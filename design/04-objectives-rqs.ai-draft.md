<!-- AI-BEGIN A-011 -->
<!-- AI draft for Step 10 (logged as A-011). If any of this text goes into the report, declare it as AI-assisted. -->

# Aim, Objectives and Research Questions

## Aim

To find out how hybrid QKD–PQC key exchanges must handle ETSI GS QKD 014 key IDs to keep their security guarantees, and what that handling costs. The project verifies four published designs in Tamarin and benchmarks them against an X25519 + ML-KEM-768 baseline.

## Terms and assumptions

**Oracle settings.** The ETSI GS QKD 014 key server is modelled in four settings:
- **Honest:** each key is delivered once to the master SAE and once to the named slave SAE, then deleted.
- **Leak:** the attacker learns a chosen key.
- **Override:** the attacker chooses the key that is delivered for an ID.
- **Reuse:** the server delivers the same key to two sessions.

**Properties checked:**
- **P1, secrecy.** The attacker does not learn the session key while at least one of the session's key sources (QKD key, KEM secret, Diffie–Hellman secret) stays uncompromised. This is the hybrid guarantee.
- **P2, injective agreement.** Each completed session has exactly one partner that agrees on the session key, the key ID and both identities.
- **P3, forward secrecy.** Long-term keys revealed after a session ends do not expose its key.
- **P4, key-ID consistency.** Two honest sessions that finish with the same session key used the same key ID, and the reverse.
- **P5, no dependent keys.** A session key stays secret even when the keys of non-partner sessions are revealed.
- **P6, no silent downgrade.** If both parties support QKD mode and keys are available, no session completes in fallback mode without both parties agreeing to it. P6 is optional; see Step 28.

**Binding.** The key ID is authenticated as part of the session, either inside a MAC or as a key-derivation input. **Key confirmation** means each party proves it holds the session key before the session is accepted.

**Minimal rule.** A set of fields drawn from the candidate set C = {key_ID, both SAE IDs, multicast set, mode or fallback flag, protocol identifier, transcript hash}, such that dropping any one field breaks at least one of P1–P6. Minimality is relative to C, to these four protocols and to this oracle.

**Symbolic assumptions (A1–A5):**
- A1. Perfect cryptography: the attacker controls the network but cannot break primitives.
- A2. KDF, MAC, KEM and signatures are function symbols; XOR uses Tamarin's built-in theory.
- A3. One key server serves all SAEs, and the SAE–server channel is authentic and confidential.
- A4. The four oracle settings above.
- A5. Unbounded sessions. Any result that needs a bound is labelled "bounded".

**Measured quantities:**
- **QKD key per session:** bits fetched from the key server for one successful handshake.
- **Wasted key:** bits fetched by handshakes that fail.
- **Recovery time:** time from the pool refilling above one session's need to the next successful handshake.
- **Fallback:** a handshake that completes without a QKD key, if the protocol allows that.

## Objectives

| # | Objective | Shown by | Deadline |
|---|---|---|---|
| O1 | Build a Tamarin model of ETSI GS QKD 014 key delivery with the four oracle settings, and validate it by reproducing the dependent-key attack of Hövelmanns et al. (Section 3.3, Fig. 5) | Sanity lemmas hold, and each fails when the rule it checks is removed; the Fig. 5 attack is found without MACs and disappears with them | 7 Mar 2027 |
| O2 | Model four published handshakes on that oracle (Muckle#, a Muckle++-style handshake adapted to ETSI 014, Hövelmanns et al., Clermont and Henrich) and settle P1–P5 for each in every oracle setting, plus P6 if time allows | Results table: protocol × property × setting, with verdicts, attack traces, run time and memory | 18 Apr 2027 |
| O3 | Derive a minimal key-ID binding rule by deleting one field at a time, in a MAC-bound and a KDF-bound variant, and re-verify all four models with it | Rule written with MUST and SHOULD; minimality table (field removed → property broken → trace); re-verification table | 25 Apr 2027 |
| O4 | Build an emulated ETSI GS QKD 014 key server and one Python + liboqs harness, implement the four handshakes and the baseline with binding on and off, and run 50 warm-up plus 1,000 runs per cell | Raw CSV for every cell, environment file, summary tables, plots, and one decision per hypothesis | 25 Apr 2027 |
| O5 | Release the models, code and raw data so that every figure can be rebuilt with one command on a fresh machine, and cross-check one protocol against Clermont and Henrich's own code | Public repository with README and pinned versions, Zenodo DOI, a figure rebuilt on Ubuntu, cross-check note | 16 May 2027 |

## Research questions

- **RQ1.** Which of P1–P6 hold for each of the four handshakes in each oracle setting (honest, leak, override, reuse)?
- **RQ2.** Under A1–A5, does the XOR combination in Hövelmanns et al.'s full protocol, protected by its two one-time MACs, satisfy P5 in each of the four oracle settings?
- **RQ3.** Which minimal set of fields from C, bound by MAC or by KDF, and with or without key confirmation, makes P1–P6 hold in all four handshakes under this oracle?
- **RQ4.** What does protecting the key ID cost?
  - (a) Per session, how much latency, how many bytes on the wire and how many QKD key bits does each handshake use compared with X25519 + ML-KEM-768?
  - (b) How much handshake latency does binding the key ID add?
- **RQ5.** As the QKD key pool drains, how do the four handshakes differ in success rate, wasted key, recovery time and fallback?

## Hypotheses (finalised in Step 11)

- **H1 (RQ1).** Designs that leave the key ID unbound, or use it only as an index, violate P4 or P5 in at least one oracle setting. The MAC-bound and KDF-bound designs satisfy P1–P5 in all four settings.
- **H2 (RQ2).** P5 holds in the honest and leak settings, and fails only under override or reuse.
- **H3 (RQ3).** No rule without key confirmation gives P2 in all four handshakes, so the minimal rule includes key confirmation. This comes from a preliminary toy-model result.
- **H4 (RQ4b).** Binding changes median handshake latency by less than Δ = 2% of the unbound variant's median in the same cell. Δ is fixed before data collection, and the test is TOST.
- **H5 (RQ5).** At refill rates of 10 and 1 kbit/s, success rate and recovery time differ across the four handshakes.

RQ4a is descriptive. Bytes and QKD bits per successful session are fixed by each design and are reported exactly. Latency is reported as a median with a 95% bootstrap confidence interval.

## Alignment matrix

| Objective | RQ | Hypothesis | Method | Output | Roadmap step | Gap |
|---|---|---|---|---|---|---|
| O1 | RQ1–RQ3 (enabling) | — | Tamarin oracle theory; tests that remove one rule at a time; replay of Fig. 5 | `oracle.spthy`, sanity table, Fig. 5 traces | 23–24 | G2 |
| O2 | RQ1 | H1 | One Tamarin model per paper, with a modelling-choices table; lemmas P1–P6 in four settings | Results table with traces, run time and memory | 25, 28 | G1, G2, G6 |
| O2 | RQ2 | H2 | Hövelmanns et al.'s full protocol in four settings; claim worded as "under A1–A5" | Four-row table with traces | 26 | G3 |
| O3 | RQ3 | H3 | Delete one field at a time; MAC-bound and KDF-bound variants; re-verify all models | Binding rule, minimality table, re-verification table | 27 | G3 |
| O4 | RQ4a | — (descriptive) | Benchmark matrix; medians with bootstrap CIs; exact byte and key counts | Cost table, bar charts, CDFs | 15–17, 29–31 | G4 |
| O4 | RQ4b | H4 | Binding on versus off in every cell; TOST on the Hodges–Lehmann shift; Mann–Whitney U with Cliff's delta | Equivalence plot with CIs | 30–31 | G4 |
| O4 | RQ5 | H5 | Runs at constrained refill rates; chi-square or Fisher for success; Kruskal–Wallis with Holm-corrected pairwise tests for recovery time | Success-rate and recovery charts | 30–31 | G5, G6 |
| O5 | All (reproducibility) | — | Fresh-machine rerun; cross-check against Clermont and Henrich's implementation | Release with DOI, README, cross-check note | 32, 35 | — |

If time runs short, cut in this order: P6 (Step 28), multicast in the oracle, the starvation runs behind RQ5, and the cross-check in O5. Never cut O1's validation, RQ2, or RQ3.

---

## Examiner review (Step 10 rubric)

**Coherence with the title and problem: 17/20.**
- **Earns:** the aim, "how hybrid QKD–PQC key exchanges must handle ETSI GS QKD 014 key IDs to keep their security guarantees, and what that handling costs", mirrors the title and the last sentence of the problem statement, and every row of the matrix maps to a gap.
- **Loses:**
  - "Reproducible" in the title is carried only by O5, with no research question (−1).
  - O4 shares its 25 April deadline with O2 and O3 (−1).
  - P6 is optional, so part of RQ1 may go unanswered (−1).

**Research questions: 16/20.**
- **Earns:** RQ3 is scoped to "C", "all four handshakes" and "this oracle", and RQ2 is a claim under A1–A5 that one trace can refute.
- **Loses:**
  - RQ1 asks for 6 properties × 4 protocols × 4 settings = 96 verdicts (−1).
  - RQ4 needs two sub-questions (−1).
  - H2's direction has no cited reason yet (−1).
  - RQ5's "fallback" assumes a fallback that the papers may not define (−1).

| Objective | S | M | A | R | T | Achievable by May 2027? |
|---|---|---|---|---|---|---|
| O1 | ✓ | ✓ | ✓ | ✓ | ✓ | Yes. Medium risk, two weeks after GATE |
| O2 | ✓ | ✓ | ⚠ | ✓ | ✓ | High risk: four models in about six weeks, and XOR slows proofs |
| O3 | ✓ | ✓ | ⚠ | ✓ | ✓ | Depends on O2 |
| O4 | ⚠ | ✓ | ⚠ | ✓ | ✓ | Broad, and overlaps O2 and O3 in April |
| O5 | ✓ | ✓ | ✓ | ✓ | ✓ | Yes. The cross-check depends on the code being available |

**Alignment:**
- Every objective has a research question: O1 enables RQ1–RQ3, and O5 covers reproducibility.
- Only RQ4a has no hypothesis, and it is descriptive by design.
- Every research question has a method.
- The Step 18 toy model and the Step 32 cross-check answer no research question directly. Both are acceptable as training and as validation.

**Title fit:**
- "Symbolic verification" → RQ1–RQ3.
- "Key-identifier handling" → RQ1–RQ3.
- "Benchmarking" → RQ4–RQ5.
- "Reproducible" → O5 only.
- No research question goes beyond the title.

**Fixes:**
1. **Major.** April overload: Step 25 (to 18 Apr), Steps 26–27 (12–25 Apr) and Steps 30–31 (5–25 Apr) overlap. Finish the implementations (Step 29) and an M2 pilot in March, so the full matrix can start before Step 26.
2. **Major.** RQ1 load: rank the properties (P4, P5, P2 first; then P1 and P3; P6 last), and state that an inconclusive lemma is reported as inconclusive and still counts as answered.
3. **Major.** RQ5 fallback: fix one fallback policy for every design in the harness (abort, or continue without QKD) and state it in the methodology. Otherwise RQ5 measures my own design choice.
4. **Minor.** H2: check in Hövelmanns et al. Section 2.5 whether their oracle lets the attacker choose keys (override), and give the reason for the predicted direction with that citation in Step 11.
5. **Minor.** H4: the 2% margin comes from the cloud pilot in the review slides. Rerun a pilot on the M2, check that Δ is above run-to-run noise, and commit Δ before the main runs.
6. **Minor.** Say in the text that reproducibility is a property of the method, tested by O5, and not a research question.
7. **Minor.** RQ4a: values fixed by each design belong in a table, not bar charts. Keep plots for latency.
8. **Minor.** State why Muckle# fills the unbound slot: Section 4 sends the ID in the first message, but Fig. 1 keeps it out of the transcript. Note ETSI TS 104 146 (VMuckle-based, with a single-use rule) as a stretch model after Step 27, since a result on a standard has more impact.
9. **Minor.** Confirm from the full text how Clermont and Henrich carry the key ID. If it is not KDF-bound, use HDKEM's binding as the KDF-bound variant in O3.
10. **Minor.** Give O4 sub-deadlines: testbed 4 Apr, runs 18 Apr, analysis 25 Apr.
<!-- AI-END A-011 -->
