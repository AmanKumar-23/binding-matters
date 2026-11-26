# AI-BEGIN A-036
"""RQ3 and H3 on the generic model (Step 27, sprint S8; methodology Section 3, binding rule).

  python3 tamarin/rq3_search.py h3        H3: the largest rule (every modelled field of C) without and with
                                          key confirmation, MAC-bound and KDF-bound: P2 for both roles in
                                          every oracle setting
  python3 tamarin/rq3_search.py search    the deletion search from the largest rule with key
                                          confirmation, MAC-bound and KDF-bound, in two field orders
  python3 tamarin/rq3_search.py base      the search's starting point: the largest rule with key confirmation,
                                          the search lemmas (P4, P5, P2) in every setting
  python3 tamarin/rq3_search.py final mac KID   every lemma for one rule with key confirmation (the final rule)
  python3 tamarin/rq3_search.py mono      the monotonicity check: MAC-bound, no key confirmation,
                                          key ID only (H3's "no smaller rule" step)

Runs go to tamarin/results/rq3-cloud/ (or rq3-mac/ on the Mac) in prove.py's format, one row per run;
a run already recorded there for the same model file is not run again. A check of a rule runs the
lemmas in a fixed order (executable, then P4, P5, P2, P1, P3, strongest oracle setting first). The
search checks P4, P5 and P2 (the properties a binding field can break; P1 and P3 are checked on the
final rule) and stops at the first lemma that is falsified or gets no verdict: the field just removed is
then kept, and the breaking run is recorded in tamarin/results/rq3-search-<binding>.csv.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import os
import platform
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prove  # noqa: E402

MODEL = os.path.join(HERE, "models", "rq3_generic.spthy")
HOST = "mac" if platform.system() == "Darwin" else "cloud"
OUT = os.path.join(HERE, "results", f"rq3-{HOST}")
FIELDS = ["KID", "IDS", "PROTO", "TH"]                 # the modelled fields of C (see the model's header)
ORDERS = {"A": ["KID", "IDS", "PROTO", "TH"], "B": ["TH", "PROTO", "IDS", "KID"]}
ORDERS = {o: f for o, f in ORDERS.items() if o in os.environ.get("RQ3_ORDERS", "AB")}   # e.g. RQ3_ORDERS=AB
SETTINGS = [("override", "-D=OVERRIDE"), ("reuse", "-D=REUSE"), ("leak", "-D=LEAK"), ("honest", "")]
LEMMAS = ["P4_same_key_same_kid", "P4_same_kid_same_key", "P5_dependent_key_alice", "P5_dependent_key_bob",
          "P2_agreement_alice", "P2_agreement_bob", "P1_secrecy_alice", "P1_secrecy_bob",
          "P3_forward_secrecy_alice", "P3_forward_secrecy_bob"]
LIMIT = int(os.environ.get("RQ3_LIMIT", "600"))
HEAP = os.environ.get("RQ3_HEAP", "5400m")   # two queues side by side: 3500m each
COLS = ["design", "binding", "setting", "flags", "run_id", "lemma", "verdict", "detail", "steps", "seconds",
        "peak_mb", "heap", "limit_s", "host", "date", "tamarin", "model_sha"]
SHA = hashlib.sha256(open(MODEL, "rb").read()).hexdigest()[:12]
# 7312a415395c: the first version of the model. Its MAC-bound rules are the same after macro expansion (only
# the KDF-bound key changed, to one KDF over both key parts), so its MAC-bound runs stand; its runs killed by
# the container's memory limit while two queues ran side by side are run again.
SAME_AS_MAC = {"7312a415395c"}
SAME_AS_ALL = {"3fe6db01e3b5"}   # the version before the search-aid lemma was appended at the end
SEARCH_LEMMAS = ["P4_same_key_same_kid", "P4_same_kid_same_key", "P5_dependent_key_alice", "P5_dependent_key_bob",
                 "P2_agreement_alice", "P2_agreement_bob"]
VERSION = "1.12.0"


def tag(bind: str, kc: bool, kept: list[str]) -> str:
    dropped = [f for f in FIELDS if f not in kept]
    return f"{bind}{'_kc' if kc else ''}_" + ("all" if not dropped else "no" + "-".join(d.lower() for d in dropped))


def flags(bind: str, kc: bool, kept: list[str], setting_flag: str, ltk: bool) -> list[str]:
    fl = [f"-D=DROP_{f}" for f in FIELDS if f not in kept]
    fl += ["-D=KDF_BOUND"] if bind == "kdf" else []
    fl += ["-D=KC"] if kc else []
    fl += [setting_flag] if setting_flag else []
    fl += ["-D=LTK"] if ltk else []
    return fl


def done() -> dict:
    path = os.path.join(OUT, "runs.csv")
    if not os.path.exists(path):
        return {}
    ok = {}
    for r in csv.DictReader(open(path)):
        if r["model_sha"] == SHA or r["model_sha"] in SAME_AS_ALL or (r["model_sha"] in SAME_AS_MAC and "-D=KDF_BOUND" not in r["flags"]
                                     and "out of memory" not in r["detail"]):
            ok[(r["run_id"], r["lemma"])] = r
    return ok


def run(run_id: str, fl: list[str], lemma: str) -> dict:
    have = done()
    if (run_id, lemma) in have:
        return have[(run_id, lemma)]
    os.makedirs(OUT, exist_ok=True)
    r = prove.run_one(MODEL, fl, lemma, os.path.join(OUT, f"{run_id}__{lemma}"), LIMIT, HEAP)
    setting = "+".join(s for s in prove.SETTINGS if f"-D={s}" in fl) or "honest"
    row = {"design": "rq3_generic", "binding": "on", "setting": setting, "flags": " ".join(fl), "run_id": run_id,
           "lemma": lemma, "verdict": r["verdict"], "detail": r["detail"], "steps": r["steps"],
           "seconds": r["seconds"], "peak_mb": r["peak_mb"], "heap": HEAP, "limit_s": LIMIT, "host": HOST,
           "date": dt.date.today().isoformat(), "tamarin": VERSION, "model_sha": SHA}
    path = os.path.join(OUT, "runs.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"{run_id:34} {lemma:26} {r['verdict']:12} {str(r['steps']):>6} steps {r['seconds']:>7} s "
          f"{r['peak_mb']:>6} MB", flush=True)
    return row


def check(bind: str, kc: bool, kept: list[str], stop: bool, lemmas: list[str] = LEMMAS,
          pairs: list[tuple[str, str]] | None = None) -> list[dict]:
    """The given lemmas in every setting for one rule (or only the given (lemma, setting) pairs, in that
    order); with stop, return at the first run that does not verify."""
    out = []
    for sname, sflag in SETTINGS:
        rid = f"{tag(bind, kc, kept)}_{sname}"
        r = run(rid, flags(bind, kc, kept, sflag, False), "executable")
        out.append(r)
        if r["verdict"] != "verified":
            print(f"!! {rid}: executable is {r['verdict']}", flush=True)
            if stop:
                return out
    todo = pairs if pairs is not None else [(lemma, s) for lemma in lemmas for s, _ in SETTINGS]
    sflags = dict(SETTINGS)
    for lemma, sname in todo:
        ltk = lemma[:2] in ("P1", "P2", "P3")
        rid = f"{tag(bind, kc, kept)}_{sname}{'_ltk' if ltk else ''}"
        r = run(rid, flags(bind, kc, kept, sflags[sname], ltk), lemma)
        out.append(r)
        if stop and r["verdict"] != "verified":
            return out
    return out


def search(binds: list[str]) -> None:
    """Greedy deletion from the largest rule with key confirmation, in two field orders. A removal is
    kept when every (lemma, setting) that verified for the largest rule still verifies; lemmas with no
    verdict for the largest rule cannot be used and are listed as open. A trial that falsifies one keeps
    the field ("needed"); a trial with no verdict keeps it too ("undecided")."""
    for bind in binds:
        path = os.path.join(HERE, "results", f"rq3-search-{bind}.csv")
        base = check(bind, True, list(FIELDS), stop=False, lemmas=SEARCH_LEMMAS)
        decided = [(r["lemma"], (r["setting"] if r["setting"] != "honest" else "honest").lower())
                   for r in base if r["lemma"] != "executable" and r["verdict"] == "verified"]
        secs = {(r["lemma"], r["setting"].lower()): float(r["seconds"] or 0) for r in base}
        decided.sort(key=lambda p: secs.get(p, 0))      # fastest first, so a break shows early
        open_ = [f"{r['lemma']}@{r['setting']}" for r in base if r["lemma"] != "executable" and r["verdict"] != "verified"]
        print(f"== {bind}: {len(decided)} decided (lemma, setting) pairs; open for the largest rule: {open_}", flush=True)
        rows = []
        for order, fields in ORDERS.items():
            kept = list(FIELDS)
            for f in fields:
                trial = [x for x in kept if x != f]
                res = check(bind, True, trial, stop=True, pairs=decided)
                bad = [r for r in res if r["verdict"] != "verified"]
                if bad:
                    b = bad[0]
                    rows.append({"binding": bind, "order": order, "field": f,
                                 "removed": "no (needed)" if b["verdict"] == "falsified" else "no (undecided)",
                                 "breaks": f"{b['lemma']} ({b['setting']})", "verdict": b["verdict"],
                                 "run_id": b["run_id"], "kept_after": " ".join(kept),
                                 "open_for_largest_rule": " ".join(open_)})
                else:
                    kept = trial
                    rows.append({"binding": bind, "order": order, "field": f, "removed": "yes", "breaks": "",
                                 "verdict": "all decided pairs verified", "run_id": tag(bind, True, trial),
                                 "kept_after": " ".join(kept) or "(none)", "open_for_largest_rule": " ".join(open_)})
                print(f"== {bind} order {order}: {f} -> {rows[-1]['removed']}; kept {kept}", flush=True)
                with open(path, "w", newline="") as fh:          # written after every step
                    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                    w.writeheader()
                    w.writerows(rows)
        print(f"{len(rows)} steps -> {os.path.relpath(path, HERE)}", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "h3"
    binds = sys.argv[2:] or ["mac", "kdf"]               # e.g. "h3 kdf" or "search mac": one binding only
    if mode == "h3":                                     # P2 decides H3; the other lemmas come with the search
        for bind in binds:
            for kc in (False, True):
                check(bind, kc, list(FIELDS), stop=False, lemmas=["P2_agreement_alice", "P2_agreement_bob"])
    elif mode == "base":                                 # the search's starting point: the largest rule with KC
        for bind in binds:
            check(bind, True, list(FIELDS), stop=False, lemmas=SEARCH_LEMMAS)
    elif mode == "final":                                # every lemma for one rule with KC: final <bind> <field>...
        check(sys.argv[2], True, [f for f in sys.argv[3:]], stop=False)
    elif mode == "search":
        search(binds)
    elif mode == "mono":
        check("mac", False, ["KID"], stop=False, lemmas=["P2_agreement_alice", "P2_agreement_bob"])
    else:
        sys.exit(__doc__)
# AI-END A-036
