# AI-BEGIN A-013
"""Benchmark harness.

For each injected key-server latency it starts a fresh emulated ETSI 014 KME
on 127.0.0.1, runs warm-up handshakes (discarded), then the measured runs in
random order across protocols, and writes one CSV row per handshake.

Timing (A-018): latency_ns is time.perf_counter_ns() inside run_handshake, from
the start of the handshake (before any key generation or KME call) to both
parties holding the session key, KME calls included; call_ns is the whole
harness call. Garbage collection is paused during each 200-run sub-block. On
macOS the thermal pressure level is logged before and after each sub-block,
and a sub-block that ends hot is rerun (up to 3 times, 30 s apart).

A-022 additions: the key server's /stats per sub-block (actual injected delay),
an optional re-warm after each pause, design and binding columns, the mode and
cause of each handshake, and the E2 starvation mode (--e2): a fresh key server
with an empty pool per replicate, back-to-back handshakes for --duration
seconds, a seed per replicate, and the key server's refusal events for
recovery time. E2 writes e2_<tag>.csv, e2_<tag>_events.csv and
e2_<tag>_replicates.csv. Under the fallback most E2 handshakes complete in
PQ-only mode (about 50,000 per 60 s replicate); these are counted in the
replicates file but get no row of their own unless --e2-all-rows is given. On the
M2 this keeps the full E2 run (240 cells of 60 s) near 80 MB instead of about 2 GB.

A-025: the four published designs (bench/protocols/registry.py), each with binding off and on, can
be run by name or all at once with --protocols e1 (the E1 matrix); E1 rows (schema 4) add the
network flights and the per-component times.

Run:  python -m bench.harness --runs 1000 --warmup 50 --latencies 0,10
      python -m bench.harness --e2 --protocols unbound,bound --refills 10000,1000 --replicates 30
"""
from __future__ import annotations

import argparse
import csv
import gc
import hashlib  # A-018
import json
import os
import platform
import random
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import version

import httpx
import oqs

from .clock import clock_ns  # A-022
from .kme.client import KMEClient
from .protocols.registry import E1_PROTOCOLS, PROTOCOLS, describe, run_handshake  # A-025: all designs

DEFAULT_PROTOCOLS = ["baseline", "unbound", "bound", "bound_kc"]   # analysis.analyze still expects these
# AI-BEGIN A-018: schema 2. latency_ns is now the Step 11 interval; call_ns is the whole call
# A-022: schema 3 adds design, binding, rewarm, the key server's per-sub-block delay, mode and cause
FIELDS = ["schema", "run_tag", "session", "seed", "git_commit", "env_sha", "block", "retries",
          "order_idx", "latency_cfg_ms", "protocol", "design", "binding", "run_id", "ok", "keys_match",
          "mode", "cause", "latency_ns", "call_ns", "cpu_ns", "kme_ns", "kme_calls", "bytes_i2r", "bytes_r2i",
          "bytes_total", "messages", "qkd_bytes", "thermal_level", "thermal_end", "rewarm",
          "kme_sleeps_blk", "kme_sleep_ns_blk", "t_start_ns", "abort",
          # AI-BEGIN A-025: schema 4 adds network flights and the Step 29 per-component timers
          # (kme_ns + t_kem_ns + t_dh_ns + t_kdf_ns + t_mac_ns + t_aead_ns + t_other_ns = latency_ns)
          "flights", "t_kem_ns", "t_dh_ns", "t_kdf_ns", "t_mac_ns", "t_aead_ns", "t_other_ns"]
PART_FIELDS = ["flights", "t_kem_ns", "t_dh_ns", "t_kdf_ns", "t_mac_ns", "t_aead_ns", "t_other_ns"]
# AI-END A-025
E2_FIELDS = ["schema", "run_tag", "seed", "git_commit", "env_sha", "protocol", "design", "binding",
             "refill_bps", "replicate", "hs_idx", "t_start_ns", "t_end_ns", "ok", "keys_match", "mode",
             "cause", "latency_ns", "kme_calls", "qkd_bytes", "bytes_total", "abort"]   # A-022


def _cmd(args: list[str]) -> str | None:
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=5)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def busy_wait(ms: float) -> None:
    """Keep the CPU busy before a timed run (pilot option against idle-state effects)."""
    end = time.perf_counter_ns() + int(ms * 1_000_000)
    while time.perf_counter_ns() < end:
        pass
# AI-END A-018


def thermal_level() -> str:
    """macOS thermal pressure: 0 nominal, 1 moderate, 2 heavy, 3 trapping, 4 sleeping."""
    if sys.platform != "darwin":
        return "NA"
    try:
        out = subprocess.run(["notifyutil", "-g", "com.apple.system.thermalpressurelevel"],
                             capture_output=True, text=True, timeout=5).stdout.split()
        return out[-1] if out else "NA"
    except (OSError, subprocess.SubprocessError):
        return "NA"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_kme(latency_ms: float, extra: list[str]) -> tuple[subprocess.Popen, str]:
    port = free_port()
    proc = subprocess.Popen([sys.executable, "-m", "bench.kme.server", "--port", str(port),
                             "--latency-ms", str(latency_ms), *extra],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            if httpx.get(url + "/healthz", timeout=0.5).status_code == 200:
                return proc, url
        except httpx.HTTPError:
            time.sleep(0.1)
    proc.kill()
    raise RuntimeError("key server did not start")


def environment() -> dict:
    env = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "python": platform.python_version(),
        "liboqs": oqs.oqs_version(),
    }
    for pkg in ["liboqs-python", "cryptography", "fastapi", "uvicorn", "httpx", "numpy", "scipy"]:
        env[pkg] = version(pkg)
    # AI-BEGIN A-018
    env["git_commit"] = _cmd(["git", "rev-parse", "HEAD"]) or "NA"
    env["git_dirty"] = ("NA" if env["git_commit"] == "NA"
                        else bool(_cmd(["git", "status", "--porcelain", "--untracked-files=no"])))
    if sys.platform == "darwin":
        env["power"] = (_cmd(["pmset", "-g", "batt"]) or "NA").splitlines()[0]
        lpm = [ln.split()[-1] for ln in (_cmd(["pmset", "-g"]) or "").splitlines() if "lowpowermode" in ln]
        env["low_power_mode"] = lpm[0] if lpm else "NA"
    # AI-END A-018
    if sys.platform == "darwin":
        for key, cmd in [("macos", ["sw_vers", "-productVersion"]),
                         ("model", ["sysctl", "-n", "hw.model"]),
                         ("chip", ["sysctl", "-n", "machdep.cpu.brand_string"]),
                         ("ram_bytes", ["sysctl", "-n", "hw.memsize"])]:
            try:
                env[key] = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
            except OSError:
                pass
    return env


def one(name: str, a: KMEClient, b: KMEClient) -> tuple[dict, int, int]:
    t0, c0 = time.perf_counter_ns(), time.process_time_ns()
    r = run_handshake(name, a, b)
    return r.__dict__, time.perf_counter_ns() - t0, time.process_time_ns() - c0


# AI-BEGIN A-022
def kme_json(url: str, path: str):
    """Read the key server's /stats or /events (outside any timed interval)."""
    return httpx.get(url + path, timeout=30).json()


def rewarm(protocols: list[str], n: int, a: KMEClient, b: KMEClient) -> None:
    """Discarded handshakes after a pause, cycling through the protocols in a fixed order."""
    for i in range(n):
        run_handshake(protocols[i % len(protocols)], a, b)


def run_e2(a, protocols: list[str], env: dict, env_sha: str, tag: str) -> list[str]:
    """E2 starvation runs: per replicate and cell, a fresh key server with an empty pool and
    `--duration` seconds of back-to-back handshakes. Cells are shuffled within each replicate."""
    if any(not PROTOCOLS[p].use_qkd for p in protocols):
        sys.exit("E2 compares designs that use QKD: leave baseline out of --protocols")
    rng = random.Random(a.seed)
    refills = [float(x) for x in a.refills.split(",")]
    paths = [os.path.join(a.out, f"e2_{tag}{s}.csv") for s in ("", "_events", "_replicates")]
    with open(paths[0], "w", newline="") as f_rows, open(paths[1], "w", newline="") as f_ev, \
            open(paths[2], "w", newline="") as f_rep:
        w_rows = csv.DictWriter(f_rows, fieldnames=E2_FIELDS)
        w_ev = csv.DictWriter(f_ev, fieldnames=["run_tag", "protocol", "refill_bps", "replicate", "seed",
                                                "t_ns", "t_ready_ns", "need", "bits"])
        w_rep = csv.DictWriter(f_rep, fieldnames=["run_tag", "protocol", "design", "binding", "refill_bps",
                                                  "replicate", "seed", "handshakes", "qkd_mode", "pq_mode",
                                                  "failed", "elapsed_ns", "bits_delivered", "pending_bits_end",
                                                  "refused_calls", "refusal_runs", "thermal_start", "thermal_end"])
        for w in (w_rows, w_ev, w_rep):
            w.writeheader()
        for rep in range(a.replicates):
            cells = [(p, r) for p in protocols for r in refills]
            rng.shuffle(cells)
            for p, refill in cells:
                seed = a.seed + rep                       # one seed per replicate, shared by its cells
                extra = ["--refill-bps", str(refill), "--initial-bits", "0",
                         "--capacity-bits", str(a.capacity_bits), "--seed", str(seed), *a.kme_args.split()]
                proc, url = start_kme(0, extra)
                alice, bob = KMEClient("SAE_A", url), KMEClient("SAE_B", url)
                design, binding = describe(p)
                therm, counts, i = thermal_level(), {"qkd": 0, "pq": 0, "failed": 0}, 0
                try:
                    t_first = clock_ns()
                    t_stop = t_first + int(a.duration * 1e9)
                    t1 = t_first
                    while clock_ns() < t_stop:
                        t0 = clock_ns()
                        r = run_handshake(p, alice, bob)
                        t1 = clock_ns()
                        key = r.mode if r.ok else "failed"
                        counts[key] += 1
                        if key != "pq" or a.e2_all_rows:   # PQ-only handshakes: counted, not written
                            w_rows.writerow({
                                "schema": 3, "run_tag": tag, "seed": seed, "git_commit": env["git_commit"],
                                "env_sha": env_sha, "protocol": p, "design": design, "binding": binding,
                                "refill_bps": refill, "replicate": rep, "hs_idx": i, "t_start_ns": t0,
                                "t_end_ns": t1, "ok": r.ok, "keys_match": r.keys_match, "mode": r.mode,
                                "cause": r.cause, "latency_ns": r.handshake_ns, "kme_calls": r.kme_calls,
                                "qkd_bytes": r.qkd_bytes, "bytes_total": r.bytes_i2r + r.bytes_r2i,
                                "abort": r.abort})
                        i += 1
                    stats, events = kme_json(url, "/stats"), kme_json(url, "/events")
                finally:
                    alice.close()
                    bob.close()
                    proc.terminate()
                    proc.wait()
                for e in events:
                    w_ev.writerow({"run_tag": tag, "protocol": p, "refill_bps": refill, "replicate": rep,
                                   "seed": seed, "t_ns": e["t_ns"], "t_ready_ns": e["t_ready_ns"],
                                   "need": e["need"], "bits": e["bits"]})
                w_rep.writerow({"run_tag": tag, "protocol": p, "design": design, "binding": binding,
                                "refill_bps": refill, "replicate": rep, "seed": seed, "handshakes": i,
                                "qkd_mode": counts["qkd"], "pq_mode": counts["pq"],
                                "failed": counts["failed"], "elapsed_ns": t1 - t_first,
                                "bits_delivered": stats["bits_delivered"],
                                "pending_bits_end": stats["pending_bits"],
                                "refused_calls": stats["refused"], "refusal_runs": stats["refusal_runs"],
                                "thermal_start": therm, "thermal_end": thermal_level()})
                for fh in (f_rows, f_ev, f_rep):
                    fh.flush()
                print(f"E2 replicate {rep + 1}/{a.replicates}: {p} at {refill:g} bit/s, {i} handshakes, "
                      f"{counts['qkd']} in QKD mode", flush=True)
    return paths
# AI-END A-022


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--protocols", default=",".join(DEFAULT_PROTOCOLS),
                    help="comma-separated names, or e1 for the E1 matrix (baseline + 4 designs x binding off/on)")  # A-025
    ap.add_argument("--latencies", default="0,10", help="injected key-server latency per request, ms")
    ap.add_argument("--runs", type=int, default=1000)
    ap.add_argument("--warmup", type=int, default=50)
    ap.add_argument("--block", type=int, default=200, help="runs between thermal checks and pauses")
    ap.add_argument("--cooldown", type=float, default=0.0, help="seconds to pause between blocks")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--kme-args", default="", help="extra arguments for the key server")
    # AI-BEGIN A-018
    ap.add_argument("--session", type=int, default=0, help="E1 session number (1-3); 0 = pilot or test")
    ap.add_argument("--busy-wait-ms", type=float, default=0.0, help="spin before each timed run (pilot option)")
    # AI-END A-018
    # AI-BEGIN A-022
    ap.add_argument("--rewarm", type=int, default=0, help="discarded handshakes after each pause")
    ap.add_argument("--e2", action="store_true", help="run E2 starvation replicates instead of E1")
    ap.add_argument("--refills", default="10000,1000", help="E2 refill rates, bits per second")
    ap.add_argument("--replicates", type=int, default=30, help="E2 replicates per cell")
    ap.add_argument("--duration", type=float, default=60.0, help="E2 seconds of handshakes per replicate")
    ap.add_argument("--capacity-bits", type=int, default=1_000_000, help="E2 pool capacity")
    ap.add_argument("--e2-all-rows", action="store_true", help="E2: also write a row per PQ-only handshake")
    # AI-END A-022
    a = ap.parse_args()

    protocols = E1_PROTOCOLS if a.protocols == "e1" else a.protocols.split(",")   # A-025
    unknown = [p for p in protocols if p not in PROTOCOLS]                          # A-025
    if unknown:
        sys.exit(f"unknown protocol(s): {', '.join(unknown)}; known: {', '.join(PROTOCOLS)}")
    latencies = [float(x) for x in a.latencies.split(",")]
    rng = random.Random(a.seed)
    tag = datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(a.out, exist_ok=True)
    csv_path = os.path.join(a.out, f"bench_{tag}.csv")
    # AI-BEGIN A-018
    env = {**environment(), "args": vars(a)}
    env_text = json.dumps(env, indent=2, sort_keys=True)
    env_sha = hashlib.sha256(env_text.encode()).hexdigest()[:12]
    with open(os.path.join(a.out, f"{'e2' if a.e2 else 'bench'}_{tag}_env.json"), "w") as f:  # A-022
        f.write(env_text)
    # AI-END A-018
    if a.e2:   # A-022
        for path in run_e2(a, protocols, env, env_sha, tag):
            print(f"wrote {path}")
        return

    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for lat in latencies:
            extra = a.kme_args.split()
            if "--seed" not in extra:
                extra += ["--seed", str(a.seed)]     # A-018: injected failures follow the run seed
            proc, url = start_kme(lat, extra)
            alice, bob = KMEClient("SAE_A", url), KMEClient("SAE_B", url)
            try:
                warm = [p for p in protocols for _ in range(a.warmup)]
                rng.shuffle(warm)
                for p in warm:
                    run_handshake(p, alice, bob)
                order = [(p, i) for p in protocols for i in range(a.runs)]
                rng.shuffle(order)
                for blk in range(0, len(order), a.block):
                    # AI-BEGIN A-018: rerun a sub-block that ends hot (up to 3 times, 30 s apart)
                    for attempt in range(4):
                        paused = attempt or (blk and a.cooldown)
                        if attempt:
                            time.sleep(30)
                        elif blk and a.cooldown:
                            time.sleep(a.cooldown)
                        if paused and a.rewarm:                  # A-022
                            rewarm(protocols, a.rewarm, alice, bob)
                        therm = thermal_level()
                        s0 = kme_json(url, "/stats")             # A-022: before the timed runs
                        gc.collect()
                        gc.disable()
                        rows = []
                        for j, (p, i) in enumerate(order[blk:blk + a.block]):
                            if a.busy_wait_ms:
                                busy_wait(a.busy_wait_ms)
                            t_start = time.perf_counter_ns()
                            r, ns, cpu = one(p, alice, bob)
                            design, binding = describe(p)       # A-022
                            rows.append({
                                "schema": 4, "run_tag": tag, "session": a.session, "seed": a.seed,  # A-025
                                "git_commit": env["git_commit"], "env_sha": env_sha,
                                "block": blk // a.block, "retries": attempt, "order_idx": blk + j,
                                "latency_cfg_ms": lat, "protocol": p, "design": design, "binding": binding,
                                "run_id": i, "ok": r["ok"], "keys_match": r["keys_match"],
                                "mode": r["mode"], "cause": r["cause"], "latency_ns": r["handshake_ns"],
                                "call_ns": ns, "cpu_ns": cpu, "kme_ns": r["kme_ns"],
                                "kme_calls": r["kme_calls"], "bytes_i2r": r["bytes_i2r"],
                                "bytes_r2i": r["bytes_r2i"], "bytes_total": r["bytes_i2r"] + r["bytes_r2i"],
                                "messages": r["messages"], "qkd_bytes": r["qkd_bytes"],
                                "thermal_level": therm, "rewarm": a.rewarm, "t_start_ns": t_start,
                                "abort": r["abort"], **{k: r[k] for k in PART_FIELDS},   # A-025
                            })
                        gc.enable()
                        s1 = kme_json(url, "/stats")             # A-022: after the timed runs
                        therm_end = thermal_level()
                        if therm_end in ("0", "NA"):
                            break
                    for row in rows:
                        row["thermal_end"] = therm_end
                        row["kme_sleeps_blk"] = s1["sleeps"] - s0["sleeps"]          # A-022
                        row["kme_sleep_ns_blk"] = s1["sleep_ns"] - s0["sleep_ns"]    # A-022
                    # AI-END A-018
                    w.writerows(rows)
                    f.flush()
                    print(f"latency {lat:g} ms: {min(blk + a.block, len(order))}/{len(order)} runs, "
                          f"thermal {therm}", flush=True)
            finally:
                alice.close()
                bob.close()
                proc.terminate()
                proc.wait()
    print(f"wrote {csv_path}")


if __name__ == "__main__":
    main()
# AI-END A-013
