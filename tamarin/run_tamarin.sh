#!/usr/bin/env bash
# AI-BEGIN A-013
# Proves all lemmas for the four variants and writes results/tamarin_summary.txt
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" == "Darwin" ]]; then export LC_ALL="${LC_ALL:-en_US.UTF-8}"; else export LC_ALL="${LC_ALL:-C.UTF-8}"; fi
mkdir -p ../results
{
  echo "Tamarin $(tamarin-prover --version 2>/dev/null | grep -o 'tamarin-prover [0-9.]*' | head -1)"
  for v in XOR UNBOUND BOUND BOUND_KC; do
    start=$(date +%s)
    tamarin-prover --prove -D="$v" fig5_keyid.spthy > "out_$v.txt" 2>&1
    echo "== $v ($(( $(date +%s) - start )) s)"
    grep -E "^\s+(executable|key_secrecy|agreement) " "out_$v.txt"
  done
} | tee ../results/tamarin_summary.txt
echo "Full proofs and attack traces: tamarin/out_<VARIANT>.txt"
echo "To see an attack graph: tamarin-prover interactive -D=XOR .  then open http://127.0.0.1:3001"
# AI-END A-013
