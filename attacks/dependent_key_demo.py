# AI-BEGIN A-013
"""Reproduces the dependent-key attack of Hovelmanns, Planken, Schaffner and
Verschoor (ePrint 2025/1671, Section 3.3, Fig. 5) against a running
implementation, then reruns it against the key-ID-bound variants.

Setting: Alice (master SAE) opens two sessions s1, s2 with Bob (slave SAE).
Each first message carries the ETSI 014 key_ID of a fresh QKD key.
Mallory swaps the two key_IDs in transit. Bob's sessions t1, t2 therefore
use the other session's QKD key, and no party's transcript matches its peer's,
so a key-exchange security game lets the adversary reveal those session keys.

With the XOR combiner (session key = KDF(KEM secrets) XOR QKD key):
    kA1 = K1 ^ Q1    kA2 = K2 ^ Q2    kB1 = K1 ^ Q2    kB2 = K2 ^ Q1
so the target key is recovered from three revealed keys:
    kA1 = kA2 ^ kB1 ^ kB2

Run:  python -m attacks.dependent_key_demo
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from bench.kme.client import KMEClient
from bench.kme.server import KMEConfig, create_app
from bench.protocols.common import HandshakeAbort, pack, unpack, xor
from bench.protocols.hybrid import PROTOCOLS, Initiator, Responder


def run_attack(name: str) -> dict:
    cfg = PROTOCOLS[name]
    http = TestClient(create_app(KMEConfig()))
    alice_kme, bob_kme = KMEClient("SAE_A", http=http), KMEClient("SAE_B", http=http)

    s1, s2 = (Initiator(cfg, "SAE_A", "SAE_B", alice_kme) for _ in range(2))
    t1, t2 = (Responder(cfg, "SAE_B", "SAE_A", bob_kme) for _ in range(2))

    m1a, m1b = s1.start(), s2.start()
    fa, fb = unpack(m1a), unpack(m1b)
    # Mallory swaps the key_ID fields and forwards everything else unchanged.
    m1a_forged = pack(fa[0], fa[1], fb[2])
    m1b_forged = pack(fb[0], fb[1], fa[2])

    out = {"protocol": name, "aborted": "", "completed": False,
           "silent_mismatch": False, "target_key_recovered": False}
    try:
        m2a, m2b = t1.respond(m1a_forged), t2.respond(m1b_forged)
        m3a, m3b = s1.finish(m2a), s2.finish(m2b)
        if m3a is not None:
            t1.finish(m3a)
            t2.finish(m3b)
    except HandshakeAbort as e:
        out["aborted"] = str(e)
        return out

    out["completed"] = True
    kA1, kA2, kB1, kB2 = s1.session_key, s2.session_key, t1.session_key, t2.session_key
    out["silent_mismatch"] = kA1 != kB1 or kA2 != kB2
    guess = xor(xor(kA2, kB1), kB2)            # uses only the three revealed keys
    out["target_key_recovered"] = guess == kA1
    out["target_key"] = kA1.hex()
    out["attacker_guess"] = guess.hex()
    return out


def main() -> None:
    print("Dependent-key attack (Hovelmanns et al., ePrint 2025/1671, Fig. 5)")
    print("Mallory swaps the key_IDs of two sessions, reveals 3 non-matching session keys,")
    print("and tries to compute the 4th: kA1 = kA2 XOR kB1 XOR kB2\n")
    rows = [run_attack(n) for n in ["xor_fig5", "unbound", "bound", "bound_kc"]]
    print(f"{'protocol':<10} {'completed':<10} {'keys silently differ':<21} {'target key recovered':<21} aborted")
    for r in rows:
        print(f"{r['protocol']:<10} {str(r['completed']):<10} {str(r['silent_mismatch']):<21} "
              f"{str(r['target_key_recovered']):<21} {'yes' if r['aborted'] else 'no'}")
    x = rows[0]
    print(f"\nxor_fig5 target key  : {x['target_key']}")
    print(f"xor_fig5 attacker key: {x['attacker_guess']}")


if __name__ == "__main__":
    main()
# AI-END A-013
