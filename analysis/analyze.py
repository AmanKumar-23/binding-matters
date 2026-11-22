# AI-BEGIN A-013
"""Summarise a benchmark CSV: tables, hypothesis tests and figures.

Run:  python -m analysis.analyze                 (newest CSV in data/raw)
      python -m analysis.analyze data/raw/bench_<tag>.csv
Writes results/summary.csv, results/tests.csv and results/figs/*.png
"""
from __future__ import annotations

import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
# AI-BEGIN A-019
import platform
import scipy
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
from scipy.stats import norm
# AI-END A-019

ORDER = ["baseline", "unbound", "bound", "bound_kc"]
LABEL = {"baseline": "Baseline\n(no QKD)", "unbound": "QKD,\nkey_ID unbound",
         "bound": "QKD,\nkey_ID bound", "bound_kc": "QKD, bound +\nkey confirmation"}
SHORT = {"baseline": "Baseline", "unbound": "Unbound", "bound": "Bound", "bound_kc": "Bound + KC"}
# Validated categorical slots 1-4 (adjacent-pair CVD and normal-vision checks pass).
COLOR = {"baseline": "#2a78d6", "unbound": "#eb6834", "bound": "#1baf7a", "bound_kc": "#eda100"}
INK, INK2, GRID = "#1f1f1d", "#5f5e57", "#e6e5e0"
# AI-BEGIN A-019: labels say what was measured; binding cost is H4 since Step 11
COMPARISONS = [("unbound", "baseline", "two key-server calls added (local emulator)"),
               ("bound", "unbound", "binding cost (H4)"),
               ("bound_kc", "unbound", "binding + key confirmation")]
DELTA = 0.02   # H4 margin: 2% of the unbound median in the same cell (Step 11)


def plain_log_axis(axis) -> None:
    """Log scale with plain tick labels (0.2, 0.5, 1, 2, ...) instead of 2x10^-1."""
    axis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_formatter(NullFormatter())


def hl_shift_ci(x: np.ndarray, y: np.ndarray, level: float = 0.90) -> tuple[float, float, float]:
    """Hodges-Lehmann shift (median of all x_i - y_j) and its distribution-free
    interval from the Mann-Whitney null distribution (normal approximation)."""
    d = np.sort(np.subtract.outer(x, y).ravel())
    n1, n2, n = len(x), len(y), len(d)
    c = int(np.floor(n / 2 - norm.ppf(1 - (1 - level) / 2) * np.sqrt(n * (n1 + n2 + 1) / 12)))
    return float(np.median(d)), float(d[c - 1]), float(d[n - c])
# AI-END A-019


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#b8b7ae")
    ax.tick_params(colors=INK2, labelsize=9)


def boot_median_ci(x: np.ndarray, rng: np.random.Generator, n: int = 10_000) -> tuple[float, float]:
    # A-019: 10,000 resamples (was 2,000), drawn in chunks of 1,000 to limit memory; percentile method
    meds = np.concatenate([np.median(x[rng.integers(0, len(x), size=(1000, len(x)))], axis=1)
                           for _ in range(n // 1000)])
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def holm(p: list[float]) -> list[float]:
    order = np.argsort(p)
    adj = np.empty(len(p))
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj.tolist()


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    rows = []
    for (lat, proto), g in df.groupby(["latency_cfg_ms", "protocol"]):
        ms = g["latency_ns"].to_numpy() / 1e6
        q1, q3 = np.percentile(ms, [25, 75])
        lo, hi = boot_median_ci(ms, rng)
        out = ((ms < q1 - 1.5 * (q3 - q1)) | (ms > q3 + 1.5 * (q3 - q1))).sum()
        rows.append({
            "latency_cfg_ms": lat, "protocol": proto, "n": len(ms),
            "success_rate": g["keys_match"].mean(),
            "median_ms": np.median(ms), "median_ci_low": lo, "median_ci_high": hi,
            "p95_ms": np.percentile(ms, 95), "p99_ms": np.percentile(ms, 99),
            "iqr_ms": q3 - q1, "mean_ms": ms.mean(), "outliers_1.5iqr": int(out),
            "median_kme_ms": np.median(g["kme_ns"]) / 1e6,
            "bytes_i2r": int(g["bytes_i2r"].median()), "bytes_r2i": int(g["bytes_r2i"].median()),
            "bytes_total": int(g["bytes_total"].median()), "messages": int(g["messages"].median()),
            "kme_calls": int(g["kme_calls"].median()), "qkd_bytes": int(g["qkd_bytes"].median()),
        })
    s = pd.DataFrame(rows)
    s["order"] = s["protocol"].map(ORDER.index)
    return s.sort_values(["latency_cfg_ms", "order"]).drop(columns="order")


def tests(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for lat, g in df.groupby("latency_cfg_ms"):
        for a, b, what in COMPARISONS:
            x = g.loc[g.protocol == a, "latency_ns"].to_numpy() / 1e6
            y = g.loc[g.protocol == b, "latency_ns"].to_numpy() / 1e6
            u, p = mannwhitneyu(x, y, alternative="two-sided")
            row = {"latency_cfg_ms": lat, "comparison": f"{a} vs {b}", "meaning": what,
                   "median_diff_ms": np.median(x) - np.median(y),
                   "U": u, "p_value": p, "cliffs_delta": 2 * u / (len(x) * len(y)) - 1}
            # AI-BEGIN A-019: H4 view, Hodges-Lehmann shift, 90% interval and the 2% margin
            if b == "unbound":
                hl, lo, hi = hl_shift_ci(x, y)
                delta = DELTA * float(np.median(y))
                row.update({"hl_shift_ms": hl, "hl_ci90_low": lo, "hl_ci90_high": hi, "delta_ms": delta,
                            "within_delta": bool(-delta < lo and hi < delta)})
            # AI-END A-019
            rows.append(row)
    t = pd.DataFrame(rows)
    t["p_holm"] = holm(t["p_value"].tolist())
    t["reject_H0_at_0.05"] = t["p_holm"] < 0.05
    return t


def fig_box(df: pd.DataFrame, path: str) -> None:
    lats = sorted(df.latency_cfg_ms.unique())
    fig, axes = plt.subplots(1, len(lats), figsize=(5.2 * len(lats), 4.4), squeeze=False)
    for ax, lat in zip(axes[0], lats):
        g = df[df.latency_cfg_ms == lat]
        data = [g.loc[g.protocol == p, "latency_ns"].to_numpy() / 1e6 for p in ORDER]
        bp = ax.boxplot(data, widths=0.5, patch_artist=True, showfliers=True,
                        medianprops={"color": INK, "linewidth": 1.6},
                        whiskerprops={"color": INK2}, capprops={"color": INK2},
                        flierprops={"marker": ".", "markersize": 3, "markeredgecolor": "none",
                                    "markerfacecolor": "#9c9b93", "alpha": 0.6})
        for patch, p in zip(bp["boxes"], ORDER):
            patch.set_facecolor(COLOR[p])
            patch.set_alpha(0.85)
            patch.set_edgecolor("white")
        for i, d in enumerate(data, start=1):
            ax.text(i + 0.3, np.median(d), f"{np.median(d):.2f}", fontsize=8.5, color=INK, va="center")
        ax.set_yscale("log")
        plain_log_axis(ax.yaxis)  # A-019
        ax.set_xticks(range(1, len(ORDER) + 1), [LABEL[p] for p in ORDER], fontsize=8.5, color=INK)
        ax.set_title(f"Injected key-server delay {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.set_ylabel("Handshake latency (ms, log scale)", fontsize=9.5, color=INK2)
        style(ax)
    n = int(df.groupby(["latency_cfg_ms", "protocol"]).size().min())
    # A-019: neutral title; the equivalence question is Fig. 4
    fig.suptitle("Handshake time by variant (MacBook Air M2, local key-server emulator)",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.text(0.01, 0.005, f"{n} runs per box after warm-up. Labels are medians in ms. "
             "Whiskers 1.5 x IQR; dots are runs beyond them (kept).", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_cdf(df: pd.DataFrame, path: str) -> None:
    lats = sorted(df.latency_cfg_ms.unique())
    fig, axes = plt.subplots(1, len(lats), figsize=(5.2 * len(lats), 4.2), squeeze=False)
    for ax, lat in zip(axes[0], lats):
        g = df[df.latency_cfg_ms == lat]
        for p in ORDER:
            x = np.sort(g.loc[g.protocol == p, "latency_ns"].to_numpy() / 1e6)
            y = np.arange(1, len(x) + 1) / len(x)
            ax.plot(x, y, color=COLOR[p], linewidth=2, label=SHORT[p])
            if p == "baseline":
                ax.text(x[int(0.5 * len(x))] * 1.15, 0.5, "Baseline", fontsize=8.5, color=INK)
            elif p == "bound":
                ax.text(x[int(0.5 * len(x))] * 1.15, 0.5, "QKD hybrids\n(3 lines overlap)",
                        fontsize=8.5, color=INK, va="center")
        ax.set_xscale("log")
        plain_log_axis(ax.xaxis)  # A-019: the default labels overlapped
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("Handshake latency (ms, log scale)", fontsize=9.5, color=INK2)
        ax.set_ylabel("Share of handshakes", fontsize=9.5, color=INK2)
        ax.set_title(f"Injected key-server delay {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        style(ax)
        ax.legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=INK)
    n = int(df.groupby(["latency_cfg_ms", "protocol"]).size().min())   # A-019
    fig.suptitle("Distribution of handshake times (same runs as Fig. 1)",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.text(0.01, 0.005, f"{n} runs per line after warm-up.", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_breakdown(df: pd.DataFrame, path: str) -> None:
    lats = sorted(df.latency_cfg_ms.unique())
    fig, axes = plt.subplots(1, len(lats), figsize=(5.2 * len(lats), 4.0), squeeze=False)
    for ax, lat in zip(axes[0], lats):
        g = df[df.latency_cfg_ms == lat]
        kme = np.array([g.loc[g.protocol == p, "kme_ns"].mean() / 1e6 for p in ORDER])
        tot = np.array([g.loc[g.protocol == p, "latency_ns"].mean() / 1e6 for p in ORDER])
        rest = tot - kme
        y = np.arange(len(ORDER))[::-1]
        ax.barh(y, rest, height=0.55, color="#b8b7ae", label="Everything else (key exchange, KDF, Python)")
        ax.barh(y, kme, left=rest, height=0.55, color="#3d3d3a", label="Key-server calls (HTTP to the local emulator)",
                edgecolor="white", linewidth=2)
        for yi, t in zip(y, tot):
            ax.text(t * 1.02 + 0.05, yi, f"{t:.2f} ms", va="center", fontsize=8.5, color=INK)
        ax.set_yticks(y, [SHORT[p] for p in ORDER], fontsize=9, color=INK)
        ax.set_xlabel("Mean handshake time (ms)", fontsize=9.5, color=INK2)
        ax.set_xlim(0, tot.max() * 1.25)
        ax.set_title(f"Injected key-server delay {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        style(ax)
        ax.grid(axis="y", visible=False)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, loc="upper left", ncol=2,
               bbox_to_anchor=(0.005, 0.93), labelcolor=INK)
    fig.suptitle("Mean time split: key-server calls and everything else (local emulator)",  # A-019
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(path, dpi=200)
    plt.close(fig)


# AI-BEGIN A-019
def fig_shift(t: pd.DataFrame, path: str) -> None:
    """H4 view: each binding shift with its 90% interval against the +/-2% margin."""
    t = t[t["meaning"] != COMPARISONS[0][2]].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    ax.axvspan(-100 * DELTA, 100 * DELTA, color="#1baf7a", alpha=0.12, label="H4 margin: \u00b12% of the unbound median")
    ax.axvline(0, color=INK2, linewidth=0.8)
    labels = []
    for i, r in t.iterrows():
        base = r["delta_ms"] / DELTA
        mid, lo, hi = (100 * r[k] / base for k in ("hl_shift_ms", "hl_ci90_low", "hl_ci90_high"))
        ax.errorbar(mid, i, xerr=[[mid - lo], [hi - mid]], fmt="o", color=INK, capsize=4, markersize=5)
        ax.text(max(hi, 100 * DELTA) + 0.15, i, f"{mid:+.2f}%  [{lo:+.2f}, {hi:+.2f}]",
                va="center", fontsize=8.5, color=INK)
        labels.append(f"{SHORT[r['comparison'].split(' vs ')[0]]} vs Unbound, {r['latency_cfg_ms']:g} ms")
    ax.set_yticks(range(len(t)), labels, fontsize=9, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(-3.5, 6)
    ax.set_xlabel("Shift in handshake time, % of the unbound median (Hodges-Lehmann, 90% interval)",
                  fontsize=9, color=INK2)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8.5, loc="lower left", bbox_to_anchor=(0, 1.0), labelcolor=INK)
    fig.suptitle("Binding shifts against the H4 margin (exploratory, one session)",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=200)
    plt.close(fig)
# AI-END A-019


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob("data/raw/bench_*[0-9].csv"))[-1]
    df = pd.read_csv(path)
    os.makedirs("results/figs", exist_ok=True)
    s, t = summarise(df), tests(df)
    s.to_csv("results/summary.csv", index=False, float_format="%.4f")
    t.to_csv("results/tests.csv", index=False, float_format="%.6g")
    fig_box(df, "results/figs/fig1_latency_box.png")
    fig_cdf(df, "results/figs/fig2_latency_cdf.png")
    fig_breakdown(df, "results/figs/fig3_time_breakdown.png")
    fig_shift(t, "results/figs/fig4_binding_shift.png")   # A-019
    env_path = path.replace(".csv", "_env.json")
    env = json.load(open(env_path)) if os.path.exists(env_path) else {}
    with open("results/source.json", "w") as f:
        json.dump({"csv": path, "environment": env,   # A-019: where the analysis itself ran
                   "analysis": {"python": platform.python_version(), "platform": platform.platform(),
                                "numpy": np.__version__, "pandas": pd.__version__,
                                "scipy": scipy.__version__, "matplotlib": matplotlib.__version__}},
                  f, indent=2)
    pd.set_option("display.width", 200)
    print(s[["latency_cfg_ms", "protocol", "n", "median_ms", "median_ci_low", "median_ci_high", "p95_ms",
             "p99_ms", "iqr_ms", "outliers_1.5iqr", "median_kme_ms", "bytes_i2r", "bytes_r2i",
             "qkd_bytes"]].to_string(index=False))  # A-019: CI, IQR, outliers, bytes each way
    print()
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
# AI-END A-013
