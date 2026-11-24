# AI-BEGIN A-025
"""Muckle++-style handshake: Muckle++ [@garms2024experimental], Fig. 2 (p. 4) and Section 2.1
(pp. 2-3), pre-shared-key branch, adapted to ETSI GS QKD 014 key delivery. This is NOT the
published protocol; the adaptations are listed below and in DESIGNS.md.

From the paper (Fig. 2; Table 1, p. 5, for the primitives):
  m0 = (header_A, qpk_A, cpk_A), tau0 = IMAC(mkey_A, m0), mkey_A = QPRF(QPRF(SecState, PSK), label_A)
  (cpk_B, k) <- KEM.Encaps(cpk_A);  (qpk_B, qsk) <- PQ-KEM.Encaps(qpk_A)
  m1 = (header_B, qpk_B, cpk_B),  tau1 = IMAC(mkey_B, m1)
  ck = PRF(k, label_ck);  qk = PRF(qsk, label_qk)
  k0 = PRF(qk, m0 || m1);  k1 = PRF(ck, k0);  k2 = QPRF(qkm[ind], k1);  k3 = QPRF(SecState, k2)
  SecState', sk_A, sk_B = QPRF(k3, m0 || m1 || ctr)
  KEM = X25519 (Curve25519 ECDH); PQ-KEM = ML-KEM-768 (the standardised Kyber, k = 3);
  PRF(k, x) = HKDF-SHA256(ikm = k, info = x), 256-bit keys.
Adaptations (mine):
  - QPRF = PRF. The paper's QPRF XORs further QKD key material into the HKDF output, and its
    IMAC is Poly1305-AES combined with QKD key material (Supporting Information, Notes S1 and S4,
    which I do not have). Here a handshake takes exactly one 256-bit QKD key, used as qkm[ind].
  - IMAC = HMAC-SHA256 under mkey (computational, not information-theoretic).
  - qkm[ind]: the shared key array becomes ETSI 014 key delivery. The initiator is the master: it
    gets the key and sends the key ID with (m0, tau0); in the paper ind is implicit.
  - header_X = pack("X25519+ML-KEM-768", SAE ID of X) (the paper: KEM types and the sender's
    identifier); the label strings are mine.
  - Every handshake is a first session: SecState = 0 (32 zero bytes) and ctr = 0 (p. 3); SecState'
    and ctr + 1 are derived but not kept. Session key: sk_A || sk_B.
Binding switch (methodology, Section 2):
  off  "index only": the key ID only selects the key; it is sent next to (m0, tau0) and is in no
       MAC or PRF input.
  on   the key ID and the master and slave SAE IDs join the QKM KDF input:
       k2 = QPRF(qkm[ind], k1 || pack(kID, master, slave)). Same number of PRF calls.
PQ-only mode: Fig. 2's caption, "In the absence of QKD hardware, a standard PRF replaces the QPRF":
k2 = PRF("", k1) (no QKD key; empty key as in Muckle#), and no key-ID field.
"""
from __future__ import annotations

from .common import HandshakeAbort, pack
from .framework import MLKEM768_CT, MLKEM768_EK, X25519_LEN, Party, bind_fields, split, sizes

KEM_TYPES = b"X25519+ML-KEM-768"
LABEL_A, LABEL_B = b"Muckle++ label A", b"Muckle++ label B"
LABEL_CK, LABEL_QK = b"Muckle++ label ck", b"Muckle++ label qk"
SECSTATE0 = bytes(32)        # "the secret state SecState (initially set to 0)", p. 3
CTR0 = (0).to_bytes(8, "big")


def header(sae_id: str) -> bytes:
    return pack(KEM_TYPES, sae_id.encode())


def mkey(p: Party, label: bytes) -> bytes:
    return p.hkdf(p.hkdf(SECSTATE0, p.dir.psk(p.id, p.peer, p.cfg.design)), label)   # QPRF(QPRF(SecState, PSK), label)


def parse(m: bytes, sender: str, ct_len: int) -> list[bytes]:
    hdr, qpk, cpk = split(m, 3)
    sizes([qpk, cpk], ct_len, X25519_LEN)
    if hdr != header(sender):
        raise HandshakeAbort("illegal_parameter: header names another party or other KEMs")
    return [qpk, cpk]


def session_keys(p: Party, m0: bytes, m1: bytes, k: bytes, qsk: bytes, master: str, slave: str) -> bytes:
    ck = p.hkdf(k, LABEL_CK)
    qk = p.hkdf(qsk, LABEL_QK)
    k0 = p.hkdf(qk, pack(m0, m1))                                       # QRA KDF
    k1 = p.hkdf(ck, k0)                                                 # CLASS KDF
    if p.q is None:
        k2 = p.hkdf(b"", k1)                                            # PQ-only: PRF, no QKD key
    elif p.cfg.bind:
        k2 = p.hkdf(p.q, k1 + bind_fields(p.kid, master, slave))        # QKM KDF, binding on
    else:
        k2 = p.hkdf(p.q, k1)                                            # QKM KDF, index only
    k3 = p.hkdf(SECSTATE0, k2)                                          # PCS KDF
    out = p.hkdf(k3, pack(m0, m1, CTR0), 96)
    p.next_secstate = out[:32]
    return out[32:]                                                     # sk_A || sk_B


class Initiator(Party):
    master = True

    def flow(self, _):
        p = self
        p.master_get_key()
        csk_a, cpk_a = p.dh_keygen()                                    # KEM.KeyGen
        kp = p.kem_keygen()                                             # PQ-KEM.KeyGen
        m0 = pack(header(p.id), kp.pk, cpk_a)
        tau0 = p.hmac(mkey(p, LABEL_A), m0)
        p.sent += 1
        f1 = yield pack(m0, tau0, p.kid) if p.q is not None else pack(m0, tau0)

        m1, tau1 = split(f1, 2)
        p.hmac_check(mkey(p, LABEL_B), m1, tau1, "bad_mac: tau1 does not verify")
        qpk_b, cpk_b = parse(m1, p.peer, MLKEM768_CT)
        k = p.dh(csk_a, cpk_b)                                          # KEM.Decaps(csk_A, cpk_B)
        qsk = p.kem_decaps(kp, qpk_b)                                   # PQ-KEM.Decaps(qsk_A, qpk_B)
        p.session_key = session_keys(p, m0, m1, k, qsk, p.id, p.peer)


class Responder(Party):
    def flow(self, f0):
        p = self
        f = split(f0, 2, 3)                                             # (m0, tau0[, key ID])
        m0, tau0 = f[0], f[1]
        p.hmac_check(mkey(p, LABEL_A), m0, tau0, "bad_mac: tau0 does not verify")
        qpk_a, cpk_a = parse(m0, p.peer, MLKEM768_EK)
        sk, cpk_b = p.dh_keygen()                                       # (cpk_B, k) <- KEM.Encaps(cpk_A)
        k = p.dh(sk, cpk_a)
        qpk_b, qsk = p.kem_encaps(qpk_a)                                # (qpk_B, qsk) <- PQ-KEM.Encaps(qpk_A)
        m1 = pack(header(p.id), qpk_b, cpk_b)
        tau1 = p.hmac(mkey(p, LABEL_B), m1)
        if len(f) == 3:
            p.slave_get_key(f[2])                                       # after tau0 and the KEM work
        else:
            p.mode = "pq"
        p.session_key = session_keys(p, m0, m1, k, qsk, p.peer, p.id)
        p.sent += 1
        yield pack(m1, tau1)
# AI-END A-025
