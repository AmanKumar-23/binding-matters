#!/bin/bash
# AI-BEGIN A-030
# Final Tamarin proofs on the Mac for the four designs of S5 (methodology limits: 4 h per lemma, 8 h for
# P4 and P5; heap capped at 5.4 GB as in the cloud). Resumable: stop with Ctrl-C at any time and run the
# same command again; --skip-done skips every run already in a design's runs.csv for its model file.
#   Pass 1: in every design, the runs that reached a verdict in the cloud triage, quickest first.
#   Pass 2: in every design, the remaining runs, each up to its full limit (P4, P5 and P2 first, the
#           published protocol before its variants), designs in this order.
# Usage (from the repository root):  caffeinate -dimsu bash tamarin/run_final.sh [design ...]
#   e.g. bash tamarin/run_final.sh hovelmanns clermont_henrich muckle_sharp   (A-035)
set -u
cd "$(dirname "$0")"
DESIGNS="${*:-muckle_pp clermont_henrich muckle_sharp hovelmanns}"   # or name the designs, in the order to run (A-035)
plan() { if [ -f "plans/$1-final.txt" ]; then echo "plans/$1-final.txt"; else echo "plans/$1.txt"; fi; }
run() {   # design, extra options
  local d=$1; shift
  [ -f "results/$d-cloud/runs.csv" ] || { echo "skip $d: no cloud triage yet"; return; }
  python3 prove.py "models/$d.spthy" "$(plan "$d")" "results/$d-mac" --design "$d" --heap 5400m \
    --skip-done --order-from "results/$d-cloud/runs.csv" "$@" || exit $?
}
for d in $DESIGNS; do run "$d" --verdict-only; done
for d in $DESIGNS; do run "$d"; done
python3 verdicts.py
echo "run_final.sh: all designs done $(date)"
# AI-END A-030
