#!/bin/bash
# AI-BEGIN A-036
# S8 (Step 27) on the Mac: the design copies for H3 and for re-verifying the binding rule, one Tamarin at a
# time, with the triage limit of the plans (10 min per run) and the 5.4 GB heap cap of the other runs.
#   *_kc   the design with its key-ID binding on plus key confirmation both ways (make_kc.py)
#   *_p2r  the design as published (and Muckle#+B) with a Run event for Alice (make_p2r.py)
# Usage (from the repository root):  caffeinate -dimsu bash tamarin/run_s8_designs.sh
# Stop with Ctrl-C at any time; the same command resumes (finished runs are skipped).
set -u
cd "$(dirname "$0")"
for d in muckle_pp_kc clermont_henrich_kc muckle_sharp_p2r clermont_henrich_p2r hovelmanns_kc; do
  echo "== $d $(date '+%H:%M')"
  python3 prove.py "models/$d.spthy" "plans/$d.txt" "results/$d-mac" --design "$d" --heap 5400m --skip-done || exit 1
done
echo "S8 design runs done $(date '+%H:%M')"
# AI-END A-036
