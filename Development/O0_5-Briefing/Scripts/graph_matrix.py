#!/usr/bin/env python3
"""Swift-Liquid/Vapor 5 dependency-graph isolation utility.

By default ONLY creates 3 disposable SwiftPM probe roots and prints commands;
no subprocesses, network calls or modifications to the production repository.
Run on a qualified development Mac with --run to execute bounded, serialized
operations. Captures all command output and SHA-256 of completed resolutions.
This is diagnostic infrastructure, not proof that a dependency graph is valid.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import time

LIQUID = "fb81cf4ff01f1bf098ceb5fff65638b1271294e0"
VAPOR = "88754c79b3bb298e2ff2765b092691aae8c757b1"
CASES = {"liquid-only": ("Liquid",), "vapor-only": ("Vapor",), "combined": ("Liquid", "Vapor")}


def content(name: str, products: tuple[str, ...]) -> tuple[str, str]:
    deps = []
    target = []
    imports = []
    if "Liquid" in products:
        deps.append(f'        .package(url: "https://github.com/ThorFuchs/Swift-Liquid.git", revision: "{LIQUID}")')
        target.append('            .product(name: "Liquid", package: "Swift-Liquid")')
        imports.append("import Liquid")
    if "Vapor" in products:
        deps.append(f'        .package(url: "https://github.com/vapor/vapor.git", revision: "{VAPOR}")')
        target.append('            .product(name: "Vapor", package: "vapor")')
        imports.append("import Vapor")
    pkg = "\n".join([
        "// swift-tools-version: 6.4",
        "import PackageDescription",
        "let package = Package(",
        f'    name: "LiquidVaporGraphProbe-{name}",',
        '    platforms: [.macOS("26.2")],',
        '    products: [.library(name: "Probe", targets: ["Probe"])],',
        "    dependencies: [", ",\n".join(deps), "    ],",
        '    targets: [.target(name: "Probe", dependencies: [', ",\n".join(target), "    ])],",
        "    swiftLanguageModes: [.v6]",
        ")", "",
    ])
    swift = "\n".join(imports+["public struct GraphProbe: Sendable { public init() {} }",""])
    return pkg, swift


def safe_write(path: Path, expected: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") != expected:
        raise SystemExit(f"Probe file was edited: {path}. Use a fresh --output path; do not overwrite.")
    path.write_text(expected, encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_bounded(argv: list[str], cwd: Path, env: dict[str,str], logpath: Path, timeout: int) -> dict:
    started = now_iso(); tick=time.monotonic(); timed_out=False; code=None
    with logpath.open('wb') as f:
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code=p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out=True
            try: os.killpg(p.pid, signal.SIGTERM)
            except ProcessLookupError: pass
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                try:os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:pass
                p.wait()
            code=124
    return {"argv": argv, "exit_code": code, "timed_out": timed_out,
            "started_utc": started, "ended_utc": now_iso(),
            "elapsed_seconds_diagnostic_only": round(time.monotonic()-tick,2),
            "log_file": str(logpath), "log_sha256": sha256(logpath)}


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, required=True, help='A caller-owned disposable diagnostics directory')
    modes=ap.add_mutually_exclusive_group()
    modes.add_argument('--run', action='store_true', help='Execute bounded, sequential SwiftPM commands (Mac only)')
    modes.add_argument('--dry-run', action='store_true', help='Only produce manifests; default')
    ap.add_argument('--phase', choices=['resolve','build','both'],default='resolve')
    ap.add_argument('--timeout-seconds',type=int,default=480)
    ap.add_argument('--jobs', type=int,default=4)
    ap.add_argument('--developer-dir', type=Path, help='Xcode developer directory; otherwise use DEVELOPER_DIR')
    args=ap.parse_args()
    if args.timeout_seconds<10 or args.timeout_seconds>3600:ap.error('timeout bound must be 10..3600 seconds')
    if not 1<=args.jobs<=16:ap.error('jobs must be 1..16')
    out=args.output.expanduser().resolve()
    out.mkdir(parents=True,exist_ok=True)
    matrix=[]
    for name,products in CASES.items():
        directory=out/name
        manifest,swift=content(name,products)
        safe_write(directory/'Package.swift',manifest)
        safe_write(directory/'Sources/Probe/Probe.swift',swift)
        matrix.append({"case":name,"source_revision_pins":{"Swift-Liquid": LIQUID if 'Liquid' in products else None,"Vapor":VAPOR if 'Vapor' in products else None},"root":str(directory),"manifest_sha256":sha256(directory/'Package.swift')})
    report={"schema_version":1,"purpose":"diagnostic graph isolation, not production qualification", "generated_utc":now_iso(),"cases":matrix,"phase":args.phase,"executed":args.run,"results":[]}
    if not args.run:
        print('Generated 3 probe manifests with pinned SHAs; NO network or SwiftPM executed.')
        for x in matrix:print(' -',x['case'],x['root'])
        print('On qualified Mac: python3 Scripts/graph_matrix.py --output <path> --run --phase resolve')
        (out/'graph-matrix-dry-run.json').write_text(json.dumps(report,indent=2)+'\n')
        return 0
    if platform.system()!='Darwin':raise SystemExit('--run requires a development Mac and a qualified Xcode 27/Swift 6.4 toolchain')
    env=os.environ.copy()
    dev=args.developer_dir or (Path(env['DEVELOPER_DIR']) if env.get('DEVELOPER_DIR') else None)
    if dev is None:raise SystemExit('Set DEVELOPER_DIR to the intended Xcode developer directory; do not default to CommandLineTools')
    if not dev.exists():raise SystemExit('DEVELOPER_DIR path does not exist: '+str(dev))
    env['DEVELOPER_DIR']=str(dev)
    env.pop('SDKROOT',None)
    env.setdefault('CLANG_MODULE_CACHE_PATH',str(out/'clang-module-cache'))
    (out/'clang-module-cache').mkdir(exist_ok=True)
    # Host commands are recorded with finite bounds, including SDK toolchain selection.
    for key,cmd in [('xcode-version',['xcodebuild','-version']),('swift-version',['swift','--version']),('xcrun-swift',['xcrun','--find','swift']),('xcrun-sdk',['xcrun','--show-sdk-path'])]:
        row=run_bounded(cmd,out,env,out/(key+'.log'),20)
        report['results'].append({'step':key,**row})
        if row['exit_code']!=0:
            (out/'graph-matrix-results.json').write_text(json.dumps(report,indent=2)+'\n')
            raise SystemExit('Toolchain check failed; see '+str(out/(key+'.log')))
    swiftlog=(out/'swift-version.log').read_text(errors='replace')
    if '6.4' not in swiftlog:
        (out/'graph-matrix-results.json').write_text(json.dumps(report,indent=2)+'\n')
        raise SystemExit('Not Swift 6.4: refusing package graph test; see '+str(out/'swift-version.log'))
    for item in matrix: # strict sequencing, never parallel
        directory=Path(item['root'])
        name=item['case']
        scratch=directory/'.build'
        cache=directory/'.swiftpm-cache'
        cache.mkdir(exist_ok=True)
        (directory/'logs').mkdir(exist_ok=True)
        base=['--package-path',str(directory),'--scratch-path',str(scratch),'--cache-path',str(cache)]
        result=None
        if args.phase in ('resolve','both'):
            cmd=['swift','package',*base,'resolve']
            result=run_bounded(cmd,directory,env,directory/'logs/resolve.log',args.timeout_seconds)
            report['results'].append({'case':name,'phase':'resolve',**result})
            lock=directory/'Package.resolved'
            report['results'][-1]['candidate_lock_sha256']=sha256(lock) if lock.exists() else None
            print(name,'resolve:',result['exit_code'],'timeout:',result['timed_out'],flush=True)
        if args.phase in ('build','both'):
            # A build is meaningful only after an explicitly successful resolution.
            prior=directory/'logs/resolve.log'
            previous=out/'graph-matrix-results.json'
            qualified_resolve=(result is not None and result['exit_code']==0 and not result['timed_out'])
            if not qualified_resolve and previous.exists():
                old=json.loads(previous.read_text()); qualified_resolve=any(v.get('case')==name and v.get('phase')=='resolve' and v.get('exit_code')==0 and not v.get('timed_out') for v in old.get('results',[]))
            if not qualified_resolve or not (directory/'Package.resolved').exists():
                report['results'].append({'case':name,'phase':'build','skipped':'no certified completed resolve of this probe'})
                continue
            cmd=['swift','build',*base,'-c','debug','--jobs',str(args.jobs),'--force-resolved-versions']
            result=run_bounded(cmd,directory,env,directory/'logs/build.log',args.timeout_seconds)
            report['results'].append({'case':name,'phase':'build',**result})
            print(name,'build:',result['exit_code'],'timeout:',result['timed_out'],flush=True)
    (out/'graph-matrix-results.json').write_text(json.dumps(report,indent=2)+'\n')
    problems=[x for x in report['results'] if x.get('exit_code') not in (0,None) or x.get('timed_out') or x.get('skipped')]
    print('Diagnostic evidence:',out/'graph-matrix-results.json','problems:',len(problems))
    return 0 if not problems else 1

if __name__=='__main__':raise SystemExit(main())
