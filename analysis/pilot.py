# AI-BEGIN A-026
"""Pilot P0 (sprint S4; methodology Section 4): spread, the busy-wait and re-warm decisions, the
joint power of H4's 36 TOSTs, and the E1 and E2 run times. Input: the folder and log that
scripts/pilot_p0.sh writes.

Decision rules, fixed before the pilot data were seen:
- Busy-wait (methodology): kept only if, with it, the baseline median in the 10 ms block is within
  10% of its median in the 0 ms block (judged on the runs without re-warm).
- Re-warm: kept only if, at 0 ms, it closes at least half of the post-pause slowdown (the median
  sub-block factor of sub-blocks 1-8 against sub-block 0, see below) and does not lower the joint
  power by more than 1 percentage point.
- Run count: E1 keeps 1,000 runs per cell if the joint power of the 36 TOSTs is at least 80% under
  a true shift of zero (hypotheses doc, Power); otherwise the smallest of 1,500, 2,000 and 3,000
  that reaches 80%. Δ does not change.
Power simulation (hypotheses doc): for each design and latency, pool the pilot's on and off runs
(true shift zero), draw n runs with replacement for each side, run the TOST of analysis/h4.py, three
times (one per session), for all 12 design-latency cells; repeat 1,000 times. Joint power is the share
of repetitions in which all 36 cells pass. Sensitivity: the same with on and off drawn from their own
pilot runs (the pilot's observed shift).
Sub-block factor: per protocol, its median in a sub-block over its median in the whole run; the
factor of a sub-block is the median of that over the nine protocols.

Run:  python -m analysis.pilot data/raw/pilot-p0 --log logs/pilot-p0-<date>.txt [--reps 1000]
Writes <out>/summary.md and CSV tables (default out: results/pilot).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np
import pandas as pd

from analysis.e2 import key_accounting, recovery_times
from analysis.h4 import DELTA, DESIGNS, CountsHL, hl_shift_ci

SESSIONS = 3


def config_of(env: dict) -> str:
    a = env["args"]
    return f"busy-wait {a['busy_wait_ms']:g} ms, re-warm {a['rewarm']}"


def load_e1(folder: str) -> pd.DataFrame:
    frames = []
    for p in sorted(glob.glob(os.path.join(folder, "bench_*[0-9].csv"))):
        env = json.load(open(p[:-4] + "_env.json"))
        df = pd.read_csv(p, dtype={"thermal_end": str, "thermal_level": str})
        df["config"] = config_of(env)
        df["busy_wait_ms"] = env["args"]["busy_wait_ms"]
        df["rewarm_runs"] = env["args"]["rewarm"]
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def md(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    def f(v):
        return floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v)
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(f(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def spread(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (cfg, lat, p), g in df.groupby(["config", "latency_cfg_ms", "protocol"]):
        ms = g["latency_ns"].to_numpy(float) / 1e6
        q1, q3 = np.percentile(ms, [25, 75])
        rows.append({"config": cfg, "latency_ms": lat, "protocol": p, "n": len(ms),
                     "ok": int((g["ok"].astype(str) == "True").sum()), "median_ms": np.median(ms),
                     "iqr_ms": q3 - q1, "iqr_pct": 100 * (q3 - q1) / np.median(ms),
                     "p95_ms": np.percentile(ms, 95), "fetch_ms": np.median(g["kme_ns"]) / 1e6,
                     "cpu_ms": np.median(g["cpu_ns"]) / 1e6})
    return pd.DataFrame(rows)


def busy_wait_rule(sp: pd.DataFrame) -> pd.DataFrame:
    b = sp[sp.protocol == "baseline"].pivot_table(index="config", columns="latency_ms", values="median_ms")
    out = pd.DataFrame({"config": b.index, "baseline_0ms": b[0.0].values})
    for lat in (10.0, 50.0):
        if lat in b:
            out[f"baseline_{lat:g}ms"] = b[lat].values
            out[f"ratio_{lat:g}_to_0"] = (b[lat] / b[0.0]).values
    return out


def subblock_factors(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (cfg, lat), g in df.groupby(["config", "latency_cfg_ms"]):
        med = g.groupby("protocol")["latency_ns"].median()
        f = (g.groupby(["block", "protocol"])["latency_ns"].median() / med.reindex(
            g.groupby(["block", "protocol"])["latency_ns"].median().index.get_level_values(1)).values)
        fb = f.groupby(level=0).median()
        later = fb[fb.index >= 1]
        rows.append({"config": cfg, "latency_ms": lat, "block0": fb.get(0, np.nan),
                     "after_pause_median": later.median(), "slowdown_vs_block0": later.median() / fb.get(0, np.nan),
                     "min": fb.min(), "max": fb.max()})
    return pd.DataFrame(rows)


def preview(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (cfg, lat, d), g in df[df.design.isin(DESIGNS)].groupby(["config", "latency_cfg_ms", "design"]):
        x = g.loc[g.binding == "on", "latency_ns"].to_numpy(float) / 1e6
        y = g.loc[g.binding == "off", "latency_ns"].to_numpy(float) / 1e6
        hl, lo, hi = hl_shift_ci(x, y)
        m = np.median(y)
        rows.append({"config": cfg, "latency_ms": lat, "design": d, "median_off_ms": m,
                     "hl_pct": 100 * hl / m, "ci90_low_pct": 100 * lo / m, "ci90_high_pct": 100 * hi / m,
                     "pass_at_n200": bool(-DELTA * m < lo and hi < DELTA * m)})
    return pd.DataFrame(rows)


def power(df: pd.DataFrame, cfg: str, n: int, reps: int, rng: np.random.Generator,
          pooled: bool = True) -> tuple[float, pd.DataFrame]:
    """Joint power of the 36 TOSTs (12 design-latency cells x 3 sessions) at n runs per side."""
    sims = []
    g = df[(df.config == cfg) & df.design.isin(DESIGNS)]
    for (lat, d), c in g.groupby(["latency_cfg_ms", "design"]):
        on = c.loc[c.binding == "on", "latency_ns"].to_numpy(float) / 1e6
        off = c.loc[c.binding == "off", "latency_ns"].to_numpy(float) / 1e6
        vx, vy = (np.concatenate([on, off]),) * 2 if pooled else (on, off)
        sims.append(((lat, d), CountsHL(vx, vy), len(vx), len(vy)))
    passed = np.zeros((reps, len(sims), SESSIONS), bool)
    for r in range(reps):
        for k, (_, h, kx, ky) in enumerate(sims):
            for s in range(SESSIONS):
                hl, lo, hi, my = h.ci(rng.multinomial(n, np.full(kx, 1 / kx)), rng.multinomial(n, np.full(ky, 1 / ky)))
                passed[r, k, s] = -DELTA * my < lo and hi < DELTA * my
    cells = pd.DataFrame([{"latency_ms": lat, "design": d, "pass_rate": passed[:, k, :].mean()}
                          for k, ((lat, d), *_) in enumerate(sims)])
    return float(passed.all(axis=(1, 2)).mean()), cells


def wall_times(log: str | None) -> pd.DataFrame:
    rows, label = [], None
    if not log or not os.path.exists(log):
        return pd.DataFrame(rows, columns=["step", "wall_s"])
    for line in open(log):
        m = re.match(r"== (.*) \(started", line)
        if m:
            label = m.group(1)
        m = re.match(r"\s+wall time (\d+) s", line)
        if m and label:
            rows.append({"step": label, "wall_s": int(m.group(1))})
    return pd.DataFrame(rows, columns=["step", "wall_s"])


def e1_estimate(df: pd.DataFrame, walls: pd.DataFrame, cfg: str, runs: int = 1000, warmup: int = 50,
                block: int = 200, pause: float = 5.0) -> pd.DataFrame:
    """E1 time per session for one configuration, scaled from the pilot."""
    rows = []
    g = df[df.config == cfg]
    busy, rewarm = float(g.busy_wait_ms.iloc[0]), int(g.rewarm_runs.iloc[0])
    for lat, c in g.groupby("latency_cfg_ms"):
        per_run = c["call_ns"].mean() / 1e9 + busy / 1000
        cells = c.protocol.nunique()
        n_pilot = len(c)
        label = f"E1 pilot: {lat:g} ms, busy-wait {busy:g} ms, re-warm {rewarm}"
        wall = walls.loc[walls.step == label, "wall_s"]
        pauses_pilot = -(-n_pilot // block) - 1
        model_pilot = (cells * warmup + n_pilot) * per_run + pauses_pilot * (pause + rewarm * per_run)
        overhead = float(wall.iloc[0]) - model_pilot if len(wall) else 10.0
        n_e1 = cells * runs
        pauses = -(-n_e1 // block) - 1
        t = overhead + (cells * warmup + n_e1) * per_run + pauses * (pause + rewarm * per_run)
        rows.append({"latency_ms": lat, "mean_run_ms": 1000 * per_run, "pilot_wall_s": float(wall.iloc[0]) if len(wall) else np.nan,
                     "e1_minutes_per_session": t / 60})
    return pd.DataFrame(rows)


def e2_estimate(walls: pd.DataFrame, duration: float = 60.0, designs: int = 4) -> pd.DataFrame:
    """E2 hours at 60 s per cell, with the per-cell overhead seen in the pilot's E2 step (8 cells of
    `duration` s each)."""
    w = walls.loc[walls.step.str.startswith("E2 pilot"), "wall_s"]
    if w.empty:
        return pd.DataFrame()
    overhead = float(w.iloc[0]) / (2 * designs) - duration      # per cell, beyond its handshake time
    per_cell = 60.0 + overhead                                     # E2 cells run 60 s each
    rows = [{"part": "main: 4 designs x 2 refills x 30 replicates", "cells": 2 * designs * 30},
            {"part": "fault cell: 4 designs x 10 replicates", "cells": designs * 10},
            {"part": "fault cell: 4 designs x 30 replicates", "cells": designs * 30}]
    for r in rows:
        r["hours"] = r["cells"] * per_cell / 3600
        r["overhead_s_per_cell"] = overhead
    return pd.DataFrame(rows)


def e2_pilot(folder: str) -> pd.DataFrame:
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "e2_*[0-9].csv"))):
        env = json.load(open(p[:-4] + "_env.json"))
        fault = "fail-prob" in env["args"].get("kme_args", "")
        hs = pd.read_csv(p, dtype=str)
        ev = pd.read_csv(p[:-4] + "_events.csv", dtype=str)
        rep = pd.read_csv(p[:-4] + "_replicates.csv")
        for r in rep.itertuples():
            sel = (hs.protocol == r.protocol) & (hs.refill_bps.astype(float) == r.refill_bps) & (hs.replicate.astype(int) == r.replicate)
            sel_e = (ev.protocol == r.protocol) & (ev.refill_bps.astype(float) == r.refill_bps) & (ev.replicate.astype(int) == r.replicate)
            rows_r = hs[sel].to_dict("records")
            rec = recovery_times(rows_r, ev[sel_e].to_dict("records"))
            acc = key_accounting(rows_r, r.bits_delivered, r.pending_bits_end)
            rows.append({"cell": ("fault " if fault else "") + f"{r.refill_bps / 1000:g} kbit/s", "protocol": r.protocol,
                         "handshakes": r.handshakes, "qkd_mode": r.qkd_mode, "pq_mode": r.pq_mode, "failed": r.failed,
                         "recovery_events": len(rec), "recovery_median_ms": np.median(rec) / 1e6 if rec else np.nan,
                         **{f"{k}_bits": v for k, v in acc.items()}})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--log")
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--out", default="results/pilot")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    df = load_e1(a.folder)
    configs = sorted(df.config.unique())
    sp, bw, sb, pv = spread(df), busy_wait_rule(spread(df)), subblock_factors(df), preview(df)
    walls = wall_times(a.log)
    pw = []
    for cfg in configs:
        p0, cells0 = power(df, cfg, 1000, a.reps, rng)
        p1, _ = power(df, cfg, 1000, a.reps, rng, pooled=False)
        pw.append({"config": cfg, "n": 1000, "joint_power_zero_shift": p0, "joint_power_pilot_shift": p1,
                   "lowest_cell_pass_rate": cells0.pass_rate.min()})
        cells0.assign(config=cfg).to_csv(os.path.join(a.out, f"power_cells_{configs.index(cfg)}.csv"), index=False)
        if p0 < 0.8:
            for n in (1500, 2000, 3000):
                pn, _ = power(df, cfg, n, a.reps, rng)
                pw.append({"config": cfg, "n": n, "joint_power_zero_shift": pn, "joint_power_pilot_shift": np.nan,
                           "lowest_cell_pass_rate": np.nan})
                if pn >= 0.8:
                    break
    pw = pd.DataFrame(pw)
    est = pd.concat([e1_estimate(df, walls, c).assign(config=c) for c in configs], ignore_index=True)
    e2 = e2_pilot(a.folder)
    e2_envs = sorted(glob.glob(os.path.join(a.folder, "e2_*_env.json")))
    e2t = e2_estimate(walls, json.load(open(e2_envs[0]))["args"]["duration"]) if e2_envs else pd.DataFrame()
    for name, t in [("spread", sp), ("busy_wait", bw), ("subblocks", sb), ("preview_n200", pv), ("power", pw),
                    ("e1_time", est), ("e2_pilot", e2), ("e2_time", e2t), ("walls", walls)]:
        t.to_csv(os.path.join(a.out, f"{name}.csv"), index=False)
    parts = [
        "# Pilot P0: tables (analysis/pilot.py)",
        f"Configurations: {', '.join(configs)}; {len(df)} E1 rows; {(df.ok.astype(str) != 'True').sum()} failed runs; "
        f"thermal_end values {sorted(df.thermal_end.astype(str).unique())}",
        "## Spread (median and IQR per cell)", md(sp),
        "## Busy-wait rule (baseline median by latency block)", md(bw),
        "## Sub-block factors (after each 5 s pause)", md(sb),
        "## H4 preview at 200 runs per cell", md(pv),
        f"## Joint power of the 36 TOSTs ({a.reps} repetitions)", md(pw),
        "## E1 time per session (scaled from the pilot)", md(est),
        "## E2 pilot", md(e2, "{:.1f}"),
        "## E2 time (scaled from the pilot)", md(e2t, "{:.2f}") if len(e2t) else "(no pilot log)",
        "## Wall times (pilot log)", md(walls),
    ]
    with open(os.path.join(a.out, "summary.md"), "w") as f:
        f.write("\n\n".join(parts) + "\n")
    print("\n\n".join(parts))


if __name__ == "__main__":
    main()
# AI-END A-026
