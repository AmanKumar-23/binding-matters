# AI-BEGIN A-028
"""Collect the proof runs of every design (tamarin/results/*-cloud/runs.csv and *-mac/runs.csv) into
tamarin/results/verdicts.csv: one row per design, configuration (-D flags), lemma and host, the latest
run of each. variant: published, bind_off (key ID and SAE IDs out of the binding) or mac_reversed
(positive control); bounded: yes for runs under the BOUND2 search aid (A5).
Run:  python3 tamarin/verdicts.py
"""
from __future__ import annotations

import csv
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["design", "binding", "variant", "setting", "property", "lemma", "bounded", "verdict", "detail", "steps",
          "seconds", "peak_mb", "heap", "limit_s", "host", "date", "tamarin", "model_sha", "flags", "run_id", "trace"]


def prop(lemma: str) -> str:
    return lemma.split("_")[0] if lemma[:2] in ("P1", "P2", "P3", "P4", "P5", "P6") else lemma


def variant(flags: str) -> str:
    """published, or the variant a flag selects (binding off, reversed MAC order)."""
    return ("bind_off" if "-D=BIND_OFF" in flags else "mac_reversed" if "-D=MAC_REVERSED" in flags
            else "published")


def main() -> None:
    latest = {}
    for path in sorted(glob.glob(os.path.join(HERE, "results", "*-*", "runs.csv"))):
        folder = os.path.relpath(os.path.dirname(path), HERE)
        for r in csv.DictReader(open(path)):
            dot = os.path.join(folder, f"{r['run_id']}__{r['lemma']}.dot")
            r["trace"] = dot if os.path.exists(os.path.join(HERE, dot)) else ""
            r["property"] = prop(r["lemma"])
            r["variant"] = variant(r["flags"])
            r["bounded"] = "yes" if "-D=BOUND2" in r["flags"] else "no"
            r.setdefault("heap", "none")
            latest[(r["design"], r["flags"], r["lemma"], r["host"])] = r     # latest run of each configuration
    order = {"published": 0, "bind_off": 1, "mac_reversed": 2}
    rows = sorted(latest.values(), key=lambda r: (r["design"], order.get(r["variant"], 9), r["setting"] != "honest",
                                                  r["setting"], r["lemma"], r["bounded"], r["host"]))
    with open(os.path.join(HERE, "results", "verdicts.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> tamarin/results/verdicts.csv")


if __name__ == "__main__":
    main()
# AI-END A-028
