# AI-BEGIN A-025
"""Shared machinery for the four published designs (Step 29, sprint S3).

Each design module (muckle_sharp, muckle_pp, hovelmanns, clermont_henrich) defines an
Initiator and a Responder with one method, step(flight) -> next flight or None. One driver
(run_design) runs every design, counts bytes and flights, and times the handshake; the
tests use the same step() calls to run two sessions side by side and change messages in
transit. The rules every design follows are listed in bench/protocols/DESIGNS.md:

- KEMs: ML-KEM-768 (liboqs) for every post-quantum KEM and X25519 (cryptography) as the
  classical KEM. Where a design has a single ephemeral KEM, it is X25519MLKEM768: the
  ML-KEM-768 share first, then the X25519 share, secrets concatenated in that order.
- Long-term keys are pinned per SAE ID in a Directory (stands in for a PKI, pre-distributed
  public keys or a pre-shared key) and created outside the timed interval.
- Every tuple that goes into a MAC, KDF or hash is encoded with common.pack (2-byte length
  per field), so two different tuples never give the same bytes.
- The party that calls Get key is the master SAE, as in each paper. If its Get key fails,
  the handshake continues in PQ-only mode (methodology, Section 2: one policy for all
  designs; what PQ-only mode means is defined per design). If the slave's Get key with key
  IDs fails, the handshake ends: the master already holds the key.
- Binding switch: "on" puts the key ID and the SAE IDs into the MAC or KDF input, "off"
  leaves them out, with the same number of MAC and KDF calls either way.
- Timers: each party adds the time of its KEM, Diffie-Hellman, KDF (including transcript
  hashes), MAC and AEAD calls to self.ns; key-server time is the KMEClient's own counter.
  run_design reports the rest of the handshake as "other", so the parts add up to the total.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import time
from dataclasses import dataclass

import oqs
from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.poly1305 import Poly1305

from ..kme.client import KMEClient, KMEError
from .common import (KEM_ALG, HandshakeAbort, MLKEMKeyPair, hkdf, mac, mlkem_encaps, pack, th, unpack,
                     x25519_keypair, x25519_shared)
from .hybrid import MLKEM768_CT, MLKEM768_EK, X25519_LEN, Result

_pc = time.perf_counter_ns
KEM, DH, KDF, MAC, AEAD = range(5)
PARTS = ("kem", "dh", "kdf", "mac", "aead")
EPH_PK, EPH_CT = MLKEM768_EK + X25519_LEN, MLKEM768_CT + X25519_LEN   # X25519MLKEM768 shares
PEER_ERRORS = (ValueError, RuntimeError, IndexError)   # input checks inside liboqs and cryptography


@dataclass(frozen=True)
class DesignConfig:
    name: str            # registry name, e.g. "hovelmanns_on"
    design: str          # muckle_sharp, muckle_pp, hovelmanns or clermont_henrich
    bind: bool           # the binding switch
    published: bool      # True only for the variant that follows the paper (see DESIGNS.md)
    qkd_bits: int = 256  # size of the one QKD key a handshake takes
    use_qkd: bool = True


# -- long-term keys --------------------------------------------------------
class StaticKEM:
    """A long-term ML-KEM-768 key pair. The secret key stays inside liboqs."""

    def __init__(self) -> None:
        self._kem = oqs.KeyEncapsulation(KEM_ALG)
        self.pk = self._kem.generate_keypair()

    def decaps(self, ct: bytes) -> bytes:
        return self._kem.decap_secret(ct)


class Directory:
    """Pinned long-term key material per design and SAE ID, set up before any handshake. Each
    design gets its own keys, so no long-term key is shared between protocols."""

    def __init__(self) -> None:
        self._kem: dict[tuple[str, str], StaticKEM] = {}
        self._psk: dict[tuple[str, str, str], bytes] = {}

    def kem(self, sae_id: str, scope: str) -> StaticKEM:
        if (scope, sae_id) not in self._kem:
            self._kem[(scope, sae_id)] = StaticKEM()
        return self._kem[(scope, sae_id)]

    def psk(self, a: str, b: str, scope: str) -> bytes:
        key = (scope, min(a, b), max(a, b))
        if key not in self._psk:
            self._psk[key] = os.urandom(32)
        return self._psk[key]

    def prepare(self, scope: str, *sae_ids: str) -> None:
        for s in sae_ids:
            self.kem(s, scope)
        for a in sae_ids:
            for b in sae_ids:
                if a < b:
                    self.psk(a, b, scope)


DIRECTORY = Directory()


def split(msg: bytes, *counts: int) -> list[bytes]:
    """Parse a flight or message; abort (like TLS decode_error) on bad framing or field count."""
    try:
        f = unpack(msg)
    except ValueError as e:
        raise HandshakeAbort(f"decode_error: {e}") from e
    if len(f) not in counts:
        raise HandshakeAbort(f"decode_error: {len(f)} fields, expected {counts}")
    return f


def sizes(f: list[bytes], *n: int | None) -> None:
    """Check fixed field lengths (None = any length)."""
    if any(k is not None and len(x) != k for x, k in zip(f, n)):
        raise HandshakeAbort("decode_error: field of the wrong length")


# -- one party -------------------------------------------------------------
class Party:
    """State and timed primitives shared by both roles of every design."""

    master = False    # set to True on the role that calls Get key in the paper

    def __init__(self, cfg: DesignConfig, my_id: str, peer_id: str, kme: KMEClient | None,
                 directory: Directory = DIRECTORY) -> None:
        self.cfg, self.id, self.peer, self.kme, self.dir = cfg, my_id, peer_id, kme, directory
        self.ns = [0] * len(PARTS)
        self.session_key: bytes | None = None
        self.kid = b""                 # key ID of this session's QKD key
        self.q: bytes | None = None    # the QKD key (None in PQ-only mode)
        self.mode = "qkd" if cfg.use_qkd else "none"
        self.cause = ""
        self.sent = 0                  # protocol messages sent, counted as in the paper's figure
        self._flow = None

    def step(self, flight: bytes | None) -> bytes | None:
        """Take the peer's flight (None to start) and return the next flight, or None when done."""
        try:
            if self._flow is None:
                self._flow = self.flow(flight)
                return next(self._flow)
            return self._flow.send(flight)
        except StopIteration:
            return None

    def flow(self, first: bytes | None):
        """The role's part of the paper's figure, top to bottom, as a generator: it yields each
        flight it sends and receives the peer's reply."""
        raise NotImplementedError

    # KEM and Diffie-Hellman
    def kem_keygen(self) -> MLKEMKeyPair:
        t = _pc()
        kp = MLKEMKeyPair()
        self.ns[KEM] += _pc() - t
        return kp

    def kem_encaps(self, pk: bytes) -> tuple[bytes, bytes]:
        t = _pc()
        try:
            return mlkem_encaps(pk)          # liboqs checks the peer's key (FIPS 203, 7.2)
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        finally:
            self.ns[KEM] += _pc() - t

    def kem_decaps(self, kp: MLKEMKeyPair, ct: bytes, free: bool = True) -> bytes:
        t = _pc()
        try:
            return kp.decaps(ct)             # implicit rejection: a bad ciphertext gives a random key
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        finally:
            if free:
                kp.free()
            self.ns[KEM] += _pc() - t

    def long_term_pk(self, sae_id: str) -> bytes:
        return self.dir.kem(sae_id, self.cfg.design).pk

    def static_decaps(self, ct: bytes) -> bytes:
        t = _pc()
        try:
            return self.dir.kem(self.id, self.cfg.design).decaps(ct)
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        finally:
            self.ns[KEM] += _pc() - t

    def dh_keygen(self):
        t = _pc()
        out = x25519_keypair()
        self.ns[DH] += _pc() - t
        return out

    def dh(self, sk, peer_pk: bytes) -> bytes:
        t = _pc()
        try:
            return x25519_shared(sk, peer_pk)   # cryptography refuses an all-zero shared secret
        except PEER_ERRORS as e:
            raise HandshakeAbort(f"illegal_parameter: {e}") from e
        finally:
            self.ns[DH] += _pc() - t

    # X25519MLKEM768 as one ephemeral KEM (ML-KEM-768 part first)
    def eph_keygen(self) -> tuple[tuple, bytes]:
        kp = self.kem_keygen()
        x_sk, x_pk = self.dh_keygen()
        return (kp, x_sk), kp.pk + x_pk

    def eph_encaps(self, pk_e: bytes) -> tuple[bytes, bytes]:
        ct, ss = self.kem_encaps(pk_e[:MLKEM768_EK])
        x_sk, x_pk = self.dh_keygen()
        return ct + x_pk, ss + self.dh(x_sk, pk_e[MLKEM768_EK:])

    def eph_decaps(self, sk_e: tuple, ct_e: bytes) -> bytes:
        kp, x_sk = sk_e
        return self.kem_decaps(kp, ct_e[:MLKEM768_CT]) + self.dh(x_sk, ct_e[MLKEM768_CT:])

    # KDF side (key derivation and the hashes that feed it)
    def hmac_prf(self, key: bytes, data: bytes) -> bytes:
        t = _pc()
        out = mac(key, data)
        self.ns[KDF] += _pc() - t
        return out

    def hkdf(self, ikm: bytes, info: bytes, length: int = 32) -> bytes:
        t = _pc()
        out = hkdf(ikm, info, length)
        self.ns[KDF] += _pc() - t
        return out

    def sha3_512(self, data: bytes) -> bytes:
        t = _pc()
        out = hashlib.sha3_512(data).digest()
        self.ns[KDF] += _pc() - t
        return out

    def hash(self, *parts: bytes) -> bytes:
        t = _pc()
        out = th(*parts)
        self.ns[KDF] += _pc() - t
        return out

    # MACs (verification always in constant time)
    def hmac(self, key: bytes, data: bytes) -> bytes:
        t = _pc()
        out = mac(key, data)
        self.ns[MAC] += _pc() - t
        return out

    def hmac_check(self, key: bytes, data: bytes, tag: bytes, why: str) -> None:
        t = _pc()
        ok = hmac.compare_digest(mac(key, data), tag)
        self.ns[MAC] += _pc() - t
        if not ok:
            raise HandshakeAbort(why)

    def poly1305(self, key: bytes, data: bytes) -> bytes:
        t = _pc()
        out = Poly1305.generate_tag(key, data)
        self.ns[MAC] += _pc() - t
        return out

    def poly1305_check(self, key: bytes, data: bytes, tag: bytes, why: str) -> None:
        t = _pc()
        try:
            Poly1305.verify_tag(key, data, tag)
        except InvalidSignature as e:
            raise HandshakeAbort(why) from e
        finally:
            self.ns[MAC] += _pc() - t

    # AEAD (Muckle# only): AES-256-GCM, 96-bit nonce = message counter per key
    def seal(self, key: bytes, n: int, ad: bytes, pt: bytes) -> bytes:
        t = _pc()
        out = AESGCM(key).encrypt(n.to_bytes(12, "big"), pt, ad)
        self.ns[AEAD] += _pc() - t
        return out

    def open(self, key: bytes, n: int, ad: bytes, ct: bytes) -> bytes:
        t = _pc()
        try:
            return AESGCM(key).decrypt(n.to_bytes(12, "big"), ct, ad)
        except InvalidTag as e:
            raise HandshakeAbort(f"bad_record_mac: {ad.decode()}") from e
        finally:
            self.ns[AEAD] += _pc() - t

    # ETSI GS QKD 014 key server
    def master_get_key(self) -> None:
        """Master SAE: Get key for the peer. A failure switches to PQ-only mode."""
        try:
            [(kid, q)] = self.kme.get_key(self.peer, size=self.cfg.qkd_bits)
        except KMEError as e:
            self.mode = "pq"
            self.cause = "empty_pool" if "not enough key material" in str(e) else "kme_error"
            return
        self.kid, self.q = kid.encode(), q

    def slave_get_key(self, kid: bytes) -> None:
        """Slave SAE: Get key with key IDs from the peer (master). A failure ends the handshake."""
        try:
            [(got, q)] = self.kme.get_key_with_ids(self.peer, [kid.decode()])
        except (KMEError, UnicodeDecodeError) as e:
            raise HandshakeAbort(f"kme_error: {e}") from e
        if got != kid.decode():
            raise HandshakeAbort("kme_error: the key server answered with another key ID")
        if len(q) * 8 != self.cfg.qkd_bits:
            raise HandshakeAbort(f"kme_error: key of {len(q) * 8} bits, expected {self.cfg.qkd_bits}")
        self.kid, self.q = kid, q


def bind_fields(kid: bytes, master_id: str, slave_id: str) -> bytes:
    """What binding "on" adds in my extensions (Muckle#+B, Muckle++-style on): key ID, master, slave."""
    return pack(kid, master_id.encode(), slave_id.encode())


# -- driver ----------------------------------------------------------------
def exchange(a: Party, b: Party, edit=None) -> tuple[int, int, int, str]:
    """Run initiator a against responder b until neither has anything to send.
    edit(i, flight) may replace flight i in transit (tests only).
    Returns (bytes initiator->responder, bytes responder->initiator, flights, abort reason)."""
    i2r = r2i = n = 0
    sender, receiver = a, b
    try:
        flight = a.step(None)
        while flight is not None:
            if edit is not None:
                flight = edit(n, flight)
            n += 1
            if sender is a:
                i2r += len(flight)
            else:
                r2i += len(flight)
            flight = receiver.step(flight)
            sender, receiver = receiver, sender
    except HandshakeAbort as e:
        return i2r, r2i, n, str(e)
    return i2r, r2i, n, ""


def run_design(cfg: DesignConfig, initiator_cls, responder_cls, alice_kme: KMEClient | None,
               bob_kme: KMEClient | None, alice_id: str = "SAE_A", bob_id: str = "SAE_B",
               directory: Directory = DIRECTORY) -> Result:
    """One honest run, no attacker, timed like hybrid.run_handshake (Step 11 interval)."""
    directory.prepare(cfg.design, alice_id, bob_id)   # long-term keys exist before the clock starts
    for k in (alice_kme, bob_kme):
        if k:
            k.reset_counters()
    a = initiator_cls(cfg, alice_id, bob_id, alice_kme, directory)
    b = responder_cls(cfg, bob_id, alice_id, bob_kme, directory)
    t0 = _pc()                                     # before any key generation or key-server call
    i2r, r2i, flights, abort = exchange(a, b)
    t1 = _pc()                                     # both session keys derived, or the abort
    master = a if a.master else b
    kmes = [k for k in (alice_kme, bob_kme) if k]
    kme_ns = sum(k.ns for k in kmes)
    parts = [a.ns[i] + b.ns[i] for i in range(len(PARTS))]
    ok = not abort and a.session_key is not None and b.session_key is not None
    return Result(
        protocol=cfg.name, ok=ok, keys_match=ok and a.session_key == b.session_key,
        bytes_i2r=i2r, bytes_r2i=r2i, messages=a.sent + b.sent,
        qkd_bytes=len(master.q) if master.q else 0,
        kme_calls=sum(k.calls for k in kmes), kme_ns=kme_ns, abort=abort, handshake_ns=t1 - t0,
        mode=master.mode, cause=abort.split(":")[0] if abort else master.cause, flights=flights,
        **{f"t_{p}_ns": v for p, v in zip(PARTS, parts)},
        t_other_ns=(t1 - t0) - kme_ns - sum(parts),
    )
# AI-END A-025
