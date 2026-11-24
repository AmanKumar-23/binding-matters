# AI-BEGIN A-025
"""Muckle# [@battarbee2025quantumsafe]: one stage of Fig. 1 (p. 13, Section 3), with the key ID
carried as Section 4 (p. 23) describes: the initiator gets the QKD key over ETSI GS QKD 014 and
sends its key ID in the first message; the responder fetches the key by that ID.

Instantiation (the paper fixes the message flow and key schedule, not the primitives):
  KEM_c  X25519 as a KEM: c_c is the responder's ephemeral X25519 key, ss_c the X25519 secret
  KEM_pq ML-KEM-768, ephemeral;  KEM_s ML-KEM-768, long-term keys pk_I and pk_R
  F(k, l || c) = HMAC-SHA256(k, pack(l, c))       labels l0..l18: Table 2 (p. 12)
  H = SHA-256 over the length-prefixed messages   contexts H0..H5: Table 1 (p. 12)
  MAC = HMAC-SHA256
  {x}_k = AES-256-GCM under k, nonce = number of earlier messages under k, associated data
          "Message i" (Section 3, p. 14, gives "Message 3" for m3)
  cert_X = pack("cert", pid_X, pk_X), checked against the pinned key (no CA signature)
Session key: IATS || RATS. Each handshake is a first stage: SecState = "" (its initial value,
p. 12); the next SecState is derived, so its cost is measured, but not kept.

Binding switch (methodology, Section 2):
  off  as published. The key ID travels in the first flight next to m1, not inside it, so it is
       in no hash, KDF or MAC input. Fig. 1 has no key ID, and Section 4 says only that the ID
       "needs to be included in the initial message".
  on   "Muckle#+B", my extension and NOT the published protocol: k2 = F(k_q, l4 || k1 || kID ||
       master SAE ID || slave SAE ID). Same number of F calls as off.
PQ-only mode (the master's Get key failed): the paper's rule for an absent input, the empty string
(Section 3, p. 12: missing pk_c, sk_c and ss_c are set to empty strings), so k_q = "" and the first
flight has no key-ID field.
"""
from __future__ import annotations

import os

from .common import HandshakeAbort, pack
from .framework import MLKEM768_CT, MLKEM768_EK, X25519_LEN, Party, split, sizes

# Table 2 (p. 12), by index; Fig. 1 uses them as given below (see IHTS, RHTS and dHS).
L = [b"derive k c", b"derive k pq", b"first ck", b"second ck", b"third ck", b"fourth ck",
     b"i hs traffic", b"r hs traffic", b"hs derived", b"first ak", b"i ahs traffic",
     b"r ahs traffic", b"ahs derived", b"second ak", b"derive i fk", b"derive r fk",
     b"i app traffic", b"r app traffic", b"secstate"]
SECSTATE0 = b""            # "SecState (which is initially set to an empty string)", p. 12
NONCE_LEN = 32             # n_I, n_R: at least 128 bits (p. 12); 256 here


def F(p: Party, key: bytes, label: int, *ctx: bytes) -> bytes:
    return p.hmac_prf(key, pack(L[label], *ctx))


def cert(sae_id: str, pk: bytes) -> bytes:
    return pack(b"cert", sae_id.encode(), pk)


def check_cert(p: Party, data: bytes, expected: str) -> bytes:
    """Stand-in for 'Verify cert[pk]': the certificate must name the intended partner and carry
    its pinned long-term key."""
    f = split(data, 3)
    if f[0] != b"cert" or f[1] != expected.encode() or f[2] != p.long_term_pk(expected):
        raise HandshakeAbort("bad_certificate: not the intended partner's pinned key")
    return f[2]


def handshake_keys(p: Party, ss_c: bytes, ss_pq: bytes, h1: bytes, master: str, slave: str):
    """Fig. 1 from k_c to dHS. k_q is p.q, or "" in PQ-only mode."""
    h0 = p.hash()                                           # H0 = H("")
    k_c = F(p, ss_c, 0, h1)
    k_pq = F(p, ss_pq, 1, h1)
    k0 = F(p, k_pq, 2, h1)
    k1 = F(p, k_c, 3, k0)
    if p.cfg.bind and p.q is not None:                      # Muckle#+B
        k2 = F(p, p.q, 4, k1, p.kid, master.encode(), slave.encode())
    else:
        k2 = F(p, p.q if p.q is not None else b"", 4, k1)
    k3 = F(p, SECSTATE0, 5, k2)
    # Fig. 1 writes IHTS with l7, RHTS with l8 and dHS with l6, while Table 2 names l6 "i hs
    # traffic", l7 "r hs traffic" and l8 "hs derived". The figure is followed; the labels stay
    # distinct, which is all the paper asks of them (Table 2 caption).
    ihts = F(p, k3, 7, h1)
    rhts = F(p, k3, 8, h1)
    dhs = F(p, k3, 6, h0)
    return ihts, rhts, dhs, h0


def auth_keys(p: Party, dhs: bytes, ss_i: bytes, h0: bytes, h2: bytes):
    ahs = F(p, dhs, 9, ss_i)
    return F(p, ahs, 10, h2), F(p, ahs, 11, h2), F(p, ahs, 12, h0)   # IAHTS, RAHTS, dAHS


class Initiator(Party):
    master = True                                           # Section 4: gets the key, sends the ID

    def flow(self, _):
        p = self
        p.master_get_key()
        n_i = os.urandom(NONCE_LEN)
        sk_c, pk_c = p.dh_keygen()                          # KEM_c.KGen
        kp = p.kem_keygen()                                 # KEM_pq.KGen
        m1 = pack(pk_c, kp.pk, n_i)
        p.sent += 1
        f2 = yield pack(m1, p.kid) if p.q is not None else pack(m1)

        m2, m3 = split(f2, 2)
        c_c, c_pq, n_r = split(m2, 3)
        sizes([c_c, c_pq, n_r], X25519_LEN, MLKEM768_CT, NONCE_LEN)
        ss_c = p.dh(sk_c, c_c)                              # KEM_c.Dec
        ss_pq = p.kem_decaps(kp, c_pq)                      # KEM_pq.Dec
        h1 = p.hash(m1, m2)
        ihts, rhts, dhs, h0 = handshake_keys(p, ss_c, ss_pq, h1, p.id, p.peer)
        pk_r = check_cert(p, p.open(rhts, 0, b"Message 3", m3), p.peer)
        c_i, ss_i = p.kem_encaps(pk_r)                      # KEM_s.Enc(pk_R)
        m4 = p.seal(ihts, 0, b"Message 4", c_i)
        h2 = p.hash(m1, m2, m3, m4)
        iahts, rahts, dahs = auth_keys(p, dhs, ss_i, h0, h2)
        m5 = p.seal(iahts, 0, b"Message 5", cert(p.id, p.long_term_pk(p.id)))
        p.sent += 2
        f4 = yield pack(m4, m5)

        (m6,) = split(f4, 1)
        c_r = p.open(rahts, 0, b"Message 6", m6)
        sizes([c_r], MLKEM768_CT)
        ss_r = p.static_decaps(c_r)                         # KEM_s.Dec(sk_I, c_R)
        ms = F(p, dahs, 13, ss_r)
        h3 = p.hash(m1, m2, m3, m4, m5, m6)
        fk_i, fk_r = F(p, ms, 14, h3), F(p, ms, 15, h3)
        m7 = p.seal(iahts, 1, b"Message 7", p.hmac(fk_i, h3))   # IF = MAC.Auth(fk_I, H3)
        h4 = p.hash(m1, m2, m3, m4, m5, m6, m7)
        iats = F(p, ms, 16, h4)
        p.sent += 1
        f6 = yield pack(m7)

        (m8,) = split(f6, 1)
        rf = p.open(rahts, 1, b"Message 8", m8)
        p.hmac_check(fk_r, h4, rf, "kc_failure: RF does not verify")
        h5 = p.hash(m1, m2, m3, m4, m5, m6, m7, m8)
        rats = F(p, dahs, 17, h5)                           # Fig. 1: RATS from dAHS, not MS
        p.next_secstate = F(p, ms, 18, h5)
        p.session_key = iats + rats


class Responder(Party):
    def flow(self, f1):
        p = self
        f = split(f1, 1, 2)                                 # (m1) in PQ-only mode, else (m1, kID)
        m1 = f[0]
        pk_c, pk_pq, n_i = split(m1, 3)
        sizes([pk_c, pk_pq, n_i], X25519_LEN, MLKEM768_EK, NONCE_LEN)
        n_r = os.urandom(NONCE_LEN)
        sk, c_c = p.dh_keygen()                             # KEM_c.Enc(pk_c): ephemeral key and
        ss_c = p.dh(sk, pk_c)                               # X25519 secret
        c_pq, ss_pq = p.kem_encaps(pk_pq)                   # KEM_pq.Enc(pk_pq)
        m2 = pack(c_c, c_pq, n_r)
        h1 = p.hash(m1, m2)
        if len(f) == 2:
            p.slave_get_key(f[1])                           # after the KEM work, before k2
        else:
            p.mode = "pq"
        ihts, rhts, dhs, h0 = handshake_keys(p, ss_c, ss_pq, h1, p.peer, p.id)
        m3 = p.seal(rhts, 0, b"Message 3", cert(p.id, p.long_term_pk(p.id)))
        p.sent += 2
        f3 = yield pack(m2, m3)

        m4, m5 = split(f3, 2)
        c_i = p.open(ihts, 0, b"Message 4", m4)
        sizes([c_i], MLKEM768_CT)
        ss_i = p.static_decaps(c_i)                         # KEM_s.Dec(sk_R, c_I)
        h2 = p.hash(m1, m2, m3, m4)
        iahts, rahts, dahs = auth_keys(p, dhs, ss_i, h0, h2)
        pk_i = check_cert(p, p.open(iahts, 0, b"Message 5", m5), p.peer)
        # Fig. 1 writes KEM_s.Enc(pk_R) here; the initiator decapsulates with sk_I, so pk_I is meant.
        c_r, ss_r = p.kem_encaps(pk_i)
        m6 = p.seal(rahts, 0, b"Message 6", c_r)
        ms = F(p, dahs, 13, ss_r)
        h3 = p.hash(m1, m2, m3, m4, m5, m6)
        fk_i, fk_r = F(p, ms, 14, h3), F(p, ms, 15, h3)
        p.sent += 1
        f5 = yield pack(m6)

        (m7,) = split(f5, 1)
        p.hmac_check(fk_i, h3, p.open(iahts, 1, b"Message 7", m7), "kc_failure: IF does not verify")
        h4 = p.hash(m1, m2, m3, m4, m5, m6, m7)
        iats = F(p, ms, 16, h4)
        m8 = p.seal(rahts, 1, b"Message 8", p.hmac(fk_r, h4))   # RF = MAC.Auth(fk_R, H4)
        h5 = p.hash(m1, m2, m3, m4, m5, m6, m7, m8)
        rats = F(p, dahs, 17, h5)
        p.next_secstate = F(p, ms, 18, h5)
        p.session_key = iats + rats
        p.sent += 1
        yield pack(m8)
# AI-END A-025
