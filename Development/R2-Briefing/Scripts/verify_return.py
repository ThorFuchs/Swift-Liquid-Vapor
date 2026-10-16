#!/usr/bin/env python3
"""Verify original R1 ZIP manifest and source snapshot; no Swift execution.

Usage: python3 Scripts/verify_return.py /path/to/Swift-Liquid-Vapor-R1-Final-2026-10-16.zip
Does not extract or execute any untrusted ZIP file. Reads all entries for SHA-256.
"""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

if len(sys.argv) != 2:
    print("Usage: verify_return.py R1-return.zip", file=sys.stderr)
    raise SystemExit(2)
p=Path(sys.argv[1]);prefix='Swift-Liquid-Vapor-R1-Final-2026-10-16/'
expected_archive='8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64'
archive_hash=hashlib.sha256(p.read_bytes()).hexdigest()
if archive_hash != expected_archive:
    raise SystemExit(f"Original archive SHA-256 mismatch: {archive_hash}")
with zipfile.ZipFile(p) as z:
    if (bad:=z.testzip()) is not None:
        raise SystemExit('ZIP CRC failure at '+bad)
    names=set(z.namelist());mf=prefix+'MANIFEST.sha256'
    lines=z.read(mf).decode('utf-8').splitlines()
    listed=set()
    for row in lines:
        if not row.strip():continue
        if '  ' not in row:raise SystemExit('Malformed manifest entry')
        expected,name=row.split('  ',1)
        if name.startswith('/') or '..' in Path(name).parts:raise SystemExit('Unsafe manifest path '+name)
        fn=prefix+name
        if fn not in names:raise SystemExit('Missing '+name)
        if hashlib.sha256(z.read(fn)).hexdigest()!=expected:raise SystemExit('Hash mismatch '+name)
        listed.add(fn)
    unknown=names-listed-{mf}
    if unknown:raise SystemExit('Unlisted archive entries: '+str(sorted(unknown)[:4]))
    nv=json.loads(z.read(prefix+'logs/R1/FINAL_NATIVE_VERIFICATION.json'))
    for path,want in nv['source_snapshot'].items():
        actual=hashlib.sha256(z.read(prefix+'source/'+path)).hexdigest()
        if actual!=want:raise SystemExit('Source mismatch '+path)
    summary_hash=hashlib.sha256(json.dumps(nv['source_snapshot'],sort_keys=True).encode()).hexdigest()
    if summary_hash!=nv['snapshot_sha256']:raise SystemExit('Composite source snapshot mismatch')
    if nv['resolved_sha256']!=hashlib.sha256(z.read(prefix+'GENERATED_PACKAGE_RESOLVED.json')).hexdigest():
        raise SystemExit('Lock mismatch')
    print(json.dumps({'archive_sha256':archive_hash,'zip_crc':'PASS','manifest_entries':len(listed),
      'source_files':len(nv['source_snapshot']),'source_snapshot_sha256':summary_hash,
      'r1_lane_summary':{k:{'exit_code':v['exit_code'],'tests':v.get('test_summary')} for k,v in nv['lanes'].items() if k in ['fresh-test-debug-third','final-test-release','full-address','full-thread']},
      'note':'Native lane claims are user-supplied receipts, not executed by this script'},indent=2))
