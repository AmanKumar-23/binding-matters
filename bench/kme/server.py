# AI-BEGIN A-013
"""Emulated ETSI GS QKD 014 V1.1.1 key manager (KME).

One process plays both KMEs of a QKD link: the master SAE's KME (Get key)
and the slave SAE's KME (Get key with key IDs). Keys are random bytes; no
quantum physics is simulated. What is emulated is the key-delivery
interface and the scarcity of QKD key material.

Endpoints (ETSI GS QKD 014, Table 2):
  GET       /api/v1/keys/{slave_SAE_ID}/status
  GET|POST  /api/v1/keys/{slave_SAE_ID}/enc_keys     (master SAE asks)
  GET|POST  /api/v1/keys/{master_SAE_ID}/dec_keys    (slave SAE asks)

Deviations from the standard (all documented in the README):
  * The caller's SAE ID comes from the X-SAE-ID header, not from a mutual-TLS
    client certificate.
  * Plain HTTP on 127.0.0.1 instead of HTTPS.
  * Extra experiment controls the standard does not have: injected latency,
    random failures, a finite key pool with a refill rate, and a fault mode
    that forgets to delete delivered keys (key reuse).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import random
import secrets
import threading
import time
import uuid
from dataclasses import dataclass, field

from fastapi import Body, FastAPI, Header, Query, Request
from fastapi.exceptions import RequestValidationError  # A-017
from fastapi.responses import JSONResponse

from ..clock import clock_ns  # A-022: the clock the harness also uses

API = "/api/v1/keys"


@dataclass
class KMEConfig:
    key_size: int = 256                 # default key size in bits
    min_key_size: int = 64
    max_key_size: int = 4096
    max_key_per_request: int = 128
    max_SAE_ID_count: int = 4           # extra slaves allowed per request
    unlimited: bool = True              # True: key material never runs out
    capacity_bits: int = 1_000_000      # pool size per SAE pair (finite mode)
    initial_bits: int = 1_000_000       # pool content at start (finite mode)
    refill_bps: float = 0.0             # QKD secret-key rate, bits per second
    latency_ms: float = 0.0             # added to every request
    fail_prob: float = 0.0              # chance of an injected 503
    delete_after_delivery: bool = True  # False = key-reuse fault mode
    kme_id: str = "KME_EMU"
    seed: int | None = 2026            # A-017: never unseeded by default


class KMEError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class _Pool:
    bits: float
    t_last: float
    refusing: bool = False   # A-022: inside a run of refused requests (pool too low)


@dataclass
class _Pending:
    master: str
    slaves: set[str]
    key: bytes
    delivered_to: set[str] = field(default_factory=set)


class KeyStore:
    """Key material per (master SAE, slave SAE) pair, plus keys handed to a
    master that are waiting for their slave(s) to fetch them."""

    def __init__(self, cfg: KMEConfig):
        self.cfg = cfg
        self.pools: dict[tuple[str, str], _Pool] = {}
        self.pending: dict[str, _Pending] = {}
        self.lock = threading.Lock()
        # AI-BEGIN A-017
        self.stats = {"enc_calls": 0, "dec_calls": 0, "bits_delivered": 0, "refused": 0,
                      "sleeps": 0, "sleep_ns": 0}   # measured injected delay, for calibration
        self._now = time.monotonic                 # injectable clock, for refill tests
        # AI-END A-017
        self.events: list[dict] = []   # A-022: one entry per run of refused requests (E2 recovery time)

    # -- pool accounting -------------------------------------------------
    def _pool(self, master: str, slave: str) -> _Pool:
        p = self.pools.get((master, slave))
        if p is None:
            p = _Pool(bits=float(self.cfg.initial_bits), t_last=self._now())  # A-017
            self.pools[(master, slave)] = p
        return p

    def _refill(self, p: _Pool) -> None:
        now = self._now()  # A-017
        p.bits = min(self.cfg.capacity_bits, p.bits + (now - p.t_last) * self.cfg.refill_bps)
        p.t_last = now

    def stored_key_count(self, master: str, slave: str) -> int:
        if self.cfg.unlimited:
            return self.cfg.capacity_bits // self.cfg.key_size
        with self.lock:
            p = self._pool(master, slave)
            self._refill(p)
            return int(p.bits // self.cfg.key_size)

    # -- Get key (master side) -------------------------------------------
    def get_keys(self, master: str, slave: str, number: int, size: int,
                 extra_slaves: list[str]) -> list[tuple[str, bytes]]:
        cfg = self.cfg
        if not 1 <= number <= cfg.max_key_per_request:
            raise KMEError(400, f"number must be 1..{cfg.max_key_per_request}")
        # AI-BEGIN A-017
        if size % 8:
            raise KMEError(400, "size shall be a multiple of 8")   # ETSI GS QKD 014, 6.2
        if not cfg.min_key_size <= size <= cfg.max_key_size:
            raise KMEError(400, f"size must be in {cfg.min_key_size}..{cfg.max_key_size}")
        # AI-END A-017
        if len(extra_slaves) > cfg.max_SAE_ID_count:
            raise KMEError(400, f"at most {cfg.max_SAE_ID_count} additional_slave_SAE_IDs")
        need = number * size
        with self.lock:
            if not cfg.unlimited:
                p = self._pool(master, slave)
                self._refill(p)
                if p.bits < need:
                    self.stats["refused"] += 1
                    # AI-BEGIN A-022: at the first refusal of a run, note when the pool will
                    # again hold one request's worth of key (nothing is taken while refusing)
                    if not p.refusing:
                        p.refusing = True
                        t = clock_ns()
                        rate = cfg.refill_bps
                        self.events.append({
                            "master": master, "slave": slave, "need": need, "bits": p.bits, "t_ns": t,
                            "t_ready_ns": t + int((need - p.bits) / rate * 1e9) if rate > 0 else None})
                    # AI-END A-022
                    raise KMEError(503, f"not enough key material: need {need} bits, have {int(p.bits)}")
                p.bits -= need
                p.refusing = False  # A-022
            out = []
            for _ in range(number):
                kid = str(uuid.uuid4())
                while kid in self.pending:          # A-017: never reuse a live key_ID
                    kid = str(uuid.uuid4())
                key = secrets.token_bytes(size // 8)
                self.pending[kid] = _Pending(master, {slave, *extra_slaves}, key)
                out.append((kid, key))
            self.stats["enc_calls"] += 1
            self.stats["bits_delivered"] += need
            return out

    # -- Get key with key IDs (slave side) --------------------------------
    def get_keys_with_ids(self, master: str, caller: str, key_ids: list[str]) -> list[tuple[str, bytes]]:
        if not key_ids:
            raise KMEError(400, "no key_IDs given")
        # AI-BEGIN A-017
        if len(set(key_ids)) != len(key_ids):
            raise KMEError(400, "duplicate key_ID in request")
        with self.lock:
            out = []
            for kid in key_ids:
                rec = self.pending.get(kid)
                if rec is None or (self.cfg.delete_after_delivery and caller in rec.delivered_to):
                    raise KMEError(400, "one or more keys specified are not found on KME")  # 6.4
                # AI-END A-017
                if rec.master != master or caller not in rec.slaves:
                    raise KMEError(401, f"SAE {caller} is not a slave for key_ID {kid}")
                out.append((kid, rec.key))
            for kid in key_ids:
                rec = self.pending[kid]
                rec.delivered_to.add(caller)
                if self.cfg.delete_after_delivery and rec.delivered_to >= rec.slaves:
                    del self.pending[kid]
            self.stats["dec_calls"] += 1
            return out


def _container(keys: list[tuple[str, bytes]]) -> dict:
    return {"keys": [{"key_ID": k, "key": base64.b64encode(v).decode()} for k, v in keys]}


def _err(e: KMEError) -> JSONResponse:
    return JSONResponse(status_code=e.status, content={"message": e.message})


def _is_int(v) -> bool:  # A-017: JSON integers only, not bool, float or string
    return isinstance(v, int) and not isinstance(v, bool)


def create_app(cfg: KMEConfig | None = None) -> FastAPI:
    cfg = cfg or KMEConfig()
    store = KeyStore(cfg)
    rng = random.Random(cfg.seed)
    app = FastAPI(title="ETSI GS QKD 014 emulator")
    app.state.store = store
    app.state.cfg = cfg

    # AI-BEGIN A-017
    @app.exception_handler(RequestValidationError)
    async def _bad_format(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"message": "bad request format"})  # 400, not 422
    # AI-END A-017

    async def _pre(caller: str | None) -> str:
        if cfg.latency_ms:
            # AI-BEGIN A-017
            t0 = time.perf_counter_ns()
            await asyncio.sleep(cfg.latency_ms / 1000)
            store.stats["sleeps"] += 1
            store.stats["sleep_ns"] += time.perf_counter_ns() - t0   # actual delay, for calibration
            # AI-END A-017
        if not caller:
            raise KMEError(401, "missing X-SAE-ID header (stands in for the mTLS client certificate)")
        if cfg.fail_prob and rng.random() < cfg.fail_prob:
            raise KMEError(503, "injected failure")
        return caller

    @app.get("/healthz")
    async def healthz():
        return {"ok": True}

    @app.get("/stats")
    async def stats():
        # AI-BEGIN A-022: key handed to a master but never fetched by its slave counts as wasted
        with store.lock:
            pending_bits = sum(8 * len(r.key) for r in store.pending.values())
        return {**store.stats, "pending_bits": pending_bits, "refusal_runs": len(store.events)}

    @app.get("/events")
    async def events():
        with store.lock:
            return list(store.events)
        # AI-END A-022

    @app.get(API + "/{slave_SAE_ID}/status")
    async def status(slave_SAE_ID: str, x_sae_id: str | None = Header(None)):
        try:
            master = await _pre(x_sae_id)
        except KMEError as e:
            return _err(e)
        return {
            "source_KME_ID": cfg.kme_id + "_A",
            "target_KME_ID": cfg.kme_id + "_B",
            "master_SAE_ID": master,
            "slave_SAE_ID": slave_SAE_ID,
            "key_size": cfg.key_size,
            "stored_key_count": store.stored_key_count(master, slave_SAE_ID),
            "max_key_count": cfg.capacity_bits // cfg.key_size,
            "max_key_per_request": cfg.max_key_per_request,
            "max_key_size": cfg.max_key_size,
            "min_key_size": cfg.min_key_size,
            "max_SAE_ID_count": cfg.max_SAE_ID_count,
        }

    def _enc(master, slave, number, size, extra, ext_mandatory):
        if ext_mandatory:
            raise KMEError(400, "not all extension_mandatory parameters are supported")  # 6.2, A-017
        size = cfg.key_size if size is None else size        # A-017: size 0 is an error, not "default"
        return _container(store.get_keys(master, slave, number, size, extra or []))

    @app.get(API + "/{slave_SAE_ID}/enc_keys")
    async def enc_keys_get(slave_SAE_ID: str, number: int = Query(1), size: int | None = Query(None),
                           x_sae_id: str | None = Header(None)):
        try:
            master = await _pre(x_sae_id)
            return _enc(master, slave_SAE_ID, number, size, [], None)
        except KMEError as e:
            return _err(e)

    @app.post(API + "/{slave_SAE_ID}/enc_keys")
    async def enc_keys_post(slave_SAE_ID: str, body: dict = Body(default_factory=dict),
                            x_sae_id: str | None = Header(None)):
        try:
            master = await _pre(x_sae_id)
            # AI-BEGIN A-017
            number, size = body.get("number", 1), body.get("size")
            extra = body.get("additional_slave_SAE_IDs") or []
            if not _is_int(number) or (size is not None and not _is_int(size)) \
                    or not isinstance(extra, list) or not all(isinstance(x, str) for x in extra):
                raise KMEError(400, "number and size must be integers; additional_slave_SAE_IDs a list of SAE IDs")
            return _enc(master, slave_SAE_ID, number, size, extra, body.get("extension_mandatory"))
            # AI-END A-017
        except (KMEError, ValueError, TypeError) as e:
            return _err(e if isinstance(e, KMEError) else KMEError(400, str(e)))

    @app.get(API + "/{master_SAE_ID}/dec_keys")
    async def dec_keys_get(master_SAE_ID: str, key_ID: str = Query(...),
                           x_sae_id: str | None = Header(None)):
        try:
            caller = await _pre(x_sae_id)
            return _container(store.get_keys_with_ids(master_SAE_ID, caller, [key_ID]))
        except KMEError as e:
            return _err(e)

    @app.post(API + "/{master_SAE_ID}/dec_keys")
    async def dec_keys_post(master_SAE_ID: str, body: dict = Body(default_factory=dict),
                            x_sae_id: str | None = Header(None)):
        try:
            caller = await _pre(x_sae_id)
            ids = [k["key_ID"] for k in body.get("key_IDs", [])]
            return _container(store.get_keys_with_ids(master_SAE_ID, caller, ids))
        except (KMEError, KeyError, TypeError) as e:
            return _err(e if isinstance(e, KMEError) else KMEError(400, "bad key_IDs body"))

    return app


def main() -> None:
    import uvicorn

    ap = argparse.ArgumentParser(description="Emulated ETSI GS QKD 014 key manager")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8014)
    ap.add_argument("--latency-ms", type=float, default=0.0)
    ap.add_argument("--fail-prob", type=float, default=0.0)
    ap.add_argument("--refill-bps", type=float, default=None,
                    help="finite pool refilled at this many bits/s; omit for unlimited key material")
    ap.add_argument("--capacity-bits", type=int, default=1_000_000)
    ap.add_argument("--initial-bits", type=int, default=None)
    ap.add_argument("--key-size", type=int, default=256)
    ap.add_argument("--reuse-bug", action="store_true", help="never delete delivered keys")
    ap.add_argument("--seed", type=int, default=2026)  # A-017
    a = ap.parse_args()
    cfg = KMEConfig(
        key_size=a.key_size, latency_ms=a.latency_ms, fail_prob=a.fail_prob,
        unlimited=a.refill_bps is None, refill_bps=a.refill_bps or 0.0,
        capacity_bits=a.capacity_bits,
        initial_bits=a.initial_bits if a.initial_bits is not None else a.capacity_bits,
        delete_after_delivery=not a.reuse_bug, seed=a.seed,
    )
    uvicorn.run(create_app(cfg), host=a.host, port=a.port, log_level="warning", access_log=False,
                timeout_keep_alive=300)  # A-018: uvicorn default is 5 s, the same as the cooldown


if __name__ == "__main__":
    main()
# AI-END A-013
