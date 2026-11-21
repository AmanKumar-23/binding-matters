#!/usr/bin/env bash
# AI-BEGIN A-013
# Runs everything: tests, attack demo, benchmark, analysis, Tamarin (if installed).
# Usage: ./run_all.sh            (RUNS=200 ./run_all.sh for a quick pass)
set -euo pipefail
cd "$(dirname "$0")"
source .venv/bin/activate
if command -v brew >/dev/null; then export OPENSSL_ROOT_DIR="${OPENSSL_ROOT_DIR:-$(brew --prefix openssl@3)}"; fi
mkdir -p results

echo "== 1/5 Unit tests"
python -m pytest -q -p no:warnings tests

echo "== 2/5 Dependent-key attack demo"
python -m attacks.dependent_key_demo 2>/dev/null | tee results/attack_demo.txt

echo "== 3/5 Benchmark (plug in the charger, close other apps; about 5 minutes)"
python -m bench.harness --runs "${RUNS:-1000}" --warmup 50 --latencies 0,10 --cooldown "${COOLDOWN:-5}"

echo "== 4/5 Analysis and figures"
python -m analysis.analyze 2>/dev/null

echo "== 5/5 Tamarin model"
if command -v tamarin-prover >/dev/null; then
  ./tamarin/run_tamarin.sh
else
  echo "tamarin-prover not installed; skipping (brew install tamarin-prover/tap/tamarin-prover)"
fi
echo
echo "Done. See results/ and results/figs/."
# AI-END A-013
