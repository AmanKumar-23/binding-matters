# AI-BEGIN A-025
"""Hövelmanns, Planken, Schaffner and Verschoor [@hovelmanns2025qkd] (version of 15 Sep 2025):
the protocol of Fig. 4 (p. 16, Section 3.2) as formalised in Fig. 9 (p. 27, Section 5). Bob, the
responder, is the master SAE: he gets the QKD key and sends its key ID in m2 (Fig. 9, lines 11
and 14); Alice fetches it by ID (line 21) and aborts if she cannot (line 22).

  Alice: (c_b, k_b) <- Encaps_stat(pk_B); (pk_e, sk_e) <- KeyGen_eph(); m1 = (c_b, pk_e)
  Bob:   k_b <- Decaps_stat(sk_B, c_b); (c_a, k_a) <- Encaps_stat(pk_A); (c_e, k_e) <- Encaps_eph(pk_e)
         k_pqc = KDF(k_b, k_a, k_e); (kID, k_qkd) <- QKD-GET-KEY; t = (m1, (c_a, c_e, kID))
         Combine: k_qkd,m || k_qkd,s = k_qkd; k_pqc,m || k_pqc,s = k_pqc; k_sess = k_qkd,s XOR k_pqc,s
                  tau1 = MAC(qkd)_{k_qkd,m}((t, i_I, i_R)); tau2 = MAC(pqc)_{k_pqc,m}((t, tau1, i_I, i_R))
         m2 = (c_a, c_e, kID, tau1, tau2)
  Alice: decapsulates, k_qkd <- QKD-GET-KEY-WITH-ID(kID), recomputes Combine, aborts unless both
         tags match (line 25).
Instantiation:
  Encaps_stat: ML-KEM-768, long-term keys pk_A and pk_B (pinned).
  KEM_eph: X25519MLKEM768, so X25519 is in the design (pk_e = ML-KEM-768 key || X25519 key).
  KDF(k_b, k_a, k_e) = HKDF-SHA256(ikm = pack(k_b, k_a, k_e), info = label, 64 bytes).
  MAC(qkd) and MAC(pqc): Poly1305 under a fresh 32-byte one-time key. Poly1305 is a Wegman-Carter
  MAC, so MAC(qkd) is statistically secure as Section 5 (p. 27) requires; both are canonical.
  l_qkd = 512 bits: k_qkd,m (32 bytes) || k_qkd,s (32 bytes); k_pqc is split the same way.
  i_I, i_R: the initiator's and responder's SAE IDs.
Binding switch (methodology, Section 2): on = as published. off = the key ID and the SAE IDs left
out of both MAC inputs: t = (m1, (c_a, c_e)), tau1 over t, tau2 over (t, tau1). Both MACs stay;
same number of MAC and KDF calls.
PQ-only mode (Bob's Get key failed; the paper defines no fallback): without k_qkd there is no
k_qkd,m, so tau1 and the XOR term go. m2 = (c_a, c_e, tau2), tau2 = MAC(pqc)_{k_pqc,m}((t, i_I, i_R))
(on) or over t (off), with t = (m1, (c_a, c_e)), and k_sess = k_pqc,s: the triple-KEM part of
Section 3.2 on its own.
"""
from __future__ import annotations

from .common import pack, xor
from .framework import EPH_CT, EPH_PK, MLKEM768_CT, Party, split, sizes

KDF_LABEL = b"Hovelmanns et al. Fig. 4: k_pqc"
TAG = 16


def kdf(p: Party, k_b: bytes, k_a: bytes, k_e: bytes) -> bytes:
    return p.hkdf(pack(k_b, k_a, k_e), KDF_LABEL, 64)


def transcript(p: Party, m1: bytes, c_a: bytes, c_e: bytes) -> bytes:
    if p.cfg.bind and p.q is not None:
        return pack(m1, c_a, c_e, p.kid)                    # Fig. 9, line 12
    return pack(m1, c_a, c_e)


def ids(p: Party, i_i: str, i_r: str) -> tuple[bytes, ...]:
    return (i_i.encode(), i_r.encode()) if p.cfg.bind else ()


class Initiator(Party):                                     # Alice: slave SAE
    def flow(self, _):
        p = self
        c_b, k_b = p.kem_encaps(p.long_term_pk(p.peer))       # Encaps_stat(pk_B)
        sk_e, pk_e = p.eph_keygen()                         # KeyGen_eph
        m1 = pack(c_b, pk_e)
        p.sent += 1
        m2 = yield m1

        f = split(m2, 5, 3)
        if len(f) == 5:
            c_a, c_e, kid, tau1, tau2 = f
            sizes(f, MLKEM768_CT, EPH_CT, None, TAG, TAG)
        else:
            (c_a, c_e, tau2), kid, tau1 = f, None, None
            sizes(f, MLKEM768_CT, EPH_CT, TAG)
            p.mode = "pq"
        k_a = p.static_decaps(c_a)                          # line 18
        k_e = p.eph_decaps(sk_e, c_e)                       # line 19
        k_pqc = kdf(p, k_b, k_a, k_e)                       # line 20
        if kid is not None:
            p.slave_get_key(kid)                            # lines 21-22
        t = transcript(p, m1, c_a, c_e)                     # line 23
        who = ids(p, p.id, p.peer)
        if p.q is None:
            p.poly1305_check(k_pqc[:32], pack(t, *who), tau2, "bad_mac: tau2 does not verify")
            p.session_key = k_pqc[32:]
            return
        p.poly1305_check(p.q[:32], pack(t, *who), tau1, "bad_mac: tau1 does not verify")   # line 25
        p.poly1305_check(k_pqc[:32], pack(t, tau1, *who), tau2, "bad_mac: tau2 does not verify")
        p.session_key = xor(p.q[32:], k_pqc[32:])


class Responder(Party):                                     # Bob: master SAE
    master = True

    def flow(self, m1):
        p = self
        c_b, pk_e = split(m1, 2)                            # line 06
        sizes([c_b, pk_e], MLKEM768_CT, EPH_PK)
        k_b = p.static_decaps(c_b)                          # line 07
        c_a, k_a = p.kem_encaps(p.long_term_pk(p.peer))       # line 08
        c_e, k_e = p.eph_encaps(pk_e)                       # line 09
        k_pqc = kdf(p, k_b, k_a, k_e)                       # line 10
        p.master_get_key()                                  # line 11
        t = transcript(p, m1, c_a, c_e)                     # line 12
        who = ids(p, p.peer, p.id)
        if p.q is None:                                     # PQ-only mode
            tau2 = p.poly1305(k_pqc[:32], pack(t, *who))
            p.session_key = k_pqc[32:]
            m2 = pack(c_a, c_e, tau2)
        else:                                               # Combine, lines 27-32
            tau1 = p.poly1305(p.q[:32], pack(t, *who))
            tau2 = p.poly1305(k_pqc[:32], pack(t, tau1, *who))
            p.session_key = xor(p.q[32:], k_pqc[32:])
            m2 = pack(c_a, c_e, p.kid, tau1, tau2)          # line 14
        p.sent += 1
        yield m2
# AI-END A-025
