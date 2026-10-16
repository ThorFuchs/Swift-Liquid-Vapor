#!/usr/bin/env python3
"""Compact checkpoint return; retain immutable R3 instead of duplicating its archive."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile
R=Path(__file__).resolve().parents[1];E=R/'Evidence/R4-2026-10-16';D=R/'Documentation/Qualification/R4'
BASE='f5ac3c8f3fbaf6bcbe478e8fa4c07beca98227ce';NAME='Swift-Liquid-Vapor-R4-Return-2026-10-16';O=R/'Return'/NAME;Z=O.with_suffix('.zip')
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not __debug__:raise SystemExit('Assertions required')
assert not git('status','--porcelain').strip()
assert git('branch','--show-current').decode().strip()=='codex/r4-checkpoint'
assert git('rev-parse','codex/r3-host-composition').decode().strip()==BASE
prior=R/'Return/Swift-Liquid-Vapor-R3-Return-2026-10-16.zip'
assert sha(prior)=='decc134ce36e423969e2c5b9eeb0ffe5976216b8c923137ce14b9448509942bf'
assert not O.exists() and not Z.exists()
head=git('rev-parse','HEAD').decode().strip();tree=git('rev-parse','HEAD^{tree}').decode().strip()
protected=['Sources','Tests','Package.swift','Package.resolved','Development/R2-HostPolicy/Sources','Development/R2-HostPolicy/Tests','Development/R2-HostPolicy/Package.swift','Development/R2-HostPolicy/Package.resolved','LICENSE','NOTICE','.github/workflows/ci.yml']
assert not git('diff',BASE,head,'--',*protected).strip()
subprocess.run(['git','diff','--check',BASE,head],cwd=R,check=True)
O.mkdir(parents=True)
for p in D.iterdir():
 if p.is_file():shutil.copy2(p,O/p.name)
shutil.copytree(E,O/'logs/R4')
input=R/'.build/R4-2026-10-16/briefing'
for name in ['Conditional-Swift-Liquid','Fixtures']:
 shutil.copytree(input/name,O/name)
(O/'CHANGES.patch').write_bytes(git('diff','--binary','--full-index',BASE,head))
changed=git('diff','--name-only',BASE,head).decode().splitlines()
for n in changed:
 p=O/'changed_source'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/n,p)
(O/'GENERATED_ROOT_PACKAGE_RESOLVED.json').write_bytes((R/'Package.resolved').read_bytes())
(O/'GENERATED_HOST_PACKAGE_RESOLVED.json').write_bytes((R/'Development/R2-HostPolicy/Package.resolved').read_bytes())
base=json.loads((E/'R4_BASELINE.json').read_text());base.update(r4_commit=head,r4_tree=tree,r4_branch='codex/r4-checkpoint',changed_files=changed,changed_files_count=len(changed),shipping_and_tested_bytes_unchanged=True,git_remotes=git('remote','-v').decode(),working_tree_clean=True,source_diff_sha256=sha(O/'CHANGES.patch'))
(O/'BASELINE.json').write_text(json.dumps(base,indent=2)+'\n')
(O/'R4_BASELINE.json').write_bytes((O/'BASELINE.json').read_bytes())
bundle=O/'r4-delta.git.bundle'
subprocess.run(['git','bundle','create',str(bundle),'refs/heads/codex/r4-checkpoint','^'+BASE],cwd=R,check=True,capture_output=True)
res=subprocess.run(['git','bundle','verify',str(bundle)],cwd=R,text=True,capture_output=True);assert res.returncode==0
(O/'PACKAGING.json').write_text(json.dumps({'bundle':'incremental; prerequisite is retained exact R3 bundle','bundle_verify_exit':res.returncode,'original_R3_copied':False,'source_scope':'changed tracked files + exact binary patch and delta bundle; unchanged source in referenced R3 archive','private_inspection_only':True},indent=2)+'\n')
files=sorted(p for p in O.rglob('*') if p.is_file());(O/'MANIFEST.sha256').write_text(''.join(sha(p)+'  '+str(p.relative_to(O))+'\n' for p in files))
with zipfile.ZipFile(Z,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(O.rglob('*')):
  if p.is_file():z.write(p,NAME+'/'+str(p.relative_to(O)))
with zipfile.ZipFile(Z) as z:assert z.testzip() is None
receipt={'archive':str(Z),'sha256':sha(Z),'bytes':Z.stat().st_size,'source_commit':head,'source_tree':tree,'manifest_entries':len(files),'crc':'PASS','independent_verification':'PENDING'}
Z.with_suffix('.verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
