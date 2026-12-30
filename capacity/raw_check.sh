#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++17 raw_table.cpp -o "$tmp/reader"
for pair in 4sep:294 4mix:2934 8sep:8246 8mix:2140253 16sep:4194377;do
 "$tmp/reader" "${pair#*:}" < "examples/deg${pair%:*}.txt"
done
