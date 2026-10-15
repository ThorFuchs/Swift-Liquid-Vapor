#!/usr/bin/env python3
"""Run a qualification command, preserving its exact invocation, output and status."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
evidence = root / "Evidence/Native-2026-10-16"
evidence.mkdir(parents=True, exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--timeout-seconds', type=int, default=1800)
parser.add_argument('label')
parser.add_argument('command', nargs=argparse.REMAINDER)
args = parser.parse_args()
label, command = args.label, args.command
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
timed_out = False
with (evidence / (label + ".log")).open("w") as output:
    process = subprocess.Popen(command, cwd=root, stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        exit_code = process.wait(timeout=args.timeout_seconds)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGINT)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        exit_code = 124
record = dict(command=command, shell_command=shlex.join(command), cwd=str(root),
              started_utc=started, ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              exit_code=exit_code, timed_out=timed_out, timeout_seconds=args.timeout_seconds, log=label + ".log")
(evidence / (label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record))
print((evidence / (label + ".log")).read_text()[-3000:])
sys.exit(exit_code)
