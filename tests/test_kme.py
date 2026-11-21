# AI-BEGIN A-013
import pytest
from fastapi.testclient import TestClient

from bench.kme.client import KMEClient, KMEError
from bench.kme.server import KMEConfig, create_app


def clients(cfg=None):
    app = create_app(cfg or KMEConfig())
    http = TestClient(app)
    return KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http), KMEClient("SAE_M", http=http)


def test_status_fields():
    a, _, _ = clients()
    s = a.status("SAE_B")
    for f in ["source_KME_ID", "target_KME_ID", "master_SAE_ID", "slave_SAE_ID", "key_size",
              "stored_key_count", "max_key_count", "max_key_per_request", "max_key_size",
              "min_key_size", "max_SAE_ID_count"]:
        assert f in s
    assert s["master_SAE_ID"] == "SAE_A" and s["key_size"] == 256


def test_key_delivered_to_both_sides_once():
    a, b, _ = clients()
    [(kid, key)] = a.get_key("SAE_B")
    assert len(key) == 32
    [(kid2, key2)] = b.get_key_with_ids("SAE_A", [kid])
    assert (kid2, key2) == (kid, key)
    with pytest.raises(KMEError) as e:
        b.get_key_with_ids("SAE_A", [kid])          # second fetch refused
    assert e.value.status == 400


def test_unknown_key_id_refused():
    _, b, _ = clients()
    with pytest.raises(KMEError) as e:
        b.get_key_with_ids("SAE_A", ["00000000-0000-0000-0000-000000000000"])
    assert e.value.status == 400


def test_only_named_slave_can_fetch():
    a, _, m = clients()
    [(kid, _)] = a.get_key("SAE_B")
    with pytest.raises(KMEError) as e:
        m.get_key_with_ids("SAE_A", [kid])          # SAE_M is not the slave
    assert e.value.status == 401


def test_empty_pool_returns_503():
    cfg = KMEConfig(unlimited=False, capacity_bits=512, initial_bits=512, refill_bps=0)
    a, _, _ = clients(cfg)
    a.get_key("SAE_B")
    a.get_key("SAE_B")
    with pytest.raises(KMEError) as e:
        a.get_key("SAE_B")                          # 512 bits = two 256-bit keys
    assert e.value.status == 503


def test_reuse_fault_mode_keeps_key():
    a, b, _ = clients(KMEConfig(delete_after_delivery=False))
    [(kid, key)] = a.get_key("SAE_B")
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key   # fault: still there


def test_multicast_to_additional_slaves():
    a, b, m = clients()
    [(kid, key)] = a.get_key("SAE_B", additional_slave_sae_ids=["SAE_M"])
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key
    assert m.get_key_with_ids("SAE_A", [kid])[0][1] == key   # same key, second slave


def test_missing_sae_header_is_401():
    app = create_app(KMEConfig())
    r = TestClient(app).post("/api/v1/keys/SAE_B/enc_keys", json={})
    assert r.status_code == 401
# AI-END A-013
