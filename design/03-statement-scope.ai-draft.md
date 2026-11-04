<!-- AI-BEGIN A-010 -->
<!-- AI draft for Step 9 (logged as A-010). If any of this text goes into the report, declare it as AI-assisted. -->
<!-- Citations are Better BibTeX keys from lit/references.bib. -->

# Problem Statement and Scope

## Terms

- **Key ID.** ETSI GS QKD 014 returns an identifier with each QKD key. The initiator gets the key and its ID from the key server, and the responder hands the same ID back to the server to receive the same key [@etsi2019quantum].
- **Binding.** A handshake binds the key ID when the ID is authenticated as part of the session (inside a MAC, as a key-derivation input, or in a confirmed transcript), so that both sides agree on which QKD key they used.
- **Oracle powers.** In my model the attacker can make the key server *leak* a key, *override* the key it delivers, or *reuse* a key it should have deleted.
- **Key-ID confusion.** Two honest sessions finish with the same session key but different key IDs, or with the same key ID but different keys.

## Problem statement

Hybrid key exchanges that mix quantum key distribution (QKD) with classical and post-quantum cryptography usually get their QKD key from a key server through ETSI GS QKD 014 [@etsi2019quantum]. The initiator receives a key and its key ID, and the responder can fetch the same key only if that ID reaches it during the handshake, a step the standard leaves to the protocol [@hovelmanns2025qkd]. Published designs take this step in different ways: Muckle# and VMuckle keep no key ID in their transcript [@battarbee2025quantumsafe; @buruaga2025versatile], Hövelmanns et al. protect the session with two one-time MACs [@hovelmanns2025qkd], Clermont and Henrich feed the QKD key into a multi-input key derivation [@clermont2026best], HDKEM binds the ID into authentication and key derivation [@shakib2026hdkem], and ETSI TS 104 146 forbids using a key ID twice [@etsi2026cybera]. The choice is not cosmetic. Hövelmanns et al. show that when IDs travel unbound and the keys are XOR-ed, an adversary who swaps two IDs can work out a session key from three other revealed keys, yet their own protocol still XORs the key material behind its MACs [@hovelmanns2025qkd]. Each design is proved in its own model [@dowling2020many; @battarbee2025quantumsafe; @buruaga2025versatile; @hovelmanns2025qkd; @clermont2026best], and my novelty check of 2 November 2026, with the source search after it, found no work that checks them in an automated tool against one adversary who can leak, override and reuse keys; a 2026 survey also lists this kind of verification as open [@alotaibi2026combining]. Measurements have the same hole. Papers report throughput for one design [@garms2024experimental], CPU cycles and bandwidth for one protocol at a time [@battarbee2025quantumsafe; @buruaga2025versatile], or mixes of key sources [@buruaga2026benchmarking], and the nearest study of key scarcity tests a key-server outage rather than a pool that slowly runs dry [@hernandez-hernandez2026sentinelbased]. Nobody has compared the designs under the same conditions or counted the QKD key each session uses. This project checks which key-ID handling keeps the hybrid guarantee, looks for the smallest binding rule that is enough, and measures what that protection costs.

## How the statement follows from the gap table

| Part of the statement | Gap |
|---|---|
| The key ID has to reach the responder, and the standard leaves this to the protocol | G2 |
| Published designs handle the key ID in different ways | G3 |
| Unbound IDs with XOR-ed keys allow a dependent-key attack, and the authors still XOR behind MACs | G2, G3 |
| Each design is proved in its own model | G1 |
| No automated check against one adversary who can leak, override and reuse keys | G1, G2 |
| No side-by-side measurement, and QKD key per session is not counted | G4 |
| A slowly draining pool and the fallback it causes are untested | G5, G6 |

## Scope

### In scope

| Item | Why it is in |
|---|---|
| Four published handshakes: Muckle# (chosen over VMuckle in Step 10), a Muckle++-style handshake adapted to ETSI GS QKD 014, Hövelmanns et al., Clermont and Henrich | They handle the key ID in four different ways (outside the transcript, as an index, behind MACs, through a multi-input KDF), so differences in the results can be traced back to that choice |
| X25519 + ML-KEM-768 baseline | It is the hybrid already deployed without QKD, so it shows what adding QKD costs |
| ETSI GS QKD 014 key delivery (Get key, Get key with key IDs) | This is the interface that hands out key IDs, and the one ETSI TS 104 146 builds on [@etsi2026cybera] |
| Symbolic (Dolev–Yao) analysis in Tamarin, with a key server that can leak, override and reuse keys | Key-ID confusion is a question of which session a key belongs to, which symbolic tools check well. Tamarin has already been used on comparable protocols [@gazdag2021formal; @malik2026quantum] |
| Software benchmark on one MacBook Air M2, in Python with liboqs, against an emulated key server | An emulator lets me set pool size, refill rate, latency and failures, which real QKD hardware does not allow, and all protocols share one codebase |
| Multicast through additional_slave_SAE_IDs | It is part of the 014 interface. It is also the first item I drop if time runs short |

### Out of scope

| Item | Why it is out |
|---|---|
| QKD physics and the quantum channel | The project starts where the key server hands a key to an application. The physics is covered by other work [@scarani2009security; @pirandola2020advances] |
| Information-theoretic, finite-key and computational proofs | They need different methods from symbolic analysis. I cite the original proofs rather than redo them [@hovelmanns2025qkd; @clermont2026best] |
| QKD hardware and side channels | I have no QKD hardware, and side channels concern devices, not how key IDs are handled |
| ETSI GS QKD 004 | It names a session key stream rather than single keys [@etsi2020quantum], so its identifier problem is a different one |
| Several key servers and trusted-node relays | One key server keeps the oracle small enough for Tamarin. Relays raise a separate trust question [@barral2026interconnecting] |
| Packet loss and jitter on the handshake channel | My latency questions are about key delivery and binding, not the network. I list this as a limitation |
| IoT, biomedical and other application domains | They add no new question about key IDs. An edge-gateway run is a stretch goal only after the four models verify |

## Can I finish this by May 2027?

I work alone, GATE takes 6–21 February, and Semester VIII runs from 22 February to a submission around 20 May.

| Work | Roadmap steps | Window | Risk | If I slip |
|---|---|---|---|---|
| Key-server emulator, baseline, naive hybrid, first plots | 14–17 | Nov–Dec 2026 | Low | — |
| Tamarin oracle and replay of the known attack | 23–24 | 22 Feb–7 Mar | Medium | Never cut |
| Four protocol models | 25 | 8 Mar–18 Apr | High: I am new to Tamarin, and XOR slows proofs | Drop the Muckle# model first and use the Step 24 model as the unbound example |
| XOR test and binding rule | 26–27 | 12–25 Apr | Medium | Never cut |
| Remaining implementations, experiment matrix, analysis | 29–31 | 1 Mar–25 Apr | Medium | Drop the draining-pool runs; keep latency, bytes and QKD key use |
| Downgrade lemma | 28 | 26 Apr–2 May | High | First thing to cut |
| Cross-check with Clermont and Henrich's Go implementation | 32 | 19–25 Apr | Low | Cut if their code is not available |

## Open checks

- Clermont and Henrich: confirm from the full text how their protocol carries the key ID. Their ePrint PDF could not be opened from here.
- Muckle#: Fig. 1 shows no key ID in any message, but Section 4 says the ID goes in the first message. I will note which version I model.
- Database searches (Scopus, Web of Science, IEEE Xplore, ACM): once they are run, update the date in the novelty sentence.
<!-- AI-END A-010 -->
