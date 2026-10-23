#!/usr/bin/env python3
"""Passive owner-response/source crosswalk check; never promotes rich runtime cases."""
from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];D=R/'Documentation/Interfaces/ContentCollections/2026-10-23'
def read(p):return json.loads(p.read_text())
r=read(D/'API-RESPONSE.json');assert r==read(D/'contracts/API-RESPONSE.template.json')
requirements=read(D/'request-contracts/interface-requirements-v1.json')['rows'];cases=read(D/'request-contracts/acceptance-cases-v1.json')['cases'];response=read(D/'ACCEPTANCE_RESPONSE.json')
assert len(requirements)==32 and len(cases)==48
by={x['id']:x for x in r['requirementsResponse']};assert set(by)=={f'LVIR-{n:02}' for n in range(1,33)}
for x in requirements:
 y=by[x['id']];assert y['status']!='UNANSWERED' and y['remainingBlocker'] and y['actualEvidence'] and y['implementationStage']
 assert x['contract']==y['requestedContract'] and x['acceptanceCases']==y['acceptanceCases']
assert len(r['operations'])==8
for x in r['operations']:
 assert x['state']!='UNANSWERED' and x['admissionAndLimits'] and x['remainingBlocker']
 if x['actualPublicSymbol'] is None:assert x['exactSignature'] is None and x['sourceURL'] is None
 assert x['externalConsumerCommand'] is None or 'ordinary' in x['externalConsumerCommand']
assert r['selectedLiquidRevision']=='fb81cf4ff01f1bf098ceb5fff65638b1271294e0'
assert r['selectedVaporRevision']=='88754c79b3bb298e2ff2765b092691aae8c757b1'
lock=read(R/'Package.resolved');pins=lock['pins'];assert len(pins)==31
state={x['identity']:x['state']['revision'] for x in pins}
assert state['swift-liquid']==r['selectedLiquidRevision'] and state['vapor']==r['selectedVaporRevision']
assert hashlib.sha256((R/'Package.resolved').read_bytes()).hexdigest()=='96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e'
assert len(response['cases'])==48 and response['fullRichCasesPassed']==response['originalS12RowsPromoted']==0
actual={x['id']:x for x in response['cases']}
for x in cases:
 y=actual[x['id']]
 for k in ['requirements','owner','expected']:assert x[k]==y[k]
 assert y['state']!='PASS' and y['remainingBlocker']
trace=read(D/'request-contracts/s12-traceability-v1.json')['rows'];assert len(trace)==42
assert len({x['sourceRequirement'] for x in trace})==len({x['sourceScenario'] for x in trace})==42
assert len({f for x in trace for f in x['sourceFixtures']})==102
baseline=r['actualCheckoutRevision']
protected=['Package.swift','Package.resolved','AGENTS.md','LICENSE','NOTICE']+[str(p.relative_to(R)) for p in (R/'Sources').rglob('*') if p.is_file()]
for n in protected:assert subprocess.check_output(['git','show',baseline+':'+n],cwd=R)==(R/n).read_bytes(),n
w=R/'Development/R1-Consumer/Tests/R1ConsumerTests/ContentInterfaceOrdinaryTests.swift';s=w.read_text();assert '@testable' not in s and 'PreparedContentExposure' not in s and 'import LiquidVapor' in s and '.running' in s
print(json.dumps({'result':'PASS','scope':'Passive interface/source/traceability audit only','LVIR':32,'operations':8,'LVIC':48,'S12Requirements':42,'S12Scenarios':42,'S12SourceCases':102,'frozenPins':31,'protectedRuntimeFiles':len(protected),'newProductionSymbols':0,'fullRichCasesPassed':0},indent=2))
