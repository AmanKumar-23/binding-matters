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

Run:  python -m bench.harness --runs 1000 --warmup 50 --latencies 0,10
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

from .kme.client import KMEClient
from .protocols.hybrid import run_handshake

DEFAULT_PROTOCOLS = ["baseline", "unbound", "bound", "bound_kc"]
# AI-BEGIN A-018: schema 2. latency_ns is now the Step 11 interval; call_ns is the whole call
FIELDS = ["schema", "run_tag", "session", "seed", "git_commit", "env_sha", "block", "retries",
          "order_idx", "latency_cfg_ms", "protocol", "run_id", "ok", "keys_match",
          "latency_ns", "call_ns", "cpu_ns", "kme_ns", "kme_calls", "bytes_i2r", "bytes_r2i",
          "bytes_total", "messages", "qkd_bytes", "thermal_level", "thermal_end", "t_start_ns", "abort"]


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--protocols", default=",".join(DEFAULT_PROTOCOLS))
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
    a = ap.parse_args()

    protocols = a.protocols.split(",")
    latencies = [float(x) for x in a.latencies.split(",")]
    rng = random.Random(a.seed)
    tag = datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(a.out, exist_ok=True)
    csv_path = os.path.join(a.out, f"bench_{tag}.csv")
    # AI-BEGIN A-018
    env = {**environment(), "args": vars(a)}
    env_text = json.dumps(env, indent=2, sort_keys=True)
    env_sha = hashlib.sha256(env_text.encode()).hexdigest()[:12]
    with open(os.path.join(a.out, f"bench_{tag}_env.json"), "w") as f:
        f.write(env_text)
    # AI-END A-018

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
                        if attempt:
                            time.sleep(30)
                        elif blk and a.cooldown:
                            time.sleep(a.cooldown)
                        therm = thermal_level()
                        gc.collect()
                        gc.disable()
                        rows = []
                        for j, (p, i) in enumerate(order[blk:blk + a.block]):
                            if a.busy_wait_ms:
                                busy_wait(a.busy_wait_ms)
                            t_start = time.perf_counter_ns()
                            r, ns, cpu = one(p, alice, bob)
                            rows.append({
                                "schema": 2, "run_tag": tag, "session": a.session, "seed": a.seed,
                                "git_commit": env["git_commit"], "env_sha": env_sha,
                                "block": blk // a.block, "retries": attempt, "order_idx": blk + j,
                                "latency_cfg_ms": lat, "protocol": p, "run_id": i, "ok": r["ok"],
                                "keys_match": r["keys_match"], "latency_ns": r["handshake_ns"],
                                "call_ns": ns, "cpu_ns": cpu, "kme_ns": r["kme_ns"],
                                "kme_calls": r["kme_calls"], "bytes_i2r": r["bytes_i2r"],
                                "bytes_r2i": r["bytes_r2i"], "bytes_total": r["bytes_i2r"] + r["bytes_r2i"],
                                "messages": r["messages"], "qkd_bytes": r["qkd_bytes"],
                                "thermal_level": therm, "t_start_ns": t_start, "abort": r["abort"],
                            })
                        gc.enable()
                        therm_end = thermal_level()
                        if therm_end in ("0", "NA"):
                            break
                    for row in rows:
                        row["thermal_end"] = therm_end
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
