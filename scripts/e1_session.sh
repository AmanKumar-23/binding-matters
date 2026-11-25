#!/usr/bin/env bash
# AI-BEGIN A-026
# E1, one session (sprint S6), exactly as pre-registered in logs/preregistration.md.
# Usage:  bash scripts/e1_session.sh 1        (then 2 and 3, each on a different day)
# Before: charger on, Low Power Mode off, other apps closed, nothing uncommitted.
# Writes data/raw/e1/bench_<tag>.csv and its _env.json; log: logs/e1-session<N>-<date>-<time>.txt.
set -euo pipefail
S=${1:?give the session number: 1, 2 or 3}
[[ "$S" =~ ^[123]$ ]] || { echo "session must be 1, 2 or 3"; exit 1; }
cd "$(dirname "$0")/.."
source .venv/bin/activate
git diff --quiet && git diff --cached --quiet || { echo "uncommitted changes: commit them first"; exit 1; }
if command -v caffeinate >/dev/null; then caffeinate -i -w $$ & fi
# Pre-registered settings (logs/preregistration.md, section 2)
RUNS=1000; WARMUP=50; BLOCK=200; PAUSE=5; BUSY_WAIT_MS=0; REWARM=0; SEED=2026
mkdir -p data/raw/e1
LOG="logs/e1-session$S-$(date +%Y%m%d-%H%M).txt"   # start time in the name: a second start never overwrites a log (A-033)
[ -e "$LOG" ] && { echo "$LOG exists: wait a minute and start again"; exit 1; }
{
  echo "E1 session $S, $(date '+%F %T'), git $(git rev-parse --short HEAD)"
  if command -v pmset >/dev/null; then pmset -g batt | head -1; pmset -g | grep -i lowpowermode || true; fi
  python -m bench.harness --protocols e1 --latencies 0,10,50 --runs "$RUNS" --warmup "$WARMUP" \
    --block "$BLOCK" --cooldown "$PAUSE" --busy-wait-ms "$BUSY_WAIT_MS" --rewarm "$REWARM" \
    --seed "$SEED" --session "$S" --out data/raw/e1
  echo "E1 session $S finished $(date '+%F %T')"
} 2>&1 | tee "$LOG"
# AI-END A-026
