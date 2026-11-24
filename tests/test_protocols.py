# AI-BEGIN A-013
# AI-BEGIN A-018 (imports for the tests added at the end)
import csv
import json
import subprocess
import sys

import bench.protocols.hybrid as hybrid
from bench.kme.client import KMEError
# AI-END A-018
import pytest
from fastapi.testclient import TestClient

from attacks.dependent_key_demo import run_attack
from bench.kme.client import KMEClient
from bench.kme.server import KMEConfig, create_app
from bench.protocols.common import HandshakeAbort, pack, unpack
from bench.protocols.hybrid import PROTOCOLS, Initiator, Responder, run_handshake


def kmes():
    http = TestClient(create_app(KMEConfig()))
    return KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http)


@pytest.mark.parametrize("name", list(PROTOCOLS))
def test_honest_run_agrees_on_key(name):
    a, b = kmes()
    r = run_handshake(name, a, b)
    assert r.ok and r.keys_match, r
    assert r.qkd_bytes == (0 if name == "baseline" else 32)
    assert r.messages == (3 if name == "bound_kc" else 2)


def test_baseline_message_sizes():
    r = run_handshake("baseline", None, None)
    # ML-KEM-768 public key 1184 + X25519 32, plus 2-byte length per field
    assert r.bytes_i2r == 1184 + 32 + 4
    assert r.bytes_r2i == 1088 + 32 + 4


def _tamper_ct(name):
    a_kme, b_kme = kmes()
    cfg = PROTOCOLS[name]
    a = Initiator(cfg, "SAE_A", "SAE_B", a_kme)
    b = Responder(cfg, "SAE_B", "SAE_A", b_kme)
    m2 = b.respond(a.start())
    f = unpack(m2)
    f[0] = bytes([f[0][0] ^ 1]) + f[0][1:]       # flip one ciphertext bit
    return a, b, pack(*f)


def test_tampering_without_confirmation_goes_unnoticed():
    a, b, m2 = _tamper_ct("unbound")
    a.finish(m2)
    assert a.session_key != b.session_key        # both "finish", keys differ silently


def test_tampering_with_confirmation_aborts():
    a, b, m2 = _tamper_ct("bound_kc")
    with pytest.raises(HandshakeAbort):
        a.finish(m2)


def test_dependent_key_attack_breaks_xor_combiner():
    r = run_attack("xor_fig5")
    assert r["completed"] and r["target_key_recovered"]


@pytest.mark.parametrize("name", ["unbound", "bound"])
def test_kdf_combiner_resists_algebraic_attack(name):
    r = run_attack(name)
    assert not r["target_key_recovered"]
    assert r["silent_mismatch"]                  # but nobody notices the key_ID swap


def test_key_confirmation_detects_key_id_swap():
    r = run_attack("bound_kc")
    assert r["aborted"] and not r["completed"]
# AI-END A-013


# AI-BEGIN A-018
def test_baseline_shares_follow_rfc10024():
    a = Initiator(PROTOCOLS["baseline"], "SAE_A", "SAE_B")
    m1 = a.start()
    m2 = Responder(PROTOCOLS["baseline"], "SAE_B", "SAE_A").respond(m1)
    assert [len(x) for x in unpack(m1)] == [1184, 32]       # ML-KEM-768 key first, then X25519
    assert [len(x) for x in unpack(m2)] == [1088, 32]       # ML-KEM-768 ciphertext first, then X25519
    assert sum(map(len, unpack(m1))) == 1216 and sum(map(len, unpack(m2))) == 1120


def test_mlkem_secret_comes_first(monkeypatch):
    seen = {}
    real_encaps, real_hkdf = hybrid.mlkem_encaps, hybrid.hkdf

    def encaps(pk):
        ct, ss = real_encaps(pk)
        seen["kem"] = ss
        return ct, ss

    def kdf(ikm, info, length=32):
        seen.setdefault("ikm", ikm)
        return real_hkdf(ikm, info, length)

    monkeypatch.setattr(hybrid, "mlkem_encaps", encaps)
    monkeypatch.setattr(hybrid, "hkdf", kdf)
    r = run_handshake("baseline", None, None)
    assert r.keys_match and len(seen["ikm"]) == 64 and seen["ikm"][:32] == seen["kem"]


@pytest.mark.parametrize("bad", ["short_key", "zero_x25519", "invalid_key", "extra_field", "truncated"])
def test_bad_client_share_aborts(bad):
    ek, xpk = unpack(Initiator(PROTOCOLS["baseline"], "SAE_A", "SAE_B").start())
    if bad == "short_key":
        m1 = pack(ek[:-1], xpk)
    elif bad == "zero_x25519":
        m1 = pack(ek, bytes(32))                     # all-zero X25519 shared secret
    elif bad == "invalid_key":
        e = bytearray(ek)
        e[0], e[1] = 0xFF, e[1] | 0x0F               # coefficient 4095 > q: FIPS 203 sec. 7.2
        m1 = pack(bytes(e), xpk)
    elif bad == "extra_field":
        m1 = pack(ek, xpk, b"x")
    else:
        m1 = pack(ek, xpk)[:-5]
    with pytest.raises(HandshakeAbort):
        Responder(PROTOCOLS["baseline"], "SAE_B", "SAE_A").respond(m1)


def test_bad_server_share_aborts():
    a = Initiator(PROTOCOLS["baseline"], "SAE_A", "SAE_B")
    ct, xpk = unpack(Responder(PROTOCOLS["baseline"], "SAE_B", "SAE_A").respond(a.start()))
    with pytest.raises(HandshakeAbort):
        a.finish(pack(ct[:-1], xpk))                 # ciphertext must be 1088 bytes


def test_replayed_first_message_cannot_reuse_the_qkd_key():
    a_kme, b_kme = kmes()
    m1 = Initiator(PROTOCOLS["bound"], "SAE_A", "SAE_B", a_kme).start()
    Responder(PROTOCOLS["bound"], "SAE_B", "SAE_A", b_kme).respond(m1)
    with pytest.raises(HandshakeAbort) as e:   # A-022: the responder now turns key-server errors into an abort
        Responder(PROTOCOLS["bound"], "SAE_B", "SAE_A", b_kme).respond(m1)   # same key_ID again
    assert str(e.value).startswith("kme_error") and isinstance(e.value.__cause__, KMEError)
    assert e.value.__cause__.status == 400


def test_harness_writes_the_fields_h4_needs(tmp_path):
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--protocols", "baseline,bound",
                          "--latencies", "0", "--runs", "5", "--warmup", "1", "--cooldown", "0",
                          "--session", "1", "--out", str(tmp_path)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    [csv_path] = tmp_path.glob("bench_*[0-9].csv")
    with open(csv_path) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10
    for r in rows:
        assert r["schema"] == "4" and r["session"] == "1" and r["seed"] == "2026" and r["git_commit"]  # A-025: was 3
        assert (r["design"], r["binding"]) in {("baseline", "na"), ("generic", "on")} and r["mode"]   # A-022
        assert r["ok"] == "True" and 0 < int(r["latency_ns"]) <= int(r["call_ns"])
    env = json.loads(next(tmp_path.glob("bench_*_env.json")).read_text())
    assert "git_commit" in env and env["args"]["session"] == 1
# AI-END A-018

# AI-BEGIN A-022
def test_describe_gives_design_and_binding():
    assert hybrid.describe("baseline") == ("baseline", "na")
    assert hybrid.describe("unbound") == ("generic", "off")
    assert hybrid.describe("bound") == ("generic", "on")
    assert hybrid.describe("bound_kc") == ("generic_kc", "on")


@pytest.mark.parametrize("name", ["unbound", "bound", "bound_kc"])
def test_empty_pool_falls_back_to_pq_only(name):
    http = TestClient(create_app(KMEConfig(unlimited=False, capacity_bits=512, initial_bits=0, refill_bps=0)))
    r = run_handshake(name, KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http))
    assert r.ok and r.keys_match and r.mode == "pq" and r.cause == "empty_pool" and r.qkd_bytes == 0


def test_key_server_failure_at_the_responder_aborts():
    a = KMEClient("SAE_A", http=TestClient(create_app(KMEConfig())))
    b = KMEClient("SAE_B", http=TestClient(create_app(KMEConfig())))   # another key server: key not found
    r = run_handshake("bound", a, b)
    assert not r.ok and r.mode == "qkd" and r.cause == "kme_error" and r.qkd_bytes == 32


def test_harness_records_kme_delay_per_sub_block_after_rewarm(tmp_path):
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--protocols", "bound", "--latencies", "5",
                          "--runs", "4", "--warmup", "1", "--block", "2", "--cooldown", "0.01",
                          "--rewarm", "2", "--out", str(tmp_path)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    [csv_path] = tmp_path.glob("bench_*[0-9].csv")
    with open(csv_path) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 4 and {r["rewarm"] for r in rows} == {"2"}
    for r in rows:   # two runs per sub-block, two key-server calls each; re-warm calls are not counted
        assert int(r["kme_sleeps_blk"]) == 4 and int(r["kme_sleep_ns_blk"]) >= 4 * 5_000_000


def test_harness_e2_writes_rows_events_and_replicates(tmp_path):
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--e2", "--protocols", "bound",
                          "--refills", "2000", "--replicates", "2", "--duration", "1.5",
                          "--out", str(tmp_path)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    with open(next(tmp_path.glob("e2_*[0-9].csv"))) as f:
        rows = list(csv.DictReader(f))
    with open(next(tmp_path.glob("e2_*_events.csv"))) as f:
        events = list(csv.DictReader(f))
    with open(next(tmp_path.glob("e2_*_replicates.csv"))) as f:
        reps = list(csv.DictReader(f))
    # by default only QKD-mode and failed handshakes get a row; PQ-only ones are counted
    assert {r["mode"] for r in rows} == {"qkd"} and {r["replicate"] for r in rows} == {"0", "1"}
    assert {r["seed"] for r in rows} == {"2026", "2027"} and all(r["keys_match"] == "True" for r in rows)
    assert events and all(int(e["t_ready_ns"]) > int(e["t_ns"]) for e in events)
    assert len(reps) == 2
    for r in reps:
        assert int(r["handshakes"]) == int(r["qkd_mode"]) + int(r["pq_mode"]) + int(r["failed"])
        assert int(r["pq_mode"]) > 0 and 1.5e9 <= int(r["elapsed_ns"]) < 3e9
    assert len(rows) == sum(int(r["qkd_mode"]) + int(r["failed"]) for r in reps)
    from analysis.e2 import key_accounting, recovery_times
    rec = recovery_times([r for r in rows if r["replicate"] == "0"], [e for e in events if e["replicate"] == "0"])
    assert rec and all(x >= 0 for x in rec)
    for rp in reps:   # honest runs: every bit taken from the pool ends in a session key
        acc = key_accounting([r for r in rows if r["replicate"] == rp["replicate"]],
                             int(rp["bits_delivered"]), int(rp["pending_bits_end"]))
        assert acc["used"] > 0 and acc["wasted"] == acc["pending"] == acc["unaccounted"] == 0


def test_e2_failure_cell_shows_wasted_key(tmp_path):
    """The extra E2 cell: injected key-server failures make the slave's fetch fail after the
    master has taken the key, so that key is wasted and stays pending."""
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--e2", "--protocols", "bound",
                          "--refills", "100000", "--replicates", "1", "--duration", "1.0",
                          "--kme-args", "--fail-prob 0.2", "--e2-all-rows", "--out", str(tmp_path)],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    with open(next(tmp_path.glob("e2_*[0-9].csv"))) as f:
        rows = list(csv.DictReader(f))
    with open(next(tmp_path.glob("e2_*_replicates.csv"))) as f:
        [rp] = list(csv.DictReader(f))
    from analysis.e2 import key_accounting
    acc = key_accounting(rows, int(rp["bits_delivered"]), int(rp["pending_bits_end"]))
    assert acc["wasted"] > 0 and acc["pending"] == acc["wasted"] and acc["unaccounted"] == 0
    assert {r["cause"] for r in rows if r["ok"] == "False"} == {"kme_error"}
    assert any(r["cause"] == "kme_error" and r["mode"] == "pq" and r["ok"] == "True" for r in rows)


def test_harness_e2_refuses_the_baseline(tmp_path):
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--e2", "--protocols", "baseline,bound",
                          "--out", str(tmp_path)], capture_output=True, text=True)
    assert out.returncode != 0 and "leave baseline out" in out.stderr
# AI-END A-022
