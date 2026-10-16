#!/usr/bin/env python3
"""Independently verify returned bytes, clone bundle and reconstruct the exact tree."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile

archive = Path(sys.argv[1]).absolute()
name = archive.stem
prefix = name + '/'
if not __debug__:
    raise SystemExit('Run return verification with Python assertions enabled')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names = z.namelist()
    assert len(names) == len(set(names))
    listed = set()
    for row in z.read(prefix + 'MANIFEST.sha256').decode().splitlines():
        digest, relative = row.split('  ', 1)
        assert not Path(relative).is_absolute() and '..' not in Path(relative).parts
        path = prefix + relative
        assert hashlib.sha256(z.read(path)).hexdigest() == digest, relative
        listed.add(path)
    assert set(names) == listed | {prefix + 'MANIFEST.sha256'}
    baseline = json.loads(z.read(prefix + 'SOURCE_BASELINE.json'))
    verification = json.loads(z.read(prefix + 'logs/R2/FINAL_NATIVE_VERIFICATION.json'))
    lock = z.read(prefix + 'GENERATED_PACKAGE_RESOLVED.json')
    assert hashlib.sha256(lock).hexdigest() == '96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e'
    assert json.loads(lock)['pins'] == json.loads(z.read(prefix + 'HOST_GENERATED_PACKAGE_RESOLVED.json'))['pins']
    for path, digest in verification['root_source_snapshot'].items():
        assert hashlib.sha256(z.read(prefix + 'source/' + path)).hexdigest() == digest
    for path, digest in verification['host_source_snapshot'].items():
        assert hashlib.sha256(z.read(prefix + 'source/Development/R2-HostPolicy/' + path)).hexdigest() == digest
    prior = z.read(prefix + 'prior/Swift-Liquid-Vapor-R1-Final-2026-10-16.zip')
    assert hashlib.sha256(prior).hexdigest() == '8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64'
    with tempfile.TemporaryDirectory(prefix='r2-return-independent-') as td:
        tmp = Path(td)
        bundle = tmp / 'source.git.bundle'
        bundle.write_bytes(z.read(prefix + 'source.git.bundle'))
        patch = tmp / 'source.patch'
        patch.write_bytes(z.read(prefix + 'SOURCE_DIFF.patch'))
        repo = tmp / 'reconstruction'
        def run(*args):
            return subprocess.check_output(args, cwd=repo if repo.exists() else tmp, stderr=subprocess.STDOUT)
        run('git', 'clone', '--no-checkout', str(bundle), str(repo))
        run('git', 'checkout', '--detach', baseline['r1_commit'])
        run('git', 'apply', '--index', '--whitespace=error-all', str(patch))
        reconstructed = run('git', 'write-tree').decode().strip()
        assert reconstructed == baseline['r2_tree']
        files = run('git', 'ls-files', '-z').decode().split('\0')[:-1]
        assert len(files) == baseline['tracked_source_file_count']
        for path in files:
            assert (repo / path).read_bytes() == z.read(prefix + 'source/' + path), path
        run('git', 'bundle', 'verify', str(bundle))
receipt_path = archive.with_suffix('.verification.json')
receipt = json.loads(receipt_path.read_text())
assert receipt['sha256'] == hashlib.sha256(archive.read_bytes()).hexdigest()
receipt.update(independent_patch_reconstruction='PASS', reconstructed_tree=reconstructed,
               source_files_byte_compared=len(files), native_source_maps='PASS',
               frozen_root_and_host_pins='PASS', immutable_prior_R1_zip='PASS')
receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
