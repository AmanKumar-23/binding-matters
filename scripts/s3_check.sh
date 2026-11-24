#!/usr/bin/env bash
# AI-BEGIN A-025
# Sprint S3 check (Step 29) on the Mac: all unit tests, then a 200-run smoke run of the E1 matrix
# (baseline + four designs x binding off/on) at 0 ms key-server latency, then its summary.
# Writes logs/pytest-s3-<date>.txt and logs/smoke-s3-<date>.txt; the smoke CSVs go to data/smoke/,
# which git ignores. Takes about 2 minutes. Works with the bash 3.2 that ships with macOS.
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
if command -v brew >/dev/null; then export OPENSSL_ROOT_DIR="${OPENSSL_ROOT_DIR:-$(brew --prefix openssl@3)}"; fi
D=$(date +%Y%m%d)
echo "== 1/2 Unit tests"
python -m pytest -q -p no:warnings tests 2>&1 | tee "logs/pytest-s3-$D.txt"
echo "== 2/2 Smoke run: 9 cells x 200 runs at 0 ms"
python -m bench.harness --protocols e1 --runs 200 --warmup 10 --latencies 0 --out data/smoke
python scripts/smoke_summary.py data/smoke | tee "logs/smoke-s3-$D.txt"
# AI-END A-025
