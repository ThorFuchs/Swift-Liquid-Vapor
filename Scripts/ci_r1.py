#!/usr/bin/env python3
"""Fail-closed, job-scoped SwiftPM selection and bounded native qualification.

Operator inputs: R1_XCODE_DEVELOPER_DIR and R1_SWIFT_TOOLCHAIN. No PATH fallback,
host configuration changes, SDK validation bypass, or repository cache seeding.
"""
from pathlib import Path
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if not __debug__:
    raise SystemExit('Run qualification with Python assertions enabled')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def capture(argv, env=None):
    return subprocess.check_output(argv, env=env, text=True, stderr=subprocess.STDOUT, timeout=30).strip()


def selection():
    env = os.environ.copy()
    developer = Path(env['R1_XCODE_DEVELOPER_DIR']).absolute()
    release = Path(env['R1_SWIFT_TOOLCHAIN']).absolute()
    assert developer.is_dir() and release.is_dir(), 'Required toolchain directories missing'
    env['DEVELOPER_DIR'] = str(developer)
    compiler = Path(capture(['xcrun', '--find', 'swiftc'], env))
    sdk = Path(capture(['xcrun', '--sdk', 'macosx', '--show-sdk-path'], env))
    libraries = developer / 'Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm'
    swift = release / 'usr/bin/swift'
    package_manager = release / 'usr/bin/swift-package'
    assert compiler.name == 'swiftc', 'Compiler must use the swiftc driver name'
    assert compiler.is_relative_to(developer), 'Compiler is outside selected Xcode'
    assert sdk.is_relative_to(developer), 'SDK is outside selected Xcode'
    assert sdk.is_dir() and swift.is_file() and package_manager.is_file()
    required = [libraries / 'ManifestAPI/libPackageDescription.dylib',
                libraries / 'PluginAPI/libPackagePlugin.dylib']
    assert all(p.is_file() for p in required), 'Missing native manifest/plugin libraries'
    # Reject inherited overrides rather than silently changing an operator's selection.
    for key, value in [('SWIFT_EXEC', compiler), ('SWIFTPM_CUSTOM_LIBS_DIR', libraries)]:
        assert key not in env or env[key] == str(value), 'Conflicting override: ' + key
        env[key] = str(value)
    env['SDKROOT'] = str(sdk)
    # This exact release binary was qualified in O0.5. Other releases need review.
    assert sha(package_manager) == 'dcfa941b8ffec3aa150e016db96581b6856c69c0ba8a8d843f4bc8224bd238a3', 'Unreviewed SwiftPM binary'
    compiler_version = capture([str(compiler), '--version'], env)
    pm_version = capture([str(swift), 'package', '--version'], env)
    assert 'Swift version 6.4' in compiler_version, compiler_version
    assert '6.4.0' in pm_version, pm_version
    record = {
        'swiftpm_version': pm_version, 'compiler_version': compiler_version,
        'xcode': capture(['xcodebuild', '-version'], env),
        'sdk_version': capture(['xcrun', '--sdk', 'macosx', '--show-sdk-version'], env),
        'sdk_settings_sha256': sha(sdk / 'SDKSettings.json'),
        'os': capture(['sw_vers']), 'architecture': platform.machine(),
        'hardware': capture(['sysctl', '-n', 'hw.model']),
        'environment': {k: env[k] for k in ['DEVELOPER_DIR', 'SDKROOT', 'SWIFT_EXEC', 'SWIFTPM_CUSTOM_LIBS_DIR']},
        'binary_sha256': {str(p): sha(p) for p in [swift, package_manager, compiler, *required]},
        'remote_ci': bool(env.get('GITHUB_ACTIONS')), 'runner_name': env.get('RUNNER_NAME'),
    }
    # R2 hardening: a different compiler/SDK/ManifestAPI with the same major
    # Swift version is not the reviewed combination. Never silently bless it.
    policy_path = ROOT / 'Documentation/Qualification/R2/SUPPORTED_TOOLCHAIN.json'
    policy = json.loads(policy_path.read_text())
    for key in ['architecture', 'xcode', 'sdk_version', 'sdk_settings_sha256']:
        assert record[key] == policy[key], 'Unreviewed toolchain field: ' + key
    roles = dict(swift=swift, package_manager=package_manager, compiler_driver=compiler,
                 manifest_library=required[0], plugin_library=required[1])
    for role, path in roles.items():
        assert record['binary_sha256'][str(path)] == policy['binary_sha256'][role], 'Unreviewed binary: ' + role
    record['supported_toolchain_policy_sha256'] = sha(policy_path)
    return str(swift), env, record


def snapshot(package):
    files = [package / 'Package.swift']
    for directory in ['Sources', 'Tests', 'Examples']:
        files.extend(p for p in (package / directory).rglob('*') if p.is_file())
    return {str(p.relative_to(package)): sha(p) for p in sorted(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package-path', type=Path, default=ROOT)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--logs', type=Path, required=True)
    parser.add_argument('--label', required=True)
    parser.add_argument('--expected-lock', type=Path, default=ROOT / 'Package.resolved')
    parser.add_argument('--consumer-lock', action='store_true', help='Consumer originHash differs; require all complete frozen pin records, including locations')
    parser.add_argument('--require-cold', action='store_true', help='Refuse populated profile paths or an existing root lock')
    parser.add_argument('--timeout', type=int, default=1800)
    parser.add_argument('--reserve-mib', type=int, default=1024)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    assert args.command and args.command[0] in ['package', 'build', 'test', 'run']
    package, profile = args.package_path.absolute(), args.profile.absolute()
    logs = args.logs.absolute() / args.label
    logs.mkdir(parents=True, exist_ok=False)
    # All jobs using this package's script serialize. Other host jobs are recorded.
    profile.mkdir(parents=True, exist_ok=True)
    (ROOT / '.build').mkdir(exist_ok=True)
    with (ROOT / '.build/r1-operation.lock').open('w') as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            swift, env, attestation = selection()
        except Exception as error:
            (logs / 'selection-failure.json').write_text(json.dumps({'exit_code': 2, 'reason': str(error), 'swiftpm_operation_spawned': False}, indent=2) + '\n')
            return 2
        paths = {k: profile / k for k in ['scratch', 'cache', 'configuration', 'security', 'module-cache']}
        provenance = {k: {'existed': p.exists(), 'empty': not p.exists() or not any(p.iterdir())} for k, p in paths.items()}
        for p in paths.values():
            p.mkdir(parents=True, exist_ok=True)
        env['CLANG_MODULE_CACHE_PATH'] = str(paths['module-cache'])
        env['SWIFTPM_MODULECACHE_OVERRIDE'] = str(paths['module-cache'])
        attestation.update(paths={k: str(p) for k, p in paths.items()}, cache_before=provenance,
                           disk_before=shutil.disk_usage(package)._asdict(), source_before=snapshot(package),
                           lock_before=sha(package / 'Package.resolved') if (package / 'Package.resolved').exists() else None)
        (logs / 'attestation.json').write_text(json.dumps(attestation, indent=2) + '\n')
        if args.require_cold and (attestation['lock_before'] is not None or any(not p['empty'] for p in provenance.values())):
            (logs / 'preflight-refusal.json').write_text(json.dumps({'exit_code': 2, 'reason': 'Cold lane requires empty independent profile paths and no root lock'}) + '\n')
            return 2
        if shutil.disk_usage(package).free < args.reserve_mib * 1024**2:
            (logs / 'preflight-refusal.json').write_text(json.dumps({'exit_code': 125, 'reason': 'Insufficient safety reserve', 'free': shutil.disk_usage(package).free, 'reserve_mib': args.reserve_mib}) + '\n')
            return 125
        spec = importlib.util.spec_from_file_location('bounded_o05', ROOT / 'Scripts/graph_matrix_o0_5.py')
        bounded = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bounded)
        kind, *tail = args.command
        argv = [swift, kind, '--package-path', str(package), '--scratch-path', str(paths['scratch']),
                '--cache-path', str(paths['cache']), '--config-path', str(paths['configuration']),
                '--security-path', str(paths['security']), '--manifest-cache', 'local', *tail]
        result = bounded.run(argv, package, env, logs, args.timeout, minimum_free_bytes=args.reserve_mib * 1024**2)
        result.update(source_before=attestation['source_before'], source_after=snapshot(package),
                      lock_before=attestation['lock_before'], lock_after=sha(package / 'Package.resolved') if (package / 'Package.resolved').exists() else None)
        (logs / 'command.json').write_text(json.dumps(result, indent=2) + '\n')
        if result['exit_code'] == 0 and kind == 'package' and tail[-1] == 'resolve':
            generated = package / 'Package.resolved'
            shutil.copyfile(generated, logs / 'generated.Package.resolved')
            expected = json.loads(args.expected_lock.read_text())
            actual = json.loads(generated.read_text())
            if args.consumer_lock:
                without_origin = lambda lock: {k: v for k, v in lock.items() if k != 'originHash'}
                equal = without_origin(actual) == without_origin(expected)
            else:
                equal = actual == expected
            (logs / 'lock-comparison.json').write_text(json.dumps({'equal': equal, 'consumer_origin_hash_ignored': args.consumer_lock, 'complete_pins_required': True, 'generated_sha256': sha(generated), 'expected_sha256': sha(args.expected_lock)}, indent=2) + '\n')
            if not equal:
                print('Generated graph differs from frozen lock; stop, do not re-pin', file=sys.stderr)
                return 3
        assert result['source_before'] == result['source_after'], 'Source changed during command'
        return result['exit_code']


if __name__ == '__main__':
    sys.exit(main())
