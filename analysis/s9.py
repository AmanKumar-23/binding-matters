# AI-BEGIN A-039
"""S9 (Step 31): supplementary numbers and one figure per statistical hypothesis, from files that the
pre-registered analysis already wrote. Nothing here changes a decision: H4 is decided by analysis/h4.py,
H5 by analysis/h5.py, H1-H3 by the decision rules in design/05-hypotheses.ai-draft.md.

Reads   results/h4_cells.csv (analysis.h4), results/h5_replicates.csv and results/h5_tests.csv
        (analysis.h5), tamarin/results/verdicts.csv (tamarin/verdicts.py) and the E1 session files.
Writes  results/s9_supplement.txt          H4 effect sizes in ms, the CPU-time cells that miss the margin,
                                           H5 without 1.5xIQR outliers, P4/P5 verdict counts (H1, H2)
        results/rq4a_descriptives.csv      RQ4a: median, p95, p99, IQR, 95% bootstrap CI of the median,
                                           bytes, messages and QKD bytes per session, protocol and latency
        results/figs/fig5_h4_tost.png      H4: shift and 90% interval per cell against the +-2% margin
        results/figs/fig6_h5_e2.png        H5: success rate and recovery time per replicate
        results/figs/fig7_h1_verdicts.png  H1 and H2: P4/P5 verdicts of the published designs

Run:  python -m analysis.s9 data/raw/e1/bench_<session 1>.csv <session 2> <session 3>
      [--verdicts tamarin/results/verdicts.csv] [--out results]
"""
from __future__ import annotations

import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import kruskal  # noqa: E402

from analysis.h4 import exclusions, tost  # noqa: E402

DESIGNS = ["muckle_sharp", "muckle_pp", "hovelmanns", "clermont_henrich"]
NAMES = {"muckle_sharp": "Muckle#", "muckle_pp": "Muckle++-style", "hovelmanns": "Hövelmanns et al.",
         "clermont_henrich": "Clermont & Henrich"}
# Categorical slots 1-4 of the reference palette, validated for CVD separation (one colour per design,
# the same in every figure); text, grid and status colours from the same palette.
COLOUR = {"muckle_sharp": "#257de0", "muckle_pp": "#f47230", "hovelmanns": "#00b894", "clermont_henrich": "#f2a600"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
GOOD, CRITICAL, NONE = "#0aac23", "#dc3c3d", "#efefef"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5, "axes.titlecolor": INK})


def h4_supplement(cells: pd.DataFrame, df: pd.DataFrame) -> list[str]:
    big = cells.loc[cells.hl_ms.abs().idxmax()]
    sig = cells[(cells.ci90_low_ms > 0) | (cells.ci90_high_ms < 0)]
    reach = (np.maximum(cells.ci90_low_pct.abs(), cells.ci90_high_pct.abs()) / 2).max()
    out = ["H4 (from results/h4_cells.csv)",
           f"  cells passing: {int(cells['pass'].sum())} of {len(cells)}; without 1.5xIQR outliers: "
           f"{int(cells.pass_without_outliers.sum())}; on CPU time: {int(cells.pass_cpu.sum())}",
           f"  shift (HL, on - off): {cells.hl_pct.min():.3f}% to {cells.hl_pct.max():.3f}% of the off median; "
           f"90% interval ends: {cells.ci90_low_pct.min():.3f}% to {cells.ci90_high_pct.max():.3f}%",
           f"  widest interval end as a share of the 2% margin: {reach:.2f}",
           f"  largest shift in ms: {big.hl_ms * 1000:.1f} us (session {big.session}, {big.design}, "
           f"{big.latency_cfg_ms:g} ms; {big.hl_pct:.3f}%)",
           f"  Cliff's delta: {cells.cliffs_delta.min():.3f} to {cells.cliffs_delta.max():.3f}",
           f"  shift without outliers: {cells.hl_pct_without_outliers.min():.3f}% to "
           f"{cells.hl_pct_without_outliers.max():.3f}%",
           f"  cells whose 90% interval excludes 0: {len(sig)}"]
    for r in sig.itertuples():
        out.append(f"    session {r.session}, {r.design}, {r.latency_cfg_ms:g} ms: shift {r.hl_ms * 1000:.1f} us "
                   f"({r.hl_pct:.3f}%), interval {r.ci90_low_pct:.3f}% to {r.ci90_high_pct:.3f}%")
    out.append("  CPU time (reported, not deciding): cells whose 90% interval leaves the 2% margin")
    k = df[(df.excluded == "") & df.design.isin(DESIGNS)]
    rel = []
    for (s, d, lat), g in k.groupby(["session", "design", "latency_cfg_ms"]):
        x = g.loc[g.binding == "on", "cpu_ns"].to_numpy(float) / 1e6
        y = g.loc[g.binding == "off", "cpu_ns"].to_numpy(float) / 1e6
        t = tost(x, y)
        q1, q3 = np.percentile(y, [25, 75])
        rel.append((q3 - q1) / np.median(y))
        if not t["pass"]:
            out.append(f"    session {s}, {d}, {lat:g} ms: off median {np.median(y):.3f} ms, shift "
                       f"{t['hl'] * 1000:.0f} us, interval {t['low'] * 1000:.0f} to {t['high'] * 1000:.0f} us, "
                       f"margin +-{t['delta'] * 1000:.0f} us")
    out.append(f"  CPU time IQR / median (binding off), all 36 cells: {min(rel):.2f} to {max(rel):.2f}")
    return out


def h5_supplement(rep: pd.DataFrame) -> list[str]:
    out = ["H5 without 1.5xIQR outliers (per design, refill rate and metric; reported, not deciding)"]
    main = rep[~rep.fault_cell.astype(str).eq("True")]
    for refill, metric in [(r, m) for r in (10000.0, 1000.0) for m in ("success_rate", "recovery_ms")]:
        groups, dropped = [], 0
        for d in DESIGNS:
            v = main.loc[(main.refill_bps == refill) & (main.design == d), metric].dropna().to_numpy(float)
            q1, q3 = np.percentile(v, [25, 75])
            keep = v[(v >= q1 - 1.5 * (q3 - q1)) & (v <= q3 + 1.5 * (q3 - q1))]
            dropped += len(v) - len(keep)
            groups.append(keep)
        h, p = kruskal(*groups)
        n = sum(len(g) for g in groups)
        out.append(f"  {refill:g} bit/s, {metric}: {dropped} replicates flagged; Kruskal-Wallis H = {h:.1f}, "
                   f"p = {p:.2e}, epsilon^2 = {h / (n - 1):.3f}, rejects: {p < 0.05}")
    return out


def verdict_grid(v: pd.DataFrame) -> tuple[dict, list[str]]:
    """Best verdict per published design, P4/P5 lemma and plain setting, cloud and Mac combined."""
    lem = ["P4_same_key_same_kid", "P4_same_kid_same_key", "P5_dependent_key_alice", "P5_dependent_key_bob"]
    extra = ("SPLIT_KEYS", "HELPERS", "BOUND2", "MAC_REVERSED")
    pub = v[(v.variant == "published") & v.design.isin(DESIGNS) & v.lemma.isin(lem)
            & ~v["flags"].str.contains("|".join(extra))]
    grid, notes = {}, ["P4/P5 of the published designs (cloud and Mac combined; F = falsified with a trace)"]
    for d in DESIGNS:
        c = {"F": 0, "V": 0, "–": 0}
        for l in lem:
            for s in ["honest", "LEAK", "OVERRIDE", "REUSE", "OVERRIDE+REUSE"]:
                got = set(pub.loc[(pub.design == d) & (pub.lemma == l) & (pub.setting == s), "verdict"])
                if not got:
                    continue
                if {"verified", "falsified"} <= got:
                    notes.append(f"  CONFLICT {d} {l} {s}: {sorted(got)}")
                g = "F" if "falsified" in got else "V" if "verified" in got else "–"
                grid[(d, l, s)] = g
                c[g] += 1
        notes.append(f"  {NAMES[d]}: {c['F']} falsified, {c['V']} verified, {c['–']} no verdict "
                     f"(lemma x setting pairs, incl. override+reuse where run)")
    split = v[(v.design == "hovelmanns") & v["flags"].str.contains("SPLIT_KEYS")]
    if (split.lemma.eq("split_key_partners_differ") & split.verdict.eq("verified")).any():
        grid[("hovelmanns", "P4_same_kid_same_key", "SPLIT")] = "F*"
    for l in lem[:1] + lem[2:]:
        grid.setdefault(("hovelmanns", l, "SPLIT"), "–")
    notes.append("  Hövelmanns et al. P5 by setting: " + ", ".join(
        f"{s} {grid.get(('hovelmanns', 'P5_dependent_key_alice', s), '·')}/"
        f"{grid.get(('hovelmanns', 'P5_dependent_key_bob', s), '·')}"
        for s in ["honest", "LEAK", "OVERRIDE", "REUSE", "OVERRIDE+REUSE"]) + " (Alice/Bob)")
    return grid, notes


def rq4a(df: pd.DataFrame, seed: int = 2026) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    k = df[df.excluded == ""]
    for (s, proto, lat), g in k.groupby(["session", "protocol", "latency_cfg_ms"]):
        ms = g.latency_ns.to_numpy(float) / 1e6
        boot = np.median(ms[rng.integers(0, len(ms), (10_000, len(ms)))], axis=1)
        q = np.percentile(ms, [25, 50, 75, 95, 99])
        rows.append({"session": s, "protocol": proto, "design": g.design.iloc[0], "binding": g.binding.iloc[0],
                     "latency_cfg_ms": lat, "n": len(ms), "median_ms": q[1],
                     "median_ci95_low_ms": np.quantile(boot, 0.025), "median_ci95_high_ms": np.quantile(boot, 0.975),
                     "p95_ms": q[3], "p99_ms": q[4], "iqr_ms": q[2] - q[0],
                     "bytes_total": "/".join(str(b) for b in sorted(g.bytes_total.unique())),
                     "messages": "/".join(str(b) for b in sorted(g.messages.unique())),
                     "qkd_bytes": "/".join(str(b) for b in sorted(g.qkd_bytes.unique())),
                     # W1 (A-040): key-server calls, key-fetch time and CPU time per cell
                     "kme_calls": "/".join(str(b) for b in sorted(g.kme_calls.unique())),
                     "kme_median_ms": g.kme_ns.median() / 1e6, "cpu_median_ms": g.cpu_ns.median() / 1e6})
    return pd.DataFrame(rows)


def fig_h4(cells: pd.DataFrame, path: str) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 5.2), sharey=True)
    ys, labels, y = {}, [], 0
    for d in DESIGNS:
        for s in (1, 2, 3):
            ys[(d, s)] = y
            labels.append(f"{NAMES[d]}   s{s}" if s == 1 else f"s{s}")
            y += 1
        y += 0.8
    for ax, lat in zip(axes, (0.0, 10.0, 50.0)):
        ax.axvspan(-2, 2, color=GRID, alpha=0.45, lw=0)
        for x in (-2, 2):
            ax.axvline(x, color=INK2, lw=1, ls=(0, (4, 3)))
        ax.axvline(0, color=AXIS, lw=0.8)
        for r in cells[cells.latency_cfg_ms == lat].itertuples():
            yy = ys[(r.design, r.session)]
            ax.plot([r.ci90_low_pct, r.ci90_high_pct], [yy, yy], color=COLOUR[r.design], lw=2, solid_capstyle="round")
            ax.plot(r.hl_pct, yy, "o", ms=5, color=COLOUR[r.design], mec="white", mew=1)
        ax.set_xlim(-2.6, 2.6)
        ax.set_title(f"Key-server latency {lat:g} ms")
        ax.set_xlabel("Shift (on − off), % of the binding-off median")
        ax.text(-2, -1.3, "−2% margin", ha="center", va="bottom", fontsize=8, color=INK2)
        ax.text(2, -1.3, "+2% margin", ha="center", va="bottom", fontsize=8, color=INK2)
        ax.grid(False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_yticks(list(ys.values()), labels)
    axes[0].set_ylim(y - 0.2, -1.6)
    fig.suptitle(f"H4: binding moves median handshake latency by {cells.hl_pct.min():+.2f}% to "
                 f"{cells.hl_pct.max():+.2f}%; all {len(cells)} 90% intervals lie inside the ±2% margin",
                 x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.01, 0.915, "Hodges–Lehmann shift and 90% rank-based interval per cell; E1 sessions 1–3 (s1–s3: "
             "24, 26 and 27 Nov 2026), 1,000 runs per side per cell. Source: results/h4_cells.csv",
             fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.92), h_pad=0.2)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_h5(rep: pd.DataFrame, tests: pd.DataFrame, path: str) -> None:
    main = rep[~rep.fault_cell.astype(str).eq("True")]
    kw = tests[tests.test == "Kruskal-Wallis"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.4))
    rng = np.random.default_rng(1)
    for i, (metric, ylab, scale) in enumerate([("success_rate", "Success rate, % of handshakes in QKD mode", 100),
                                               ("recovery_ms", "Recovery time, ms (median per replicate)", 1)]):
        for j, refill in enumerate((10000.0, 1000.0)):
            ax = axes[i][j]
            for k, d in enumerate(DESIGNS):
                v = main.loc[(main.refill_bps == refill) & (main.design == d), metric].dropna().to_numpy(float) * scale
                ax.plot(k + rng.uniform(-0.18, 0.18, len(v)), v, "o", ms=3.5, color=COLOUR[d], alpha=0.85, mew=0)
                ax.plot([k - 0.3, k + 0.3], [np.median(v)] * 2, color=INK, lw=1.6)
            ax.set_xticks(range(4), [NAMES[d].replace(" et al.", "\net al.").replace(" & ", " &\n") for d in DESIGNS])
            ax.set_ylabel(ylab)
            t = kw[(kw.refill_bps == refill) & (kw.metric == metric)].iloc[0]
            ax.set_title(f"{refill / 1000:g} kbit/s refill: Kruskal–Wallis p = {t.p:.1e}, ε² = {t.effect:.2f}")
            ax.grid(axis="y", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    fig.suptitle("H5: the four designs differ in success rate and in recovery time at both refill rates",
                 x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.01, 0.93, "30 replicates per design and refill rate (dots; line = median), 60 s of back-to-back "
             "handshakes from an empty pool. Source: results/h5_replicates.csv, results/h5_tests.csv",
             fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_h1(grid: dict, path: str) -> None:
    lem = [("P4_same_key_same_kid", "P4  same key ⇒ same key ID"), ("P4_same_kid_same_key", "P4  same key ID ⇒ same key"),
           ("P5_dependent_key_alice", "P5  Alice"), ("P5_dependent_key_bob", "P5  Bob")]
    cols = [("honest", "Honest"), ("LEAK", "Leak"), ("OVERRIDE", "Override"), ("REUSE", "Reuse"),
            ("SPLIT", "Override,\nsplit keys")]
    fig, ax = plt.subplots(figsize=(8.6, 6.0))
    y = 0
    for d in DESIGNS:
        ax.text(-0.1, y - 0.75, NAMES[d] + ("  (key ID unbound)" if d in ("muckle_sharp", "muckle_pp") else
                                             "  (key ID bound)"), fontsize=9.5, fontweight="bold", va="center")
        for l, lname in lem:
            ax.text(-0.1, y, lname, fontsize=8.5, va="center", color=INK2)
            for j, (s, _) in enumerate(cols):
                g = grid.get((d, l, s))
                if g is None:
                    continue
                # A falsified cell is the finding: full red, white letter. Verified cells recede (muted green).
                face, alpha = {"F": (CRITICAL, 1), "F*": (CRITICAL, 1), "V": (GOOD, 0.28)}.get(g, (NONE, 1))
                ax.add_patch(plt.Rectangle((1.9 + j - 0.45, y - 0.42), 0.9, 0.84, color=face, alpha=alpha, lw=0))
                ax.text(1.9 + j, y, g, ha="center", va="center", fontsize=9, fontweight="bold",
                        color="white" if g in ("F", "F*") else INK)
            y += 1
        y += 1.1
    for j, (_, cname) in enumerate(cols):
        ax.text(1.9 + j, -1.9, cname, ha="center", va="center", fontsize=9, color=INK2)
    ax.set_xlim(-0.2, 1.9 + len(cols) - 0.4)
    ax.set_ylim(y - 0.9, -2.5)
    ax.axis("off")
    fig.suptitle("H1: P4/P5 fail only in the unbound designs, except Hövelmanns et al. under split-key override",
                 x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.01, 0.925, "Published designs, Tamarin under A1–A5, cloud triage and the Mac's final runs combined. "
             "F falsified (trace), F* falsified by a guided trace,\nV verified, – no verdict; split keys apply to "
             "Hövelmanns et al. only. Source: tamarin/results/verdicts.csv", fontsize=8.5, color=INK2, va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs=3, help="the three valid E1 session files")
    ap.add_argument("--verdicts", default="tamarin/results/verdicts.csv")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "figs"), exist_ok=True)
    df = exclusions(pd.concat([pd.read_csv(p, dtype={"thermal_end": str}) for p in a.csv], ignore_index=True))
    cells = pd.read_csv(os.path.join(a.out, "h4_cells.csv"))
    rep = pd.read_csv(os.path.join(a.out, "h5_replicates.csv"))
    tests = pd.read_csv(os.path.join(a.out, "h5_tests.csv"))
    v = pd.read_csv(a.verdicts, dtype=str).fillna("")
    grid, vnotes = verdict_grid(v)
    text = "\n".join(h4_supplement(cells, df) + [""] + h5_supplement(rep) + [""] + vnotes) + "\n"
    open(os.path.join(a.out, "s9_supplement.txt"), "w").write(text)
    rq4a(df).round(4).to_csv(os.path.join(a.out, "rq4a_descriptives.csv"), index=False)
    fig_h4(cells, os.path.join(a.out, "figs", "fig5_h4_tost.png"))
    fig_h5(rep, tests, os.path.join(a.out, "figs", "fig6_h5_e2.png"))
    fig_h1(grid, os.path.join(a.out, "figs", "fig7_h1_verdicts.png"))
    print(text)


if __name__ == "__main__":
    main()
# AI-END A-039
