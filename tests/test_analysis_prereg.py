# AI-BEGIN A-026
"""Checks for the pre-registered analyses (analysis/h4.py, analysis/h5.py) and the pilot helpers."""
import json

import numpy as np
import pandas as pd
import pytest

from analysis import h4, h5
from analysis.analyze import hl_shift_ci as hl_reference


@pytest.mark.parametrize("n1,n2", [(200, 200), (199, 201), (37, 51), (1000, 1000)])
def test_h4_interval_equals_the_a019_interval(n1, n2):
    rng = np.random.default_rng(n1 + n2)
    x, y = rng.lognormal(0, 0.2, n1), rng.lognormal(0.01, 0.2, n2)
    assert h4.hl_shift_ci(x, y) == hl_reference(x, y)


def test_counts_interval_equals_the_direct_interval_on_resampled_data():
    rng = np.random.default_rng(7)
    v = rng.lognormal(0, 0.3, 300)
    c = h4.CountsHL(v, v)
    for n1, n2 in [(1000, 1000), (999, 1001), (10, 11)]:
        for _ in range(10):
            cx, cy = rng.multinomial(n1, np.full(300, 1 / 300)), rng.multinomial(n2, np.full(300, 1 / 300))
            x, y = np.repeat(v, cx), np.repeat(v, cy)
            assert c.ci(cx, cy) == (*h4.hl_shift_ci(x, y), float(np.median(y)))


def test_tost_passes_a_null_shift_and_fails_a_large_one():
    rng = np.random.default_rng(1)
    y = 1.2 * rng.lognormal(0, 0.05, 1000)
    assert h4.tost(1.2 * rng.lognormal(0, 0.05, 1000), y)["pass"]
    assert not h4.tost(1.2 * 1.05 * rng.lognormal(0, 0.05, 1000), y)["pass"]   # +5% > Δ = 2%


def _e1_rows(rng, shift=0.0, n=300):
    rows = []
    for s in (1, 2, 3):
        for d in h4.DESIGNS:
            for lat, base in zip(h4.LATENCIES, (1.2, 28.0, 110.0)):
                for b in ("off", "on"):
                    v = base * (1 + (shift if b == "on" else 0)) * rng.lognormal(0, 0.03, n)
                    for i, ms in enumerate(v):
                        rows.append({"session": s, "design": d, "binding": b, "latency_cfg_ms": lat,
                                     "latency_ns": int(ms * 1e6), "cpu_ns": int(0.3 * ms * 1e6), "ok": "True",
                                     "keys_match": "True", "mode": "qkd", "thermal_end": "0", "protocol": f"{d}_{b}"})
    return pd.DataFrame(rows)


def test_h4_on_synthetic_e1_data(tmp_path, monkeypatch):
    rng = np.random.default_rng(3)
    df = _e1_rows(rng)
    df.loc[0, "ok"] = "False"
    df.loc[1, "mode"] = "pq"
    df.loc[2, "thermal_end"] = "1"
    df.to_csv(tmp_path / "e1.csv", index=False)
    env = {"power": "Now drawing from 'AC Power'", "low_power_mode": "0", "git_dirty": False, "args": {"session": 1}}
    (tmp_path / "e1_env.json").write_text(json.dumps(env))
    monkeypatch.setattr("sys.argv", ["h4", str(tmp_path / "e1.csv"), "--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        h4.main()
    text = (tmp_path / "h4_summary.txt").read_text()
    assert "H4 cells: 36 of 36 expected" in text and "H4 SUPPORTED" in text and "Run conditions: met" in text
    env["power"] = "Now drawing from 'Battery Power'"
    (tmp_path / "e1_env.json").write_text(json.dumps(env))
    with pytest.raises(SystemExit):
        h4.main()
    text2 = (tmp_path / "h4_summary.txt").read_text()
    assert "NOT MET" in text2 and "H4 NOT SUPPORTED" in text2
    assert "'failed': 1" in text and "'not_qkd_mode': 1" in text and "'hot_subblock': 1" in text
    cells = pd.read_csv(tmp_path / "h4_cells.csv")
    assert cells[["excluded_on", "excluded_off"]].to_numpy().sum() == 3


def test_h4_fails_when_one_cell_shifts():
    rng = np.random.default_rng(4)
    df = _e1_rows(rng, n=300)
    sel = (df.session == 2) & (df.design == "hovelmanns") & (df.latency_cfg_ms == 0.0) & (df.binding == "on")
    df.loc[sel, "latency_ns"] = (df.loc[sel, "latency_ns"] * 1.06).astype(int)
    cells = h4.cell_tests(h4.exclusions(df))
    assert len(cells) == 36 and (~cells["pass"]).sum() == 1


def test_holm_and_h5_tests():
    assert h5.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    rng = np.random.default_rng(5)
    rep = pd.DataFrame([{"fault_cell": False, "refill_bps": r, "design": d, "replicate": i,
                         "success_rate": rng.normal(0.1 + 0.05 * k, 0.005), "recovery_ms": rng.normal(5, 0.5)}
                        for r in (10000.0, 1000.0) for k, d in enumerate(h4.DESIGNS) for i in range(30)])
    t = h5.tests(rep)
    kw = t[t.test == "Kruskal-Wallis"].set_index(["refill_bps", "metric"])
    assert kw.loc[(10000.0, "success_rate"), "reject"] and not kw.loc[(10000.0, "recovery_ms"), "reject"]
    assert (t.test == "Mann-Whitney U").sum() == 12          # 6 pairs, success rate, two refill rates


def test_pilot_busy_wait_rule_and_subblock_factors():
    from analysis.pilot import busy_wait_rule, spread, subblock_factors
    rows = []
    for cfg, slow in (("busy-wait 0 ms, re-warm 0", 1.5), ("busy-wait 1 ms, re-warm 0", 1.05)):
        for lat in (0.0, 10.0):
            for blk in range(3):
                for i in range(20):
                    ms = 0.2 * (slow if lat == 10.0 else 1) * (1.3 if blk else 1)
                    rows.append({"config": cfg, "latency_cfg_ms": lat, "protocol": "baseline", "block": blk,
                                 "latency_ns": int(ms * 1e6), "ok": "True", "kme_ns": 0, "cpu_ns": int(ms * 1e6)})
    df = pd.DataFrame(rows)
    bw = busy_wait_rule(spread(df)).set_index("config")
    assert bw.loc["busy-wait 0 ms, re-warm 0", "ratio_10_to_0"] == pytest.approx(1.5, rel=1e-3)
    assert bw.loc["busy-wait 1 ms, re-warm 0", "ratio_10_to_0"] == pytest.approx(1.05, rel=1e-3)
    sb = subblock_factors(df)
    assert (sb.slowdown_vs_block0.round(3) == 1.3).all()
# AI-END A-026
