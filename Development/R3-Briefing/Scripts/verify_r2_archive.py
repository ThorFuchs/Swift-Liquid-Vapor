#!/usr/bin/env python3
"""Check original R2 return integrity and replayable JSON envelopes only.

Usage: python3 Scripts/verify_r2_archive.py /path/to/Swift-Liquid-Vapor-R2-Return-2026-10-16.zip
Does NOT run Swift/Vapor or claim random sentinels independently observed.
"""
import base64
import hashlib
import json
import sys
import uuid
import zipfile
from pathlib import Path

ROOT = 'Swift-Liquid-Vapor-R2-Return-2026-10-16/'
EXPECTED = 'd958f276c7fd5f7b1bffc8654c2129dcc522a0b98eee56f7ed4871df6ae45d66'


def main() -> int:
    if len(sys.argv) != 2:
        print('Usage: verify_r2_archive.py original-R2.zip',file=sys.stderr)
        return 2
    p=Path(sys.argv[1]); sha=hashlib.sha256(p.read_bytes()).hexdigest()
    if sha!=EXPECTED:raise ValueError('Original R2 ZIP SHA differs: '+sha)
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None:raise ValueError('ZIP CRC failure')
        names=set(z.namelist())
        manifest=z.read(ROOT+'MANIFEST.sha256').decode().splitlines()
        listed=set()
        for line in manifest:
            if not line.strip():continue
            if '  ' not in line:raise ValueError('Malformed manifest line')
            want,name=line.split('  ',1)
            if name.startswith('/') or '..' in Path(name).parts:raise ValueError('Unsafe archive manifest path')
            full=ROOT+name
            if full not in names:raise ValueError('Missing '+full)
            if hashlib.sha256(z.read(full)).hexdigest()!=want:raise ValueError('Changed entry '+full)
            listed.add(full)
        if names-listed-{ROOT+'MANIFEST.sha256'}:raise ValueError('Extra unlisted archive entries')
        report=json.loads(z.read(ROOT+'logs/R2/FINAL_NATIVE_VERIFICATION.json'))
        for name,want in report['root_source_snapshot'].items():
            if hashlib.sha256(z.read(ROOT+'source/'+name)).hexdigest()!=want:raise ValueError('Root snapshot mismatch '+name)
        for name,want in report['host_source_snapshot'].items():
            if hashlib.sha256(z.read(ROOT+'source/Development/R2-HostPolicy/'+name)).hexdigest()!=want:
                raise ValueError('Host snapshot mismatch '+name)
        root_digest=hashlib.sha256(json.dumps(report['root_source_snapshot'],sort_keys=True).encode()).hexdigest()
        host_digest=hashlib.sha256(json.dumps(report['host_source_snapshot'],sort_keys=True).encode()).hexdigest()
        if root_digest!=report['root_snapshot_sha256'] or host_digest!=report['host_snapshot_sha256']:
            raise ValueError('Composite source digest mismatch')
        if hashlib.sha256(z.read(ROOT+'GENERATED_PACKAGE_RESOLVED.json')).hexdigest()!=report['root_lock_sha256']:
            raise ValueError('Root lock changed')
        if hashlib.sha256(z.read(ROOT+'HOST_GENERATED_PACKAGE_RESOLVED.json')).hexdigest()!=report['host_lock_sha256']:
            raise ValueError('Host lock changed')
        captures=json.loads(z.read(ROOT+'logs/R2/HTTP_POLICY_RESPONSES.json'))
        triplets=set();ids=set();status={}
        for r in captures:
            raw=base64.b64decode(r['body_base64'],validate=True)
            if hashlib.sha256(raw).hexdigest()!=r['body_sha256']:
                raise ValueError('HTTP evidence body hash mismatch')
            obj=json.loads(raw)
            if set(obj)!={'error','code','request_id'} or obj['error'] is not True:
                raise ValueError('HTTP body not closed schema')
            uuid.UUID(obj['request_id'])
            if obj['request_id'] in ids:raise ValueError('Reused UUID across capture rows')
            ids.add(obj['request_id'])
            key=(r['lane'],r['environment'],r['case'])
            if key in triplets:raise ValueError('Duplicate response capture tuple')
            triplets.add(key)
            if 'Cache-Control:no-store' not in r['headers'] or 'Content-Type:application/json' not in r['headers']:
                raise ValueError('HTTP evidence missing closed headers')
            status[r['status']]=status.get(r['status'],0)+1
        print(json.dumps({'archive_sha256':sha,'manifest_entries_verified':len(listed),
            'root_inputs_verified':len(report['root_source_snapshot']),
            'host_inputs_verified':len(report['host_source_snapshot']),
            'root_lock_sha256':report['root_lock_sha256'],'host_lock_sha256':report['host_lock_sha256'],
            'response_structural_records_verified':len(captures),'http_status_counts':status,
            'note':'This does NOT re-execute native Swift/Vapor or independently know the random synthetic sentinels'},indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())
