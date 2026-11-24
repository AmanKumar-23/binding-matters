# AI-BEGIN A-025
"""Step 29 checks for the four published designs (sprint S3), each with binding off and on.

Per design: both sides get the same key; PQ-only fallback; a tampered field in any flight makes
the handshake fail; each QKD key is used once; swapped key IDs are caught when binding is on (and,
as a control, go through when binding is off and the key server hands out one key under two IDs);
a replayed key ID is refused; binding on and off differ only in the binding; the timers add up.
"""
import csv
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from bench.kme.client import KMEClient, KMEError
from bench.kme.server import KMEConfig, create_app
from bench.protocols import framework
from bench.protocols.common import HandshakeAbort, pack, unpack
from bench.protocols.framework import Party, exchange
from bench.protocols.registry import DESIGNS, E1_PROTOCOLS, describe, parties, run_handshake

CELLS = list(DESIGNS)
ON = [n for n in CELLS if DESIGNS[n].bind]
OFF = [n for n in CELLS if not DESIGNS[n].bind]
KEY_CONFIRMATION = {"muckle_sharp", "hovelmanns", "clermont_henrich"}   # Muckle++ has none
SHAPE = {"muckle_sharp": (8, 6), "muckle_pp": (2, 2), "hovelmanns": (2, 2), "clermont_henrich": (4, 4)}


def kme_pair(cfg: KMEConfig | None = None, reuse_issue: bool = False, override: bool = False):
    """Both SAEs on one emulated key server. reuse_issue: the key server hands out the same key
    bytes under every new key ID (Hövelmanns et al.'s REUSE power, issue form). override: the
    slave receives other key bytes than the master got (their OVERRIDE power)."""
    app = create_app(cfg or KMEConfig())
    if override:
        real_ids = app.state.store.get_keys_with_ids
        app.state.store.get_keys_with_ids = lambda master, caller, ids: [
            (k, bytes([v[0] ^ 1]) + v[1:]) for k, v in real_ids(master, caller, ids)]
    if reuse_issue:
        store, real, first = app.state.store, app.state.store.get_keys, {}

        def get_keys(master, slave, number, size, extra):
            out = real(master, slave, number, size, extra)
            key = first.setdefault(size, out[0][1])
            for kid, _ in out:
                store.pending[kid].key = key
            return [(kid, key) for kid, _ in out]

        store.get_keys = get_keys
    http = TestClient(app)
    return KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http), app


def master_and_slave(i: Party, r: Party) -> tuple[Party, Party]:
    return (i, r) if i.master else (r, i)


# -- both sides get the same key --------------------------------------------
@pytest.mark.parametrize("name", CELLS)
def test_honest_run_agrees_on_key(name):
    a, b, _ = kme_pair()
    r = run_handshake(name, a, b)
    cfg = DESIGNS[name]
    assert r.ok and r.keys_match and r.mode == "qkd" and not r.abort, r
    assert r.qkd_bytes * 8 == cfg.qkd_bits and r.kme_calls == 2
    assert (r.messages, r.flights) == SHAPE[cfg.design]


@pytest.mark.parametrize("name", CELLS)
def test_empty_pool_falls_back_to_pq_only(name):
    a, b, _ = kme_pair(KMEConfig(unlimited=False, capacity_bits=1024, initial_bits=0, refill_bps=0))
    r = run_handshake(name, a, b)
    assert r.ok and r.keys_match and r.mode == "pq" and r.cause == "empty_pool", r
    assert r.qkd_bytes == 0 and r.kme_calls == 1          # only the master's refused Get key


@pytest.mark.parametrize("name", CELLS)
def test_slave_key_server_failure_aborts(name):
    a, b, _ = kme_pair()
    other_a, other_b, _ = kme_pair()                       # the slave asks a key server without the key
    alice, bob = (a, other_b) if DESIGNS[name].design != "hovelmanns" else (other_a, b)
    r = run_handshake(name, alice, bob)
    assert not r.ok and r.cause == "kme_error" and r.qkd_bytes * 8 == DESIGNS[name].qkd_bits, r


# -- a tampered message fails -----------------------------------------------
def _flip(data: bytes, pos: int) -> bytes:
    return data[:pos] + bytes([data[pos] ^ 1]) + data[pos + 1:]


def _tamper_cases(name):
    """(flight index, field index, byte position) for the middle and last byte of every field."""
    a, b, _ = kme_pair()
    i, r = parties(name, a, b)
    seen = []
    exchange(i, r, edit=lambda n, fl: seen.append(unpack(fl)) or fl)
    return [(n, k, pos) for n, fields in enumerate(seen) for k, f in enumerate(fields)
            for pos in sorted({len(f) // 2, len(f) - 1})]


@pytest.mark.parametrize("name", CELLS)
def test_tampered_field_in_any_flight_aborts(name):
    cases = _tamper_cases(name)
    assert len(cases) >= 6
    for n, k, pos in cases:
        a, b, _ = kme_pair()
        i, r = parties(name, a, b)

        def edit(m, flight):
            if m != n:
                return flight
            f = unpack(flight)
            f[k] = _flip(f[k], pos)
            return pack(*f)

        *_, abort = exchange(i, r, edit)
        assert abort, f"{name}: flight {n}, field {k}, byte {pos} changed and nobody noticed"


# -- each QKD key is used once ----------------------------------------------
@pytest.mark.parametrize("name", CELLS)
def test_each_qkd_key_is_used_once(name):
    a, b, app = kme_pair()
    store = app.state.store
    kids, keys = set(), set()
    for _ in range(5):
        i, r = parties(name, a, b)
        assert exchange(i, r)[3] == ""
        m, s = master_and_slave(i, r)
        assert m.kid == s.kid and m.q == s.q and len(m.q) * 8 == DESIGNS[name].qkd_bits
        kids.add(m.kid)
        keys.add(m.q)
        assert not store.pending                           # deleted once the slave has it
    assert len(kids) == len(keys) == 5
    assert store.stats["enc_calls"] == store.stats["dec_calls"] == 5
    with pytest.raises(KMEError) as e:                     # a used key cannot be fetched again
        (a if s is i else b).get_key_with_ids(m.id, [m.kid.decode()])
    assert e.value.status == 400


# -- swapped key IDs ----------------------------------------------------------
def _two_sessions(name, kmes, change):
    """Run two sessions of one SAE pair in lockstep. change(step, flights, masters) may alter the
    two flights of a step in transit. Returns one dict per session."""
    a, b = kmes
    pairs = [parties(name, a, b) for _ in range(2)]
    st = [{"next": i, "other": r, "msg": None, "abort": "", "done": False} for i, r in pairs]
    step = 0
    while True:
        outs = []
        for x in st:
            out = None
            if not (x["abort"] or x["done"]):
                try:
                    out = x["next"].step(x["msg"])
                except HandshakeAbort as e:
                    x["abort"] = str(e)
                x["done"] = out is None and not x["abort"]
            outs.append(out)
        if all(o is None for o in outs):
            break
        outs = change(step, outs, [master_and_slave(*p)[0] for p in pairs])
        for x, o in zip(st, outs):
            if o is not None:
                x["msg"], x["next"], x["other"] = o, x["other"], x["next"]
        step += 1
    res = []
    for (i, r), x in zip(pairs, st):
        m, s = master_and_slave(i, r)
        both = i.session_key is not None and r.session_key is not None
        res.append({"abort": x["abort"], "same_key": both and i.session_key == r.session_key,
                    "both_accept": both and not x["abort"], "same_kid": m.kid == s.kid})
    return res


def _swap_kids(step, flights, masters):
    """Mallory exchanges the two sessions' key IDs wherever a flight carries one."""
    k0, k1 = masters[0].kid, masters[1].kid
    if not (k0 and k1):
        return flights
    out = []
    for f, mine, other in zip(flights, (k0, k1), (k1, k0)):
        if f is not None and mine in unpack(f):
            f = pack(*[other if x == mine else x for x in unpack(f)])
        out.append(f)
    return out


@pytest.mark.parametrize("reuse_issue", [False, True], ids=["honest_kme", "kme_reuses_keys"])
@pytest.mark.parametrize("name", ON)
def test_swapped_key_ids_are_caught_when_binding_is_on(name, reuse_issue):
    a, b, _ = kme_pair(reuse_issue=reuse_issue)
    for res in _two_sessions(name, (a, b), _swap_kids):
        assert not res["same_kid"]                          # the swap happened
        assert not (res["both_accept"] and res["same_key"]), res   # P4: same key under different key IDs
        if DESIGNS[name].design in KEY_CONFIRMATION:
            assert res["abort"], res                        # caught: the handshake aborts
        else:
            assert res["both_accept"] and not res["same_key"]   # Muckle++: keys differ, no abort


@pytest.mark.parametrize("name", OFF)
def test_swapped_key_ids_go_through_when_binding_is_off_and_keys_repeat(name):
    """Control: with binding off nothing ties the key to its ID, so when the key server hands out one
    key under two IDs, both sessions finish with equal keys although the parties hold different
    key IDs (a P4 violation). This shows that 'off' really is unbound."""
    a, b, _ = kme_pair(reuse_issue=True)
    for res in _two_sessions(name, (a, b), _swap_kids):
        assert res["both_accept"] and res["same_key"] and not res["same_kid"], res


@pytest.mark.parametrize("name", CELLS)
def test_key_server_override_is_noticed(name):
    """Step 29, question 3: the slave gets other key bytes under the right key ID."""
    a, b, _ = kme_pair(override=True)
    i, r = parties(name, a, b)
    *_, abort = exchange(i, r)
    if DESIGNS[name].design in KEY_CONFIRMATION:
        assert abort, name
    else:                                                  # Muckle++: no key confirmation
        assert not abort and i.session_key != r.session_key


# -- a replayed key ID is refused ---------------------------------------------
@pytest.mark.parametrize("name", CELLS)
def test_replayed_key_id_is_refused(name):
    a, b, app = kme_pair()
    i1, r1 = parties(name, a, b)
    assert exchange(i1, r1)[3] == ""
    used = master_and_slave(i1, r1)[0].kid
    delivered = app.state.store.stats["dec_calls"]
    i2, r2 = parties(name, a, b)
    m2 = master_and_slave(i2, r2)[0]

    def replay(n, flight):                                 # Mallory puts the used key ID back in
        f = unpack(flight)
        return pack(*[used if (m2.kid and x == m2.kid) else x for x in f])

    *_, abort = exchange(i2, r2, replay)
    assert abort.split(":")[0] in ("kme_error", "bad_mac"), abort
    if abort.startswith("kme_error"):
        assert "400" in abort                              # ETSI 014: key not found on KME
    assert app.state.store.stats["dec_calls"] == delivered  # the old key was not handed out again


# -- fair comparison: binding on and off differ only in the binding ------------
COUNTED = {"hmac_prf": "kdf", "hkdf": "kdf", "sha3_512": "kdf", "hash": "kdf", "hmac": "mac",
           "hmac_check": "mac", "poly1305": "mac", "poly1305_check": "mac", "seal": "aead", "open": "aead",
           "kem_encaps": "kem", "kem_decaps": "kem", "static_decaps": "kem", "kem_keygen": "kem",
           "dh": "dh", "dh_keygen": "dh"}


@pytest.mark.parametrize("design", ["muckle_sharp", "muckle_pp", "hovelmanns", "ch"])
def test_binding_on_and_off_differ_only_in_the_binding(design, monkeypatch):
    calls = {}
    for meth in COUNTED:
        real = getattr(Party, meth)

        def counted(self, *args, _real=real, _m=meth, **kw):
            calls[_m] = calls.get(_m, 0) + 1
            return _real(self, *args, **kw)

        monkeypatch.setattr(Party, meth, counted)
    shape = {}
    for b in ("off", "on"):
        calls.clear()
        k_a, k_b, _ = kme_pair()
        r = run_handshake(f"{design}_{b}", k_a, k_b)
        assert r.ok and r.keys_match
        shape[b] = (dict(calls), r.bytes_i2r, r.bytes_r2i, r.messages, r.flights, r.qkd_bytes, r.kme_calls)
    assert shape["off"] == shape["on"]                     # same calls of every kind, same bytes
    assert framework.KEM_ALG == "ML-KEM-768" and calls["dh"] > 0 and calls["kem_encaps"] > 0


# Where the key ID enters a KDF or MAC input in one honest handshake (both parties together):
# exactly the places DESIGNS.md lists for binding on, and nowhere for binding off.
KID_INPUTS = {"muckle_sharp_on": {"kdf": 2}, "muckle_pp_on": {"kdf": 2},
              "hovelmanns_on": {"mac": 4}, "ch_on": {"kdf": 2, "mac": 4}}


@pytest.mark.parametrize("name", CELLS)
def test_key_id_enters_exactly_the_bound_inputs(name, monkeypatch):
    seen = []
    for meth, kind in COUNTED.items():
        if kind not in ("kdf", "mac"):
            continue
        real = getattr(Party, meth)

        def spy(self, *args, _real=real, _k=kind, **kw):
            seen.append((_k, b"".join(x for x in args if isinstance(x, bytes))))
            return _real(self, *args, **kw)

        monkeypatch.setattr(Party, meth, spy)
    a, b, _ = kme_pair()
    i, r = parties(name, a, b)
    assert exchange(i, r)[3] == ""
    kid = master_and_slave(i, r)[0].kid
    hits = {}
    for kind, data in seen:
        if kid in data:
            hits[kind] = hits.get(kind, 0) + 1
    assert hits == KID_INPUTS.get(name, {})


# -- per-component timers ------------------------------------------------------
@pytest.mark.parametrize("name", ["baseline", "bound_kc"] + CELLS)
def test_component_times_add_up_to_the_total(name):
    a, b, _ = kme_pair()
    r = run_handshake(name, a, b)
    parts = [r.kme_ns, r.t_kem_ns, r.t_dh_ns, r.t_kdf_ns, r.t_mac_ns, r.t_aead_ns, r.t_other_ns]
    assert r.ok and all(x >= 0 for x in parts) and sum(parts) == r.handshake_ns
    assert r.t_kem_ns > 0 and r.t_dh_ns > 0 and r.t_kdf_ns > 0
    assert (r.t_aead_ns > 0) == name.startswith("muckle_sharp")
    assert (r.t_mac_ns > 0) == (name != "baseline")


# -- test vectors ----------------------------------------------------------------
def test_clermont_henrich_matches_the_authors_code():
    pytest.skip("Clermont & Henrich publish Go code (code.fbi.h-da.de/hybridizekeyservice/"
                "gohybridizekeyservice), but it could not be read from Claude's workspace "
                "(robots and proxy). No fixed-seed vector yet. Muckle#, Muckle++ and "
                "Hövelmanns et al. publish no code.")


# -- harness -------------------------------------------------------------------
def test_registry_names_and_e1_matrix():
    assert E1_PROTOCOLS[0] == "baseline" and len(E1_PROTOCOLS) == 9
    assert {describe(n) for n in CELLS} == {(d, b) for d in
                                            ("muckle_sharp", "muckle_pp", "hovelmanns", "clermont_henrich")
                                            for b in ("on", "off")}
    assert sorted(n for n in CELLS if DESIGNS[n].published) == ["ch_on", "hovelmanns_on", "muckle_sharp_off"]


def test_harness_runs_the_designs_and_writes_the_timers(tmp_path):
    out = subprocess.run([sys.executable, "-m", "bench.harness", "--protocols", "muckle_sharp_on,ch_off",
                          "--latencies", "0", "--runs", "3", "--warmup", "1", "--out", str(tmp_path)],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    with open(next(tmp_path.glob("bench_*[0-9].csv"))) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 6 and {(r["design"], r["binding"]) for r in rows} == {
        ("muckle_sharp", "on"), ("clermont_henrich", "off")}
    for r in rows:
        assert r["schema"] == "4" and r["ok"] == "True" and r["keys_match"] == "True"
        parts = ["kme_ns", "t_kem_ns", "t_dh_ns", "t_kdf_ns", "t_mac_ns", "t_aead_ns", "t_other_ns"]
        assert sum(int(r[k]) for k in parts) == int(r["latency_ns"])
# AI-END A-025
