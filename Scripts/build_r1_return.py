#!/usr/bin/env python3
"""Build an inspectable R1 return from a clean committed tree; never publish."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = 'c1fea23150a9e82ee935db1b64f480be76ebb646'
NAME = 'Swift-Liquid-Vapor-R1-Final-2026-10-16'
PACKET = ROOT / 'Return' / NAME
ZIP = PACKET.with_suffix('.zip')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert not git('status', '--porcelain').strip(), 'Commit the complete reviewed return source first'
assert not PACKET.exists() and not ZIP.exists(), 'Never overwrite an immutable return'
tracked = [ROOT / n for n in git('ls-files', '-z').decode().split('\0') if n]
source_bytes = sum(p.stat().st_size for p in tracked)
evidence_bytes = sum(p.stat().st_size for p in (ROOT / 'Evidence/R1-2026-10-16').rglob('*') if p.is_file())
git_object_bytes = sum(p.stat().st_size for p in (ROOT / '.git/objects').rglob('*') if p.is_file())
prior_bytes = (ROOT / 'Return/Swift-Liquid-Vapor-O0_5-2026-10-16.zip').stat().st_size
required = 256 * 1024**2 + 4 * (source_bytes + evidence_bytes + git_object_bytes + prior_bytes)
preflight = {'tracked_source_bytes': source_bytes, 'evidence_bytes': evidence_bytes,
             'git_object_bytes': git_object_bytes, 'prior_zip_bytes': prior_bytes,
             'required_free_bytes': required, 'actual_free_bytes': shutil.disk_usage(ROOT).free,
             'estimate': '256 MiB reserve plus four times measured inputs for source, logs, diff, bundle and ZIP'}
assert preflight['actual_free_bytes'] >= required, 'Insufficient packaging headroom: ' + json.dumps(preflight)
verification = json.loads((ROOT / 'Evidence/R1-2026-10-16/FINAL_NATIVE_VERIFICATION.json').read_text())
assert verification['source_snapshot'] == json.loads((ROOT / 'Evidence/R1-2026-10-16/final-test-release/command.json').read_text())['source_after']
for relative, digest in verification['source_snapshot'].items():
    assert sha(ROOT / relative) == digest, relative
assert sha(ROOT / 'Package.resolved') == verification['resolved_sha256']
PACKET.mkdir(parents=True)
(PACKET / 'BUILD_PREFLIGHT.json').write_text(json.dumps(preflight, indent=2) + '\n')
for name in git('ls-files', '-z').decode().split('\0'):
    if not name:
        continue
    source = ROOT / name
    target = PACKET / 'source' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
shutil.copytree(ROOT / 'Evidence/R1-2026-10-16', PACKET / 'logs/R1', dirs_exist_ok=True)
for source in (ROOT / 'Documentation/Qualification/R1').iterdir():
    if source.is_file():
        shutil.copyfile(source, PACKET / source.name)
prior = ROOT / 'Return/Swift-Liquid-Vapor-O0_5-2026-10-16.zip'
assert sha(prior) == 'cce993a4221eda2ee89117182d5bccbfe97fd00001697c08cbfb66ad7e182f95'
(PACKET / 'prior').mkdir()
shutil.copyfile(prior, PACKET / 'prior' / prior.name)
shutil.copyfile(ROOT / 'Package.resolved', PACKET / 'GENERATED_PACKAGE_RESOLVED.json')
toolchain = json.loads((ROOT / 'Evidence/R1-2026-10-16/cold-normal-resolve/attestation.json').read_text())
toolchain['sdk_settings_inspection'] = json.loads((ROOT / 'Evidence/R1-2026-10-16/sdk-settings-inspection.json').read_text())
(PACKET / 'TOOLCHAIN_ATTESTATION.json').write_text(json.dumps(toolchain, indent=2) + '\n')
shutil.copyfile(ROOT / 'Evidence/R1-2026-10-16/UNICODE_PARTIAL_PROBES.json', PACKET / 'UNICODE_PARTIAL_PROBES.json')
commit = git('rev-parse', 'HEAD').decode().strip()
source = {'source_commit': commit, 'parent': git('rev-parse', 'HEAD^').decode().strip(),
          'baseline': BASE, 'branch': git('branch', '--show-current').decode().strip(),
          'git_remotes': git('remote', '-v').decode(), 'publication': 'No merge, push, remote PR, tag or release performed',
          'upstreams': {'swift-liquid': 'fb81cf4ff01f1bf098ceb5fff65638b1271294e0', 'vapor': '88754c79b3bb298e2ff2765b092691aae8c757b1'},
          'lock_sha256': sha(ROOT / 'Package.resolved'), 'source_snapshot_sha256': verification['snapshot_sha256'],
          'source_tree': git('rev-parse', 'HEAD^{tree}').decode().strip(),
          'changed_files': git('diff', '--name-status', BASE, commit).decode().splitlines(),
          'prior_O0_5_zip_sha256': sha(prior)}
superseded = ROOT / 'Return/Swift-Liquid-Vapor-R1-2026-10-16.zip'
source['superseded_R1_zip_sha256'] = sha(superseded)
source['superseded_R1_reason'] = 'Final controlled-suspension coverage added in independent consumer; prior verified ZIP preserved separately'
(PACKET / 'PINNED_BASELINE.json').write_text(json.dumps(source, indent=2) + '\n')
(PACKET / 'SOURCE_DIFF.patch').write_bytes(git('diff', '--binary', BASE, commit))
subprocess.run(['git', 'bundle', 'create', str(PACKET / 'source.git.bundle'), '--all'], cwd=ROOT, check=True)
check = subprocess.run(['git', 'bundle', 'verify', str(PACKET / 'source.git.bundle')], cwd=ROOT, capture_output=True, text=True)
(PACKET / 'BUNDLE_VERIFY.txt').write_text(check.stdout + check.stderr)
check.check_returncode()
manifest = {str(p.relative_to(PACKET)): sha(p) for p in sorted(PACKET.rglob('*')) if p.is_file()}
(PACKET / 'MANIFEST.sha256').write_text(''.join(h + '  ' + n + '\n' for n, h in manifest.items()))
with zipfile.ZipFile(ZIP, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(PACKET.rglob('*')):
        if p.is_file():
            z.write(p, NAME + '/' + str(p.relative_to(PACKET)))
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None
    for n, h in manifest.items():
        assert hashlib.sha256(z.read(NAME + '/' + n)).hexdigest() == h, n
receipt = {'source_commit': commit, 'zip_path': str(ZIP), 'zip_bytes': ZIP.stat().st_size,
           'zip_sha256': sha(ZIP), 'zip_crc': 'PASS', 'manifest_entries_verified': len(manifest), 'bundle_verify_exit': check.returncode}
(ZIP.with_suffix('.verification.json')).write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
