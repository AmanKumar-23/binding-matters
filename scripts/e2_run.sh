#!/usr/bin/env bash
# AI-BEGIN A-026
# E2 (sprint S7), exactly as pre-registered in logs/preregistration.md: the four designs (published
# variant, or the closest) x refill 10 and 1 kbit/s x 30 replicates x 60 s, then the fault cell.
# Usage:  bash scripts/e2_run.sh        (overnight; charger on, Low Power Mode off)
# Writes data/raw/e2/e2_<tag>*.csv and _env.json; log: logs/e2-<date>.txt.
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
git diff --quiet && git diff --cached --quiet || { echo "uncommitted changes: commit them first"; exit 1; }
if command -v caffeinate >/dev/null; then caffeinate -i -w $$ & fi
# Pre-registered settings (logs/preregistration.md, section 3)
DESIGNS=muckle_sharp_off,muckle_pp_off,hovelmanns_on,ch_on
REPLICATES=30; DURATION=60; FAULT_PROB=0.05; FAULT_REPLICATES=10
mkdir -p data/raw/e2
LOG="logs/e2-$(date +%Y%m%d).txt"
{
  echo "E2, $(date '+%F %T'), git $(git rev-parse --short HEAD)"
  if command -v pmset >/dev/null; then pmset -g batt | head -1; pmset -g | grep -i lowpowermode || true; fi
  python -m bench.harness --e2 --protocols "$DESIGNS" --refills 10000,1000 --replicates "$REPLICATES" \
    --duration "$DURATION" --out data/raw/e2
  python -m bench.harness --e2 --protocols "$DESIGNS" --refills 10000 --replicates "$FAULT_REPLICATES" \
    --duration "$DURATION" --kme-args "--fail-prob $FAULT_PROB" --out data/raw/e2
  echo "E2 finished $(date '+%F %T')"
} 2>&1 | tee "$LOG"
# AI-END A-026
