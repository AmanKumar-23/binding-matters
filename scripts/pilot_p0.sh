#!/usr/bin/env bash
# AI-BEGIN A-026
# Pilot P0 (sprint S4; methodology Section 4) on the M2.
#  1. E1 procedure at 200 runs per cell (50 warm-up runs per cell, 200-run sub-blocks with GC off,
#     5 s pauses, seed 2026) for the 9 E1 cells at 0, 10 and 50 ms key-server latency, in four
#     configurations: busy-wait 0 or 1 ms before each timed run x re-warm 0 or 50 discarded runs after
#     each pause. Within each latency the four configurations run back to back, in a rotated order.
#  2. E2 pilot: the four designs (published variant, or the closest: Muckle++-style index only) x
#     refill 10 and 1 kbit/s x 1 replicate x 60 s; then the fault cell candidate: 10 kbit/s with 5%
#     injected key-server failures, 1 replicate per design.
# Output: data/raw/pilot-p0/ (committed with the pre-registration); log: logs/pilot-p0-<date>.txt.
# About 50 minutes. Charger on, Low Power Mode off, other apps closed; caffeinate keeps the Mac awake.
# Test overrides (cloud only): OUT, RUNS, WARMUP, COOLDOWN, DURATION, LATS.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f .venv/bin/activate ]] && source .venv/bin/activate
if command -v caffeinate >/dev/null; then caffeinate -i -w $$ & fi
OUT=${OUT:-data/raw/pilot-p0}
RUNS=${RUNS:-200}; WARMUP=${WARMUP:-50}; COOLDOWN=${COOLDOWN:-5}; DURATION=${DURATION:-60}
LATS=${LATS:-"0 10 50"}
E2_DESIGNS=muckle_sharp_off,muckle_pp_off,hovelmanns_on,ch_on
mkdir -p "$OUT" logs
LOG="logs/pilot-p0-$(date +%Y%m%d).txt"

run() {   # run <label> <harness args...>: one harness call with its wall time
  local t0=$(date +%s)
  echo "== $1 (started $(date '+%H:%M:%S'))"
  shift
  python -m bench.harness "$@" --out "$OUT" | grep -E "^wrote|E2 replicate"
  echo "   wall time $(( $(date +%s) - t0 )) s"
}

{
  echo "Pilot P0, $(date '+%F %T'), git $(git rev-parse --short HEAD)$(git diff --quiet || echo ' (dirty)')"
  if command -v pmset >/dev/null; then pmset -g batt | head -1; pmset -g | grep -i lowpowermode || true; fi
  CONFIGS=("0 0" "1 0" "0 50" "1 50")       # busy-wait ms, re-warm runs
  k=0
  for LAT in $LATS; do
    for i in 0 1 2 3; do
      set -- ${CONFIGS[$(( (i + k) % 4 ))]}
      run "E1 pilot: ${LAT} ms, busy-wait $1 ms, re-warm $2" --protocols e1 --latencies "$LAT" \
        --runs "$RUNS" --warmup "$WARMUP" --block 200 --cooldown "$COOLDOWN" \
        --busy-wait-ms "$1" --rewarm "$2" --session 0
    done
    k=$(( k + 1 ))
  done
  run "E2 pilot: 10 and 1 kbit/s" --e2 --protocols "$E2_DESIGNS" --refills 10000,1000 \
    --replicates 1 --duration "$DURATION"
  run "E2 fault cell: 10 kbit/s, 5% injected failures" --e2 --protocols "$E2_DESIGNS" --refills 10000 \
    --replicates 1 --duration "$DURATION" --kme-args "--fail-prob 0.05"
  echo "Pilot P0 finished $(date '+%F %T')"
} 2>&1 | tee "$LOG"
# AI-END A-026
