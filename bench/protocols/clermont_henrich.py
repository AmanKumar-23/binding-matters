# AI-BEGIN A-025
"""Clermont and Henrich [@clermont2026best]: the protocol Pi_HAKE of Fig. 3 (p. 13), with the
combiner inputs of Section 4 (pp. 14-15). Alice, the initiator, is the master SAE: she calls
GetKey after checking tau1 and sends qkdKeyId with her second message; Bob fetches the key by ID
and fails if he cannot (Fig. 3).

  Alice: k1, ct1 <- Encaps(pk_b)                                                   -> ct1
  Bob:   pk_e, sk_e <- KGen; k1' <- Decaps(sk_b, ct1); k2, ct2 <- Encaps(pk_a); s = ct1 || ct2
         tau1 <- Tag(k1', pk_e || s || A)                                          <- pk_e, tau1, ct2
  Alice: Vrfy(k1, pk_e || s || A, tau1); k2' <- Decaps(sk_a, ct2); k*, ct* <- Encaps(pk_e)
         kqkd, qkdKeyId <- GetKey; tau2 <- Tag(k2', qkdKeyId || ct* || s || B)      -> ct*, qkdKeyId, tau2
  Bob:   Vrfy tau2; k* <- Decaps(sk_e, ct*); kqkd <- GetKeyById(qkdKeyId), fail if none
  Both:  kh = F(((sigma_KEM, c_KEM), (sigma_QKD, c_QKD)), "KEM-QKD-Hybrid KEX", 512); k1h || k2h = kh
         sigma_KEM = k*, c_KEM = A || pk_a || B || pk_b || pk_e || k1 || k2 || k*
         sigma_QKD = kqkd, c_QKD = A || B || qkdKeyId                              (Section 4)
  Bob:   tau3 <- Tag(k1h, k1 || qkdKeyId || pk_e || tau1 || k2 || tau2)             <- tau3
  Alice: Vrfy tau3. The session key is k2h (256 bits).
Instantiation:
  long-term KEM (pk_a, pk_b): ML-KEM-768, pinned; ephemeral KEM (pk_e): X25519MLKEM768, so X25519
  is in the design. Tag = HMAC-SHA256 (Section 5.1, p. 20). F = SHA3-512 (Section 5.1: SHA3-512 for
  the key combination; Section 4: 512-bit output) over pack(pack(sigma_KEM, c_KEM), pack(sigma_QKD,
  c_QKD), lbl, L): Backendal et al.'s random-oracle KDF in shape, KEM source first (Section 2.4,
  Sigma-map); its exact byte encoding is not reproduced. QKD key: 256 bits (not fixed in the paper).
Binding switch (methodology, Section 2): on = as published. off = qkdKeyId left out of tau2, tau3
and c_QKD, and the SAE IDs A and B left out of c_QKD (c_QKD = ""). The methodology table says "KDF
input", but tau2 and tau3 also carry the key ID, and leaving it there would keep the binding.
Same number of MAC and KDF calls.
PQ-only mode (Alice's GetKey failed; my extension: Fig. 3 says nothing for this case and fails
when GetKeyById returns nothing): m3 = (ct*, tau2) with no key ID, F runs on the KEM input pair
alone (an n-KDF with one source), and tau2 and tau3 carry no key ID.
"""
from __future__ import annotations

from .common import pack
from .framework import EPH_CT, EPH_PK, MLKEM768_CT, Party, split, sizes

LBL = b"KEM-QKD-Hybrid KEX"
L_BITS = 512


def combiner(p: Party, k_star: bytes, c_kem: bytes, master: str, slave: str) -> bytes:
    """kh = F(((sigma_KEM, c_KEM), (sigma_QKD, c_QKD)), lbl, 512), Section 4."""
    sources = [pack(k_star, c_kem)]
    if p.q is not None:
        c_qkd = pack(master.encode(), slave.encode(), p.kid) if p.cfg.bind else b""
        sources.append(pack(p.q, c_qkd))
    return p.sha3_512(pack(*sources, LBL, L_BITS.to_bytes(2, "big")))


def kid_field(p: Party) -> tuple[bytes, ...]:
    """qkdKeyId where tau2 and tau3 carry it: QKD mode with binding on."""
    return (p.kid,) if p.cfg.bind and p.q is not None else ()


class Initiator(Party):                                     # Alice (A): master SAE
    master = True

    def flow(self, _):
        p = self
        a, b = p.id.encode(), p.peer.encode()
        pk_a, pk_b = p.long_term_pk(p.id), p.long_term_pk(p.peer)
        ct1, k1 = p.kem_encaps(pk_b)
        p.sent += 1
        m2 = yield pack(ct1)

        pk_e, tau1, ct2 = split(m2, 3)
        sizes([pk_e, tau1, ct2], EPH_PK, 32, MLKEM768_CT)
        s = pack(ct1, ct2)
        p.hmac_check(k1, pack(pk_e, s, a), tau1, "bad_mac: tau1 does not verify")
        k2 = p.static_decaps(ct2)
        ct_star, k_star = p.eph_encaps(pk_e)
        p.master_get_key()                                  # after tau1: no key wasted on a bad peer
        tau2 = p.hmac(k2, pack(*kid_field(p), ct_star, s, b))
        p.sent += 1
        m4 = yield pack(ct_star, p.kid, tau2) if p.q is not None else pack(ct_star, tau2)

        (tau3,) = split(m4, 1)
        c_kem = pack(a, pk_a, b, pk_b, pk_e, k1, k2, k_star)
        kh = combiner(p, k_star, c_kem, p.id, p.peer)
        p.hmac_check(kh[:32], pack(k1, *kid_field(p), pk_e, tau1, k2, tau2), tau3,
                     "kc_failure: tau3 does not verify")
        p.session_key = kh[32:]                             # k2h


class Responder(Party):                                     # Bob (B): slave SAE
    def flow(self, m1):
        p = self
        a, b = p.peer.encode(), p.id.encode()
        pk_a, pk_b = p.long_term_pk(p.peer), p.long_term_pk(p.id)
        (ct1,) = split(m1, 1)
        sizes([ct1], MLKEM768_CT)
        sk_e, pk_e = p.eph_keygen()
        k1 = p.static_decaps(ct1)
        ct2, k2 = p.kem_encaps(pk_a)
        s = pack(ct1, ct2)
        tau1 = p.hmac(k1, pack(pk_e, s, a))
        p.sent += 1
        m3 = yield pack(pk_e, tau1, ct2)

        f = split(m3, 3, 2)                                 # (ct*, qkdKeyId, tau2) or PQ-only (ct*, tau2)
        if len(f) == 3:
            ct_star, kid, tau2 = f
        else:
            (ct_star, tau2), kid = f, None
            p.mode = "pq"
        sizes([ct_star, tau2], EPH_CT, 32)
        # Vrfy tau2 before anything else; on binding on the key ID is checked here, before the fetch.
        tau2_kid = (kid,) if p.cfg.bind and kid is not None else ()
        p.hmac_check(k2, pack(*tau2_kid, ct_star, s, b), tau2, "bad_mac: tau2 does not verify")
        k_star = p.eph_decaps(sk_e, ct_star)
        if kid is not None:
            p.slave_get_key(kid)
        c_kem = pack(a, pk_a, b, pk_b, pk_e, k1, k2, k_star)
        kh = combiner(p, k_star, c_kem, p.peer, p.id)
        tau3 = p.hmac(kh[:32], pack(k1, *kid_field(p), pk_e, tau1, k2, tau2))
        p.session_key = kh[32:]
        p.sent += 1
        yield pack(tau3)
# AI-END A-025
