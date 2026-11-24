# AI-BEGIN A-027
"""E1 session check (sprint S6): the pre-registered run conditions and data quality of one session,
without the H4 test (no interim look at the outcome; logs/preregistration.md, Section 2).

Checks: environment (AC power, Low Power Mode off, clean tree, session 1-3); 1,000 runs per cell
and latency; exclusions per cell (rerun rule: more than 1%); thermal level at the start and end of
every sub-block and the harness's reruns; design runs in QKD mode; constant bytes and QKD bits per
protocol. Prints RERUN if a pre-registered rerun rule applies.

Run:  python -m analysis.e1_check data/raw/e1/bench_<tag>.csv
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from analysis.h4 import conditions, exclusions


def main(path: str) -> int:
    env = json.load(open(path[:-4] + "_env.json"))
    df = exclusions(pd.read_csv(path, dtype={"thermal_end": str, "thermal_level": str}))
    cells = df.groupby(["latency_cfg_ms", "protocol"])
    n = cells.size().astype(int)
    excl = cells["excluded"].apply(lambda s: (s != "").mean())
    problems = conditions([path])
    lines = [f"{path}: session {env['args']['session']}, started {env['timestamp_utc']}, git {env['git_commit'][:7]}",
             f"Run conditions: {'met' if not problems else '; '.join(problems)}",
             f"Rows: {len(df)}; runs per cell and latency: {sorted(int(x) for x in n.unique())} (expected [1000])",
             f"Excluded rows: {int((df.excluded != '').sum())} {df.loc[df.excluded != '', 'excluded'].value_counts().to_dict()}; "
             f"cells above 1%: {int((excl > 0.01).sum())}",
             f"Thermal level at sub-block start: {df.thermal_level.astype(str).value_counts().to_dict()}; at end: "
             f"{df.thermal_end.astype(str).value_counts().to_dict()}; sub-blocks rerun: {int((df.retries > 0).sum())} rows",
             f"Design runs not in QKD mode: {int(((df.design != 'baseline') & (df['mode'] != 'qkd')).sum())}",
             f"Bytes and QKD bits constant per protocol: "
             f"{bool((df.groupby('protocol')[['bytes_total', 'qkd_bytes']].nunique() == 1).all().all())}"]
    rerun = bool(problems) or bool((excl > 0.01).any()) or sorted(int(x) for x in n.unique()) != [1000] or len(n) != 27
    lines.append("RERUN this session (pre-registered rule)" if rerun else "Session valid: no rerun")
    print("\n".join(lines))
    return 1 if rerun else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
# AI-END A-027
