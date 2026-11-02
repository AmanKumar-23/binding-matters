<!-- AI-BEGIN A-003 -->
<!-- AI draft for Step 4. Reference only: write your own version in design/01-problem.md. -->

# Identification of Research Problem

**Background.** Hybrid key exchange combines quantum key distribution (QKD) with classical and post-quantum cryptography (PQC) so that the session key stays secret while any one component holds. Such handshakes range from the Muckle family (Muckle [1], Muckle+ [2], Muckle++ [3], Muckle# [4], VMuckle [5]) to newer designs by Hövelmanns et al. [6], Clermont and Henrich [7] and HDKEM [8]. Applications obtain QKD keys from a key management entity through ETSI GS QKD 014 [9]: the initiator's *Get key* call returns a key and a key identifier (key ID), and the peer passes that ID to *Get key with key IDs* to fetch the same key. The key ID must therefore travel inside the handshake, and the standard leaves how it travels out of scope [6].

**Binding the key ID.** A handshake binds the key ID when the ID is authenticated as part of the session, for example in the transcript covered by a MAC or as a key-derivation input, so that both parties agree on which QKD key was used and no other session can use it. Hövelmanns et al. show why this matters [6]. In their dependent-key attack on an XOR-combined design, an adversary swaps the two key IDs Bob intended for two sessions; Alice's session is left without a partner, so revealing three other session keys and XOR-ing them yields Alice's key. They fix this by including the key ID in the transcript, prove a new protocol secure in a CK+-style model with an ETSI-014-like QKD oracle, and report gaps in the analyses of Muckle, Muckle+, Muckle++ and Muckle# [6].

**What is missing.** Formal analysis covers only parts of this picture: the ETSI QKD key-delivery protocol on its own in ProVerif [10] and Tamarin [11], and the classical control of QKD protocols in Tamarin [12]. The hybrid handshakes have pen-and-paper proofs, each in its own model [1]–[8]. To my knowledge, as of the novelty check of 2 November 2026, no work compares the published hybrid QKD–PQC handshakes in one automated tool against a common adversary who can leak, override and reuse ETSI GS QKD 014 key IDs; a 2026 survey lists formal verification of hybrid handshakes as an open problem [13]. Measurements share the gap. Garms et al. report about one hybrid key per second but no per-handshake latency, message sizes or baseline [3]; Clermont and Henrich benchmark only their own protocol [7]; Buruaga et al. compare key-source combinations on real QKD hardware [14]; Hernandez-Hernandez et al. compare IKEv2 configurations [15]. None measures the published handshakes under the same conditions, with the QKD key used per session and the behaviour as the key pool runs low.

**Why it matters now.** ETSI TS 104 146, published in August 2026, standardises a VMuckle-based authenticated hybrid key establishment that fetches QKD keys through the GS QKD 014 calls above and requires that each key ID "shall be only used once" [16]. Meanwhile, the NSA does not recommend QKD for National Security Systems "unless the limitations below are overcome", including its lack of source authentication [17], and the UK NCSC "will not support the use of QKD for government or military applications" and says QKD "must be combined with other cryptographic services" [18]. Where QKD is deployed, it is therefore likely to sit inside a hybrid handshake with post-quantum authentication, which is exactly where key-ID handling decides whether the hybrid guarantee survives.

**Problem statement.** Published hybrid QKD–PQC handshakes treat the GS QKD 014 key ID differently: in the transcript [6], in authentication and key derivation [8], or through a single-use rule [16]. These choices have not been checked side by side by an automated tool or measured under the same conditions. This project asks:

1. Which published handshakes keep secrecy, agreement and forward secrecy, and resist key-ID confusion, dependent-key and downgrade attacks, when the adversary controls key IDs?
2. What is the smallest key-ID binding rule under which all of these properties hold?
3. What does each handshake cost in latency, bytes on the wire and QKD key per session, and how does it behave as the key pool runs low, compared with an X25519 + ML-KEM-768 baseline?

## References

[1] B. Dowling, T. B. Hansen, and K. G. Paterson, "Many a mickle makes a muckle: A framework for provably quantum-secure hybrid key exchange," in *Post-Quantum Cryptography (PQCrypto 2020)*, LNCS, vol. 12100. Springer, 2020, pp. 483–502, doi: 10.1007/978-3-030-44223-1_26.

[2] S. Bruckner, S. Ramacher, and C. Striecks, "Muckle+: End-to-end hybrid authenticated key exchanges," in *Post-Quantum Cryptography (PQCrypto 2023)*. Springer, 2023, doi: 10.1007/978-3-031-40003-2_22.

[3] L. Garms, T. K. Paraïso, N. Hanley, A. Khalid, C. Rafferty, J. Grant, J. Newman, A. J. Shields, C. Cid, and M. O'Neill, "Experimental integration of quantum key distribution and post-quantum cryptography in a hybrid quantum-safe cryptosystem," *Adv. Quantum Technol.*, vol. 7, no. 4, Art. no. 2300304, 2024, doi: 10.1002/qute.202300304.

[4] C. Battarbee, C. Striecks, L. Perret, S. Ramacher, and K. Verhaeghe, "Quantum-safe hybrid key exchanges with KEM-based authentication," *EPJ Quantum Technol.*, vol. 12, 2025, doi: 10.1140/epjqt/s40507-025-00425-3.

[5] J. S. Buruaga, A. Bugler, J. P. Brito, V. Martin, and C. Striecks, "Versatile quantum-safe hybrid key exchange and its application to MACsec," *EPJ Quantum Technol.*, vol. 12, 2025, doi: 10.1140/epjqt/s40507-025-00382-x.

[6] K. Hövelmanns, D. Planken, C. Schaffner, and S. Verschoor, "QKD oracles for authenticated key exchange," IACR Cryptology ePrint Archive, Paper 2025/1671, 2025 (arXiv:2509.12478).

[7] S. Clermont and J. Henrich, "The best of both worlds: Hybrid authenticated key exchange for QKD(N) without signatures," IACR Cryptology ePrint Archive, Paper 2026/1231, 2026.

[8] K. H. Shakib, M. A. Hafeez, and A. Munir, "HDKEM: Authentication allocation for deniable hybrid key exchange," arXiv:2610.16100, 2026.

[9] ETSI, "Quantum Key Distribution (QKD); Protocol and data format of REST-based key delivery API," ETSI GS QKD 014 V1.1.1, Feb. 2019.

[10] T. Prévost, B. Martin, and O. Alibart, "Formal verification of the ETSI proposal on a standard QKD protocol," presented at GTMFS 2024, Saint-Pierre-d'Oléron, France, Apr. 2024, HAL: hal-04624766.

[11] G. Grigolo, "Formal security verification of key delivery protocols in quantum key distribution networks: An overview of the security and soundness of the ETSI GS QKD 014 key delivery protocol standard," B.Sc. (Hons) dissertation, Dept. Comput. Sci., Univ. of Malta, 2025.

[12] A. H. Malik, R. H. Anwar, and M. T. Raza, "Beyond the quantum promise: A security analysis of classical control in quantum key distribution," arXiv:2608.07626, 2026.

[13] M. Alotaibi, N. Fetais, and S. Al-Kuwari, "Combining post-quantum cryptography and quantum key distribution: Taxonomy, constructions, proofs, standards, deployments and open problems," arXiv:2610.19039, 2026.

[14] J. S. Buruaga, J. P. Brito, and V. Martin, "Benchmarking hybrid quantum-safe cryptography over real-world infrastructures," *EPJ Quantum Technol.*, vol. 13, Art. no. 75, 2026, doi: 10.1140/epjqt/s40507-026-00521-y.

[15] J. C. Hernandez-Hernandez, F. Vista, H. G. Abreha, I. Bedhief, S. Koudia, and S. Chatzinotas, "Sentinel-based failover for QKD-augmented IPsec tunnels," arXiv:2609.01121, 2026.

[16] ETSI, "Cyber Security (CYBER); Quantum-Safe Cryptography (QSC); Authenticated quantum safe hybrid key establishment," ETSI TS 104 146 V1.1.1, Aug. 2026.

[17] National Security Agency, "Quantum key distribution (QKD) and quantum cryptography (QC)." Accessed: Nov. 2, 2026. [Online]. Available: https://www.nsa.gov/Cybersecurity/Quantum-Key-Distribution-QKD-and-Quantum-Cryptography-QC/

[18] National Cyber Security Centre, "Quantum networking technologies," white paper, v1.0, Aug. 5, 2025. [Online]. Available: https://www.ncsc.gov.uk/whitepaper/quantum-networking-technologies
<!-- AI-END A-003 -->
