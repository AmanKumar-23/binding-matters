# AI-BEGIN A-028
"""Markdown tables of Tamarin verdicts for one design, from tamarin/results/verdicts.csv.

Usage:  python3 tamarin/tables.py <design> [--host cloud|mac]
Prints one table per variant (published, bind_off, bind_on, mac_reversed): a row per lemma and configuration,
a column per oracle setting, each cell "verdict (steps; time; peak memory)". Bounded runs are
marked "bounded"; exists-trace lemmas are marked "trace exists" or "no trace".
"""
from __future__ import annotations

import argparse
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = ["honest", "LEAK", "OVERRIDE", "REUSE", "OVERRIDE+REUSE"]


def secs(s: str) -> str:
    x = float(s)
    return f"{x:.0f} s" if x < 600 else f"{x / 60:.0f} min"


def cell(r: dict) -> str:
    v, d = r["verdict"], r["detail"]
    if d.startswith("exists-trace") and r["lemma"] != "executable":
        v = "trace exists" if v == "verified" else "no trace" if v == "falsified" else v
    if v == "inconclusive":
        why = "memory" if "memory" in d else "time" if "time" in d else d.replace("no verdict: ", "")
        txt = f"inconclusive ({why}; {secs(r['seconds'])}; {int(float(r['peak_mb'])):,} MB)"
    else:
        txt = f"{v} ({r['steps']} steps; {secs(r['seconds'])}; {int(float(r['peak_mb'])):,} MB)"
    if r.get("bounded") == "yes":
        txt += ", bounded"
    return txt


def extra_flags(flags: str) -> str:
    keep = [f[3:] if f.startswith("-D=") else f for f in flags.split()
            if f[3:] not in ("LEAK", "OVERRIDE", "REUSE", "BIND_OFF", "MAC_REVERSED")]
    return ", ".join(keep) or "-"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("--host", default="cloud")
    a = ap.parse_args()
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "results", "verdicts.csv")))
            if r["design"] == a.design and r["host"] == a.host]
    for variant in ("published", "bind_off", "bind_on", "mac_reversed"):   # bind_on: A-030
        vr = [r for r in rows if r["variant"] == variant]
        if not vr:
            continue
        present = list(dict.fromkeys(r["setting"] for r in vr))
        settings = [s for s in SETTINGS if s in present] + sorted(s for s in present if s not in SETTINGS)
        print(f"\n**{variant}** ({a.host})\n")
        print("| Lemma | Other flags | " + " | ".join(settings) + " |")
        print("|---|---|" + "---|" * len(settings))
        keys = []
        for r in vr:
            k = (r["lemma"], extra_flags(r["flags"]))
            if k not in keys:
                keys.append(k)
        order = ["executable", "P1", "P2", "P3", "P4", "P5"]
        keys.sort(key=lambda k: (next((i for i, p in enumerate(order) if k[0].startswith(p)), 9), k[0], k[1]))
        for lemma, fl in keys:
            cells = []
            for s in settings:
                m = [r for r in vr if r["lemma"] == lemma and extra_flags(r["flags"]) == fl and r["setting"] == s]
                cells.append(cell(m[-1]) if m else "")
            print(f"| `{lemma}` | {fl} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
# AI-END A-028
