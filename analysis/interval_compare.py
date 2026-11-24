# AI-BEGIN A-026
"""Pilot P0: the rank-based 90% interval for the Hodges-Lehmann shift (analysis/h4.py, primary)
against the 90% percentile bootstrap interval (2,000 resamples), per configuration, latency and
design, at the pilot's 200 runs per side. Used to choose H4's interval method
(logs/preregistration.md, section 2).

Run:  python -m analysis.interval_compare data/raw/pilot-p0 [--out results/pilot]
Writes <out>/interval_compare_n200.csv and prints the table and the width ratios.
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

from analysis.h4 import DESIGNS, boot_hl_ci, hl_shift_ci
from analysis.pilot import load_e1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", default="results/pilot")
    ap.add_argument("--resamples", type=int, default=2000)
    a = ap.parse_args()
    df = load_e1(a.folder)
    rng = np.random.default_rng(2026)
    rows = []
    for (cfg, lat, d), g in df[df.design.isin(DESIGNS)].groupby(["config", "latency_cfg_ms", "design"]):
        x = g.loc[g.binding == "on", "latency_ns"].to_numpy(float) / 1e6
        y = g.loc[g.binding == "off", "latency_ns"].to_numpy(float) / 1e6
        hl, lo, hi = hl_shift_ci(x, y)
        blo, bhi = boot_hl_ci(x, y, rng, n=a.resamples)
        m = np.median(y)
        rows.append({"config": cfg, "latency_ms": lat, "design": d, "hl_pct": 100 * hl / m,
                     "rank_low_pct": 100 * lo / m, "rank_high_pct": 100 * hi / m,
                     "boot_low_pct": 100 * blo / m, "boot_high_pct": 100 * bhi / m,
                     "width_ratio_boot_to_rank": (bhi - blo) / (hi - lo)})
    r = pd.DataFrame(rows)
    os.makedirs(a.out, exist_ok=True)
    r.to_csv(os.path.join(a.out, "interval_compare_n200.csv"), index=False)
    print(r.round(3).to_string(index=False))
    w = r.width_ratio_boot_to_rank
    print(f"bootstrap width / rank width: median {w.median():.3f}, range {w.min():.3f} to {w.max():.3f}")


if __name__ == "__main__":
    main()
# AI-END A-026
