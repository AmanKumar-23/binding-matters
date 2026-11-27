<!-- AI-BEGIN A-002 -->
# Novelty log — Binding Matters

One entry per check, newest at the bottom: date, window, sources and queries, hits, and what changes in my claims.

## Check 1 · 2026-11-02 · baseline (Step 3)

- **Window:** all dates. No earlier check was recorded, so this is the baseline; work from 2024 onward was read closely.
- **Already known, excluded:** Hövelmanns et al. (ePrint 2025/1671), Clermont & Henrich (ePrint 2026/1231), HDKEM (arXiv 2610.16100), Malik et al. (arXiv 2608.07626), Prévost et al. (GTMFS 2024), Alotaibi et al. (arXiv 2610.19039), Grigolo (2025, BSc dissertation, University of Malta), and the protocols already in my plan (Muckle, Muckle+, Muckle++ / Garms et al. 2024, Muckle# arXiv 2411.04030, VMuckle arXiv 2505.14162).
- **Done by:** Claude (AI-use entry A-002). Check every item against its source before citing it.

### Verdict

No new work does the whole project. I found no Tamarin, ProVerif, CryptoVerif or Verifpal model of a published hybrid QKD–PQC handshake under an ETSI GS QKD 014 key-ID oracle, and no same-conditions benchmark of several published hybrid AKE protocols. Two benchmark papers and one code repository narrow the Part 2 claim; one repository and one standard touch Part 1.

### Hits

1. **Benchmarking hybrid quantum-safe cryptography over real-world infrastructures** — Jaime S. Buruaga, Juan P. Brito, Vicente Martin — EPJ Quantum Technology 13:75, published 15 May 2026 — https://doi.org/10.1140/epjqt/s40507-026-00521-y — **(c)**
   - Overlap: benchmarks DH, ECDH, ML-KEM and QKD alone and combined (e.g. ECDH+QKD+PQC) side by side on real QKD hardware with ETSI 014 key export, for about six months (latency, message sizes). It compares key-source mixes inside one handshake, not published HAKE protocols, and has no per-session QKD key accounting, no pool-depletion test and no key-ID handling.
2. **Sentinel-Based Failover for QKD-Augmented IPsec Tunnels** — Juan Carlos Hernandez-Hernandez, Francesco Vista, Haftay Gebreslasie Abreha, Intidhar Bedhief, Seid Koudia, Symeon Chatzinotas — arXiv 2609.01121, 1 Sep 2026 — https://arxiv.org/abs/2609.01121 — **(c)**
   - Overlap: X25519 + ML-KEM + ETSI 014 QKD keys in IKEv2 (RFC 9370, strongSwan plugin). It compares five configurations on a 33 km QKD link (full hybrid ~103 ms vs ~61 ms baseline) and keeps the tunnel up through a KME outage. It covers one protocol, with no key-ID analysis, no gradual pool depletion and no formal model.
3. **QKD-HAKE research testbed** (GitHub `Abhinav-055/qkd-hybrid-security`) — repository created 19 Oct 2026 — https://github.com/Abhinav-055/qkd-hybrid-security — **(c), code only**
   - Overlap: Python + liboqs against a mock ETSI 014 KME, running one signature-free KEM-authenticated HAKE against a pure-PQC baseline. It measures what happens when QKD supply runs short: a throughput ceiling of supply_bps/256, silent downgrade to KEM-only (61% of handshakes at 100/s against 10 kbps), and the effect of quotas, admission control and downgrade signalling. The key ID adds 36 bytes on the wire. This is my Part 2 "pool runs low" metric for one protocol, with no paper and no Tamarin model. A starter copy of the same course project is `Veda-ch/qkd-hake-testbed_Veda`.
4. **Q-HYDRA** (GitHub `bgupta55/q-hydra`; manuscript marked "under revision", aimed at Elsevier *Internet of Things*) — repository created 26 Aug 2026 — https://github.com/bgupta55/q-hydra — **(a), code + unpublished manuscript**
   - Overlap: an X25519 + ML-KEM-768 + QKD key hierarchy with ProVerif models (combiner security, replay rejection) and Tamarin cross-checks. It works at the combiner and key-hierarchy level for IoT, not on Muckle-family, Hövelmanns or Clermont–Henrich handshakes, and does not mention ETSI 014 key IDs.
5. **ETSI TS 104 146 V1.1.1, Authenticated Quantum Safe Hybrid Key Establishment** — ETSI TC CYBER — August 2026 — https://www.etsi.org/deliver/etsi_ts/104100_104199/104146/01.01.01_60/ts_104146v010101p.pdf — **(b), standard**
   - Overlap: VMuckle-based. It mandates GS QKD 014 `GetKey` / `GetKeyWithKeyIDs`, carries the key IDs in the responder's message (so they fall under the transcript hash; my reading, not stated outright), and says "each key ID … shall be only used once". It is not research, but it is now published rather than a draft, and it is close to my "VMuckle adapted to ETSI 014" target.

### Near misses (useful for the literature review; no overlap with the core claim)

- Abelard, Vieira Giestinhas, Kahrobaei, Perret, Spiller, …, Striecks — *Assessment of provably secure hybrid authenticated key exchange for dual-use applications* — EPJ Quantum Technology 13:86, 11 Jun 2026 — https://doi.org/10.1140/epjqt/s40507-026-00532-9 — reviews Muckle, Muckle+, Muckle++, Muckle#, VMuckle and Hövelmanns et al.; no tool, no AKE benchmark.
- Loïc Ferreira — *AKE Protocol Combining PQC and QKD* — ePrint 2026/036 (Jan 2026, revised Jun 2026; IACR CiC 2026) — https://eprint.iacr.org/2026/036 — computational model that opens the QKD black box; no key IDs, no tool; a possible extra protocol to model.
- *Problems with ETSI GS QKD 014 v1.1.1* — blog post, 20 Mar 2026 — https://kpetrucena.lv/posts/etsi-014-v1-problems/ — informal (b): key_ID redemption rights, timeouts and retries that silently consume keys; says a 014 revision is in draft. Threat input for the oracle.
- Lauterbach, Ereksonas, Jakovlev, Mehic, Rass, Voznak — *Implementation-level benchmark of ETSI GS QKD 004 and ETSI GS QKD 014 key-delivery interfaces in NS-3/QKDNetSim* — Optical Switching and Networking 61:100856, Mar 2026 — https://doi.org/10.1016/j.osn.2026.100856 — measures key-ID signalling and key debit; no handshakes.
- Blanco-Romero et al. — *Hybrid Quantum Security for IPsec* — arXiv 2507.09288, Jul 2025 — https://arxiv.org/abs/2507.09288 — sequential vs parallel QKD+PQC in IKEv2 with ETSI 004/014 and IDQ hardware.
- Sanz et al. — *Extending Quantum-Safe Communications to Real-World Networks: An Adaptive Security Framework* — arXiv 2511.22416, Nov 2025 — https://arxiv.org/abs/2511.22416 — four QKD/PQC/hybrid security levels compared on latency; ETSI 014 key IDs relayed between vKMSs.
- Abouelkheir, Alhalangy — *AQ-TESLA: Adaptive Hybrid QKD–TESLA Authentication for Edge-Assisted 6G IoT Networks* — Applied Sciences 16(19):9562, 25 Sep 2026 — https://doi.org/10.3390/app16199562 — QKD + ML-KEM epoch key with a PQC-only fallback; formal verification left as future work.
- Vieira Giestinhas, Spiller — *Information-Theoretic Solutions for Seedless QRNG Bootstrapping and Hybrid PQC-QKD Key Combination* — arXiv 2603.26907, Mar 2026 — https://arxiv.org/abs/2603.26907 — information-theoretic combiner that binds transcript data into the key.
- GitHub `jtcoolen/hybrid-crypto-qkd-pqkem-lean` (Mar 2026) — Lean 4 proof of a QKD + PQ-KEM combiner; not protocol-level.
- Sophie Stevens (Arqit) — Tamarin analysis of IKEv2 PPK (RFC 8784) — ePrint 2023/1753 (withdrawn) and https://github.com/sophie-arqit/ikev2-rfc8784-tamarin-analysis — models `PPK_ID`; a precedent for modelling an externally supplied key and its identifier.

### Checked, not relevant

ePrint 2026/819 (Tamarin, PQ migration, no QKD) · 2026/1230 (classical+PQ) · 2026/2480 (Tamarin, WireGuard PSK, no QKD) · 2026/1803 (QKD/PQ/DH switching simulation) · arXiv 2610.12024 HPQ-AKE (no QKD) · 2609.21273 (classical+PQ downgrade combiner) · 2610.30645 FVQKD (Rocq, BB84 only) · 2512.04429 (finite-key hybrid, no handshake comparison) · 2604.20376 (cross-domain QKD relay over Kyber) · 2411.01086 (hybrid network designs) · 2609.11991 (survey) · 2506.19409 / ePrint 2025/389 (ETSI 014 TLS, QKD only) · `jovan-djukic/QTEE-V` (ProVerif; QKD key abstracted, key IDs out of scope) · Malik et al. artifacts (`KhwarizmiLab/QVerify`, `QKD-FEV`, PQQS 2026 Tamarin bench; QKD only) · student QKD/PQC demo repositories.

### Effect on my claims

- **Part 2:** do not claim the "first side-by-side benchmark of hybrid QKD–PQC key exchange" (Buruaga et al. 2026; Hernandez-Hernandez et al. 2026). Narrow it to a same-conditions benchmark of *published hybrid AKE protocols* (Muckle family, Hövelmanns et al., Clermont & Henrich) plus an X25519 + ML-KEM-768 baseline against one emulated ETSI 014 KME, reporting QKD key per session and behaviour as the pool drains.
- Acknowledge the QKD-HAKE testbed: key-pool starvation and silent downgrade have been measured for one protocol. My addition is several protocols plus a tool-checked downgrade lemma.
- **Part 1:** still open at protocol level. Avoid "first formal model of hybrid QKD+PQC key establishment" (Q-HYDRA has combiner-level ProVerif/Tamarin; Malik et al., Grigolo and Prévost et al. cover QKD / ETSI 014 alone). Narrow it to symbolic models of published hybrid QKD–PQC HAKEs under an ETSI 014 key-ID oracle (leak, override, reuse), with key-ID confusion and dependent-key lemmas.
- **Step 4:** ETSI TS 104 146 is published (V1.1.1, Aug 2026), not a draft. Consider modelling TS 104 146 itself as the "VMuckle on ETSI 014" handshake.

### Sources and queries

- **Web search (29 queries):** Tamarin / ProVerif / CryptoVerif / Verifpal + hybrid QKD post-quantum key exchange; "ETSI GS QKD 014" key_ID security analysis attack; "dependent-key" attack QKD key identifier; QKD key identifier reuse / replay / confusion; QKD key ID bound transcript KDF hybrid; VMuckle ETSI TS 104 146; Muckle / Muckle+ / Muckle# / VMuckle Tamarin, ProVerif, benchmark; benchmark comparison hybrid QKD PQC latency, message size, QKD key consumption 2026; QKD key pool exhaustion hybrid handshake fallback ETSI 014; ETSI GS QKD 004 / 014 ProVerif or Tamarin key delivery; formal analysis QKD TLS 1.3 / IKEv2 RFC 8784; Tamarin or ProVerif QKD network key relay trusted node; master thesis Tamarin or ProVerif hybrid QKD; site:eprint.iacr.org QKD hybrid AKE 2026; site:arxiv.org QKD PQC hybrid formal verification or benchmark 2026; arXiv October 2026 hybrid QKD PQC AKE; QUBIP hybridization module; Buruaga Brito Martin hybrid QKD PQC; title searches for leads.
- **arXiv / ePrint:** the arXiv API and search pages and ePrint search block automated access, so both were covered through the queries above. The ePrint "updated in the last 60 days" title list had no QKD, hybrid, Muckle, ETSI or key-exchange titles.
- **Cited by (Semantic Scholar, because Google Scholar blocks automated access):** Hövelmanns et al. (8 citing works; 3 new, checked: arXiv 2609.11991, 2603.26907, IEEE JSAC 10.1109/JSAC.2026.3731124); HDKEM (0); Clermont & Henrich (0); Malik et al. (not indexed).
- **GitHub repository search** (name, description, README): `qkd tamarin`, `muckle`, `qkd proverif`, `qkd spthy`, `hybrid qkd pqc`, `etsi qkd 014`, `qkd key_id`, `qkd kem hybrid`, `qkd verifpal`, `qkd cryptoverif`, `hybrid qkd key exchange`, `qkd tls hybrid`, `qkd hake`, `tamarin qkd in:readme`, `proverif qkd in:readme`, `spthy qkd in:readme`, `muckle qkd in:readme`, `key_ID tamarin in:readme`.

### Not covered this time (do these by hand)

- GitHub code search (needs a login): `QKD extension:spthy`, `Muckle extension:spthy`, `key_ID extension:spthy`, `QKD extension:pv`, `key_ID extension:pv`.
- GitLab search: `tamarin QKD`, `proverif QKD`.
- Google Scholar "Cited by" for Hövelmanns et al., Clermont & Henrich, HDKEM and Malik et al.

### Next check

1 Dec 2026, covering work posted since 2026-11-02.
<!-- AI-END A-002 -->

<!-- AI-BEGIN A-041 -->
## Check 2 · 2026-11-27 · sprint W2 (utility prompt U3)

- **Window:** work posted since 2026-11-02 (Check 1). Items from before the window that Check 1 did not list are recorded separately below.
- **Already known, excluded:** the U3 list in `logs/prompt-pack-v2.md` and every item of Check 1.
- **Done by:** Claude (AI-use entry A-041), with web search; each item below was opened, except where marked. Check every item against its source before citing it.

### Verdict

Nothing posted since 2 November 2026 overlaps with the project. No new symbolic model of a hybrid QKD–PQC handshake, no new work on ETSI GS QKD 014 key IDs, key-ID confusion or dependent-key attacks, no new side-by-side benchmark of hybrid QKD–PQC handshakes, and no key-ID binding rule. One item from late October, not in Check 1, touches RQ5 at the key-management level. No claim has to narrow further.

### New since 2 November 2026

- None with overlap. Three arXiv postings of November 2026 came up and look unrelated by title: 2611.27735 (*Post-Quantum Migration in Brownfield 5G Core Networks: Verified Hybrid Key Establishment, Performance, and Rollback*; its page could not be read, rate-limited, so check by hand whether it involves QKD), 2611.12479 (introduction to PQC in industrial applications) and 2611.09707 (PQC adoption in TLS).

### Found now, posted before the window (not in Check 1)

1. **Orchestrating Key Scarcity: Global Capacity Allocation in Hybrid QKD-PQC Networks** — Pablo P. Rejo, Manuel Fernández-Veiga, Ana Fernández-Vilas, Diego Cajaraville-Aboy, Javier Vecino-Peñas, Rebeca P. Díaz-Redondo — arXiv 2610.27332, October 2026 (exact date not shown in the PDF) — https://arxiv.org/pdf/2610.27332 — **(c), partial**
   - Overlap: key scarcity in a hybrid QKD–PQC key-management system: an SDN controller fills per-peer key buffers (trusted-relay QKD with an end-to-end ML-KEM wrap), files keys under ETSI 014 key IDs, and answers overload with rate limiting rather than empty buffers. It works at network and KMS level, with one design and no handshake comparison; the PQC fallback is described, not evaluated. RQ5's handshake-level starvation results stay distinct.
2. **PQC-Enhanced QKD Networks: A Layered Approach** — Paul Spooren, Andreas Neuhold, Sebastian Ramacher, Thomas Hühn — arXiv 2604.05599, 7 Apr 2026 — https://www.emergentmind.com/papers/2604.05599 (summary page) — near miss: ETSI 014 keys as WireGuard pre-shared keys, with Rosenpass end to end over trusted-node hops; no key-ID handling, no formal model, no comparison of handshakes.
3. **Key Transport over Untrusted QKD Relay Networks** — Sebastian Clermont, Antoine Gansel, Patrick Struck — ePrint 2026/1095, 29 May 2026 — https://eprint.iacr.org/2026/1095 — near miss: information-theoretic key transport over relays; no PQC, no key IDs.
4. **Integrity from Algebraic Manipulation Detection in Trusted-Repeater QKD Networks** — Ailsa Robertson, Christian Schaffner, Sebastian R. Verschoor — ePrint 2026/092, 20 Jan 2026 — https://eprint.iacr.org/2026/092 — near miss: integrity for trusted-repeater networks; no PQC, no key IDs.
5. **ITU-T Technical Report XSTR.hyb-qsafe, Overview of key management of hybrid approaches for quantum-safe communications** — ITU-T, June 2026 — https://www.itu.int/dms_pub/itu-t/opb/tut/T-TUT-ICTS-2026-5-PDF-E.pdf — standards context: QKD keys "combined with keys established using PQC" in a key manager, and "A comprehensive security analysis is therefore needed" for such systems; no key IDs, no protocol analysis. Useful for the problem statement.
6. **qkdsec** (PyPI, John Jepsen; 0.2.0 on 19 May 2026, 0.3.0 on 2 Jul 2026) — https://pypi.org/project/qkdsec/ — tool: an ETSI GS QKD 014 client and conformance probe; it says it is not a hybrid QKD+PQC system.
7. **A Unified Security Assessment Framework for Hybrid Cryptographic Key Distribution Architectures** — Marek Szulc, Aalborg University, master's thesis, 2026 — https://projekter.aau.dk/a-unified-security-assessment-framework-for-hybrid-cryptographic-key-distribution-architectures-1edc3347.html — near miss: attacker models and practical attacks on QKD key-distribution infrastructure; no Tamarin or ProVerif and no key IDs in the abstract (only the landing page was read).

### Checked, not relevant

ePrint 2026/2462 (Snyman, Boureanu, Gardham, 13 Oct 2026, PQQS '26: quantum–computational key distribution with reduced assumptions; no handshake, no key IDs) · ePrint 2026/1147 (Kobeissi, June 2026: ProVerif, hybrid ECDHE + ML-KEM in TLS 1.3; no QKD) · GitHub `adamsjack711-ux/adaptive-hybrid` (Tamarin and ProVerif, X25519 + ML-KEM policy switching; no QKD; no dates on the page).

### Versions and venues of the papers I model

- Hövelmanns et al., ePrint 2025/1671: no revision since 15 Sep 2025, the version modelled. Presented as a contributed talk at QCrypt 2026 (24 Aug 2026; https://qcrypt.net/2026/technical/accepted-papers/). The poster by Vieira Giestinhas and Spiller (already known) was at QCrypt 2026 too.
- Clermont & Henrich, ePrint 2026/1231: no revision since 10 Jun 2026; "Published elsewhere. Minor revision. Africacrypt 2026".

### Effect on my claims

- No change. The narrowed claims of Check 1 stand: Part 1, "symbolic models of published hybrid QKD–PQC HAKEs under an ETSI 014 key-ID oracle (leak, override, reuse), with key-ID confusion and dependent-key lemmas"; Part 2, "a same-conditions benchmark of *published hybrid AKE protocols* … reporting QKD key per session and behaviour as the pool drains".
- RQ5's related work gains Rejo et al. (2610.27332) for key scarcity at the key-management level; say that my results are per handshake, not per network.

### Sources and queries

- **Web search (25 queries):** Tamarin prover hybrid QKD post-quantum key exchange formal verification; ETSI GS QKD 014 key ID security analysis attack; hybrid QKD PQC authenticated key exchange protocols benchmark comparison latency 2026; dependent-key attack QKD key identifier hybrid key exchange; QKD key ID binding key confirmation hybrid key exchange KDF MAC; arXiv 2611 quantum key distribution post-quantum hybrid key exchange; site:eprint.iacr.org QKD hybrid key exchange 2026; ProVerif QKD post-quantum hybrid protocol formal analysis key identifier; "Muckle" hybrid authenticated key exchange QKD new protocol; ETSI TS 104 146 hybrid key establishment analysis; "QKD Oracles for Authenticated Key Exchange" Hövelmanns; "Hybrid Authenticated Key Exchange for QKD" without signatures Clermont Henrich; github QKD key_ID tamarin spthy hybrid post-quantum; the title of 2611.27735; hybrid QKD PQC key exchange formal verification ProVerif Tamarin November 2026; QKD key pool exhaustion hybrid handshake fallback benchmark ETSI 014 key management; hybrid QKD post-quantum TLS IPsec MACsec key exchange arXiv November 2026; QKD key relay trusted node formal verification Tamarin ProVerif 2026; semanticscholar citations of Hövelmanns et al.; arXiv 2604.01831 QKD; arXiv 2605.04650 hybrid key exchange QKD; "PQC-Enhanced QKD Networks: A Layered Approach"; "key ID" confusion QKD ETSI 014 hybrid protocol vulnerability 2026; github ETSI QKD 014 KME emulator hybrid post-quantum handshake benchmark tamarin model; master thesis 2026 Tamarin QKD hybrid key exchange verification.
- **Pages opened:** the ePrint pages of 2025/1671, 2026/1231, 2026/2462, 2026/1147, 2026/1095 and 2026/092; arXiv 2610.27332 (PDF); the QCrypt 2026 accepted-papers page; the ITU-T report; the summary page of 2604.05599; PyPI qkdsec; the AAU thesis page; the `adaptive-hybrid` repository.

### Not covered this time (do these by hand)

- arXiv 2611.27735 (page rate-limited), and the titles of arXiv 2604.01831 and 2605.04650 (seen in search results, not identified).
- arXiv 2503.07196, *QKD-KEM: Hybrid QKD Integration into TLS with OpenSSL Providers* (seen in search results, not opened; not in Check 1).
- Still open from Check 1: GitHub code search (`QKD extension:spthy`, `key_ID extension:spthy`, `QKD extension:pv`), GitLab search, and Google Scholar "Cited by" for Hövelmanns et al., Clermont & Henrich, HDKEM and Malik et al.

### Next check

Step 33: 26 Apr 2027 and again on submission day, covering work posted since 2026-11-27.
<!-- AI-END A-041 -->
