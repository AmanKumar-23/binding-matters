# AI-BEGIN A-013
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
