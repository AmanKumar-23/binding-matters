# AI-BEGIN A-026
"""H5 (RQ5): under key starvation, do the four designs differ in success rate and recovery time?
Pre-registered analysis of E2 (logs/preregistration.md; design/05-hypotheses.ai-draft.md, H5).

Unit of analysis: the replicate (a fresh key server with an empty pool and 60 s of back-to-back
handshakes of one design at one refill rate).
  success rate    handshakes completed in QKD mode / all handshakes of the replicate
  recovery time   median of the replicate's recovery times (analysis/e2.py: from the moment the
                  pool again holds enough key for one session to the end of the next QKD-mode
                  handshake); a replicate without a recovery event has none and is left out
For each refill rate (10 and 1 kbit/s) and metric: Kruskal-Wallis across the four designs at
α = 0.05, effect size ε² = H / (n - 1); if it rejects, pairwise two-sided Mann-Whitney U with Holm
correction across the 6 pairs, effect size Cliff's delta. H5 is supported for a refill rate and
metric when Kruskal-Wallis rejects. Reported, not tested: the fallback (PQ-only) rate, failed
handshakes, key accounting per replicate (unaccounted must be 0) and the fault cell's wasted key.

Run:  python -m analysis.h5 data/raw/e2/e2_<tag>.csv [more e2_<tag>.csv] [--out results]
(the matching _events.csv, _replicates.csv and _env.json files are found by name)
Writes <out>/h5_replicates.csv, <out>/h5_tests.csv and <out>/h5_summary.txt.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu

from analysis.e2 import key_accounting, recovery_times

ALPHA = 0.05


def holm(p: list[float]) -> list[float]:
    order = np.argsort(p)
    adj, running = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj.tolist()


def replicates(paths: list[str]) -> pd.DataFrame:
    rows = []
    for p in paths:
        stem = p[:-4]
        env = json.load(open(stem + "_env.json"))
        fault = "fail-prob" in env["args"].get("kme_args", "")
        hs = pd.read_csv(p, dtype=str)
        ev = pd.read_csv(stem + "_events.csv", dtype=str)
        for r in pd.read_csv(stem + "_replicates.csv").itertuples():
            key = (r.protocol, float(r.refill_bps), int(r.replicate))
            pick = lambda t: t[(t.protocol == key[0]) & (t.refill_bps.astype(float) == key[1])
                               & (t.replicate.astype(int) == key[2])].to_dict("records")
            rows_r, ev_r = pick(hs), pick(ev)
            rec = recovery_times(rows_r, ev_r)
            acc = key_accounting(rows_r, r.bits_delivered, r.pending_bits_end)
            rows.append({"file": os.path.basename(p), "fault_cell": fault, "protocol": r.protocol,
                         "design": r.design, "refill_bps": float(r.refill_bps), "replicate": int(r.replicate),
                         "handshakes": r.handshakes, "success_rate": r.qkd_mode / r.handshakes if r.handshakes else np.nan,
                         "fallback_rate": r.pq_mode / r.handshakes if r.handshakes else np.nan,
                         "failed": r.failed, "recovery_events": len(rec),
                         "recovery_ms": float(np.median(rec)) / 1e6 if rec else np.nan,
                         **{f"{k}_bits": v for k, v in acc.items()}})
    return pd.DataFrame(rows)


def tests(rep: pd.DataFrame) -> pd.DataFrame:
    out = []
    main = rep[~rep.fault_cell]
    for refill, g in main.groupby("refill_bps"):
        for metric in ("success_rate", "recovery_ms"):
            groups = {d: v[metric].dropna().to_numpy() for d, v in g.groupby("design")}
            groups = {d: v for d, v in groups.items() if len(v)}
            if len(groups) < 2:
                continue
            h, p = kruskal(*groups.values())
            n = sum(len(v) for v in groups.values())
            out.append({"refill_bps": refill, "metric": metric, "test": "Kruskal-Wallis",
                        "pair": "all", "statistic": h, "p": p, "p_holm": np.nan, "effect": h / (n - 1),
                        "effect_name": "epsilon^2", "reject": p < ALPHA})
            if p < ALPHA:
                pairs = list(itertools.combinations(sorted(groups), 2))
                res = [mannwhitneyu(groups[a], groups[b], alternative="two-sided") for a, b in pairs]
                adj = holm([r.pvalue for r in res])
                for (a, b), r, pa in zip(pairs, res, adj):
                    out.append({"refill_bps": refill, "metric": metric, "test": "Mann-Whitney U",
                                "pair": f"{a} vs {b}", "statistic": r.statistic, "p": r.pvalue, "p_holm": pa,
                                "effect": 2 * r.statistic / (len(groups[a]) * len(groups[b])) - 1,
                                "effect_name": "Cliff's delta", "reject": pa < ALPHA})
    return pd.DataFrame(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rep = replicates(a.csv)
    t = tests(rep)
    rep.to_csv(os.path.join(a.out, "h5_replicates.csv"), index=False)
    t.to_csv(os.path.join(a.out, "h5_tests.csv"), index=False)
    desc = rep.groupby(["fault_cell", "refill_bps", "design"]).agg(
        replicates=("replicate", "count"), success=("success_rate", "median"),
        fallback=("fallback_rate", "median"), recovery_ms=("recovery_ms", "median"),
        events=("recovery_events", "median"), wasted_bits=("wasted_bits", "median"),
        unaccounted_max=("unaccounted_bits", lambda v: int(np.abs(v).max())))
    lines = ["E2 replicates per cell (medians across replicates):", desc.to_string(float_format="%.4g"), "",
             "Tests (main cells only):", t.to_string(index=False, float_format="%.4g") if len(t) else "(none)"]
    if (rep.unaccounted_bits != 0).any():
        lines.append("WARNING: key taken from the pool that no row accounts for (unaccounted != 0)")
    text = "\n".join(lines)
    with open(os.path.join(a.out, "h5_summary.txt"), "w") as f:
        f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
# AI-END A-026
