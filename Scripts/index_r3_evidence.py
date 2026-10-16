#!/usr/bin/env python3
"""Index immutable R3 raw evidence before the final source commit/return."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
EV=ROOT/'Evidence/R3-2026-10-16'
if not __debug__: raise SystemExit('Assertions required')
excluded={'INDEX.json','RECEIPTS.sha256'}
files=sorted(p for p in EV.rglob('*') if p.is_file() and p.name not in excluded)
rows={str(p.relative_to(EV)):{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in files}
(EV/'INDEX.json').write_text(json.dumps({'kind':'Private raw evidence, complete in R3 return ZIP','files':rows,'no_publication_approval':True},indent=2)+'\n')
files=sorted(p for p in EV.rglob('*') if p.is_file() and p.name!='RECEIPTS.sha256')
(EV/'RECEIPTS.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(EV))+'\n' for p in files))
print('Indexed',len(files),'R3 evidence assets')
