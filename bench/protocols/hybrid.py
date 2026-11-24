# AI-BEGIN A-013
"""Hybrid key exchanges: X25519 + ML-KEM-768, optionally plus a QKD key
delivered through the ETSI GS QKD 014 interface.

The initiator (Alice) is the master SAE: she asks her KME for a key and sends
its key_ID to the responder (Bob), the slave SAE, who fetches the same key by ID.

Protocol variants (see PROTOCOLS at the bottom):

  baseline   X25519MLKEM768-style key exchange, no QKD. Shared secret is the
             ML-KEM secret followed by the X25519 secret, as in the IETF
             ECDHE-MLKEM design, fed to HKDF with the transcript hash.
  unbound    baseline + QKD key in HKDF, but the key_ID and the SAE identities
             are NOT in the key-derivation context. No key confirmation.
  bound      as unbound, but key_ID, master SAE and slave SAE are bound into
             the HKDF context.
  bound_kc   bound + key confirmation: HMAC tags over the full transcript in
             both directions (adds a third message).
  xor_fig5   the vulnerable pattern from Hovelmanns et al. (ePrint 2025/1671,
             Fig. 5): session key = KDF(KEM secrets) XOR QKD key, key_ID unbound,
             no MAC. Used only by the attack demo.

Messages are passed in-process; only the KME calls go over HTTP.
"""
from __future__ import annotations

import time  # A-018
from dataclasses import dataclass

from ..kme.client import KMEClient, KMEError  # A-022: KMEError for the fallback
from .common import (HandshakeAbort, MLKEMKeyPair, hkdf, mac, mac_ok, mlkem_encaps, pack, th,
                     unpack, x25519_keypair, x25519_shared, xor)

QKD_KEY_BITS = 256
_pc = time.perf_counter_ns   # A-025: component timers

# AI-BEGIN A-018
# X25519MLKEM768 share sizes: RFC 10024 (draft-ietf-tls-ecdhe-mlkem-05), sections 4.1-4.2
MLKEM768_EK, MLKEM768_CT, X25519_LEN = 1184, 1088, 32
PEER_ERRORS = (ValueError, RuntimeError, IndexError)   # input checks inside liboqs and cryptography


def _fields(msg: bytes, sizes: tuple[int, ...], extra: int | tuple[int, ...] = 0) -> list[bytes]:
    """Split a message and check the key-share lengths; abort like TLS does.
    extra: allowed number of fields after the key shares (A-022: a tuple allows several)."""
    try:
        f = unpack(msg)
    except ValueError as e:
        raise HandshakeAbort(f"decode_error: {e}") from e
    allowed = (extra,) if isinstance(extra, int) else extra   # A-022
    if len(f) - len(sizes) not in allowed or any(len(x) != n for x, n in zip(f, sizes)):
        raise HandshakeAbort("illegal_parameter: wrong number or length of fields")
    return f
# AI-END A-018


@dataclass(frozen=True)
class HybridConfig:
    name: str
    use_qkd: bool
    bind_kid: bool
    key_confirmation: bool
    combiner: str = "kdf"          # "kdf" or "xor"

    @property
    def label(self) -> bytes:
        return b"binding-matters/v1/" + self.name.encode()


PROTOCOLS: dict[str, HybridConfig] = {
    "baseline": HybridConfig("baseline", use_qkd=False, bind_kid=False, key_confirmation=False),
    "unbound": HybridConfig("unbound", use_qkd=True, bind_kid=False, key_confirmation=False),
    "bound": HybridConfig("bound", use_qkd=True, bind_kid=True, key_confirmation=False),
    "bound_kc": HybridConfig("bound_kc", use_qkd=True, bind_kid=True, key_confirmation=True),
    "xor_fig5": HybridConfig("xor_fig5", use_qkd=True, bind_kid=False, key_confirmation=False, combiner="xor"),
}


# AI-BEGIN A-022
def describe(name: str) -> tuple[str, str]:
    """(design, binding) for the CSV. Binding is on or off where the design has a switch, else na."""
    cfg = PROTOCOLS[name]
    design = {"baseline": "baseline", "bound_kc": "generic_kc", "xor_fig5": "xor_fig5"}.get(name, "generic")
    binding = "na" if not cfg.use_qkd else ("on" if cfg.bind_kid else "off")
    return design, binding
# AI-END A-022


def _derive(cfg: HybridConfig, ss: bytes, q: bytes | None, kem_transcript: bytes,
            kid: bytes, id_i: bytes, id_r: bytes) -> tuple[bytes, bytes, bytes]:
    """Returns (session key, key-confirmation key, context hash)."""
    if cfg.bind_kid:
        ctx = th(cfg.label, kem_transcript, kid, id_i, id_r)
    else:
        ctx = th(cfg.label, kem_transcript)
    if cfg.combiner == "xor":
        k_pq = hkdf(ss, ctx, 32)
        return xor(k_pq, q), b"", ctx
    okm = hkdf(ss + (q or b""), ctx, 64)
    return okm[:32], okm[32:], ctx


class Initiator:
    """Alice: master SAE."""

    def __init__(self, cfg: HybridConfig, my_id: str, peer_id: str, kme: KMEClient | None = None):
        self.cfg, self.id, self.peer, self.kme = cfg, my_id, peer_id, kme
        self.session_key: bytes | None = None
        self.kid = b""
        self.q: bytes | None = None
        self.mode, self.cause = ("qkd" if cfg.use_qkd else "none"), ""   # A-022
        self.ns = [0] * 5   # A-025: kem, dh, kdf, mac, aead (ns), as in framework.PARTS

    def start(self) -> bytes:
        t = _pc()                                    # A-025: component timers
        self.kem = MLKEMKeyPair()
        t1 = _pc()
        self.x_sk, self.x_pk = x25519_keypair()
        self.ns[0] += t1 - t
        self.ns[1] += _pc() - t1
        fields = [self.kem.pk, self.x_pk]
        if self.cfg.use_qkd:
            # AI-BEGIN A-022: uniform fallback (methodology, Section 2). If the key server cannot
            # deliver, carry on without the QKD share (PQ-only mode). Leaving out the key_ID field
            # signals the mode, so an attacker could strip it: a downgrade (P6), cut from the sprint.
            try:
                [(kid, q)] = self.kme.get_key(self.peer, size=QKD_KEY_BITS)
                self.kid, self.q = kid.encode(), q
                fields.append(self.kid)
            except KMEError as e:
                self.mode = "pq"
                self.cause = "empty_pool" if "not enough key material" in str(e) else "kme_error"
            # AI-END A-022
        self.m1 = pack(*fields)
        return self.m1

    def finish(self, m2: bytes) -> bytes | None:
        # AI-BEGIN A-018
        try:
            f = _fields(m2, (MLKEM768_CT, X25519_LEN), extra=1 if self.cfg.key_confirmation else 0)
            ct, x_pk_r = f[0], f[1]
            t = _pc()                                # A-025
            ss = self.kem.decaps(ct)
            t1 = _pc()
            ss += x25519_shared(self.x_sk, x_pk_r)
            self.ns[0] += t1 - t
            self.ns[1] += _pc() - t1
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        finally:
            self.kem.free()
        # AI-END A-018
        t = _pc()                                    # A-025
        tkem = th(self.kem.pk, self.x_pk, ct, x_pk_r)
        key, kc, ctx = _derive(self.cfg, ss, self.q, tkem, self.kid, self.id.encode(), self.peer.encode())
        self.ns[2] += _pc() - t
        if self.cfg.key_confirmation:
            t = _pc()                                # A-025
            full = th(ctx, self.m1, pack(ct, x_pk_r))
            t1 = _pc()
            ok = mac_ok(kc, b"responder" + full, f[2])
            tag = mac(kc, b"initiator" + full) if ok else b""
            self.ns[2] += t1 - t
            self.ns[3] += _pc() - t1
            if not ok:
                raise HandshakeAbort("initiator: responder's key-confirmation tag is wrong")
            self.session_key = key
            return pack(tag)
        self.session_key = key
        return None


class Responder:
    """Bob: slave SAE."""

    def __init__(self, cfg: HybridConfig, my_id: str, peer_id: str, kme: KMEClient | None = None):
        self.cfg, self.id, self.peer, self.kme = cfg, my_id, peer_id, kme
        self.session_key: bytes | None = None
        self.kid = b""
        self.q: bytes | None = None
        self.ns = [0] * 5   # A-025: kem, dh, kdf, mac, aead (ns)

    def respond(self, m1: bytes) -> bytes:
        self.m1 = m1
        # AI-BEGIN A-018: check the shares and run KEM + DH before spending a QKD key
        f = _fields(m1, (MLKEM768_EK, X25519_LEN), extra=(0, 1) if self.cfg.use_qkd else 0)  # A-022
        kem_pk, x_pk_i = f[0], f[1]
        try:
            t = _pc()                                  # A-025
            ct, ss_kem = mlkem_encaps(kem_pk)          # liboqs runs the FIPS 203 sec. 7.2 key check
            t1 = _pc()
            self.ns[0] += t1 - t
            x_sk, x_pk_r = x25519_keypair()
            ss = ss_kem + x25519_shared(x_sk, x_pk_i)  # cryptography refuses an all-zero secret
            self.ns[1] += _pc() - t1
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        if self.cfg.use_qkd and len(f) == 3:           # A-022: two fields = PQ-only fallback
            self.kid = f[2]
            try:                                       # A-022: a key-server failure ends the handshake
                [(_, q)] = self.kme.get_key_with_ids(self.peer, [self.kid.decode()])
            except (KMEError, UnicodeDecodeError) as e:
                raise HandshakeAbort(f"kme_error: {e}") from e
            self.q = q
        # AI-END A-018
        t = _pc()                                      # A-025
        tkem = th(kem_pk, x_pk_i, ct, x_pk_r)
        key, kc, ctx = _derive(self.cfg, ss, self.q, tkem, self.kid, self.peer.encode(), self.id.encode())
        self.ns[2] += _pc() - t
        self._key, self._kc = key, kc
        if self.cfg.key_confirmation:
            t = _pc()                                  # A-025
            self._full = th(ctx, m1, pack(ct, x_pk_r))
            t1 = _pc()
            tag = mac(kc, b"responder" + self._full)
            self.ns[2] += t1 - t
            self.ns[3] += _pc() - t1
            return pack(ct, x_pk_r, tag)
        self.session_key = key
        return pack(ct, x_pk_r)

    def finish(self, m3: bytes) -> None:
        (tag,) = unpack(m3)
        t = _pc()                                      # A-025
        ok = mac_ok(self._kc, b"initiator" + self._full, tag)
        self.ns[3] += _pc() - t
        if not ok:
            raise HandshakeAbort("responder: initiator's key-confirmation tag is wrong")
        self.session_key = self._key


@dataclass
class Result:
    protocol: str
    ok: bool
    keys_match: bool
    bytes_i2r: int
    bytes_r2i: int
    messages: int
    qkd_bytes: int
    kme_calls: int
    kme_ns: int
    abort: str = ""
    handshake_ns: int = 0   # A-018: Step 11 interval, handshake start to both keys derived
    mode: str = ""          # A-022: qkd, pq (fallback) or none (baseline)
    cause: str = ""         # A-022: why it fell back or failed (empty_pool, kme_error, kc_failure, ...)
    # AI-BEGIN A-025: Step 29 per-component timers (ns) and network flights. kme_ns is the key-fetch
    # part; t_other_ns is the rest (framing, parsing, Python), so kme_ns + all t_* = handshake_ns.
    flights: int = 0
    t_kem_ns: int = 0
    t_dh_ns: int = 0
    t_kdf_ns: int = 0
    t_mac_ns: int = 0
    t_aead_ns: int = 0
    t_other_ns: int = 0
    # AI-END A-025


def run_handshake(name: str, alice_kme: KMEClient | None, bob_kme: KMEClient | None,
                  alice_id: str = "SAE_A", bob_id: str = "SAE_B") -> Result:
    """One honest run, no attacker. Counts bytes on the wire and KME usage."""
    cfg = PROTOCOLS[name]
    for k in (alice_kme, bob_kme):
        if k:
            k.reset_counters()
    a = Initiator(cfg, alice_id, bob_id, alice_kme)
    b = Responder(cfg, bob_id, alice_id, bob_kme)
    i2r = r2i = msgs = 0
    abort = ""
    t0 = time.perf_counter_ns()          # A-018: before any key generation or key-server call
    try:
        m1 = a.start(); i2r += len(m1); msgs += 1
        m2 = b.respond(m1); r2i += len(m2); msgs += 1
        m3 = a.finish(m2)
        if m3 is not None:
            i2r += len(m3); msgs += 1
            b.finish(m3)
    except HandshakeAbort as e:
        abort = str(e)
    t1 = time.perf_counter_ns()          # A-018: both session keys derived, or the abort
    kmes = [k for k in (alice_kme, bob_kme) if k]
    ok = not abort and a.session_key is not None and b.session_key is not None
    parts = [x + y for x, y in zip(a.ns, b.ns)]                  # A-025
    kme_ns = sum(k.ns for k in kmes)
    return Result(
        protocol=name, ok=ok, keys_match=ok and a.session_key == b.session_key,
        bytes_i2r=i2r, bytes_r2i=r2i, messages=msgs,
        qkd_bytes=len(a.q) if a.q else 0,
        kme_calls=sum(k.calls for k in kmes), kme_ns=kme_ns, abort=abort,
        handshake_ns=t1 - t0,  # A-018
        mode=a.mode,           # A-022
        cause=("kc_failure" if "key-confirmation" in abort else abort.split(":")[0]) if abort else a.cause,
        # AI-BEGIN A-025
        flights=msgs, t_kem_ns=parts[0], t_dh_ns=parts[1], t_kdf_ns=parts[2], t_mac_ns=parts[3],
        t_aead_ns=parts[4], t_other_ns=(t1 - t0) - kme_ns - sum(parts),
        # AI-END A-025
    )
# AI-END A-013
