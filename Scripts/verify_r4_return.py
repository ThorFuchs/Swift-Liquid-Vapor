#!/usr/bin/env python3
"""Verify compact return using the immutable locally retained R3 prerequisite."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,zipfile
p=Path(sys.argv[1]).absolute();prefix=p.stem+'/'
if not __debug__:raise SystemExit('Assertions required')
hashb=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 listed=set()
 for l in z.read(prefix+'MANIFEST.sha256').decode().splitlines():
  h,n=l.split('  ',1);assert not Path(n).is_absolute() and '..' not in Path(n).parts
  assert hashb(z.read(prefix+n))==h;listed.add(prefix+n)
 assert len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==listed|{prefix+'MANIFEST.sha256'}
 baseline=json.loads(z.read(prefix+'BASELINE.json'));native=json.loads(z.read(prefix+'logs/R4/FINAL_NATIVE_VERIFICATION.json'))
 ref=json.loads(z.read(prefix+'original_R3_reference.json'));prior=Path(ref['archive']);assert hashb(prior.read_bytes())==ref['sha256']
 for kind in ['root','host']:
  lock=z.read(prefix+('GENERATED_ROOT_PACKAGE_RESOLVED.json' if kind=='root' else 'GENERATED_HOST_PACKAGE_RESOLVED.json'))
  assert hashb(lock)==native[kind+'_lock_sha256']==baseline[kind+'_lock_sha256']
  assert native[kind+'_source_snapshot']==baseline[kind+'_source_snapshot']
 with tempfile.TemporaryDirectory(prefix='r4-independent-') as td:
  t=Path(td);repo=t/'repo'
  with zipfile.ZipFile(prior) as old:(t/'r3.bundle').write_bytes(old.read(prior.stem+'/source.git.bundle'))
  (t/'r4.bundle').write_bytes(z.read(prefix+'r4-delta.git.bundle'));(t/'changes.patch').write_bytes(z.read(prefix+'CHANGES.patch'))
  def run(*args):return subprocess.check_output(args,cwd=repo if repo.exists() else t,stderr=subprocess.STDOUT)
  run('git','clone','--no-checkout',str(t/'r3.bundle'),str(repo))
  run('git','bundle','verify',str(t/'r4.bundle'));run('git','fetch',str(t/'r4.bundle'),'refs/heads/codex/r4-checkpoint:refs/remotes/r4/checkpoint')
  assert run('git','rev-parse','refs/remotes/r4/checkpoint').decode().strip()==baseline['r4_commit']
  run('git','checkout','--detach',baseline['initial_head']);run('git','apply','--index','--whitespace=error-all',str(t/'changes.patch'))
  tree=run('git','write-tree').decode().strip();assert tree==baseline['r4_tree']
  for n in baseline['changed_files']:assert (repo/n).read_bytes()==z.read(prefix+'changed_source/'+n)
  for kind,root in [('root',repo),('host',repo/'Development/R2-HostPolicy')]:
   for n,h in native[kind+'_source_snapshot'].items():assert hashb((root/n).read_bytes())==h
  assert not run('git','diff',baseline['initial_head'],baseline['r4_commit'],'--','Sources','Tests','Package.swift','Package.resolved','Development/R2-HostPolicy/Sources','Development/R2-HostPolicy/Tests','Development/R2-HostPolicy/Package.swift','Development/R2-HostPolicy/Package.resolved','LICENSE','NOTICE','.github/workflows/ci.yml').strip()
receipt_path=p.with_suffix('.verification.json');receipt=json.loads(receipt_path.read_text());assert hashb(p.read_bytes())==receipt['sha256']
receipt.update(independent_verification='PASS',manifest_verified=len(listed),delta_bundle_and_exact_patch_tree='PASS',reconstructed_tree=tree,retained_R3_archive='PASS',changed_files_byte_compared=len(baseline['changed_files']),frozen_root_and_host_source_and_locks='PASS')
receipt_path.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
