#!/usr/bin/env python3
"""Package a clean committed O0.5 snapshot and its preserved actual receipts."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BASELINE='c594cd30527bb725a31662144df5efcf0e4aaea5'
NAME='Swift-Liquid-Vapor-O0_5-2026-10-16'
PACKET=ROOT/'Return'/NAME

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

if git('status','--porcelain').strip():raise SystemExit('Commit source and metadata before packaging')
if PACKET.exists() or PACKET.with_suffix('.zip').exists():raise SystemExit('Refusing to overwrite a return')
verification=json.loads((ROOT/'Evidence/O0_5-2026-10-16/FINAL_NATIVE_VERIFICATION.json').read_text())
inputs=[ROOT/'Package.swift']
for directory in ['Sources','Tests','Examples']:
    inputs.extend(p for p in (ROOT/directory).rglob('*') if p.is_file())
snapshot={str(p.relative_to(ROOT)):sha(p) for p in sorted(inputs)}
assert snapshot==verification['source_snapshot'],'Shipping inputs differ from tested snapshot'
assert sha(ROOT/'Package.resolved')==verification['package_resolved_sha256']
assert all(lane['exit_code']==0 for lane in verification['lanes'].values())
commit=git('rev-parse','HEAD').decode().strip()
subprocess.run(['git','merge-base','--is-ancestor',BASELINE,commit],cwd=ROOT,check=True)
PACKET.mkdir(parents=True)
for relative in git('ls-files','-z').decode().split('\0'):
    if not relative:continue
    destination=PACKET/'source'/relative
    destination.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/relative,destination)
for folder,label in [('O0_5-2026-10-16','O0_5'),('Native-2026-10-16','original-core-and-failures')]:
    shutil.copytree(ROOT/'Evidence'/folder,PACKET/'logs'/label)
for path in (ROOT/'Documentation/Qualification/O0_5').iterdir():
    if path.is_file():shutil.copy2(path,PACKET/path.name)
shutil.copy2(ROOT/'Package.resolved',PACKET/'Package.resolved')
(PACKET/'source.patch').write_bytes(git('diff','--binary',BASELINE,commit))
subprocess.run(['git','bundle','create',str(PACKET/'source.git.bundle'),'--all'],cwd=ROOT,check=True)
bundle_check=subprocess.run(['git','bundle','verify',str(PACKET/'source.git.bundle')],cwd=ROOT,capture_output=True,text=True)
(PACKET/'BUNDLE_VERIFY.txt').write_text(bundle_check.stdout+bundle_check.stderr)
bundle_check.check_returncode()

source={
    'date':'2026-10-16','timezone':'Europe/Berlin','source_commit':commit,
    'baseline_commit':BASELINE,'parent_commit':git('rev-parse',commit+'^').decode().strip(),
    'branch':git('branch','--show-current').decode().strip(),
    'working_tree':'clean at packaging','git_remotes':git('remote','-v').decode(),
    'changed_files':git('diff','--name-status',BASELINE,commit).decode().splitlines(),
    'shipping_source_test_example_manifest_diff':git('diff',BASELINE,commit,'--','Sources','Tests','Examples','Package.swift','Package.resolved').decode(),
    'upstreams':json.loads((ROOT/'Documentation/References/UPSTREAM_LOCK.json').read_text()),
    'lock_qualification':'Genuine normal-resolver output; native Debug/Release build and complete 57-test suites qualified on the recorded tool selection',
    'package_resolved_sha256':sha(ROOT/'Package.resolved'),
    'package_resolved':json.loads((ROOT/'Package.resolved').read_text()),
    'tested_snapshot_sha256':verification['snapshot_sha256'],
    'publication':'No push, merge, adapter release tag or public release performed'
}
(PACKET/'SOURCE_AND_LOCK.json').write_text(json.dumps(source,indent=2)+'\n')
commands=[]
evidence=ROOT/'Evidence/O0_5-2026-10-16'
for path in sorted(evidence.rglob('resolve-command.json')):
    record=json.loads(path.read_text())
    commands.append({'receipt':str(path.relative_to(ROOT)),'argv':record['argv'],
                     'cwd':record['cwd'],'started_utc':record['started_utc'],
                     'ended_utc':record['ended_utc'],'exit_code':record['exit_code'],
                     'elapsed_seconds':record['elapsed_seconds'],'timed_out':record['timed_out']})
    enhanced=path.parent/'command.json'
    if enhanced.exists():
        extra=json.loads(enhanced.read_text())
        commands[-1]['selected_environment']=extra.get('selected_environment')
        commands[-1]['guard_scope']=extra.get('guard_scope','host')
    commands[-1]['resource_stop']=record.get('resource_stop',False)
(PACKET/'TOOLCHAIN_AND_COMMANDS.json').write_text(json.dumps({
    'environment':json.loads((evidence/'G0_BASELINE.json').read_text()),
    'commands':commands,
    'final_native_verification':json.loads((evidence/'FINAL_NATIVE_VERIFICATION.json').read_text()),
    'note':'Exact argv arrays; exit 124 is the time bound and 125 is a disk reserve stop, not a SwiftPM diagnostic. Per-command logs include compiler/SDK invocations. Failed swift-frontend driver attempts are instrumentation failures. Native workspace guard differs explicitly from graph host guard.'
},indent=2)+'\n')
manifest=[]
for path in sorted(PACKET.rglob('*')):
    if path.is_file():manifest.append(sha(path)+'  '+path.relative_to(PACKET).as_posix())
(PACKET/'MANIFEST.sha256').write_text('\n'.join(manifest)+'\n')
archive=PACKET.with_suffix('.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in sorted(PACKET.rglob('*')):
        if path.is_file():z.write(path,path.relative_to(PACKET.parent))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for line in (PACKET/'MANIFEST.sha256').read_text().splitlines():
        expected,relative=line.split('  ',1)
        assert hashlib.sha256(z.read(NAME+'/'+relative)).hexdigest()==expected,relative
receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,
         'source_commit':commit,'baseline_commit':BASELINE,'zip_crc':'PASS',
         'manifest_entries_verified':len(manifest),'bundle_verify_exit':bundle_check.returncode}
(ROOT/'Return'/(NAME+'.verification.json')).write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
