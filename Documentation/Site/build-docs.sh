#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Builds the DocC archive of LiquidVapor with the toolchain's own docc.
# The website runs this script on the documented release, so it lives next to the website.
# Usage: Documentation/Site/build-docs.sh [output]     default: .build/docs/LiquidVapor.doccarchive
set -euo pipefail
cd "$(dirname "$0")/../.."
out="${1:-.build/docs/LiquidVapor.doccarchive}"
graphs=.build/docs-symbol-graphs
rm -rf "$graphs" "$out"
mkdir -p "$graphs" "$(dirname "$out")"
# dump-symbol-graph rebuilds the graphs every time; its output folder differs by platform.
written=$(swift package dump-symbol-graph --minimum-access-level public | sed -n 's/^Files written to //p')
cp "$written"/LiquidVapor.symbols.json "$graphs/"
find "$written" -name 'LiquidVapor@*.symbols.json' -exec cp {} "$graphs/" \;
# Warnings fail the build. 2.0.0-beta.1 has no guides and an unresolved link in its
# doc comments, so its reference is built without the guides and without this check.
catalog=Sources/LiquidVapor/Documentation.docc
args=(convert)
if [ -d "$catalog" ]; then args+=("$catalog" --warnings-as-errors); fi
args+=(--additional-symbol-graph-dir "$graphs"
    --fallback-display-name LiquidVapor
    --fallback-bundle-identifier com.github.thorfuchs.swift-liquid-vapor
    --output-path "$out")
if command -v docc >/dev/null; then docc "${args[@]}"; else xcrun docc "${args[@]}"; fi
echo "Documentation written to $out"
