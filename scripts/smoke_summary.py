# AI-BEGIN A-025
"""Summary of a benchmark smoke run: per protocol, the number of runs, failures, the median latency
and the medians of its parts, and a first look at binding on against off per design.

Usage:  python scripts/smoke_summary.py data/smoke        (newest bench_*.csv in that folder)
Exit code 1 if any run failed, any keys differed, or any row's parts do not add up to its latency.
Medians are not additive, so the median parts need not sum to the median latency.
"""
from __future__ import annotations

import csv
import glob
import os
import statistics
import sys

PARTS = ["kme_ns", "t_kem_ns", "t_dh_ns", "t_kdf_ns", "t_mac_ns", "t_aead_ns", "t_other_ns"]
ORDER = ["baseline", "muckle_sharp_off", "muckle_sharp_on", "muckle_pp_off", "muckle_pp_on",
         "hovelmanns_off", "hovelmanns_on", "ch_off", "ch_on"]


def main() -> int:
    path = sorted(glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else "data/smoke",
                                         "bench_*[0-9].csv")))[-1]
    with open(path) as f:
        rows = list(csv.DictReader(f))
    names = sorted(dict.fromkeys(r["protocol"] for r in rows),
                   key=lambda p: (ORDER.index(p) if p in ORDER else len(ORDER), p))
    print(f"{os.path.basename(path)}: {len(rows)} runs, git {rows[0]['git_commit'][:7]}, "
          f"key-server latency {sorted({r['latency_cfg_ms'] for r in rows})} ms")
    print(f"{'protocol':17} {'runs':>4} {'ok':>4} {'same':>4} {'median':>8}   median parts, us "
          f"(fetch kem dh kdf mac aead other){'':6} bytes  flights qkd_bits")
    bad, med = [], {}
    for p in names:
        rs = [r for r in rows if r["protocol"] == p]
        ok = sum(r["ok"] == "True" for r in rs)
        same = sum(r["keys_match"] == "True" for r in rs)
        if ok < len(rs) or same < len(rs):
            bad.append(f"{p}: {len(rs) - ok} failed, {len(rs) - same} with different keys")
        if any(sum(int(r[k]) for k in PARTS) != int(r["latency_ns"]) for r in rs):
            bad.append(f"{p}: parts do not add up to the latency")
        med[p] = statistics.median(int(r["latency_ns"]) for r in rs)
        parts = " ".join(f"{statistics.median(int(r[k]) for r in rs) / 1e3:5.0f}" for k in PARTS)
        r0 = rs[0]
        print(f"{p:17} {len(rs):4} {ok:4} {same:4} {med[p] / 1e6:6.3f} ms   {parts}   "
              f"{int(r0['bytes_total']):6} {r0['flights']:>4} {8 * int(r0['qkd_bytes']):>6}")
    print("\nBinding on against off (difference of medians; a first look, not the H4 test):")
    for p in names:
        if p.endswith("_on") and p[:-3] + "_off" in med:
            off = med[p[:-3] + "_off"]
            print(f"  {p[:-3]:15} {100 * (med[p] - off) / off:+6.2f} %")
    print("\nSMOKE OK: every run finished, both sides agreed, parts add up" if not bad
          else "SMOKE FAILED:\n  " + "\n  ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
# AI-END A-025
