<!-- AI-BEGIN A-007 -->
<!-- AI draft for Step 8. Reference only: write your own version in design/02-literature.md. -->
<!-- Citations are Better BibTeX keys from lit/references.bib ([@key], pandoc style). -->
<!-- 4 Nov 2026: RQ numbers updated to RQ1–RQ5 of the Step 9 scope (A-010). -->

# Literature Review

## Scope and sources

This review draws on the 73 sources in `lit/matrix.xlsx`: 46 primary studies, 10 landmark papers, 9 standards, 5 reviews and 3 policy statements. Thirty-five date from 2025–2026. They were found through the roadmap list, web search, Semantic Scholar cited-by lists and reference lists; the database searches in `lit/search-protocol.md` have not yet been run, so the review covers work found by those routes up to 3 November 2026. The review is organised by theme, and each theme ends with what it means for this project.

## 1. QKD and its authentication problem

Quantum key distribution lets two parties grow a shared key whose secrecy rests on physics rather than on a hardness assumption [@bennett2014quantum]. Every QKD protocol, however, assumes an authenticated classical channel. The classical answer is a Wegman–Carter one-time MAC [@wegman1981new], which is information-theoretically secure but consumes pre-shared key, so QKD expands a secret rather than creating one. The two major reviews of practical QKD treat this authentication as a precondition and concentrate on device imperfections and implementation attacks [@scarani2009security; @pirandola2020advances].

Later work replaces the pre-shared key with public-key authentication. Mosca, Stebila and Ustaoglu place QKD inside the classical authenticated key exchange framework and argue that keys from QKD authenticated by a computational scheme stay secure even if that scheme is broken later [@mosca2013quantum]. Wang et al. demonstrate QKD authenticated with post-quantum signatures [@wang2021experimental], and Vieira Giestinhas and Spiller propose PKI-based post-quantum authentication for QKD network users [@giestinhas2025postquantum].

Security agencies draw a sharper conclusion from the same dependency. The NSA notes that QKD does not authenticate the transmission source and does not recommend it for National Security Systems unless its limitations are overcome [@nationalsecurityagency2026quantum]; the UK NCSC will not support QKD for government or military use [@nationalcybersecuritycentreuk2025quantum]; and the French, German, Dutch and Swedish agencies recommend prioritising post-quantum cryptography [@anssi2024position].

**Comparison.** The physics reviews treat authentication as given, the agencies treat its absence as disqualifying, and the experimental papers close it with post-quantum signatures. All three positions imply that a deployed QKD key will sit inside a handshake whose authentication is classical or post-quantum. **For this project:** the adversary model must give the attacker the network and the QKD key-delivery interface, while authentication comes from the classical or post-quantum parts of the handshake.

## 2. PQC standards and hybrid combiners

Shor's algorithm breaks factoring and discrete-logarithm schemes on a large quantum computer [@shor1994algorithms]. Kyber [@bos2018crystals] became ML-KEM in FIPS 203 [@nationalinstituteofstandardsandtechnologyus2024modulelatticebased], alongside the ML-DSA signature standard [@nationalinstituteofstandardsandtechnologyus2024modulelatticebaseda], and liboqs from the Open Quantum Safe project provides implementations for experiments [@stebila2016postquantum].

Because ML-KEM is new, deployments combine it with a classical exchange. Giacon, Heuer and Poettering show which KEM combiners keep security when one input is secure, and that simple XOR of keys does not preserve CCA security in general [@giacon2018kem]. Bindel et al. extend this to hybrid authenticated key exchange with quantum adversaries [@bindel2019hybrid]. X-Wing fixes one concrete hybrid, X25519 with ML-KEM-768 [@barbosa2024xwing], which is the baseline in Part 2. ETSI TS 103 744 standardises hybrid key derivation from ECDH and quantum-safe KEMs and mentions a QKD-derived pre-shared key only as an alternative input [@etsi2026cyber].

Recent work moves the question from the combiner to what it is bound to. Gupta and Rana bind the combiner to the transcript to resist downgrade [@gupta2026transcriptbound]; Bkakria and Bafouetila prove per-stage secrecy of staged hybrid key exchange through transcript binding and key-derivation ancestry [@bkakria2026formula]; and Vieira Giestinhas and Spiller give a universal-hash combiner with a QKD key as one input and transcript information mixed into the key [@giestinhas2026informationtheoretic]. KEMTLS [@schwabe2020postquantum] and HPQ-AKE [@pham-tuan2026hpqake] remove handshake signatures and authenticate with KEMs.

**Comparison.** These works bind ciphertexts and transcripts, and their proofs assume both parties feed the same input values into the combiner. None of the abstracts treats an input that is fetched by reference, where the adversary can influence which value each side fetches. **For this project:** a QKD key enters through a key ID, so the combiner proofs above apply only once both parties are known to hold the same QKD key. Establishing that is the role of key-ID binding.

## 3. Hybrid QKD–PQC key-exchange protocols

The Muckle family defines hybrid authenticated key exchange (HAKE). Muckle combines a QKD key with classical and post-quantum KEMs, authenticates with pre-shared symmetric keys, and keeps the session key secret while any one component holds [@dowling2020many]. Muckle+ adds end-to-end authentication [@bruckner2023muckle]; Muckle++ integrates Toshiba QKD, an FPGA Kyber core and a PUF, and generated about one hybrid key per second for more than 18 hours [@garms2024experimental]; Muckle# authenticates with KEMs [@battarbee2025quantumsafe]; and VMuckle makes the design modular and applies it to MACsec [@buruaga2025versatile]. ETSI TS 104 146 standardises a VMuckle-based authenticated hybrid key establishment [@etsi2026cybera].

Three 2025–2026 designs take different routes. Hövelmanns et al. model QKD as an oracle resembling the ETSI GS QKD 014 interface and build a triple-KEM handshake with two one-time MACs over the transcript [@hovelmanns2025qkd]. Clermont and Henrich avoid signatures, prove security through a multi-input key-derivation framework in the CK01 model, and benchmark their protocol with ML-KEM, FrodoKEM and Classic McEliece [@clermont2026best]. Ferreira does not treat the QKD phase as a black box and analyses its security loss inside a new multi-property model [@ferreira2026ake]. HDKEM allocates authentication across three slots, uses ring signatures for deniability, and treats QKD as an optional pairwise source [@shakib2026hdkem]. Other designs add finite-key analysis [@gupta2025combined], network-level design [@zeng2024practical], statistical evaluation without a security proof [@chen2025hybrid], or adaptive switching evaluated in simulation [@abouelkheir2026aqtesla; @hillary2026adaptive].

Table 1 compares the designs Part 1 will model.

| Design | How the QKD key enters | Authentication | Proof | Implementation |
|---|---|---|---|---|
| Muckle [@dowling2020many] | Pre-shared QKD key per stage (as modelled in [@hovelmanns2025qkd]) | Pre-shared symmetric key, MAC | Computational (HAKE), pen-and-paper | None |
| Muckle++ [@garms2024experimental] | Key material indexed in a QPRF | ITS MAC with PSK, or ECDSA P-256 + Falcon-512 | Computational, supporting notes | Toshiba QKD, FPGA Kyber, PUF |
| Muckle# [@battarbee2025quantumsafe] | to check | KEM-based | Computational, pen-and-paper | to check |
| VMuckle [@buruaga2025versatile] | to check | Modular | Computational, pen-and-paper | MACsec |
| Hövelmanns et al. [@hovelmanns2025qkd] | ETSI-014-like oracle | Two one-time MACs over transcript | CK+-style, pen-and-paper | None |
| Clermont–Henrich [@clermont2026best] | to check | KEM-based, no signatures | Multi-input KDF in CK01 | Own benchmark |
| HDKEM [@shakib2026hdkem] | Optional pairwise source | Ring signatures | Stated component models | FalconRS, Gandalf |

**Comparison.** The designs differ on all three axes in Table 1, and each is proved in its own model. When Hövelmanns et al. re-examined the family under a key-delivery oracle, they reported that Muckle can be desynchronised by dropping one response, that Muckle+ mishandles session keys in its analysis, that Muckle#'s cleanliness definition is incomplete, and that Muckle++'s QPRF cannot give information-theoretic security [@hovelmanns2025qkd]. Abelard et al. assess the same family together with Hövelmanns et al. and Ferreira and rate technology readiness, but do not use an automated tool [@abelard2026assessment], and a 2026 survey lists formal verification of hybrid handshakes as open [@alotaibi2026combining]. **For this project:** separate pen-and-paper models have already missed flaws that a common model exposed, which is the case for checking the designs side by side in one tool.

## 4. Key-ID handling and dependent-key attacks

In ETSI GS QKD 014, the initiator's *Get key* call returns a key and its key ID, and the peer passes that ID to *Get key with key IDs* to obtain the same key [@etsi2019quantum]. How the ID reaches the peer is left to the application [@hovelmanns2025qkd]. GS QKD 004 instead opens a session-based key stream with its own identifier [@etsi2020quantum; @lauterbach2026implementationlevel].

Hövelmanns et al. show the cost of leaving the ID unbound. In their dependent-key attack, the adversary swaps the key IDs Bob intended for two sessions; Alice's session is left without a partner, and revealing three other session keys and XOR-ing them yields Alice's key. Their fix is to include the key ID in the transcript [@hovelmanns2025qkd]. HDKEM binds the QKD key identifier, when present, into authentication and key derivation [@shakib2026hdkem]. ETSI TS 104 146 fetches keys with GetKey and GetKeyWithKeyIDs and requires that each key ID be used only once [@etsi2026cybera]. IKEv2 offers an older parallel: RFC 8784 names an external post-quantum pre-shared key with a PPK identifier [@fluhrer2020mixing], RFC 9867 names QKD as a source of frequently changing PPKs [@smyslov2025mixing], and Gazdag et al. analyse the RFC 8784 extension in Tamarin [@gazdag2021formal].

Engineering papers treat key IDs as a coordination cost. Blanco-Romero et al. coordinate quantum keys by identifier in IKEv2 [@blanco-romero2025hybrid]; Sanz et al. relay *Get key with key IDs* between virtual key management systems and leave the application-level ID exchange out of scope [@sanz2026qulore]; and Lauterbach et al. measure how much key-ID synchronisation costs in ETSI 014 against 004 [@lauterbach2026implementationlevel]. The ProVerif model of ETSI key delivery models the key-ID flow only indirectly [@prevost2024formal].

**Comparison.** The literature contains four treatments of the identifier: binding it in the transcript, binding it in authentication and key derivation, a single-use rule, and naming it as in PPK_ID. Each appears in a different paper or standard, and only Hövelmanns et al. let the adversary manipulate the ID. **For this project:** RQ1 places all four under one adversary, and RQ3 asks which binding rule is the smallest that suffices.

## 5. Formal verification of key exchange and of QKD

The models used in this field descend from the Dolev–Yao network adversary [@dolev1983security] and the Bellare–Rogaway and Canetti–Krawczyk definitions of key-exchange security [@bellare1994entity; @canetti2001analysis]; HKDF fixes how secrets become keys [@krawczyk2010cryptographic]. ProVerif [@blanchet2001efficient] and Tamarin [@meier2013tamarin] automate symbolic analysis for unbounded sessions, Verifpal aims at accessibility [@kobeissi2020verifpal], and CryptoVerif is now post-quantum sound [@blanchet2024postquantum].

Two streams use these tools. The first verifies classical and post-quantum hybrid handshakes: TLS 1.3 in Tamarin [@cremers2017comprehensive], Signal's PQXDH in ProVerif and CryptoVerif [@bhargavan2024formal], Apple's PQ3 in Tamarin [@linker2025formal], hybrid WireGuard with SAPIC+ [@lafourcade2025tale], hybrid TLS and SSH in CryptoVerif [@blanchet2024postquantum], the IKEv2 PPK extension in Tamarin [@gazdag2021formal], and PSK provisioning into WireGuard in Tamarin [@ng2026postquantum]. The second verifies QKD itself: ETSI key delivery in ProVerif [@prevost2024formal] and in Tamarin [@grigolo2025formal], and the classical control of QKD protocols in Tamarin [@malik2026quantum].

**Comparison.** The first stream has no QKD key; the second has no hybrid handshake. Hybrid QKD–PQC handshakes appear in neither and are proved only by hand (Section 3). Tamarin is the most common tool across both streams. Symbolic models assume perfect primitives, so they cannot show the computational combiner properties of Section 2 or information-theoretic security; they can show which session a key belongs to, which is the question key-ID binding raises. **For this project:** Part 1 uses Tamarin for agreement, secrecy and key-ID properties and relies on the cited computational proofs for the combiners.

## 6. Benchmarks and emulators

Post-quantum handshakes are routinely benchmarked with liboqs [@stebila2016postquantum] under emulated network conditions [@paquin2020benchmarking]. QKD networks are simulated with QKDNetSim [@mehic2017implementation], which Lauterbach et al. use to compare ETSI 004 and 014 key delivery [@lauterbach2026implementationlevel]. Measurements that include QKD vary widely in what they report (Table 2).

| Study | Handshake latency | Bytes | QKD key per session | Pool running low | Non-QKD baseline | Several published HAKEs |
|---|---|---|---|---|---|---|
| Garms et al. [@garms2024experimental] | ✗ (rate only) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Clermont–Henrich [@clermont2026best] | ? | ? | ? | ? | ? | ✗ |
| Buruaga et al. 2026 [@buruaga2026benchmarking] | ✓ | ✓ | ✗ | ✗ | ~ | ✗ |
| Hernandez-Hernandez et al. [@hernandez-hernandez2026sentinelbased] | ✓ | ? | ✗ | ~ (KME outage) | ✓ | ✗ |
| Blanco-Romero et al. [@blanco-romero2025hybrid] | ✓ | ✓ | ? | ✗ | ? | ✗ |
| Sanz et al. [@sanz2026qulore] | ✓ | ? | ? | ✗ | ~ | ✗ |
| Lauterbach et al. [@lauterbach2026implementationlevel] | ✗ (no handshake) | ✓ (key delivery) | ~ (key debited, no session) | ? | ✗ | ✗ |
| Abouelkheir and Alhalangy [@abouelkheir2026aqtesla] | simulated | ? | aggregate | simulated | ✓ | ✗ |

✓ reported · ~ partly · ✗ not reported · ? not stated in the abstract, check full text

Buruaga et al. ran DH, ECDH, ML-KEM and QKD combinations on real QKD hardware through an ETSI 014 key manager for about six months and report per-operation times, handshake durations and message sizes [@buruaga2026benchmarking]. Hernandez-Hernandez et al. measured a full hybrid IKEv2 tunnel at about 103 ms against about 61 ms for the baseline, with about 7 ms for QKD key retrieval, and kept the tunnel alive through a key-manager outage [@hernandez-hernandez2026sentinelbased]. Prévost et al. add ETSI 014 to a Rust TLS stack [@prevost2025etsi], and Barral et al. deliver keys across three regional QKD networks [@barral2026interconnecting].

**Comparison.** The real-hardware studies compare key-source mixes or one protocol family; the simulations track key consumption but run no handshake; and the one study of a published HAKE family reports throughput only. None measures the published HAKEs side by side, and none reports QKD key used per session together with behaviour as the pool drains. **For this project:** Part 2 measures exactly those quantities against an X25519 + ML-KEM-768 baseline, using an emulated ETSI 014 key server so that pool size can be controlled.

## Gap table

| # | Gap | Evidence | Partly addressed by | What remains | RQ |
|---|---|---|---|---|---|
| G1 | Published hybrid QKD–PQC handshakes have no automated analysis | Pen-and-paper proofs in separate models [@dowling2020many; @battarbee2025quantumsafe; @buruaga2025versatile; @hovelmanns2025qkd; @clermont2026best]; survey lists it as open [@alotaibi2026combining]; review assesses proofs without tools [@abelard2026assessment] | QKD key delivery in tools [@prevost2024formal; @grigolo2025formal; @malik2026quantum]; hybrid PQ handshakes in tools [@linker2025formal; @lafourcade2025tale] | Hybrid handshakes with a QKD key, in one tool, one model | RQ1 |
| G2 | No common adversary that leaks, overrides or reuses key IDs | ID transport left to the application [@etsi2019quantum; @hovelmanns2025qkd]; key-ID flow modelled only indirectly [@prevost2024formal] | Dependent-key attack on one design [@hovelmanns2025qkd]; single-use rule [@etsi2026cybera] | The same adversary applied to every design | RQ1 |
| G3 | No agreed minimal key-ID binding rule | Four different treatments [@hovelmanns2025qkd; @shakib2026hdkem; @etsi2026cybera; @fluhrer2020mixing]; combiners bind transcripts but not IDs [@gupta2026transcriptbound; @bkakria2026formula] | Transcript binding with proof for one design [@hovelmanns2025qkd] | Which rule is necessary and sufficient across designs | RQ2, RQ3 |
| G4 | No side-by-side cost of published HAKEs against a PQ-only baseline | Throughput only [@garms2024experimental]; own protocol only [@clermont2026best]; key-source mixes [@buruaga2026benchmarking]; one IKEv2 family [@hernandez-hernandez2026sentinelbased] | Real-hardware latency and sizes [@buruaga2026benchmarking; @hernandez-hernandez2026sentinelbased] | Latency, bytes and QKD key per session for each HAKE under the same conditions | RQ4 |
| G5 | Behaviour as the QKD key pool runs low is not measured | Outage, not gradual depletion [@hernandez-hernandez2026sentinelbased]; no depletion test [@buruaga2026benchmarking]; consumption simulated without handshakes [@lauterbach2026implementationlevel; @abouelkheir2026aqtesla] | Failover design [@hernandez-hernandez2026sentinelbased]; PQC-only degraded mode [@abouelkheir2026aqtesla] | Handshake success, latency and fallback as the pool drains | RQ5 |
| G6 | Downgrade from hybrid to non-QKD mode is not analysed formally for QKD hybrids | Downgrade resilience proved only without QKD [@gupta2026transcriptbound]; degraded modes without machine-checked proof [@abouelkheir2026aqtesla; @hernandez-hernandez2026sentinelbased] | Transcript-bound combiner [@gupta2026transcriptbound] | A downgrade lemma for QKD hybrids under key-ID control | RQ1, RQ5 |

<!-- AI-END A-007 -->
