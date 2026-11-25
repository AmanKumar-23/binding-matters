# AI-BEGIN A-024
"""Print a Tamarin trace (from --output-json) as a numbered list of protocol, key-server and reveal
steps in an order consistent with the trace, leaving out the attacker's own deduction steps.

Usage:  python3 tamarin/trace_steps.py <trace.json or trace.json.gz> [> steps.txt]
"""
import gzip   # A-032: large traces are kept gzip-compressed
import json
import sys
from collections import defaultdict
from graphlib import TopologicalSorter

XOR = "â\u008a\u0095"            # how Tamarin's JSON encodes the XOR sign


def show(fact: str) -> str:
    return fact.replace(XOR, " XOR ").replace("⊕", " XOR ")


def main(path: str) -> None:
    g = json.load(gzip.open(path, "rt") if path.endswith(".gz") else open(path))["graphs"][0]   # A-032
    nodes = {n["jgnId"]: n for n in g["jgNodes"]}
    deps = defaultdict(set)
    for e in g["jgEdges"]:
        src, dst = e["jgeSource"].split(":")[0], e["jgeTarget"].split(":")[0]
        if src in nodes and dst in nodes and src != dst:
            deps[dst].add(src)
    order = list(TopologicalSorter({n: deps[n] for n in nodes}).static_order())
    print(g["jgLabel"])
    for a in g.get("jgAbbrevs", []):
        term = a["jgaTerm"].get("jgnShow") or a["jgaTerm"].get("jgnConst", "?")   # constants have no jgnShow (A-028)
        print(f'  {a["jgaAbbrev"]["jgnConst"]} = {show(term)}')
    step, seen = 0, set()
    for nid in order:
        n = nodes[nid]
        if n["jgnType"] != "isProtocolRule":
            continue                       # attacker deductions (Send, Recv, Coerce, ...) are left out
        md = n.get("jgnMetadata") or {}
        sig = (n["jgnLabel"], tuple(f["jgnFactShow"] for f in md.get("jgnActs", [])),
               tuple(f["jgnFactShow"] for f in md.get("jgnPrems", [])))
        if sig in seen and n["jgnLabel"].startswith("Reveal"):
            continue                       # the same reveal drawn twice in Tamarin's graph
        seen.add(sig)
        step += 1
        print(f"{step:2d}. {n['jgnLabel']}")
        for key, tag in (("jgnPrems", "in "), ("jgnActs", "act"), ("jgnConcs", "out")):
            for f in md.get(key, []):
                name = f["jgnFactName"]
                if name in ("Fr",) or (tag == "out" and name.startswith(("A_St", "B_St", "P_I", "P_R"))):
                    continue
                if tag == "in " and name.startswith(("A_St", "B_St", "!Ltk", "!Pk")):
                    continue
                print(f"      {tag} {show(f['jgnFactShow'])}")


if __name__ == "__main__":
    main(sys.argv[1])
# AI-END A-024
