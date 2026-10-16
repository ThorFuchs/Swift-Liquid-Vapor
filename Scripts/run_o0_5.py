#!/usr/bin/env python3
"""One bounded, serialized native SwiftPM operation with an explicit environment."""
from pathlib import Path
import argparse
import importlib.util
import json
import os
import subprocess
import time
import hashlib
import sys

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('o05_matrix',ROOT/'Scripts/graph_matrix_o0_5.py')
M=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(M)
parser=argparse.ArgumentParser()
parser.add_argument('--label',required=True)
parser.add_argument('--profile',required=True)
parser.add_argument('--package-path',type=Path,default=ROOT)
parser.add_argument('--timeout-seconds',type=int,default=480)
parser.add_argument('--sample-after',type=int,default=120)
parser.add_argument('--quiet-after',type=int,default=45)
parser.add_argument('--minimum-free-mib',type=int,default=256)
parser.add_argument('--idle-wait-seconds',type=int,default=0)
parser.add_argument('--workspace-guard',action='store_true',help='Native build/test only: block jobs in this workspace; record other projects')
parser.add_argument('--swift',default='/Applications/Xcode-beta.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swift')
parser.add_argument('--compiler',type=Path)
parser.add_argument('--swiftpm-libraries',type=Path)
parser.add_argument('--without-candidate-lock',action='store_true')
parser.add_argument('command',nargs=argparse.REMAINDER)
args=parser.parse_args()
if args.workspace_guard and args.command[0] not in ['build','test']:
    raise SystemExit('Graph/manifest operations require the host guard; workspace guard is only for native build/test')
logs=ROOT/'Evidence/O0_5-2026-10-16'/args.label
logs.mkdir(parents=True,exist_ok=True)
if (logs/'command.json').exists():
    raise SystemExit('Refusing to overwrite a completed command receipt: '+str(logs))
wait_start=time.monotonic();waits=[];last_report=-30
while True:
    processes=subprocess.check_output(['ps','-axo','pid,comm'],text=True)
    active=[line for line in processes.splitlines() if any(line.rstrip().endswith('/'+name) for name in ['swift-package','swift-build','swift-test'])]
    if args.workspace_guard and active:
        workspace_active=[]
        other=[]
        for line in active:
            pid=line.split()[0]
            result=subprocess.run(['lsof','-a','-p',pid,'-d','cwd','-Fn'],capture_output=True,text=True)
            directories=[s[1:] for s in result.stdout.splitlines() if s.startswith('n')]
            if not directories or any(p==str(ROOT) or p.startswith(str(ROOT)+'/') for p in directories):workspace_active.append(line)
            else:other.append(line)
        (logs/'other-workspace-processes.json').write_text(json.dumps({'utc':M.now(),'guard_scope':'workspace','other_swiftpm':other,'other_paths_omitted':True},indent=2)+'\n')
        active=workspace_active
    elapsed=time.monotonic()-wait_start
    if not active:break
    if elapsed-last_report>=30:
        waits.append({'utc':M.now(),'elapsed_seconds':round(elapsed,2),'active':active});last_report=elapsed
        (logs/'serialization-wait.json').write_text(json.dumps(waits,indent=2)+'\n')
        print('WAIT '+args.label+' for unrelated SwiftPM processes',flush=True)
    if elapsed>=args.idle_wait_seconds:
        (logs/'guard-refusal.json').write_text(json.dumps({
            'utc':M.now(),'runner_argv':sys.argv,'exit_code':1,
            'swiftpm_spawned':False,'waited_seconds':round(elapsed,2),'active':active
        },indent=2)+'\n')
        raise SystemExit('Refusing overlapping SwiftPM operation: '+json.dumps(active))
    time.sleep(2)
profile=ROOT/'.build/O0_5-2026-10-16'/args.profile
paths={key:profile/key for key in ['scratch','cache','configuration','security','module-cache']}
for path in paths.values():path.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env.update(DEVELOPER_DIR='/Applications/Xcode-beta.app/Contents/Developer',SDKROOT='/Applications/Xcode-beta.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX27.2.sdk',CLANG_MODULE_CACHE_PATH=str(paths['module-cache']),SWIFTPM_MODULECACHE_OVERRIDE=str(paths['module-cache']))
if args.compiler:env['SWIFT_EXEC']=str(args.compiler.absolute())
if args.swiftpm_libraries:env['SWIFTPM_CUSTOM_LIBS_DIR']=str(args.swiftpm_libraries.absolute())
kind,*command=args.command
base=['--package-path',str(args.package_path.resolve()),'--scratch-path',str(paths['scratch']),'--cache-path',str(paths['cache']),'--config-path',str(paths['configuration']),'--security-path',str(paths['security']),'--manifest-cache','local']
argv=[args.swift,kind,*base,*command]
lock=args.package_path.resolve()/'Package.resolved'
candidate=None
if args.without_candidate_lock and lock.exists():
    candidate=lock.read_bytes()
    (logs/'candidate.Package.resolved').write_bytes(candidate)
    lock.unlink()
def source_snapshot():
    package=args.package_path.resolve()
    files=[package/'Package.swift']
    for directory in ['Sources','Tests','Examples']:
        if (package/directory).exists():files.extend(p for p in (package/directory).rglob('*') if p.is_file())
    return {str(p.relative_to(package)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files) if p.exists()}
before=source_snapshot()
lock_before=hashlib.sha256(lock.read_bytes()).hexdigest() if lock.exists() else None
try:
    result=M.run(argv,args.package_path.resolve(),env,logs,args.timeout_seconds,args.sample_after,args.quiet_after,args.minimum_free_mib*1024*1024)
finally:
    if args.without_candidate_lock:
        generated=lock.read_bytes() if lock.exists() else None
        if generated is not None:
            (logs/'generated.Package.resolved').write_bytes(generated)
        if candidate is not None and ('result' not in locals() or result['exit_code']!=0):
            lock.write_bytes(candidate)
        (logs/'lock-treatment.json').write_text(json.dumps({
            'candidate_removed':candidate is not None,
            'candidate_sha256':hashlib.sha256(candidate).hexdigest() if candidate is not None else None,
            'generated_sha256':hashlib.sha256(generated).hexdigest() if generated is not None else None,
            'candidate_restored_after_failure':candidate is not None and ('result' not in locals() or result['exit_code']!=0)
        },indent=2)+'\n')
result['profile']=str(profile)
result['guard_scope']='workspace' if args.workspace_guard else 'host'
result['source_snapshot_before']=before
result['source_snapshot_after']=source_snapshot()
result['source_unchanged_during_command']=before==result['source_snapshot_after']
result['resolved_sha256_before']=lock_before
result['resolved_sha256_after']=hashlib.sha256(lock.read_bytes()).hexdigest() if lock.exists() else None
result['selected_environment']={k:env.get(k) for k in ['DEVELOPER_DIR','SDKROOT','CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','SWIFT_EXEC','SWIFTPM_CUSTOM_LIBS_DIR']}
(logs/'command.json').write_text(json.dumps(result,indent=2)+'\n')
raise SystemExit(result['exit_code'])
