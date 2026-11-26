# AI-BEGIN A-028
"""Run a plan of Tamarin proofs, one at a time, each with a time limit, and record the verdict,
steps, wall time and peak memory of each (methodology Section 3: 4 h per lemma, 8 h for P4 and P5;
a lemma without a verdict at its limit, or whose run runs out of memory, is inconclusive).

Plan file, one run per line:   <run_id> <flags, comma-separated, or none> <lemma> [limit_s]
Lines starting with # are comments.

Usage:  python3 tamarin/prove.py <model.spthy> <plan.txt> <out_dir> [--limit 14400] [--design NAME]
        [--only run_id,...]   (run only these runs)   [--cap S]   (triage: no limit above S seconds)
        [--heap 6g]           (cap Tamarin's heap; a run that hits it is "out of memory")
        [--skip-done]         (resume: skip runs already in <out_dir>/runs.csv for this host and model)
        [--order-from runs.csv] (run first what reached a verdict in that earlier run, quickest first)
        [--verdict-only]      (with --order-from: only those runs; A-030)
        [--dry-run]           (list the runs in order with their limits, and stop)
Writes <out_dir>/<run_id>__<lemma>.txt (Tamarin output), .json and .dot for every trace found,
and appends one row per run to <out_dir>/runs.csv (design, binding, setting, flags, lemma, verdict,
steps, seconds, peak_mb, heap, host, date, tamarin, model_sha: the first 12 hex digits of the model
file's SHA-256). peak_mb is the peak resident memory of the
largest process of the run (Tamarin or Maude). Works on macOS and Linux with the system python3.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import os
import platform
import re
import resource
import signal
import subprocess
import sys
import time

SETTINGS = ("LEAK", "OVERRIDE", "REUSE")
# AI-BEGIN A-030
# Designs whose published key handling is binding off, so that -D=BIND_OFF runs are the published ones
# (bench/protocols/DESIGNS.md, Section 1); in the others -D=BIND_OFF selects our unbound variant.
PUBLISHED_OFF = ("muckle_pp", "muckle_sharp", "muckle_sharp_p2r")   # _p2r: S8 copy (A-036)
# AI-END A-030


def peak_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return r / 1e6 if platform.system() == "Darwin" else r / 1e3   # bytes on macOS, KiB on Linux


def child(limit: int, outfile: str, args: list[str]) -> None:
    """Run one Tamarin call in this fresh process, so RUSAGE_CHILDREN is that call's own peak. Tamarin
    runs in its own process group, so that at the time limit its Maude processes stop with it, and so
    that Ctrl-C, a closed terminal or a kill stops Tamarin too instead of leaving it running."""
    with open(outfile, "a") as out:
        p = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)

        def stop(*_):
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            sys.exit(130)
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, stop)
        try:
            rc = p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            rc = "timeout"
    print(f"{rc} {peak_mb():.0f}")


def run_one(model: str, flags: list[str], lemma: str, base: str, limit: int, heap: str = "") -> dict:
    # The message-derivation check runs once per flag set in wellformed() (it takes about 25 s and 700 MB
    # here), so it is switched off in the proof runs and their time and memory are the proof's own.
    args = ["tamarin-prover", *(["+RTS", f"-M{heap}", "-RTS"] if heap else []), "--derivcheck-timeout=0",
            f"--prove={lemma}", f"--output-json={base}.json", f"--output-dot={base}.dot", *flags, model]
    for ext in (".json", ".dot"):
        if os.path.exists(base + ext):
            os.remove(base + ext)
    with open(base + ".txt", "w") as out:
        out.write("$ " + " ".join(args) + "\n")
    t0 = time.time()
    res = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", str(limit), base + ".txt", *args],
                         capture_output=True, text=True).stdout.split()
    secs = time.time() - t0
    rc = res[0] if res else "?"
    rc = int(rc) if rc.lstrip("-").isdigit() else rc
    mem = float(res[1]) if len(res) > 1 else 0.0
    text = open(base + ".txt").read()
    m = re.search(rf"^\s+{re.escape(lemma)} \((all-traces|exists-trace)\): (.*)$", text, re.M)
    if m:
        verdict_text = f"{m.group(1)}: {m.group(2)}"
        verdict = ("verified" if m.group(2).startswith("verified") else
                   "falsified" if m.group(2).startswith("falsified") else "inconclusive")
        steps = re.search(r"\((\d+) steps\)", verdict_text)
        steps = int(steps.group(1)) if steps else ""
        detail = verdict_text
    else:
        verdict, steps = "inconclusive", ""
        detail = ("no verdict: time limit" if rc == "timeout" else
                  "no verdict: out of memory" if rc in (-9, 137, 9) or "Heap exhausted" in text else
                  f"no verdict: exit {rc}")
    if re.search(r"wellformedness checks? failed", text):
        detail += " [well-formedness warning]"
    if lemma == "executable" and os.path.exists(base + ".json"):
        os.remove(base + ".json")          # 1.7 MB per run and no information beyond "verified"; .dot kept
    if not (os.path.exists(base + ".dot") and os.path.getsize(base + ".dot") > 0):
        for ext in (".json", ".dot"):
            if os.path.exists(base + ext):
                os.remove(base + ext)
    return {"verdict": verdict, "detail": detail, "steps": steps, "seconds": round(secs, 1),
            "peak_mb": round(mem), "rc": rc}


def wellformed(model: str, flag_sets: list[str], out: str) -> dict:
    """Tamarin's well-formedness checks, with the full message-derivation check, once per flag set.
    Results go to <out>/wellformed.csv; returns {flags: 'ok' or a short failure note}."""
    path = os.path.join(out, "wellformed.csv")
    new = not os.path.exists(path)
    res = {}
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["flags", "wellformed", "seconds", "date"])
        for flags in flag_sets:
            fl = [] if flags == "none" else flags.split(",")
            t0 = time.time()
            try:
                text = subprocess.run(["tamarin-prover", "--derivcheck-timeout=600", *fl, model],
                                      capture_output=True, text=True, timeout=900).stdout
            except subprocess.TimeoutExpired:
                text = "check timed out"
            ok = "All wellformedness checks were successful" in text
            res[flags] = "ok" if ok else "FAILED or timed out"
            w.writerow([" ".join(fl), res[flags], round(time.time() - t0, 1), dt.date.today().isoformat()])
            f.flush()
            print(f"well-formedness  {' '.join(fl) or '(no flags)':40} {res[flags]}", flush=True)
    return res


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        child(int(sys.argv[2]), sys.argv[3], sys.argv[4:])
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--limit", type=int, default=14400)
    ap.add_argument("--design", default=os.path.splitext(os.path.basename(sys.argv[1]))[0])
    ap.add_argument("--only", default="", help="run only these run ids (comma-separated)")
    ap.add_argument("--lemmas", default="", help="run only these lemmas (comma-separated)")
    ap.add_argument("--cap", type=int, default=0, help="triage: lower every limit to this many seconds")
    ap.add_argument("--heap", default="", help="GHC heap limit for Tamarin, e.g. 6g (default: none)")
    ap.add_argument("--skip-done", action="store_true",
                    help="skip runs that <out_dir>/runs.csv already has for this host and model (resume)")
    ap.add_argument("--same-as", default="",
                    help="with --skip-done: also count runs made with these model hashes (comma-separated), "
                         "for a model file that changed only by lemmas added at its end")
    ap.add_argument("--order-from", default="",
                    help="runs.csv of an earlier (triage) run: run first what reached a verdict there, quickest "
                         "first; then the rest, the published protocol before its variants, and within each P4, P5 and "
                         "P2 first, then the other lemmas, then P1 and P3")
    ap.add_argument("--verdict-only", action="store_true",
                    help="with --order-from: run only what reached a verdict there (A-030: a first pass over "
                         "several designs before their long runs)")
    ap.add_argument("--dry-run", action="store_true", help="list the runs in order with their limits and stop")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    only = set(filter(None, a.only.split(",")))
    host = "mac" if platform.system() == "Darwin" else "cloud"
    version = subprocess.run(["tamarin-prover", "--version"], capture_output=True, text=True).stdout
    version = (re.search(r"tamarin-prover ([0-9.]+)", version) or [None, "?"])[1]
    model = os.path.abspath(a.model)
    model_sha = hashlib.sha256(open(model, "rb").read()).hexdigest()[:12]
    csv_path = os.path.join(a.out, "runs.csv")
    new = not os.path.exists(csv_path)
    fields = ["design", "binding", "setting", "flags", "run_id", "lemma", "verdict", "detail", "steps", "seconds",
              "peak_mb", "heap", "limit_s", "host", "date", "tamarin", "model_sha"]
    done = set()
    if not new:                                       # keep the columns of an existing file
        fields = next(csv.reader(open(csv_path)))
        if a.skip_done:
            shas = {model_sha, *filter(None, a.same_as.split(","))}
            done = {(r["run_id"], r["lemma"]) for r in csv.DictReader(open(csv_path))
                    if r.get("host") == host and r.get("model_sha") in shas}
    with open(csv_path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        plan = [l.split() for l in open(a.plan) if l.strip() and not l.lstrip().startswith("#")]
        lemmas = set(filter(None, a.lemmas.split(",")))
        plan = [p for p in plan if (not only or p[0] in only) and (not lemmas or p[2] in lemmas)
                and (p[0], p[2]) not in done]
        if done:
            print(f"skipping {len(done)} runs already in {csv_path}", flush=True)
        if a.order_from:
            seen = {}
            for r in csv.DictReader(open(a.order_from)):     # the latest row of each run counts
                seen[(r["run_id"], r["lemma"])] = (r["verdict"] != "inconclusive", float(r["seconds"] or 0))
            prio = {"P4": 0, "P5": 1, "P2": 2, "P1": 4, "P3": 5}   # methodology: P4, P5, P2 first, then P1, P3
            def rank(p: list[str]) -> tuple:
                ok, secs = seen.get((p[0], p[2]), (False, 0.0))
                variant = (any(f in p[1] for f in ("SPLIT_KEYS", "MAC_REVERSED"))         # published first
                           or ("-D=BIND_OFF" in p[1]) != (a.design in PUBLISHED_OFF))   # (A-030)
                return (0, 0, secs) if ok else (1, int(variant), prio.get(p[2][:2], 3))
            plan = sorted(plan, key=rank)                    # stable: plan order within each group
            if a.verdict_only:                                # A-030
                plan = [p for p in plan if seen.get((p[0], p[2]), (False, 0.0))[0]]
        if a.dry_run:
            for p in plan:
                lim = int(p[3]) if len(p) > 3 else a.limit
                print(f"{p[0]:18} {p[2]:28} {p[1]:40} limit {min(lim, a.cap) if a.cap else lim} s")
            print(f"{len(plan)} runs; at most {sum(min(int(p[3]) if len(p) > 3 else a.limit, a.cap or 10**9) for p in plan) / 3600:.1f} h")
            return
        wf = wellformed(model, list(dict.fromkeys(p[1] for p in plan)), a.out)
        for parts in plan:
            run_id, flags, lemma = parts[0], parts[1], parts[2]
            limit = int(parts[3]) if len(parts) > 3 else a.limit
            if a.cap:
                limit = min(limit, a.cap)
            fl = [] if flags == "none" else flags.split(",")
            base = os.path.join(a.out, f"{run_id}__{lemma}")
            r = run_one(model, fl, lemma, base, limit, a.heap)
            if wf.get(flags) != "ok":
                r["detail"] += " [well-formedness check failed or timed out: see wellformed.csv]"
            setting = "+".join(s for s in SETTINGS if f"-D={s}" in fl) or "honest"
            row = {"design": a.design, "binding": "off" if "-D=BIND_OFF" in fl else "on", "setting": setting,
                   "flags": " ".join(fl), "run_id": run_id, "lemma": lemma, "verdict": r["verdict"],
                   "detail": r["detail"], "steps": r["steps"], "seconds": r["seconds"], "peak_mb": r["peak_mb"],
                   "heap": a.heap or "none", "limit_s": limit, "host": host, "date": dt.date.today().isoformat(), "tamarin": version,
                   "model_sha": model_sha}
            w.writerow(row)
            f.flush()
            print(f"{run_id:22} {lemma:28} {r['verdict']:12} {str(r['steps']):>6} steps "
                  f"{r['seconds']:>8} s {str(r['peak_mb']):>6} MB  {r['detail'][:60]}", flush=True)


if __name__ == "__main__":
    main()
# AI-END A-028
