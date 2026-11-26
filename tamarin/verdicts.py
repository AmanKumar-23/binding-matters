# AI-BEGIN A-028
"""Collect the proof runs of every design (tamarin/results/*-cloud/runs.csv and *-mac/runs.csv) into
tamarin/results/verdicts.csv: one row per design, configuration (-D flags), lemma and host, the latest
run of each. variant: published, bind_off (key ID and SAE IDs out of the binding), bind_on (our binding
added to a design published without it), mac_reversed (positive control) or generic (the S8 generic
model rq3_generic, whose binding is in the flags); bounded: yes for runs under the BOUND2 search aid (A5).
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


# AI-BEGIN A-030
# The binding each design is published with (bench/protocols/DESIGNS.md, Section 1); every other design: on.
PUBLISHED_BINDING = {"muckle_pp": "off", "muckle_sharp": "off",
                     "muckle_pp_kc": "off", "muckle_sharp_p2r": "off"}   # S8 copies: the design they copy (A-036)


def variant(design: str, flags: str) -> str:
    """published, or the variant the flags select: the other binding (bind_off or bind_on), or the
    reversed MAC order (mac_reversed)."""
    if "-D=MAC_REVERSED" in flags:
        return "mac_reversed"
    if design == "rq3_generic":
        return "generic"    # S8 generic model: its binding is in the flags (A-036)
    binding = "off" if "-D=BIND_OFF" in flags else "on"
    if binding == PUBLISHED_BINDING.get(design, "on"):
        return "published"
    return "bind_" + binding
# AI-END A-030


def main() -> None:
    latest = {}
    for path in sorted(glob.glob(os.path.join(HERE, "results", "*-*", "runs.csv"))):
        folder = os.path.relpath(os.path.dirname(path), HERE)
        for r in csv.DictReader(open(path)):
            dot = os.path.join(folder, f"{r['run_id']}__{r['lemma']}.dot")
            r["trace"] = dot if os.path.exists(os.path.join(HERE, dot)) else ""
            r["property"] = prop(r["lemma"])
            r["variant"] = variant(r["design"], r["flags"])
            r["bounded"] = "yes" if "-D=BOUND2" in r["flags"] else "no"
            r.setdefault("heap", "none")
            latest[(r["design"], r["flags"], r["lemma"], r["host"])] = r     # latest run of each configuration
    order = {"published": 0, "bind_off": 1, "bind_on": 1, "mac_reversed": 2}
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
