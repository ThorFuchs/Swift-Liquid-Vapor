#!/usr/bin/env python3
"""Verify R4 host reruns, unchanged R3 maps and compact checkpoint evidence."""
from pathlib import Path
import base64, hashlib, json, re, shlex, uuid
ROOT = Path(__file__).resolve().parents[1]
EV = ROOT/'Evidence/R4-2026-10-16'
DOC = ROOT/'Documentation/Qualification/R4'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, x): p.write_text(json.dumps(x,indent=2)+'\n')
if not __debug__: raise SystemExit('Assertions required')
prior=json.loads((ROOT/'Evidence/R3-2026-10-16/FINAL_NATIVE_VERIFICATION.json').read_text())
root={n:sha(ROOT/n) for n in prior['root_source_snapshot']}
assert root==prior['root_source_snapshot']
host=ROOT/'Development/R2-HostPolicy'
files=[host/'Package.swift']+list((host/'Sources').rglob('*.swift'))+list((host/'Tests').rglob('*.swift'))
snapshot={str(p.relative_to(host)):sha(p) for p in sorted(files)}
assert sha(ROOT/'Package.resolved')=='96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e'
assert sha(host/'Package.resolved')==prior['host_lock_sha256']
without=lambda d:{k:v for k,v in d.items() if k!='originHash'}
assert without(json.loads((ROOT/'Package.resolved').read_text()))==without(json.loads((host/'Package.resolved').read_text()))
lanes={}; captures=[]; logarrays=[]
labels=['host-debug-final','host-release-final','host-address-final']
expected_codes={400:'bad_request',401:'unauthorized',403:'forbidden',404:'not_found',405:'method_not_allowed',413:'content_too_large',415:'unsupported_media_type',429:'too_many_requests',500:'internal_error',503:'service_unavailable'}
ids=set()
for label in labels:
 d=json.loads((EV/label/'command.json').read_text());text=(EV/label/'resolve.log').read_text()
 assert d['exit_code']==0 and not d['timed_out'] and not d['resource_stop']
 assert d['source_before']==d['source_after']==snapshot
 assert d['lock_before']==d['lock_after']==prior['host_lock_sha256']
 assert sha(EV/label/'resolve.log')==d['log_sha256']
 summary=re.search(r'Test run with (\d+) tests in (\d+) suites passed[^\n]*',text)
 assert summary and int(summary[1])==6 and int(summary[2])==3
 assert 'sensitive-' not in text and 'private-' not in text, 'Native output sentinel leak'
 if 'address' in label:
  assert '--sanitize' in d['argv'] and 'address' in d['argv']
  assert not re.search(r'ERROR: (AddressSanitizer|LeakSanitizer)|SUMMARY: AddressSanitizer',text)
 lines=text.splitlines()
 for marker in ['R2_CANCELLATION confirmed_suspension=true typed_cancellation=true status=503','R2_CONCURRENCY TCP overlap=17 successes=16 safe_failure=1 exact_bytes=true','R2_PUBLIC_CONSUMER TCP lifecycle and exact HTML bytes PASS']:
  assert marker in text
 for prefix,count in [('R2_HTTP ',78),('R3_HTTP ',90)]:
  rows=[json.loads(l[len(prefix):]) for l in lines if l.startswith(prefix)]
  assert len(rows)==count
  assert {r['environment'] for r in rows}=={'development','testing','production'}
  assert {r['release_compilation'] for r in rows}==({'true'} if 'release' in label else {'false'})
  for r in rows:
   b=base64.b64decode(r['body_base64'],validate=True);o=json.loads(b)
   assert set(o)=={'error','code','request_id'} and o['error'] is True
   assert b==('{"error":true,"code":"'+o['code']+'","request_id":"'+o['request_id']+'"}').encode()
   assert o['code']==expected_codes[int(r['status'])]
   uuid.UUID(o['request_id']);assert o['request_id'] not in ids;ids.add(o['request_id'])
   assert r['sentinel_absent']=='true'
   assert 'Cache-Control:no-store' in r['headers'] and 'Content-Type:application/json' in r['headers']
   if prefix=='R3_HTTP ':
    assert 'X-Host-Reviewed:active' in r['headers'] and 'Access-Control-Allow-Origin:https://example.test' in r['headers']
   r.update(lane=label,kind=prefix.strip(),body_sha256=hashlib.sha256(b).hexdigest());captures.append(r)
 arrays=[json.loads(l[len('R3_LOGS '):]) for l in lines if l.startswith('R3_LOGS ')]
 assert len(arrays)==3 and all(len(a)==34 for a in arrays)
 for a in arrays:
  assert all(set(e)=={'message','category','status','request_id'} and e['message']=='host_policy_event' for e in a)
  assert sum(e['category']=='authentication_denied' for e in a)==2
  assert sum(e['category']=='audit_denied' for e in a)==1
 logarrays.append(dict(lane=label,logs=arrays))
 assert text.count('R3_COMPOSITION environment=')==3
 d['test_summary']=summary[0];lanes[label]=d
 # Selection itself already fail-closes against exact R2 policy; verify persisted record again.
 a=json.loads((EV/label/'attestation.json').read_text());policy=json.loads((ROOT/'Documentation/Qualification/R2/SUPPORTED_TOOLCHAIN.json').read_text())
 for key in ['architecture','xcode','sdk_version','sdk_settings_sha256']: assert a[key]==policy[key]
 assert a['supported_toolchain_policy_sha256']==sha(ROOT/'Documentation/Qualification/R2/SUPPORTED_TOOLCHAIN.json')
allcommands=[]
for p in sorted(EV.glob('*/command.json')):
 d=json.loads(p.read_text());allcommands.append({k:d[k] for k in ['argv','exit_code','elapsed_seconds','timed_out','resource_stop','log_sha256']}|{'label':p.parent.name,'source_stable':d['source_before']==d['source_after'],'qualified_final_lane':p.parent.name in labels})
result=dict(root_source_snapshot=root,root_snapshot_sha256=prior['root_snapshot_sha256'],root_execution='UNCHANGED_HISTORICAL_R2_NOT_RERUN',host_source_snapshot=snapshot,host_snapshot_sha256=hashlib.sha256(json.dumps(snapshot,sort_keys=True).encode()).hexdigest(),root_lock_sha256=sha(ROOT/'Package.resolved'),host_lock_sha256=sha(host/'Package.resolved'),lanes=lanes,all_commands=allcommands,http_capture_count=len(captures),new_composition_capture_count=sum(r['kind']=='R3_HTTP' for r in captures),typed_sink_events=sum(len(a) for x in logarrays for a in x['logs']))
guidance=json.loads((EV/'GUIDANCE_SNAPSHOT.json').read_text())
assert all(sha(ROOT/n)==h for n,h in guidance.items())
assert snapshot==prior['host_source_snapshot'], 'Host source must remain frozen at R3'
result['guidance_snapshot']=guidance
result['qualification_reason']='Explicit user V1 rerun after consumer README edits; no new runtime behavior'
write(EV/'FINAL_NATIVE_VERIFICATION.json',result)
write(EV/'HTTP_POLICY_RESPONSES.json',captures);write(EV/'TYPED_LOG_RESPONSES.json',logarrays)
write(DOC/'HOST_SOURCE_AND_LOCK.json',{k:result[k] for k in ['root_source_snapshot','root_snapshot_sha256','host_source_snapshot','host_snapshot_sha256','root_lock_sha256','host_lock_sha256']})
report=['# R4 affected host rerun — 16 October 2026','', 'Shipping root unchanged: R2 62/62 Debug, Release and full ASan receipts are historical. R4 does not rerun or combine root and host counts.','', '| R4 host lane | Exit | Tests/suites | Seconds |','| --- | --- | --- | --- |']
for label,d in lanes.items():report.append(f"| {label} | {d['exit_code']} | 6/3 | {d['elapsed_seconds']} |")
report+=['',f"Each host lane retains all five original R2 test functions plus one existing R3 three-environment composition test. Per lane: 78 original failure vectors + 90 existing composition failure vectors = 168 closed JSON captures. Across three lanes: {len(captures)} captures (270 composition, 234 original regressions). These are HTTP vectors, not test-function counts. Additional per lane: three HEAD, three preflight, three authenticated success checks, exact raw/escaped HTML consumer, suspended cancellation and 17 overlapping requests (16 successes/one failure).",'', 'Existing composition tests verify 32 existing-layer side effects per environment, real sessions/auth.require, fixed CORS/preflight, Basic/Bearer, 405 Allow, 429 rate/retry, 503 retry, returned/thrown failures, inner default ErrorMiddleware, unsupported 418/302 and 405-without-Allow. Closed logging captures 34 typed messages per environment (31 terminal failures including HEAD, two authentication audits, one audit denial), correlated by generated request ID; raw ambient logs are suppressed. Native tests assert no synthetic secret reaches tested bodies/headers/log sink. The scanner verifies no sentinel prefixes in final native output. Success responses remain host-trusted, not generally scrubbed.','', 'All operations use reviewed Swift 6.4, Xcode 27.2 compiler/SDK 27.2 on macOS 27.0 arm64, warm task-private profiles, strict concurrency and warnings-as-errors, frozen complete locks. Exact selection binary hashes, source before/after and exit evidence are in each lane attestation/command JSON. ASan object/runtime audit is separate. No external CI, TSan execution or 26.2 runtime claim.','', '## Every R4 native attempt','']
for d in allcommands:report.append(f"- `{d['label']}` exit {d['exit_code']}, {d['elapsed_seconds']} seconds; timeout={d['timed_out']}, resource_stop={d['resource_stop']}.")
report+=['', 'R4 changes consumer README prose only and reruns these lanes because the direct V1 request explicitly requires host Debug/Release/ASan after documentation changes. Host source/test bytes, root bytes, pins and runtime policy are unchanged from R3. These are six existing test functions re-executed, not new functions; old R3 runs are not relabeled. The original R3 compiler failures, invalidated Release and source snapshots remain immutable in the retained archive, not rerun in R4. No new CI surrogate, cold resolution, TSan diagnostic or minimum-runtime run is performed.', '', '## Exact native commands', '']
for d in allcommands:report+=['```sh',shlex.join(d['argv']),'```','']
(DOC/'TESTS_AND_COMMANDS.md').write_text('\n'.join(report).rstrip()+'\n')
print('Verified R4 host rerun: 6 tests/3 suites per host lane;',len(captures),'closed TCP captures')
