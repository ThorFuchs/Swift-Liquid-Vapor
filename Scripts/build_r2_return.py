#!/usr/bin/env python3
"""Build an immutable self-contained R2 review ZIP, with exact source reconstruction.

Run only after final local commit and clean Git. No remote actions or publication.
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = 'f4e6578204ea327df48263dac6c1f309cbbe7f75'
NAME = 'Swift-Liquid-Vapor-R2-Return-2026-10-16'
OUT = ROOT / 'Return' / NAME
ARCHIVE = OUT.with_suffix('.zip')
EV = ROOT / 'Evidence/R2-2026-10-16'
DOC = ROOT / 'Documentation/Qualification/R2'
PRIOR = ROOT / 'Return/Swift-Liquid-Vapor-R1-Final-2026-10-16.zip'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)

if not __debug__:
    raise SystemExit('Run return verification with Python assertions enabled')
assert not git('status', '--porcelain').strip(), 'Commit/review changes before packaging'
assert git('branch', '--show-current').decode().strip() == 'codex/r2-release-policy'
assert git('rev-parse', 'codex/r1-release-hardening').decode().strip() == BASE
assert sha(PRIOR) == '8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64'
assert not OUT.exists() and not ARCHIVE.exists(), 'Never overwrite a return'
head = git('rev-parse', 'HEAD').decode().strip()
tree = git('rev-parse', 'HEAD^{tree}').decode().strip()
tracked = git('ls-files', '-z').decode().split('\0')[:-1]
source_bytes = sum((ROOT / n).stat().st_size for n in tracked)
needed = 256 * 1024**2 + 4 * (source_bytes + PRIOR.stat().st_size)
assert shutil.disk_usage(ROOT).free >= needed, 'Insufficient measured packaging headroom'
OUT.mkdir(parents=True)
for name in ['STATUS.md', 'CI_TRUST_REVIEW.md', 'HTTP_POLICY_AND_TESTS.md', 'UNICODE_POLICY_DECISION.md',
             'TSAN_PLATFORM_STATUS.md', 'TSAN_ISSUE_DRAFT.md', 'LEGAL_AND_RELEASE_DECISION.md',
             'TEST_REPORT.md', 'R2_CASE_RESULTS.json', 'COMMANDS_AND_TOOLCHAIN.md', 'EVIDENCE_POLICY.md',
             'SUPPORTED_TOOLCHAIN.json']:
    shutil.copyfile(DOC / name, OUT / name)
source = OUT / 'source'
source.mkdir()
for name in tracked:
    target = source / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / name, target)
# Full R2 raw receipts include ignored *.log files. Do not copy caches/binaries.
shutil.copytree(EV, OUT / 'logs/R2')
shutil.copyfile(EV / 'CI_RUN_REPORT.json', OUT / 'CI_RUN_REPORT.json')
shutil.copyfile(ROOT / 'Package.resolved', OUT / 'GENERATED_PACKAGE_RESOLVED.json')
shutil.copyfile(ROOT / 'Development/R2-HostPolicy/Package.resolved', OUT / 'HOST_GENERATED_PACKAGE_RESOLVED.json')
(OUT / 'prior').mkdir()
shutil.copyfile(PRIOR, OUT / 'prior' / PRIOR.name)
patch = git('diff', '--binary', '--full-index', BASE, head)
(OUT / 'SOURCE_DIFF.patch').write_bytes(patch)
(OUT / 'PUBLIC_API_DIFF.patch').write_bytes(git('diff', '--full-index', BASE, head, '--', 'Package.swift', 'Sources'))
bundle = OUT / 'source.git.bundle'
subprocess.run(['git', 'bundle', 'create', str(bundle), 'refs/heads/codex/r2-release-policy',
                'refs/heads/codex/r1-release-hardening', 'refs/heads/codex/o0-5-graph-native-vapor'], cwd=ROOT, check=True, capture_output=True)
verified = subprocess.run(['git', 'bundle', 'verify', str(bundle)], cwd=ROOT, capture_output=True, text=True)
assert verified.returncode == 0
baseline = dict(r1_commit=BASE, r2_commit=head, r2_tree=tree, r2_branch='codex/r2-release-policy',
                o0_5_commit='c1fea23150a9e82ee935db1b64f480be76ebb646',
                prior_archive_sha256=sha(PRIOR), source_diff_sha256=sha(OUT / 'SOURCE_DIFF.patch'),
                generated_lock_sha256=sha(ROOT / 'Package.resolved'),
                host_generated_lock_sha256=sha(ROOT / 'Development/R2-HostPolicy/Package.resolved'),
                root_source_snapshot=json.loads((EV / 'FINAL_NATIVE_VERIFICATION.json').read_text())['root_source_snapshot'],
                shipping_source_diff=git('diff', BASE, head, '--', 'Sources', 'Package.swift').decode(),
                git_remotes=git('remote', '-v').decode(), clean_tree=True,
                upstreams={'Swift-Liquid': 'fb81cf4ff01f1bf098ceb5fff65638b1271294e0', 'Vapor': '88754c79b3bb298e2ff2765b092691aae8c757b1'},
                tracked_source_file_count=len(tracked), package_scope='Full tracked source; full raw R2 logs; immutable prior R1 ZIP',
                publication='HOLD; no remote/push/merge/PR/tag/release/license/settings action')
assert baseline['shipping_source_diff'] == '' and baseline['git_remotes'] == ''
(OUT / 'SOURCE_BASELINE.json').write_text(json.dumps(baseline, indent=2) + '\n')
(OUT / 'PACKAGING_VERIFICATION.json').write_text(json.dumps(dict(bundle_exit=verified.returncode,
    bundle_output=verified.stdout + verified.stderr, packaging_required_free_bytes=needed,
    source_bytes=source_bytes, source_files=len(tracked), private_review_only=True), indent=2) + '\n')
files = sorted(p for p in OUT.rglob('*') if p.is_file())
manifest = ''.join(sha(p) + '  ' + str(p.relative_to(OUT)) + '\n' for p in files)
(OUT / 'MANIFEST.sha256').write_text(manifest)
with zipfile.ZipFile(ARCHIVE, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file():
            z.write(p, NAME + '/' + str(p.relative_to(OUT)))
with zipfile.ZipFile(ARCHIVE) as z:
    assert z.testzip() is None
    rows = z.read(NAME + '/MANIFEST.sha256').decode().splitlines()
    assert len(rows) == len(files)
    assert len(z.namelist()) == len(files) + 1
    for row in rows:
        digest, name = row.split('  ', 1)
        assert hashlib.sha256(z.read(NAME + '/' + name)).hexdigest() == digest
receipt = dict(archive=str(ARCHIVE), sha256=sha(ARCHIVE), bytes=ARCHIVE.stat().st_size,
               source_commit=head, source_tree=tree, manifest_entries_verified=len(files),
               crc='PASS', bundle='PASS', independent_patch_reconstruction='PENDING_SEPARATE_CHECK')
ARCHIVE.with_suffix('.verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
