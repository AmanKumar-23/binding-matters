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
    with pytest.raises(KMEError) as e:
        Responder(PROTOCOLS["bound"], "SAE_B", "SAE_A", b_kme).respond(m1)   # same key_ID again
    assert e.value.status == 400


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
        assert r["schema"] == "2" and r["session"] == "1" and r["seed"] == "2026" and r["git_commit"]
        assert r["ok"] == "True" and 0 < int(r["latency_ns"]) <= int(r["call_ns"])
    env = json.loads(next(tmp_path.glob("bench_*_env.json")).read_text())
    assert "git_commit" in env and env["args"]["session"] == 1
# AI-END A-018
