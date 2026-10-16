#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$(mktemp -d)/exact-name-probe"
trap 'rm -rf "$(dirname "$BIN")"' EXIT
swift --version
swiftc -swift-version 6 -parse-as-library "$ROOT/ExactNameProbe.swift" -o "$BIN"
"$BIN"
