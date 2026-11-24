#!/usr/bin/env bash
# AI-BEGIN A-024
# Fig. 5 replay (Step 24, sprint S2; validation VA2) on the shared ETSI 014 oracle.
# Proves tamarin/models/hovelmanns_fig5_replay.spthy without and with the two MACs, with the
# binding KEM (default, as ML-KEM) and the non-binding KEM (-D=KEM_NOBIND), and the MAC version
# with a leaking oracle (-D=LEAK), and compares every verdict with the expected table below. Writes tamarin/results/fig5-<mac|cloud>/ (Tamarin output
# and, for every trace found, .json and .dot) and tamarin/results/fig5_summary_<mac|cloud>.txt.
# Usage:  bash tamarin/run_fig5.sh            all runs (about 15 min in the cloud; two need 4-5 GB)
#         QUICK=1 bash tamarin/run_fig5.sh    skips the two heavy runs (under 2 min)
# Works with the bash 3.2 that ships with macOS.
set -uo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" == "Darwin" ]]; then
  export LC_ALL="${LC_ALL:-en_US.UTF-8}"; HOST=mac
else
  export LC_ALL="${LC_ALL:-C.UTF-8}"; HOST=cloud
fi
MODEL=models/hovelmanns_fig5_replay.spthy
OUT=results/fig5-$HOST
SUM=results/fig5_summary_$HOST.txt
mkdir -p "$OUT"

# <run> <flags, comma-separated or none> <lemma> <expected verdict> [heavy]
# "heavy" runs need 4-5 GB of memory and a few minutes each; QUICK=1 skips them.
EXPECTED='
nomac none executable verified
nomac none swapped_kid_accepted verified
nomac none fig5_attack_trace verified
nomac none no_key_replication verified
nomac_2p -D=TWO_PARTIES dependent_key_alice falsified heavy
nomac_nobind -D=KEM_NOBIND executable verified
nomac_nobind -D=KEM_NOBIND no_key_replication falsified
nomac_nobind -D=KEM_NOBIND dependent_key_bob falsified
nomac_nobind -D=KEM_NOBIND dependent_key_alice falsified heavy
macs -D=MACS executable verified
macs -D=MACS swapped_kid_accepted falsified
macs -D=MACS dependent_key_alice verified
macs -D=MACS dependent_key_bob verified
macs -D=MACS no_key_replication verified
macs_nobind -D=MACS,-D=KEM_NOBIND executable verified
macs_nobind -D=MACS,-D=KEM_NOBIND swapped_kid_accepted falsified
macs_nobind -D=MACS,-D=KEM_NOBIND dependent_key_alice verified
macs_nobind -D=MACS,-D=KEM_NOBIND dependent_key_bob verified
macs_nobind -D=MACS,-D=KEM_NOBIND no_key_replication verified
macs_leak -D=MACS,-D=LEAK dependent_key_alice verified
macs_leak -D=MACS,-D=LEAK dependent_key_bob verified
'

# prove <run> <flags> <lemma>: one Tamarin call with wall time and peak memory; traces as json and dot
prove() {
  local run=$1 flags=$2 lemma=$3
  local base="$OUT/${run}__${lemma}" t0 t1 mem
  local args=(--prove="$lemma" --output-json="$base.json" --output-dot="$base.dot")
  [[ "$flags" != none ]] && IFS=',' read -r -a extra <<< "$flags" && args+=("${extra[@]}")
  rm -f "$base.json" "$base.dot"
  t0=$(date +%s)
  if [[ $HOST == mac ]]; then
    /usr/bin/time -l tamarin-prover "${args[@]}" "$MODEL" > "$base.txt" 2> "$base.resources"
    mem=$(awk '/maximum resident set size/ {printf "%.0f MB", $1 / 1048576}' "$base.resources")
    grep -q "processing time" "$base.txt" || cat "$base.resources" >> "$base.txt"
  else
    python3 -c 'import resource, subprocess, sys
with open(sys.argv[1], "w") as f:
    subprocess.run(sys.argv[2:], stdout=f, stderr=subprocess.STDOUT)
print("maximum resident set size %d" % (resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024))' \
      "$base.txt" tamarin-prover "${args[@]}" "$MODEL" > "$base.resources" 2>&1
    mem=$(awk '/maximum resident set size/ {printf "%.0f MB", $5 / 1048576}' "$base.resources")
  fi
  t1=$(date +%s)
  [[ -s "$base.dot" ]] || rm -f "$base.json" "$base.dot"       # keep trace files only when a trace exists
  echo "== $run $lemma: $((t1 - t0)) s, peak memory ${mem:-NA}; tamarin-prover ${args[0]} ${flags/none/} $MODEL"
}

{
  echo "Fig. 5 replay, $(date -u '+%Y-%m-%d %H:%M UTC'), $(uname -sm)"
  echo "$(tamarin-prover --version 2>/dev/null | grep -o 'tamarin-prover [0-9.]*' | head -1); maude $(maude --version 2>/dev/null | head -1)"
  while read -r run flags lemma want heavy; do
    [[ -z "$run" ]] && continue
    [[ "${QUICK:-0}" == 1 && "$heavy" == heavy ]] && continue
    prove "$run" "$flags" "$lemma"
  done <<< "$EXPECTED"

  echo
  echo "Verdicts against the expected table:"
  ok=0; bad=0
  while read -r run flags lemma want heavy; do
    [[ -z "$run" ]] && continue
    [[ "${QUICK:-0}" == 1 && "$heavy" == heavy ]] && continue
    line=$(grep -E "^[[:space:]]+$lemma \((all-traces|exists-trace)\): " "$OUT/${run}__${lemma}.txt" | head -1 | sed 's/^[[:space:]]*//')
    got=$(echo "$line" | awk '{print $3}')
    if [[ "$got" == "$want" ]]; then ok=$((ok + 1)); mark=OK; else bad=$((bad + 1)); mark="MISMATCH (expected $want)"; fi
    printf "  %-13s %-34s %-42s %s\n" "$run" "$lemma" "${line#*: }" "$mark"
  done <<< "$EXPECTED"
  echo
  if [[ $bad -eq 0 ]]; then echo "RESULT: all $ok verdicts as expected"; else echo "RESULT: $bad of $((ok + bad)) verdicts NOT as expected"; fi
} 2>&1 | tee "$SUM"
echo "Summary: tamarin/$SUM   Full output and traces: tamarin/$OUT/"
# AI-END A-024
