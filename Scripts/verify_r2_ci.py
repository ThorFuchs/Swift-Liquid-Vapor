#!/usr/bin/env python3
"""Offline workflow trust checks. Requires operator-provisioned PyYAML 6.0.3.

Models GitHub's job-if predicate; does not attest remote protection/runner settings.
"""
from pathlib import Path
import ast
import hashlib
import itertools
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
if not __debug__ or yaml.__version__ != '6.0.3':
    raise SystemExit('Require Python assertions and operator-provisioned PyYAML 6.0.3')
path = ROOT / '.github/workflows/ci.yml'
workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
assert set(workflow['on']) == {'push', 'workflow_dispatch'}
assert workflow['on']['push']['branches'] == ['main']
assert workflow['permissions'] == {'contents': 'read'}
assert set(workflow['jobs']) == {'swift-6-4-vapor-5'}
job = workflow['jobs']['swift-6-4-vapor-5']
assert job['runs-on'] == ['self-hosted', 'macOS', 'ARM64', 'swift-6.4']
assert all('${{ runner.' not in value for value in job.get('env', {}).values()), 'Runner context is not available at job-level env'
expression = job['if'].strip().removeprefix('${{').removesuffix('}}').strip()
keys = ['vars.R2_TRUSTED_RUNNER_ENABLED', 'github.ref_protected', 'github.event_name', 'github.ref']
for key in keys:
    expression = expression.replace(key, key.replace('.', '_'))
expression = expression.replace('&&', ' and ').replace('||', ' or ')
expression = ' '.join(expression.split())
tree = ast.parse(expression, mode='eval')
assert all(isinstance(n, (ast.Expression, ast.BoolOp, ast.Compare, ast.Name, ast.Load,
                         ast.Constant, ast.And, ast.Or, ast.Eq)) for n in ast.walk(tree))
assert {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} == {k.replace('.', '_') for k in keys}
rows = []
for event, ref, protected, enabled in itertools.product(
    ['push', 'workflow_dispatch', 'pull_request', 'pull_request_target', 'workflow_run'],
    ['refs/heads/main', 'refs/heads/contributor', 'refs/pull/42/merge'], [False, True], ['', 'false', 'true']
):
    values = dict(zip([k.replace('.', '_') for k in keys], [enabled, protected, event, ref]))
    actual = bool(eval(compile(tree, '<workflow job-if>', 'eval'), {'__builtins__': {}}, values))
    expected = event in ['push', 'workflow_dispatch'] and ref == 'refs/heads/main' and protected and enabled == 'true'
    assert actual == expected, values
    rows.append(dict(event=event, ref=ref, protected=protected, enabled=enabled, runner_eligible=actual))
steps = job['steps']
actions = [s for s in steps if 'uses' in s]
assert [s['uses'] for s in actions] == [
    'actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683',
    'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
]
assert actions[0]['with']['persist-credentials'] == 'false'
assert actions[0]['with']['ref'] == '${{ github.sha }}'
assert 'run_id' in actions[0]['with']['path'] and 'run_attempt' in actions[0]['with']['path']
text = path.read_text()
assert not re.search(r'\b(secrets\.|pull_request_target:|pull_request:|sudo |actions/cache@)', text)
assert '--require-cold' in text and '--disable-automatic-resolution' in text
record = dict(status='PASS_LOCAL_MODEL', workflow_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
              evaluated_combinations=len(rows), runner_assignment_model=rows,
              external_configuration_verified=False, yaml_version=yaml.__version__)
if len(sys.argv) == 2:
    Path(sys.argv[1]).write_text(json.dumps(record, indent=2) + '\n')
print(f'PASS: {len(rows)} event/ref/protection/opt-in combinations; no PR runner path; pinned read-only checkout')
