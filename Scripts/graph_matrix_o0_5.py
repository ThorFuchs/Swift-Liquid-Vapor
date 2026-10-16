#!/usr/bin/env python3
"""Serialized O0.5 diagnostics built on the supplied graph_matrix.py generators.

Uses no candidate lock. Every case has its own scratch, repository/manifest cache,
configuration, security and compiler module cache. Samples are evidence, not a
claim of a SwiftPM defect. Only disposable probe storage is optionally reclaimed.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('supplied_graph_matrix', ROOT / 'Development/O0_5-Briefing/Scripts/graph_matrix.py')
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + '\n')

def process_tree(pid):
    raw = subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,%cpu,rss,comm'], text=True)
    lines = raw.splitlines()
    found = {pid}
    for _ in range(10):
        before = len(found)
        for line in lines[1:]:
            parts = line.split(None, 5)
            if len(parts) == 6 and int(parts[1]) in found:
                found.add(int(parts[0]))
        if len(found) == before:
            break
    return '\n'.join([lines[0]] + [line for line in lines[1:] if int(line.split()[0]) in found]) + '\n'

def other_swiftpm(pid):
    raw = subprocess.check_output(['ps', '-axo', 'pid,ppid,comm'], text=True)
    return [line for line in raw.splitlines()[1:]
            if line.split()[0] != str(pid) and
            any(line.rstrip().endswith('/'+name) for name in ['swift-package','swift-build','swift-test'])]

def run(argv, cwd, env, logs, timeout, sample_after=120, quiet_after=45, minimum_free_bytes=0):
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / 'resolve.log'
    start = now(); tick = time.monotonic(); last_size = 0; last_activity = tick
    sampled = False; samples = []; snapshots = []; next_snapshot = 0; resource_stop = False
    disk_before = shutil.disk_usage(cwd)._asdict()
    print('START ' + str(cwd.name) + ' ' + json.dumps(argv), flush=True)
    with log.open('wb') as output:
        process = subprocess.Popen(argv, cwd=cwd, env=env, stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        while process.poll() is None and time.monotonic() - tick < timeout:
            if minimum_free_bytes and shutil.disk_usage(cwd).free < minimum_free_bytes:
                resource_stop = True
                break
            elapsed = time.monotonic() - tick
            size = log.stat().st_size
            if size != last_size:
                last_size = size; last_activity = time.monotonic()
            if elapsed >= next_snapshot:
                snapshots.append({'utc': now(), 'elapsed_seconds': round(elapsed, 2), 'tree': process_tree(process.pid),
                                  'other_swiftpm': other_swiftpm(process.pid),
                                  'log_bytes': size, 'seconds_since_output': round(time.monotonic()-last_activity, 2),
                                  'disk_free_bytes': shutil.disk_usage(cwd).free})
                next_snapshot += 30
                save(logs/'process-snapshots.json', snapshots)
            if elapsed >= sample_after and time.monotonic()-last_activity >= quiet_after and not sampled:
                sampled = True
                sample_path = logs/'process-sample.txt'
                result = subprocess.run(['sample', str(process.pid), '1', '10', '-file', str(sample_path)],
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20)
                samples.append({'argv':['sample',str(process.pid),'1','10','-file',str(sample_path)], 'exit_code':result.returncode, 'output':result.stdout})
                save(logs/'sample-command.json', samples)
                print('SAMPLE ' + cwd.name + ' at ' + str(round(elapsed)) + 's', flush=True)
            save(logs/'live-process.json', {'pid':process.pid,'argv':argv,'started_utc':start,'elapsed_seconds':round(elapsed,2),'log_bytes':size,'last_activity_seconds_ago':round(time.monotonic()-last_activity,2)})
            time.sleep(1)
        timed_out = process.poll() is None and not resource_stop
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGINT)
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        code = 125 if resource_stop else 124 if timed_out else process.returncode
    result = {'argv':argv,'cwd':str(cwd),'started_utc':start,'ended_utc':now(), 'pid':process.pid,
              'exit_code':code,'child_returncode':process.returncode,'timed_out':timed_out,'timeout_seconds':timeout,
              'resource_stop':resource_stop,'minimum_free_bytes':minimum_free_bytes,
              'elapsed_seconds':round(time.monotonic()-tick,2),'stdout_stderr':str(log),
              'log_sha256':BASE.sha256(log),'disk_before':disk_before,'disk_after':shutil.disk_usage(cwd)._asdict(),
              'samples':samples,'last_output':log.read_text(errors='replace')[-5000:]}
    save(logs/'resolve-command.json', result)
    print('END ' + cwd.name + ' exit=' + str(code), flush=True)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--timeout-seconds',type=int,default=480)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--reclaim-completed-storage',action='store_true')
    args = parser.parse_args()
    assert 10 <= args.timeout_seconds <= 3600
    output = args.output.resolve(); output.mkdir(parents=True,exist_ok=True)
    env = os.environ.copy()
    env['DEVELOPER_DIR']='/Applications/Xcode-beta.app/Contents/Developer'
    env['SDKROOT']='/Applications/Xcode-beta.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX27.2.sdk'
    swift = '/Applications/Xcode-beta.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swift'
    report = {'date':'2026-10-16','started_utc':now(),'candidate_lock_used':False,'serialized':True,'results':[]}
    for name, products in BASE.CASES.items():
        case = output/name
        package, source = BASE.content(name,products)
        BASE.safe_write(case/'Package.swift',package)
        BASE.safe_write(case/'Sources/Probe/Probe.swift',source)
        paths = {key:case/key for key in ['scratch','cache','configuration','security','module-cache']}
        for path in paths.values(): path.mkdir(exist_ok=True)
        case_env = env.copy()
        case_env['CLANG_MODULE_CACHE_PATH']=str(paths['module-cache'])
        case_env['SWIFTPM_MODULECACHE_OVERRIDE']=str(paths['module-cache'])
        case_env['PYTHONPYCACHEPREFIX']=str(case/'python-cache')
        command = [swift,'package','--package-path',str(case),'--scratch-path',str(paths['scratch']),
                   '--cache-path',str(paths['cache']),'--config-path',str(paths['configuration']),
                   '--security-path',str(paths['security']),'--manifest-cache','local','--very-verbose','resolve']
        row={'case':name,'manifest_sha256':BASE.sha256(case/'Package.swift'),'paths':{k:str(v) for k,v in paths.items()},
             'selected_environment':{k:case_env[k] for k in ['DEVELOPER_DIR','SDKROOT','CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE']}}
        if not args.dry_run:
            row.update(run(command,case,case_env,case/'logs',args.timeout_seconds))
            lock=case/'Package.resolved'
            row['resolved_file']=json.loads(lock.read_text()) if lock.exists() else None
            row['resolved_sha256']=BASE.sha256(lock) if lock.exists() else None
            if args.reclaim_completed_storage and name != 'combined':
                row['reclaimed_disposable_paths']=[]
                for key in ['scratch','cache','module-cache']:
                    path=paths[key]
                    shutil.rmtree(path)
                    row['reclaimed_disposable_paths'].append(str(path))
        else:
            row['dry_run_command']=command
        report['results'].append(row)
        save(output/'graph-matrix-results.json',report)
    report['ended_utc']=now(); save(output/'graph-matrix-results.json',report)
    return int(any(row.get('exit_code',0)!=0 for row in report['results']))

if __name__=='__main__':
    raise SystemExit(main())
