# AI-BEGIN A-013
# AI-BEGIN A-017 (imports for the tests added at the end)
import base64
import socket
import subprocess
import sys
import time
import uuid

import httpx
# AI-END A-017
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

# AI-BEGIN A-017
H_A, H_B = {"X-SAE-ID": "SAE_A"}, {"X-SAE-ID": "SAE_B"}


def test_get_variants_uuid_ids_and_base64_keys():
    http = TestClient(create_app(KMEConfig()))
    r = http.get("/api/v1/keys/SAE_B/enc_keys", params={"number": 2, "size": 128}, headers=H_A)
    keys = r.json()["keys"]
    assert r.status_code == 200 and len(keys) == 2 and len({k["key_ID"] for k in keys}) == 2
    for k in keys:
        uuid.UUID(k["key_ID"])                             # 6.3: UUID format
        assert len(base64.b64decode(k["key"])) == 16       # 6.3: base64, 128 bits
    r = http.get("/api/v1/keys/SAE_A/dec_keys", params={"key_ID": keys[0]["key_ID"]}, headers=H_B)
    assert r.status_code == 200 and r.json()["keys"] == keys[:1]


@pytest.mark.parametrize("body", [
    {"size": 100}, {"size": 0}, {"size": 8192}, {"number": 0}, {"number": 129},
    {"number": "2"}, {"number": 1.5}, {"number": True},
    {"additional_slave_SAE_IDs": "SAE"}, {"additional_slave_SAE_IDs": ["S1", "S2", "S3", "S4", "S5"]},
    {"extension_mandatory": [{"x": 1}]},
])
def test_bad_key_requests_are_400(body):
    r = TestClient(create_app(KMEConfig())).post("/api/v1/keys/SAE_B/enc_keys", json=body, headers=H_A)
    assert r.status_code == 400 and "message" in r.json()


def test_size_not_multiple_of_8_uses_standard_message():
    r = TestClient(create_app(KMEConfig())).post("/api/v1/keys/SAE_B/enc_keys", json={"size": 100}, headers=H_A)
    assert r.json()["message"] == "size shall be a multiple of 8"


def test_extension_optional_is_ignored():
    r = TestClient(create_app(KMEConfig())).post(
        "/api/v1/keys/SAE_B/enc_keys", json={"extension_optional": [{"x": 1}]}, headers=H_A)
    assert r.status_code == 200


def test_malformed_requests_are_400_not_422():
    http = TestClient(create_app(KMEConfig()))
    assert http.get("/api/v1/keys/SAE_B/enc_keys", params={"number": "abc"}, headers=H_A).status_code == 400
    assert http.get("/api/v1/keys/SAE_A/dec_keys", headers=H_B).status_code == 400   # key_ID missing
    assert http.post("/api/v1/keys/SAE_B/enc_keys", json=[1, 2], headers=H_A).status_code == 400


def test_multicast_slave_cannot_fetch_twice():
    a, b, m = clients()
    [(kid, key)] = a.get_key("SAE_B", additional_slave_sae_ids=["SAE_M"])
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key
    with pytest.raises(KMEError) as e:
        b.get_key_with_ids("SAE_A", [kid])          # B again, before M has fetched
    assert e.value.status == 400
    assert m.get_key_with_ids("SAE_A", [kid])[0][1] == key


def test_duplicate_key_ids_refused_and_key_kept():
    a, b, _ = clients()
    [(kid, key)] = a.get_key("SAE_B")
    with pytest.raises(KMEError) as e:
        b.get_key_with_ids("SAE_A", [kid, kid])
    assert e.value.status == 400
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key


def test_request_with_one_unknown_id_delivers_nothing():
    a, b, _ = clients()
    [(kid, key)] = a.get_key("SAE_B")
    with pytest.raises(KMEError):
        b.get_key_with_ids("SAE_A", [kid, str(uuid.uuid4())])
    assert b.get_key_with_ids("SAE_A", [kid])[0][1] == key


def test_wrong_master_in_path_is_401():
    a, b, _ = clients()
    [(kid, _)] = a.get_key("SAE_B")
    with pytest.raises(KMEError) as e:
        b.get_key_with_ids("SAE_X", [kid])
    assert e.value.status == 401


def test_pools_are_per_pair_and_status_counts_down():
    cfg = KMEConfig(unlimited=False, capacity_bits=1024, initial_bits=1024, refill_bps=0)
    a, _, m = clients(cfg)
    assert a.status("SAE_B")["stored_key_count"] == 4
    a.get_key("SAE_B", number=4)
    assert a.status("SAE_B")["stored_key_count"] == 0
    assert m.status("SAE_B")["stored_key_count"] == 4    # pair (SAE_M, SAE_B) is separate


def test_refill_follows_the_clock_and_caps_at_capacity():
    t = [100.0]
    app = create_app(KMEConfig(unlimited=False, capacity_bits=1024, initial_bits=0, refill_bps=256))
    app.state.store._now = lambda: t[0]
    a = KMEClient("SAE_A", http=TestClient(app))
    with pytest.raises(KMEError):
        a.get_key("SAE_B")                               # empty at the start
    t[0] += 1.0                                          # 1 s at 256 bit/s = one key
    a.get_key("SAE_B")
    t[0] += 100.0
    assert a.status("SAE_B")["stored_key_count"] == 4    # capped at capacity


def test_failures_are_seeded_and_consume_no_key():
    assert KMEConfig().seed is not None

    def pattern():
        a = KMEClient("SAE_A", http=TestClient(create_app(KMEConfig(fail_prob=0.5, seed=7))))
        out = []
        for _ in range(20):
            try:
                a.status("SAE_B")
                out.append(200)
            except KMEError as e:
                out.append(e.status)
        return out

    assert pattern() == pattern() and 503 in pattern()
    cfg = KMEConfig(unlimited=False, capacity_bits=512, initial_bits=512, refill_bps=0, fail_prob=1.0)
    a, _, _ = clients(cfg)
    with pytest.raises(KMEError):
        a.get_key("SAE_B")
    cfg.fail_prob = 0.0
    assert a.status("SAE_B")["stored_key_count"] == 2   # the injected 503 took no key


def test_injected_latency_is_applied_and_measured():
    app = create_app(KMEConfig(latency_ms=20))
    http = TestClient(app)
    a = KMEClient("SAE_A", http=http)
    t0 = time.perf_counter()
    a.status("SAE_B")
    assert time.perf_counter() - t0 >= 0.020
    s = http.get("/stats").json()
    assert s["sleeps"] == 1 and s["sleep_ns"] >= 20_000_000


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_real_server_serves_both_saes():
    port = _free_port()
    proc = subprocess.Popen([sys.executable, "-m", "bench.kme.server", "--port", str(port)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                if httpx.get(url + "/healthz", timeout=0.5).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.1)
        a, b = KMEClient("SAE_A", url), KMEClient("SAE_B", url)
        keys = a.get_key("SAE_B", number=3)
        assert b.get_key_with_ids("SAE_A", [k for k, _ in keys]) == keys
        with pytest.raises(KMEError):
            b.get_key_with_ids("SAE_A", [keys[0][0]])
        a.close()
        b.close()
    finally:
        proc.terminate()
        proc.wait()
# AI-END A-017

# AI-BEGIN A-022
def test_refusal_runs_record_when_the_pool_is_ready_again():
    t = [100.0]
    app = create_app(KMEConfig(unlimited=False, capacity_bits=1024, initial_bits=0, refill_bps=256))
    app.state.store._now = lambda: t[0]
    http = TestClient(app)
    a, b = KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http)
    for _ in range(3):                                   # three refusals in a row: one event
        with pytest.raises(KMEError):
            a.get_key("SAE_B")
    [ev] = http.get("/events").json()
    assert ev["need"] == 256 and ev["t_ready_ns"] - ev["t_ns"] == 1_000_000_000   # 256 bits at 256 bit/s
    t[0] += 1.0
    [(kid, _)] = a.get_key("SAE_B")                      # served: the run of refusals ends
    with pytest.raises(KMEError):
        a.get_key("SAE_B")                               # a new run starts
    assert len(http.get("/events").json()) == 2
    s = http.get("/stats").json()
    assert s["refusal_runs"] == 2 and s["pending_bits"] == 256 and s["refused"] == 4
    b.get_key_with_ids("SAE_A", [kid])
    assert http.get("/stats").json()["pending_bits"] == 0
# AI-END A-022
