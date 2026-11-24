# AI-BEGIN A-026
"""H4 (RQ4b): does binding change handshake latency? Pre-registered analysis of E1
(logs/preregistration.md; design/05-hypotheses.ai-draft.md, H4).

For every session s (1-3), design d (4) and key-server latency L (0, 10, 50 ms), 36 cells:
  x = latency_ns of binding on, y = latency_ns of binding off, in ms, after the exclusions below
  shift      Hodges-Lehmann estimate: the median of all differences x_i - y_j
  interval   90% distribution-free interval for the shift from the Mann-Whitney null
             distribution, normal approximation (the A-019 interval in analysis/analyze.py)
  margin     Δ = 2% of the median of y in the same cell
  decision   TOST at α = 0.05: the cell passes if -Δ < low and high < Δ.
H4 is supported only if all 36 cells pass (intersection-union test, no multiplicity correction).
Reported, not deciding: the same without 1.5×IQR outliers (per group); the same on CPU time
(Δ = 2% of the off median CPU time); a 90% percentile bootstrap interval for the shift
(10,000 resamples, --bootstrap; slow); Cliff's delta.
Exclusions (counted per cell and reported): runs that failed or ended with different keys; design
runs not in QKD mode; rows of a sub-block that still ended hot after the harness's three reruns
(thermal_end not "0" or "NA").

Run:  python -m analysis.h4 data/raw/e1/bench_*.csv [--bootstrap] [--out results]
Writes <out>/h4_cells.csv and <out>/h4_summary.txt.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, norm

DELTA = 0.02
LEVEL = 0.90
DESIGNS = ["muckle_sharp", "muckle_pp", "hovelmanns", "clermont_henrich"]
LATENCIES = [0.0, 10.0, 50.0]


def _ranks(n1: int, n2: int, level: float = LEVEL) -> tuple[int, int, int]:
    """1-based ranks of the interval ends among the n1*n2 sorted differences (A-019 rule)."""
    n = n1 * n2
    c = int(np.floor(n / 2 - norm.ppf(1 - (1 - level) / 2) * np.sqrt(n * (n1 + n2 + 1) / 12)))
    return c, n - c + 1, n


def hl_shift_ci(x: np.ndarray, y: np.ndarray, level: float = LEVEL) -> tuple[float, float, float]:
    """Hodges-Lehmann shift and its distribution-free interval; equals analyze.hl_shift_ci, but
    selects the three order statistics instead of sorting all n1*n2 differences."""
    d = np.subtract.outer(np.asarray(x, float), np.asarray(y, float)).ravel()
    lo_r, hi_r, n = _ranks(len(x), len(y), level)
    mid = [n // 2 - 1, n // 2] if n % 2 == 0 else [n // 2]
    d = np.partition(d, sorted({lo_r - 1, hi_r - 1, *mid}))
    return float(np.mean(d[mid])), float(d[lo_r - 1]), float(d[hi_r - 1])


class CountsHL:
    """The same interval for samples drawn with replacement from fixed values (power simulation):
    each sample is a vector of counts over the values, so the n1*n2 differences never have to be
    formed. Gives exactly the order statistics of hl_shift_ci on the expanded samples."""

    def __init__(self, vx: np.ndarray, vy: np.ndarray) -> None:
        d = np.subtract.outer(np.asarray(vx, float), np.asarray(vy, float)).ravel()
        self.order = np.argsort(d, kind="stable")
        self.d = d[self.order]
        self.vy = np.asarray(vy, float)
        self.vy_order = np.argsort(self.vy, kind="stable")

    def ci(self, cx: np.ndarray, cy: np.ndarray, level: float = LEVEL) -> tuple[float, float, float, float]:
        """(shift, low, high, median of y) for count vectors cx over vx and cy over vy."""
        n1, n2 = int(cx.sum()), int(cy.sum())
        lo_r, hi_r, n = _ranks(n1, n2, level)
        cum = np.cumsum(np.outer(cx, cy).ravel()[self.order])
        mid = [n // 2, n // 2 + 1] if n % 2 == 0 else [n // 2 + 1]
        idx = np.searchsorted(cum, [lo_r, hi_r, *mid])         # first position with cum >= rank
        cy_sorted = np.cumsum(cy[self.vy_order])
        my = [n2 // 2, n2 // 2 + 1] if n2 % 2 == 0 else [n2 // 2 + 1]
        y_mid = self.vy[self.vy_order][np.searchsorted(cy_sorted, my)]
        return float(np.mean(self.d[idx[2:]])), float(self.d[idx[0]]), float(self.d[idx[1]]), float(np.mean(y_mid))


def boot_hl_ci(x: np.ndarray, y: np.ndarray, rng: np.random.Generator, n: int = 10_000,
               level: float = LEVEL) -> tuple[float, float]:
    """Percentile bootstrap interval for the Hodges-Lehmann shift (sensitivity analysis)."""
    hl = np.empty(n)
    for b in range(n):
        d = np.subtract.outer(x[rng.integers(0, len(x), len(x))], y[rng.integers(0, len(y), len(y))])
        hl[b] = np.median(d)
    a = (1 - level) / 2
    return float(np.quantile(hl, a)), float(np.quantile(hl, 1 - a))


def tost(x: np.ndarray, y: np.ndarray) -> dict:
    hl, lo, hi = hl_shift_ci(x, y)
    delta = DELTA * float(np.median(y))
    return {"hl": hl, "low": lo, "high": hi, "delta": delta, "pass": bool(-delta < lo and hi < delta)}


def no_outliers(v: np.ndarray) -> np.ndarray:
    q1, q3 = np.percentile(v, [25, 75])
    return v[(v >= q1 - 1.5 * (q3 - q1)) & (v <= q3 + 1.5 * (q3 - q1))]


def exclusions(df: pd.DataFrame) -> pd.DataFrame:
    """Add the column 'excluded' with the reason (empty = kept)."""
    df = df.copy()
    reason = pd.Series("", index=df.index)
    bad = (df["ok"].astype(str) != "True") | (df["keys_match"].astype(str) != "True")
    reason[bad] = "failed"
    notqkd = (df["design"] != "baseline") & (df["mode"] != "qkd") & (reason == "")
    reason[notqkd] = "not_qkd_mode"
    hot = ~df["thermal_end"].astype(str).isin(["0", "NA", "nan"]) & (reason == "")
    reason[hot] = "hot_subblock"
    df["excluded"] = reason
    return df


def conditions(paths: list[str]) -> list[str]:
    """Run-condition problems per input file (pre-registered rerun rule (a)): power not AC,
    Low Power Mode on, uncommitted changes, or not a session 1-3 run."""
    import json
    problems = []
    for p in paths:
        env_path = p[:-4] + "_env.json"
        if not os.path.exists(env_path):
            problems.append(f"{os.path.basename(p)}: no environment file")
            continue
        env = json.load(open(env_path))
        if "AC Power" not in str(env.get("power", "")):
            problems.append(f"{os.path.basename(p)}: not on AC power ({env.get('power')})")
        if str(env.get("low_power_mode", "0")) != "0":
            problems.append(f"{os.path.basename(p)}: Low Power Mode on")
        if env.get("git_dirty") is not False:
            problems.append(f"{os.path.basename(p)}: uncommitted changes (git_dirty = {env.get('git_dirty')})")
        if env.get("args", {}).get("session") not in (1, 2, 3):
            problems.append(f"{os.path.basename(p)}: session {env.get('args', {}).get('session')} is not 1-3")
    return problems


def cell_tests(df: pd.DataFrame, bootstrap: bool = False, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for (s, d, lat), g in df.groupby(["session", "design", "latency_cfg_ms"]):
        if d not in DESIGNS:
            continue
        k = g[g["excluded"] == ""]
        x = k.loc[k.binding == "on", "latency_ns"].to_numpy(float) / 1e6
        y = k.loc[k.binding == "off", "latency_ns"].to_numpy(float) / 1e6
        if len(x) == 0 or len(y) == 0:
            continue
        t = tost(x, y)
        t_no = tost(no_outliers(x), no_outliers(y))
        t_cpu = tost(k.loc[k.binding == "on", "cpu_ns"].to_numpy(float) / 1e6,
                     k.loc[k.binding == "off", "cpu_ns"].to_numpy(float) / 1e6)
        u = mannwhitneyu(x, y, alternative="two-sided").statistic
        row = {"session": s, "design": d, "latency_cfg_ms": lat, "n_on": len(x), "n_off": len(y),
               "excluded_on": int((g.binding == "on").sum() - len(x)),
               "excluded_off": int((g.binding == "off").sum() - len(y)),
               "median_off_ms": float(np.median(y)), "median_on_ms": float(np.median(x)),
               "delta_ms": t["delta"], "hl_ms": t["hl"], "ci90_low_ms": t["low"], "ci90_high_ms": t["high"],
               "hl_pct": 100 * t["hl"] / np.median(y), "ci90_low_pct": 100 * t["low"] / np.median(y),
               "ci90_high_pct": 100 * t["high"] / np.median(y), "pass": t["pass"],
               "cliffs_delta": 2 * u / (len(x) * len(y)) - 1,
               "pass_without_outliers": t_no["pass"], "hl_pct_without_outliers": 100 * t_no["hl"] / np.median(y),
               "cpu_hl_pct": 100 * t_cpu["hl"] / (t_cpu["delta"] / DELTA), "pass_cpu": t_cpu["pass"]}
        if bootstrap:
            lo, hi = boot_hl_ci(x, y, rng)
            row.update({"boot_low_ms": lo, "boot_high_ms": hi, "pass_bootstrap": bool(-t["delta"] < lo and hi < t["delta"])})
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--bootstrap", action="store_true")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    df = exclusions(pd.concat([pd.read_csv(p, dtype={"thermal_end": str}) for p in a.csv], ignore_index=True))
    cells = cell_tests(df, a.bootstrap)
    os.makedirs(a.out, exist_ok=True)
    cells.to_csv(os.path.join(a.out, "h4_cells.csv"), index=False)
    expected = 3 * len(DESIGNS) * len(LATENCIES)
    problems = conditions(a.csv)
    over = cells[(cells.excluded_on > 0.01 * (cells.n_on + cells.excluded_on))
                 | (cells.excluded_off > 0.01 * (cells.n_off + cells.excluded_off))]
    lines = [f"H4 cells: {len(cells)} of {expected} expected; passing: {int(cells['pass'].sum())}",
             "Run conditions: " + ("met" if not problems else "NOT MET, rerun these sessions: " + "; ".join(problems)),
             "Cells with more than 1% of rows excluded: " + ("none" if over.empty else
                                                             ", ".join(f"session {r.session} {r.design} {r.latency_cfg_ms:g} ms"
                                                                       for r in over.itertuples())),
             f"Excluded rows: {df['excluded'].ne('').sum()} of {len(df)} "
             f"({df.loc[df.excluded != '', 'excluded'].value_counts().to_dict()})"]
    supported = len(cells) == expected and bool(cells["pass"].all()) and not problems and over.empty
    lines.append("H4 SUPPORTED: every cell's 90% interval lies inside ±2% of the off median" if supported
                 else "H4 NOT SUPPORTED" + ("" if len(cells) == expected and not problems and over.empty
                                            else " (or not decidable yet: cells missing or a session to rerun)"))
    for col, what in (("pass_without_outliers", "without 1.5×IQR outliers"), ("pass_cpu", "on CPU time"),
                      ("pass_bootstrap", "with the bootstrap interval")):
        if col in cells:
            lines.append(f"Sensitivity, {what}: {int(cells[col].sum())} of {len(cells)} cells pass")
    lines.append(cells[["session", "design", "latency_cfg_ms", "n_on", "n_off", "median_off_ms", "hl_pct",
                        "ci90_low_pct", "ci90_high_pct", "pass"]].to_string(index=False, float_format="%.3f"))
    text = "\n".join(lines)
    with open(os.path.join(a.out, "h4_summary.txt"), "w") as f:
        f.write(text + "\n")
    print(text)
    sys.exit(0)


if __name__ == "__main__":
    main()
# AI-END A-026
