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

ORDER = ["baseline", "unbound", "bound", "bound_kc"]
LABEL = {"baseline": "Baseline\n(no QKD)", "unbound": "QKD,\nkey_ID unbound",
         "bound": "QKD,\nkey_ID bound", "bound_kc": "QKD, bound +\nkey confirmation"}
SHORT = {"baseline": "Baseline", "unbound": "Unbound", "bound": "Bound", "bound_kc": "Bound + KC"}
# Validated categorical slots 1-4 (adjacent-pair CVD and normal-vision checks pass).
COLOR = {"baseline": "#2a78d6", "unbound": "#eb6834", "bound": "#1baf7a", "bound_kc": "#eda100"}
INK, INK2, GRID = "#1f1f1d", "#5f5e57", "#e6e5e0"
COMPARISONS = [("unbound", "baseline", "QKD key added"),
               ("bound", "unbound", "binding cost (H2)"),
               ("bound_kc", "unbound", "binding + key confirmation")]


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#b8b7ae")
    ax.tick_params(colors=INK2, labelsize=9)


def boot_median_ci(x: np.ndarray, rng: np.random.Generator, n: int = 2000) -> tuple[float, float]:
    idx = rng.integers(0, len(x), size=(n, len(x)))
    meds = np.median(x[idx], axis=1)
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
            rows.append({"latency_cfg_ms": lat, "comparison": f"{a} vs {b}", "meaning": what,
                         "median_diff_ms": np.median(x) - np.median(y),
                         "U": u, "p_value": p, "cliffs_delta": 2 * u / (len(x) * len(y)) - 1})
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
        ax.set_xticks(range(1, len(ORDER) + 1), [LABEL[p] for p in ORDER], fontsize=8.5, color=INK)
        ax.set_title(f"Key server latency {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.set_ylabel("Handshake latency (ms, log scale)", fontsize=9.5, color=INK2)
        style(ax)
    n = int(df.groupby(["latency_cfg_ms", "protocol"]).size().min())
    fig.suptitle("Adding the QKD key costs most; binding the key_ID costs almost nothing",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.text(0.01, 0.005, f"{n} runs per box after warm-up. Labels are medians in ms.",
             fontsize=8.5, color=INK2)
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
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("Handshake latency (ms, log scale)", fontsize=9.5, color=INK2)
        ax.set_ylabel("Share of handshakes", fontsize=9.5, color=INK2)
        ax.set_title(f"Key server latency {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        style(ax)
        ax.legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=INK)
    fig.suptitle("Latency distributions: hybrid handshakes move right by the key-server round trips",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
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
        ax.barh(y, rest, height=0.55, color="#b8b7ae", label="Key exchange and KDF")
        ax.barh(y, kme, left=rest, height=0.55, color="#3d3d3a", label="ETSI 014 key retrieval",
                edgecolor="white", linewidth=2)
        for yi, t in zip(y, tot):
            ax.text(t * 1.02 + 0.05, yi, f"{t:.2f} ms", va="center", fontsize=8.5, color=INK)
        ax.set_yticks(y, [SHORT[p] for p in ORDER], fontsize=9, color=INK)
        ax.set_xlabel("Mean handshake time (ms)", fontsize=9.5, color=INK2)
        ax.set_xlim(0, tot.max() * 1.25)
        ax.set_title(f"Key server latency {lat:g} ms per request", fontsize=10.5, color=INK, loc="left")
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        style(ax)
        ax.grid(axis="y", visible=False)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, loc="upper left", ncol=2,
               bbox_to_anchor=(0.005, 0.93), labelcolor=INK)
    fig.suptitle("Where the time goes: key retrieval dominates every QKD hybrid",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(path, dpi=200)
    plt.close(fig)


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
    env_path = path.replace(".csv", "_env.json")
    env = json.load(open(env_path)) if os.path.exists(env_path) else {}
    with open("results/source.json", "w") as f:
        json.dump({"csv": path, "environment": env}, f, indent=2)
    pd.set_option("display.width", 200)
    print(s[["latency_cfg_ms", "protocol", "n", "success_rate", "median_ms", "p95_ms", "p99_ms",
             "median_kme_ms", "bytes_total", "messages", "qkd_bytes"]].to_string(index=False))
    print()
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
# AI-END A-013
