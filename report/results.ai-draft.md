<!-- AI-BEGIN A-040 -->
<!-- AI draft for sprint W1 (logged as A-040). Not my own text: if any of it goes into the report, declare it as AI-assisted, and only after my supervisor's written agreement (logs/agreements/). -->

# Results

This chapter reports what the two tracks found, one section per research question (RQ1–RQ5, `design/04-objectives-rqs.ai-draft.md`). Every number names the file it comes from. Tamarin results are symbolic: they hold under the assumptions A1–A5 and the modelling choices of each design note, and "verified" means that Tamarin found no attack in that model, not that the protocol is computationally secure. Benchmark results come from one MacBook Air M2 (8 GB) and an emulated ETSI GS QKD 014 key server.

| Hypothesis | Decision | Section |
|---|---|---|
| H1 (RQ1): unbound designs break P4 or P5, bound designs do not | Supported by its decision rule if split-key override is not counted as the override setting; refuted for Hövelmanns et al. if it is | 2 |
| H2 (RQ2): P5 holds in honest and leak and fails under override or reuse for Hövelmanns et al. | Not decided: no P5 failure found, three P5 cells without a verdict | 3 |
| H3 (RQ3): no binding rule without key confirmation gives P2 in all four handshakes | Supported (under monotonicity and the Run-based reading of P2) | 4 |
| H4 (RQ4b): binding changes median latency by less than 2% | Supported: 36 of 36 cells | 5.2 |
| H5 (RQ5): the designs differ in success rate and recovery time under starvation | Supported at both refill rates, for both outcomes | 6 |

Source: `analysis/notes/02-decisions.md`, which also holds the Step 31 review of these decisions.

## 1. Validation before any result

Both tracks reproduced known results before producing new ones (methodology, VA1–VA3).

- **VA1, the oracle.** All 71 verdicts of the oracle's sanity lemmas in the four settings are as expected, and each of the 9 mutations makes the lemma it targets fail (`tamarin/results/sanity.md`, Sections 1–2). The oracle is compared with ETSI GS QKD 014 and with Hövelmanns et al.'s oracle in `tamarin/results/oracle-mismatch.md`.
- **VA2, the Fig. 5 replay.** Without the two MACs, Tamarin finds Hövelmanns et al.'s dependent-key attack of Fig. 5 unaided (two Alice and two Bob sessions, swapped key IDs, three session-key reveals). With the MACs, the attack disappears while the protocol still runs: all 21 verdicts as expected (`tamarin/results/fig5-replay.md`, Verdict and Section 1).
- **VA3, symbolic against concrete.** The verdicts of the generic variants matched the attack demo in code (`RESULTS.md`, Sections 1–2; methodology, VA3).
- **The Mac reproduces the cloud.** Pass 1 of the final runs on the M2 reran every run that had a verdict in the cloud triage: 262 runs, 262 identical verdicts (`tamarin/results/mac-final.md`).

## 2. RQ1: which of P1–P5 hold for the four handshakes

Table 2.1 gives the verdicts of the published protocols, from the cloud triage and the Mac's final runs together (`results/rq1_matrix.md`, built by `analysis/rq1_matrix.py` from `tamarin/results/verdicts.csv` and the design notes). P6 (no silent downgrade) was cut in the sprint and is not modelled.

**Table 2.1.** Verdicts under A1–A5. V verified; F falsified (counterexample trace); F\* falsified by a trace that another run found and that is also a trace of this configuration; – no verdict within the limits. Pairs are Alice / Bob.

| Design (published key handling) | Property | Honest | Leak | Override | Reuse |
|---|---|---|---|---|---|
| Muckle# (key ID unbound) | P1 secrecy | – / – | – / – | F\* / F\* | F\* / F\* |
| | P2 agreement | – / F | – / F | F\* / F | F\* / F |
| | P3 forward secrecy | – / – | – / – | F\* / F\* | F\* / F\* |
| | P4 same key ⇒ same key ID | V | V | F | F |
| | P4 same key ID ⇒ same key | V | V | F\* | – |
| | P5 no dependent keys | V / V | V / V | F\* / F | F\* / F\* |
| Muckle++-style (index only) | P1 secrecy | V / V | V / V | F / F | F / F |
| | P2 agreement | F / F | F / F | F / F | F / F |
| | P3 forward secrecy | V / V | V / V | F / F | F / F |
| | P4 same key ⇒ same key ID | V | V | F | F |
| | P4 same key ID ⇒ same key | F | F | F | F\* |
| | P5 no dependent keys | V / V | V / V | F / F | F / F |
| Hövelmanns et al. (MAC-bound) | P1 secrecy | V / V | F / – | – / – | – / F |
| | P2 agreement | V / F | V / F | V / F | V / F |
| | P3 forward secrecy | V / V | F / – | – / – | – / F |
| | P4 same key ⇒ same key ID | V | V | V | V |
| | P4 same key ID ⇒ same key | V | V | V | V |
| | P5 no dependent keys | V / V | V / V | V / – | – / – |
| Clermont & Henrich (KDF-bound) | P1 secrecy | V / V | V / V | V / V | V / V |
| | P2 agreement | V / F | V / F | V / F | V / F |
| | P3 forward secrecy | V / V | V / V | V / V | V / V |
| | P4 same key ⇒ same key ID | V | V | V | V |
| | P4 same key ID ⇒ same key | V | V | V | V |
| | P5 no dependent keys | V / V | V / V | V / V | V / V |

Each lemma ran in the corruption setting it needs: P1 and P3 with long-term-key and KEM reveals (and Diffie–Hellman reveals in the two Muckle designs), P2 with long-term-key reveals, P4 and P5 with session-key reveals only.

**What the table shows, under A1–A5:**

- **Where the key ID is not bound, a misbehaving key server is enough to break the designs.** In Muckle# and Muckle++-style, override or reuse lets Mallory put one QKD key under two key IDs. The two sessions then accept the same session key under different key IDs, and revealing one gives the other: P4, P5 and, through the same traces, P1 and P3 fail (`muckle_sharp.md`, 2.2; `muckle_pp.md`, 2.3). In the honest and leak settings these lemmas hold. In Muckle#, this happens although both sides confirm the key, because the key confirmation does not cover the key ID.
- **Muckle++-style also fails `P4_same_kid_same_key` in every setting**, with either binding: the tag τ0 does not cover the key ID and there is no key confirmation, so Mallory can give Bob another session's key ID and the two sides accept different keys under one ID. No key leaks (`muckle_pp.md`, 2.1).
- **Clermont & Henrich verifies P1, P3, P4 and P5 in all four settings**, and P4 and P5 also with override and reuse together (`clermont_henrich.md`, Verdict). The key ID is in τ2, τ3 and the combiner input c_QKD.
- **Hövelmanns et al. verifies P4 in all four settings and P5 wherever Tamarin reached a verdict** (Section 3 for the open P5 cells).
- **P2 for Bob fails in every design and setting.** These are not attacks: in this lemma, P2 asks for a partner that has already accepted, which the party that sends the last message can never have (`binding-rule.md`, Section 1). The Run-based reading of P2 is in Section 4.

**The secrecy failures of Hövelmanns et al. are not breaks of the hybrid guarantee.** P1 and P3 fail for Alice under leak (24 steps, `tamarin/results/hovelmanns-mac/leak_ltk_kem__P1_secrecy_alice`; the P3 trace has the same rules and reveals) and for Bob under reuse (13 steps, `reuse_ltk_kem__P1_secrecy_bob`). In both, every key source of the attacked session is compromised:

- *Leak.* A Bob session answers Alice's first message unchanged, so it encapsulates exactly Alice's KEM secrets. Mallory reveals that session's KEM secret and leaks the QKD key of another key ID. With both, she recomputes both MACs on the Bob session's reply with the leaked key ID in place of its own, and Alice accepts under that key ID. The Bob session is not Alice's partner by transcript, so the lemma does not count its KEM reveal, although the revealed secret is Alice's.
- *Reuse.* The key server hands Bob's QKD key to a session of another pair of parties, whose session key and KEM secret Mallory reveals; with Bob's own KEM secret revealed as well, she has Bob's key. The lemma counts only leak and override as a broken QKD source, not reuse (the class described in `hovelmanns.md`, 2.5).

So these traces show that the P1 and P3 lemmas are narrower than the hybrid guarantee they stand for ("secret while one key source is uncompromised"), not that the protocol loses a key with one source intact. A lemma that counts a KEM reveal of any session holding the same KEM secret, and reuse as a broken QKD source, should verify in these cases; that rerun has not been done. This reading is mine (with Claude) and is to be checked with my supervisor.

**H1 decision.** The rule looks only at P4 and P5 of the published designs. The unbound designs have P4/P5 lemmas falsified with traces: Muckle# 3 lemma × setting pairs, Muckle++-style 9. The bound designs have none: Hövelmanns et al. 0 (13 verified, 5 without a verdict) and Clermont & Henrich 0 of 20 (`results/s9_supplement.txt`; Figure 7, `results/figs/fig7_h1_verdicts.png`). H1 is therefore **supported**, with one open call: under override with split keys (the attacker sets each part of a QKD key), a guided trace gives two partners of Hövelmanns et al. the same key ID and different session keys, a counterexample to `P4_same_kid_same_key` (`override_split__split_key_partners_differ`, 16 steps; `hovelmanns.md`, 2.3 and Section 4). If split-key override counts as the override setting, H1 is refuted for this design. H1's wording also claims P1–P5 for the bound designs; the rule tests only P4 and P5, and the P1/P3 traces above contradict that wording but not the rule.

## 3. RQ2: the XOR combiner of Hövelmanns et al.

RQ2 asks whether the XOR combination in Hövelmanns et al.'s full protocol, protected by its two one-time MACs, satisfies P5 in each setting.

**Table 3.1.** P5 for the published protocol (Alice / Bob), cloud triage and the Mac's final runs (`results/s9_supplement.txt`).

| Setting | P5 | Why there is no verdict |
|---|---|---|
| Honest | V / V | |
| Leak | V / V | |
| Override | V / – | Bob: no verdict in the cloud (15 min) or on the Mac (out of memory at 8 GB) |
| Reuse | – / – | Out of memory on the Mac; no verdict in the cloud, also with helper lemmas and a bound |
| Override and reuse together | – / – | Out of memory on the Mac |

Under A1–A5, no dependent-key attack on the full protocol was found in any setting. **H2 is not decided**: it predicted a P5 failure under override or reuse, which was not found, so it is not supported; it is refuted only if P5 is verified in all four settings, and three cells have no verdict (`hovelmanns.md`, Section 3).

Three further runs show that the model could have found such an attack:

- **Positive control.** With the MAC order reversed, as in the paper's own counter-example on p. 28, Tamarin finds non-partner sessions with the same key under override (`hovelmanns.md`, 2.2).
- **Binding off.** With the key ID and the party IDs removed from the MACs, P4 and P5 fail under override and reuse and still hold in the honest and leak settings (`hovelmanns.md`, 2.4).
- **Split keys.** Under override with split keys, the MACs authenticate only the MAC part of the QKD key, so two partners can end with the same key ID and different session keys. No session key leaks (`hovelmanns.md`, 2.3).

The disclosure plan is not triggered: no trace is an attack on the published protocol inside the paper's assumptions and claims (`hovelmanns.md`, Section 5).

## 4. RQ3: the minimal key-ID binding rule

Source for this section: `tamarin/results/binding-rule.md`.

**H3 is supported.** On the generic oracle model (the Step 24 handshake with each field of C bindable by MAC or by KDF), the largest rule without key confirmation gives no P2 for Bob in any of the four settings, bound by MAC or by KDF; KDF-bound, P2 for Alice fails too (Section 2, Table). In the designs, P2 for the party that sends the last message fails without its peer's confirmation: in every setting for Muckle++-style and Hövelmanns et al., and under override for Clermont & Henrich, whose MAC from Alice covers the key ID but not the QKD key (`clermont_henrich_p2r-cloud`, 12 steps). The decision assumes monotonicity (binding fewer fields never strengthens agreement), which held in its one test (Section 6), and reads P2 as Lowe's injective agreement with Run events: "a partner session that agrees on the session key, the key ID and both identities", as the methodology words it, rather than the accepted-partner form of Table 2.1.

**Deletion search** (generic model, with key confirmation both ways; Section 3). Modelled fields of C: the key ID, both SAE IDs, the protocol identifier and the transcript hash; the multicast set and the mode flag are not modelled.

- KDF-bound, both deletion orders end at the key ID alone, so the minimal rule is unique there.
- MAC-bound, order A keeps the key ID (needed) and the transcript hash (undecided: one lemma had no verdict); order B was not run.
- The SAE IDs and the protocol identifier can go in every pass.
- The only deletion that breaks a property is the key ID: without it, one QKD key ends up under two key IDs under override, even with key confirmation.

**The rule**, worded with RFC 2119 (Section 4):

- R1. The key ID MUST be bound to the session, by MAC or by KDF.
- R2. Each party MUST receive key confirmation from its peer before it accepts.
- R3. Both SAE IDs and a transcript hash SHOULD be bound.
- R4. A protocol identifier MAY be bound.

**Re-verification** (Section 5). On the generic model, the KDF-bound final rule verifies P1–P5 for both roles in every setting except three pairs with no verdict, the same three that the largest rule leaves open. On copies of the designs with the rule applied (their own binding plus key confirmation both ways), nothing is falsified: Clermont & Henrich verifies all 28 runs of its plan, Muckle++-style 24 (4 without a verdict), Hövelmanns et al. 23 (5 without a verdict), and Muckle#+B verifies P2 for Bob (Run-based) in the honest and leak settings. P1 and P3 were not rerun on these copies.

## 5. RQ4: what protecting the key ID costs

### 5.1 RQ4a: cost per session

E1 ran three sessions on three days (24, 26 and 27 November 2026), each with 1,000 measured runs per cell and key-server latency: 81,000 runs, none excluded (`results/h4_summary.txt`; session checks in `results/e1-session*-check.txt`). Table 5.1 gives the cost per handshake; latencies are the range of the three session medians (`results/rq4a_descriptives.csv`, which also holds p95, p99, IQR and a 95% bootstrap interval for each median).

**Table 5.1.** Cost per handshake; binding off and on together (they do not differ in size). Latencies are medians in ms, the range over the three sessions.

| Design | Bytes on the wire | Messages | QKD key (bits) | Median latency at 0 ms (ms) | at 10 ms | at 50 ms |
|---|---|---|---|---|---|---|
| Baseline X25519 + ML-KEM-768 | 2,344 | 2 | 0 | 0.194–0.196 | 0.87–1.30 | 0.94–1.35 |
| Muckle# | 7,200 | 8 | 256 | 1.334–1.378 | 31.2–32.8 | 112.4–113.0 |
| Muckle++-style | 2,510 | 2 | 256 | 1.187–1.231 | 30.3–31.9 | 111.5–112.0 |
| Hövelmanns et al. | 4,594 | 2 | 512 | 1.206–1.251 | 30.2–32.0 | 111.5–112.1 |
| Clermont & Henrich | 4,660 | 4 | 256 | 1.225–1.272 | 30.2–32.1 | 111.5–112.1 |

- **Binding changes no size**: bytes, messages and QKD key are the same with binding off and on in every design, because the key ID travels in all variants and binding changes only what goes into a MAC or the key derivation.
- **The key server dominates.** Every design makes two key-server calls per handshake, which take a median of 0.89–0.93 ms of the 1.19–1.38 ms at 0 ms injected latency, and 28.3–29.8 ms and 109.5–109.8 ms at 10 and 50 ms (`kme_median_ms`). At 0 ms, the rest of the handshake, cryptography included, takes 0.30–0.45 ms. <!-- A-047: was "The rest of the handshake, cryptography included, takes roughly 0.3–0.5 ms." (the paper was corrected in A-044; this chapter was not) -->
- **The baseline is unauthenticated** and makes no key-server call; the difference to it mixes the cost of QKD with the cost of authentication (limitation L13). Its median rises from 0.19 ms in the 0 ms block to 0.87–1.35 ms in the 10 and 50 ms blocks, although it never calls the key server, so latencies are compared only within a block.

### 5.2 RQ4b: the latency cost of binding (H4)

**H4 is supported.** In all 36 cells (4 designs × 3 latencies × 3 sessions), the 90% rank-based interval of the Hodges–Lehmann shift (binding on minus off) lies inside ±2% of the binding-off median, so each TOST passes at α = 0.05 (`results/h4_summary.txt`; Figure 5, `results/figs/fig5_h4_tost.png`).

- The shifts lie between −0.30% and +0.32%; the interval ends between −0.82% and +0.88%, at most 0.44 of the margin. The largest shift is 140 µs (session 3, Muckle++-style, 50 ms latency; 0.125%). Cliff's delta lies between −0.025 and 0.071 (`results/s9_supplement.txt`).
- In 5 of the 36 cells the interval excludes zero, all with binding on slower: 2.1–3.0 µs at 0 ms latency and the 140 µs above. These shifts are detectable but small, and none appears in all three sessions. The supported claim is therefore "less than 2%", not "no effect".
- Without 1.5×IQR outliers, 36 of 36 cells pass (shifts −0.32% to +0.31%). On CPU time, reported but not deciding, 32 of 36 pass; the four that miss are at 10 or 50 ms latency, where CPU time is noisy (IQR up to 30% of the median), with shifts of −68 to +117 µs in both directions. Every 0 ms cell passes on CPU time.
- With the pre-registered bootstrap interval (10,000 resamples, a sensitivity analysis), 36 of 36 cells pass as well; each bootstrap interval is 0.99–1.01 times as wide as the rank-based one (`results/h4-bootstrap/h4_summary.txt`).

## 6. RQ5: behaviour when the QKD key pool drains

E2 ran each design for 30 replicates of 60 s at refill rates of 10 and 1 kbit/s, each from an empty pool, plus a fault cell with 5% injected key-server failures (10 replicates per design at 10 kbit/s). Every replicate's key accounting balances: no unaccounted bits (`results/h5_summary.txt`).

**Table 6.1.** Medians across replicates (`results/h5_summary.txt`; exact values in `results/h5_replicates.csv`).

| Design | QKD-mode handshakes at 10 kbit/s | at 1 kbit/s | Recovery time at 10 kbit/s (ms) | at 1 kbit/s (ms) | Key wasted in the fault cell (bits per replicate) |
|---|---|---|---|---|---|
| Muckle# | 3.66% | 0.358% | 1.62 | 1.63 | 28,288 |
| Muckle++-style | 3.05% | 0.298% | 1.39 | 1.39 | 29,184 |
| Hövelmanns et al. | 1.53% | 0.150% | 1.21 | 1.22 | 32,256 |
| Clermont & Henrich | 3.22% | 0.314% | 1.21 | 1.22 | 31,744 |

In the main cells, the other handshakes completed in PQ-only fallback and none failed. **H5 is supported** at both refill rates for both outcomes: Kruskal–Wallis p ≤ 1.3e−21, ε² 0.84–0.94; pairwise with Holm, every pair differs in success rate, and in recovery time every pair except Clermont & Henrich against Hövelmanns et al. (`results/h5_tests.csv`; Figure 6, `results/figs/fig6_h5_e2.png`). Without 1.5×IQR outliers all four tests still reject (`results/s9_supplement.txt`).

**The differences are mechanical.** With back-to-back handshakes, every refilled key becomes exactly one QKD-mode session: 2,343 per minute at 10 kbit/s with 256-bit keys, and 1,171 for Hövelmanns et al., whose key is 512 bits (`results/h5_summary.txt`, recovery events). The success rate is therefore keys per minute over handshakes per minute, and recovery time is about one handshake. H5 shows that the designs differ in speed and key size, not that one copes better with starvation. In the fault cell, 5% injected failures waste about 28–32 kbit per replicate in every design.

## 7. What these results do not show

- No computational or information-theoretic security: every Tamarin result holds under A1–A5 (L1–L3).
- Cells without a verdict are not verified (L4): Muckle#'s P1–P3 in the honest and leak settings, Hövelmanns et al.'s P5 under override (Bob) and reuse, and the open cells of the rule's re-verification.
- The binding rule is minimal only within the modelled fields of C, these four designs and this oracle (L7), and its search was run on the generic model, KDF-bound in both orders and MAC-bound in one.
- The benchmark measures Python implementations on one machine against an emulated key server (L10–L12); absolute times do not carry over to real key servers.

The limitations are in `design/07-limitations.ai-draft.md`, and what was actually run, against the plan, in `design/06-methodology.ai-draft.md`, Section 10.

---

## Review with the Step 34 questions (not part of the chapter)

Verdict: the chapter can go to my supervisor as a draft. Its numbers were checked against their files (Table 2.1 against `results/rq1_matrix.md` by script, the rest by hand), and every symbolic result is worded under A1–A5. Two readings still need a decision, and one figure is missing.

1. **Major: two readings decide H1 and H3.** H1 depends on whether split-key override counts, and H3 on the Run-based reading of P2 and on monotonicity. Both are stated where the decision is made (Sections 2 and 4); the supervisor has to choose before the chapter is final.
2. **Major: the analysis of the Hövelmanns et al. secrecy traces is an argument, not a rerun.** Section 2 explains them from the traces; the corrected P1/P3 lemma has not been run. Until it has, write "the traces compromise both key sources", not "P1 holds".
3. **Major: no over-claims found, but two phrases need care.** "Binding adds no latency" must stay "less than 2%" (5.2), and H5 must not be read as a robustness ranking (Section 6).
4. **Minor: a missing figure.** The planned box plots and CDFs for RQ4a (`design/05`, analysis plan) were not redrawn for the three E1 sessions; `results/figs/fig1`–`fig4` are from the 22 Nov run. Table 5.1 and `results/rq4a_descriptives.csv` carry the numbers meanwhile.
5. **Minor: references.** Each design is named by its paper in the design notes; the report chapter needs the citation keys when it is assembled (W4).
6. **Minor: notation.** P1–P5, A1–A5 and C follow `design/04`; "Muckle#+B" and "F\*" are defined where first used.
<!-- AI-END A-040 -->
