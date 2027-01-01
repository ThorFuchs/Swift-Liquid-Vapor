#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Starts the example server, sends GET requests and prints the answers.

    python3 Documentation/Site/Example/ask.py / /typo
"""
import http.client
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

EXAMPLE = Path(__file__).resolve().parent
SHOWN = ("content-type", "content-length")

subprocess.run(["swift", "build", "-q", "--product", "Server"], cwd=EXAMPLE, check=True, stdout=sys.stderr)
binaries = subprocess.run(["swift", "build", "--show-bin-path"], cwd=EXAMPLE, check=True, capture_output=True, text=True)
with socket.socket() as probe:
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
# Vapor lets HOSTNAME and PORT override the address in main.swift, and containers set HOSTNAME.
environment = {name: value for name, value in os.environ.items() if name not in ("HOSTNAME", "PORT")}
server = subprocess.Popen([Path(binaries.stdout.strip()) / "Server", str(port)],
                          cwd=EXAMPLE, env=environment, stdout=sys.stderr)
try:
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            break
        except OSError:
            if server.poll() is not None:
                sys.exit("The server stopped.")
            time.sleep(.1)
    answers = []
    for path in sys.argv[1:]:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read().decode()
        headers = [f"{name}: {response.headers[name]}" for name in SHOWN if name in response.headers]
        answers.append("\n".join([f"GET {path}", "", f"{response.status} {response.reason}", *headers, "", body]).rstrip())
        connection.close()
    print("\n\n".join(answers))
finally:
    server.terminate()
    server.wait(timeout=20)
