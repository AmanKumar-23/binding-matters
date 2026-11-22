#!/usr/bin/env bash
# AI-BEGIN A-023
# ETSI GS QKD 014 oracle, sanity check (Step 23, sprint S1; validation VA1).
# Proves tamarin/models/oracle.spthy in the four oracle settings, runs the nine mutations against the
# lemma each one must break, and compares every verdict with the expected table below.
# Writes tamarin/results/oracle-<mac|cloud>/ (full Tamarin output, traces included) and
# tamarin/results/oracle_summary_<mac|cloud>.txt.   Usage:  bash tamarin/run_oracle.sh
# Works with the bash 3.2 that ships with macOS.
set -uo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" == "Darwin" ]]; then
  export LC_ALL="${LC_ALL:-en_US.UTF-8}"; HOST=mac
else
  export LC_ALL="${LC_ALL:-C.UTF-8}"; HOST=cloud
fi
MODEL=models/oracle.spthy
OUT=results/oracle-$HOST
SUM=results/oracle_summary_$HOST.txt
mkdir -p "$OUT"

# Expected verdicts: <run> <lemma> <verified|falsified>. Runs: the four settings, then M1-M7.
EXPECTED='
honest executable verified
honest probe_executable verified
honest multi_tenant_executable verified
honest key_id_unique verified
honest delivery_named_slave_only verified
honest delivery_at_most_once verified
honest delivery_at_most_once_unless_reuse verified
honest delivered_key_matches verified
honest delivered_key_matches_unless_override verified
honest qkd_secrecy_master verified
honest qkd_secrecy_slave verified
honest qkd_secrecy_master_unless_leak_or_override verified
honest qkd_secrecy_slave_unless_leak_or_override verified
honest probe_hybrid_secrecy verified
honest probe_all_sources_compromised falsified
LEAK executable verified
LEAK probe_executable verified
LEAK multi_tenant_executable verified
LEAK key_id_unique verified
LEAK delivery_named_slave_only verified
LEAK delivery_at_most_once verified
LEAK delivery_at_most_once_unless_reuse verified
LEAK delivered_key_matches verified
LEAK delivered_key_matches_unless_override verified
LEAK qkd_secrecy_master falsified
LEAK qkd_secrecy_slave falsified
LEAK qkd_secrecy_master_unless_leak_or_override verified
LEAK qkd_secrecy_slave_unless_leak_or_override verified
LEAK probe_hybrid_secrecy verified
LEAK probe_all_sources_compromised verified
OVERRIDE executable verified
OVERRIDE probe_executable verified
OVERRIDE multi_tenant_executable verified
OVERRIDE key_id_unique verified
OVERRIDE delivery_named_slave_only verified
OVERRIDE delivery_at_most_once verified
OVERRIDE delivery_at_most_once_unless_reuse verified
OVERRIDE delivered_key_matches falsified
OVERRIDE delivered_key_matches_unless_override verified
OVERRIDE qkd_secrecy_master falsified
OVERRIDE qkd_secrecy_slave falsified
OVERRIDE qkd_secrecy_master_unless_leak_or_override verified
OVERRIDE qkd_secrecy_slave_unless_leak_or_override verified
OVERRIDE override_pending_usable verified
OVERRIDE probe_hybrid_secrecy verified
OVERRIDE probe_all_sources_compromised verified
REUSE executable verified
REUSE probe_executable verified
REUSE multi_tenant_executable verified
REUSE key_id_unique verified
REUSE delivery_named_slave_only verified
REUSE delivery_at_most_once falsified
REUSE delivery_at_most_once_unless_reuse verified
REUSE delivered_key_matches verified
REUSE delivered_key_matches_unless_override verified
REUSE qkd_secrecy_master verified
REUSE qkd_secrecy_slave verified
REUSE qkd_secrecy_master_unless_leak_or_override verified
REUSE qkd_secrecy_slave_unless_leak_or_override verified
REUSE reuse_issue_usable verified
REUSE probe_hybrid_secrecy verified
REUSE probe_all_sources_compromised falsified
M1_SWAPPED_PAIR executable falsified
M2_NO_DELETE delivery_at_most_once falsified
M3_ANY_SLAVE delivery_named_slave_only falsified
M4_WRONG_KEY delivered_key_matches falsified
M5_CHANNEL qkd_secrecy_master falsified
M6_NO_QKD_IN_KDF probe_hybrid_secrecy falsified
M7_DEAD_REVEAL probe_all_sources_compromised falsified
M8_DUP_KID key_id_unique falsified
M9_NO_MASTER_CHECK delivery_named_slave_only falsified
'

# run <name> <tamarin arguments...>: one Tamarin call, with wall time and peak memory
run() {
  local name=$1; shift
  local log="$OUT/$name.txt" res="$OUT/$name.resources" t0 t1 mem
  t0=$(date +%s)
  if [[ $HOST == mac ]]; then
    /usr/bin/time -l tamarin-prover "$@" "$MODEL" > "$log" 2> "$res"
    mem=$(awk '/maximum resident set size/ {printf "%.0f MB", $1 / 1048576}' "$res")
    grep -q "processing time" "$log" || cat "$res" >> "$log"   # a failed run: keep its error in the log
  else
    python3 -c 'import resource, subprocess, sys
with open(sys.argv[1], "w") as f:
    subprocess.run(sys.argv[2:], stdout=f, stderr=subprocess.STDOUT)
print("maximum resident set size %d" % (resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024))' \
      "$log" tamarin-prover "$@" "$MODEL" > "$res" 2>&1
    mem=$(awk '/maximum resident set size/ {printf "%.0f MB", $5 / 1048576}' "$res")
  fi
  t1=$(date +%s)
  echo "== $name: $((t1 - t0)) s, peak memory ${mem:-NA}; tamarin-prover $* $MODEL"
}

{
  echo "Oracle sanity check, $(date -u '+%Y-%m-%d %H:%M UTC'), $(uname -sm)"
  echo "$(tamarin-prover --version 2>/dev/null | grep -o 'tamarin-prover [0-9.]*' | head -1); maude $(maude --version 2>/dev/null | head -1)"
  run honest --prove
  for s in LEAK OVERRIDE REUSE; do run "$s" --prove -D="$s"; done
  run M1_SWAPPED_PAIR  --prove=executable                    -D=MUT_SWAPPED_PAIR
  run M2_NO_DELETE     --prove=delivery_at_most_once         -D=MUT_NO_DELETE
  run M3_ANY_SLAVE     --prove=delivery_named_slave_only     -D=MUT_ANY_SLAVE
  run M4_WRONG_KEY     --prove=delivered_key_matches         -D=MUT_WRONG_KEY
  run M5_CHANNEL       --prove=qkd_secrecy_master            -D=MUT_CHANNEL
  run M6_NO_QKD_IN_KDF --prove=probe_hybrid_secrecy          -D=MUT_NO_QKD_IN_KDF
  run M7_DEAD_REVEAL   --prove=probe_all_sources_compromised -D=LEAK -D=MUT_DEAD_REVEAL
  run M8_DUP_KID       --prove=key_id_unique                 -D=MUT_DUP_KID
  run M9_NO_MASTER_CHECK --prove=delivery_named_slave_only   -D=MUT_NO_MASTER_CHECK

  echo
  echo "Verdicts against the expected table:"
  ok=0; bad=0
  while read -r name lemma want; do
    [[ -z "$name" ]] && continue
    line=$(grep -E "^[[:space:]]+$lemma \((all-traces|exists-trace)\): " "$OUT/$name.txt" | head -1 | sed 's/^[[:space:]]*//')
    got=$(echo "$line" | awk '{print $3}')
    if [[ "$got" == "$want" ]]; then ok=$((ok + 1)); mark=OK; else bad=$((bad + 1)); mark="MISMATCH (expected $want)"; fi
    printf "  %-19s %-45s %-45s %s\n" "$name" "$lemma" "${line#*: }" "$mark"
  done <<< "$EXPECTED"
  echo
  if [[ $bad -eq 0 ]]; then echo "RESULT: all $ok verdicts as expected"; else echo "RESULT: $bad of $((ok + bad)) verdicts NOT as expected"; fi
} 2>&1 | tee "$SUM"
echo "Summary: tamarin/$SUM   Full output and traces: tamarin/$OUT/"
# AI-END A-023
