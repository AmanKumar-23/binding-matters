<!-- AI-BEGIN A-014 -->
<!-- AI draft for Step 12 (logged as A-014). If any of this text goes into the report, declare it as AI-assisted. -->
<!-- Terms, P1–P6, A1–A5 and C: design/04-objectives-rqs.ai-draft.md. Hypotheses and operational definitions: design/05-hypotheses.ai-draft.md. -->

# Methodology

## 1. Overview

The project runs two tracks on the same protocols and joins them at the binding rule. Track A checks each design symbolically in Tamarin against an ETSI GS QKD 014 key-delivery oracle. Track B implements the same designs in Python and measures them against an emulated key server. A track produces results only after it has reproduced a known result: the dependent-key attack of Hövelmanns et al. [@hovelmanns2025qkd].

```mermaid
flowchart LR
  P[Published designs] --> M[Tamarin models on the ETSI 014 oracle]
  P --> I[Python implementations on the emulated key server]
  M --> VA[Validation A: sanity lemmas with mutations, Fig. 5 replay]
  I --> VB[Validation B: unit tests, attack demo, test vectors]
  VA --> RA[RQ1–RQ3: verdicts, traces, binding rule]
  VB --> RB[RQ4–RQ5: latency, bytes, QKD key, scarcity]
  RA -->|rule applied to code| RB
```

## 2. Protocols and variants

| Design | Source | Key-ID handling | Binding switch ("off" = key ID and SAE IDs removed from the MAC or KDF input, with the same number of MAC and KDF calls) |
|---|---|---|---|
| Muckle# | [@battarbee2025quantumsafe] | Sent in the first message (Section 4), not in the transcript (Fig. 1) | Off = as published, modelled on the Section 4 version because the responder needs the key ID to fetch the key. On = my extension, which adds the key ID and SAE IDs to the KDF input. It is labelled "Muckle#+B" and is not the published protocol |
| Muckle++-style | [@garms2024experimental], adapted to ETSI 014 | Index into the QKD key material | Off = index only. On = the key ID and SAE IDs added to the KDF input |
| Hövelmanns et al. | [@hovelmanns2025qkd] | Two one-time MACs over the transcript; session key = XOR of the remaining material | On = as published. Off = the key ID (and SAE IDs, if present) left out of the MAC input; the MACs stay |
| Clermont & Henrich | [@clermont2026best] | Key ID in both MAC tags τ2 and τ3 and in the combiner context c_QKD = A‖B‖qkdKeyId (Fig. 3, Section 4) <!-- A-025: was "Multi-input KDF (key-ID handling to confirm from the full text)" --> | On = as published. Off = the key ID left out of τ2, τ3 and c_QKD, and the SAE IDs out of c_QKD <!-- A-025: was "left out of the KDF input"; τ2 and τ3 would keep the binding --> |
| Baseline | X25519 + ML-KEM-768, ML-KEM secret first; key agreement only, with no authentication | No QKD | — |

Four generic variants already exist from the Semester VII prototype (A-013): unbound, bound (key ID and SAE IDs in HKDF), bound with key confirmation, and XOR (the Fig. 5 pattern). They serve as validation controls, not as results about published designs.

**Fallback policy.** One policy applies to every design. If a key request fails, the handshake continues without the QKD share and sets a PQ-only mode flag. This is my choice, not the papers', so RQ5 results describe this policy, not the designs as published. For a design that keys its authentication with QKD material, what PQ-only mode means is fixed per design in Step 29 (done in S3: `bench/protocols/DESIGNS.md`, Section 4). <!-- A-025 -->

## 3. Track A: symbolic verification

**Tool.** Tamarin 1.12.0 with Maude 3.5.1, installed locally on the M2. Every result records the command, the `-D` flags, the wall time and the peak memory (`/usr/bin/time -l`).

**Adversary.** Dolev–Yao control of the network under A1–A5. The four oracle settings are compiled from one theory with `-D` flags:
- Honest: no oracle attacker rules.
- Leak: a rule `OracleLeak(keyID)` gives the attacker a chosen key.
- Override: a rule `OracleOverride(keyID)` lets the attacker choose the delivered key.
- Reuse: a rule `OracleReuse(keyID)` delivers one key to two sessions.

Each power has its own action fact, so a trace shows which power it used. Reveal rules for each session's KEM and Diffie–Hellman secrets let P1 test the hybrid guarantee: the session key must stay secret while any one of its key sources is uncompromised.

**Oracle rules:**
- `Get key` creates a fresh key and key ID for a master–slave pair and delivers it once to the master.
- `Get key with key IDs` delivers the same key once, only to the named slave. One-time delivery uses linear facts, and the server deletes each key after delivery.
- Several SAE pairs share the server (multi-tenancy).
- Multicast through `additional_slave_SAE_IDs` comes last and is the first item cut.
- The SAE–server channel is a secure channel (A3), matching ETSI 014's TLS.

**Protocol models.** Each model follows the protocol figure of its paper, message by message. A modelling-choices table lists every simplification and whether it could hide or create an attack. KEMs are modelled as encapsulation with a decapsulation equation, X25519 with the Diffie–Hellman builtin, XOR with the built-in theory, and the KDF and MAC as free functions (A2).

**Lemmas.** Each property becomes one lemma, worked in this order: P4, P5 and P2 first, then P1 and P3, and P6 last.

| Property | Lemma idea |
|---|---|
| Executability | An exists-trace lemma per role, so no other lemma passes because the model cannot run |
| P1 secrecy (hybrid) | The attacker never knows a session key unless it revealed that key or the session's long-term keys, or compromised every key source of the session: the QKD key (leak), the KEM secret and the Diffie–Hellman secret (reveal rules) |
| P2 injective agreement | Each accepted session has exactly one partner session agreeing on the session key, the key ID and both identities |
| P3 forward secrecy | As P1, but long-term keys may be revealed after the session ends |
| P4 key-ID consistency | No two honest sessions finish with the same key and different key IDs, or the same key ID and different keys |
| P5 no dependent keys | P1 for the test session while the keys of non-partner sessions are revealed. Partners are sessions with matching transcripts, never sessions that only share a key ID, so a swapped key ID cannot make two sessions partners |
| P6 no silent downgrade | No session ends in PQ-only mode while QKD keys were available and both parties supported QKD, unless both parties agreed to fall back |

**Proof procedure.** Run `tamarin-prover --prove=<lemma> -D=<setting> <model>.spthy` per lemma.
- Each lemma gets 4 h. P4 and P5, on which H1 and H2 rest, get up to 8 h. A lemma with no verdict at its limit, or whose run runs out of memory, is reported as inconclusive.
- A non-terminating lemma gets help in this order: a sources lemma or `--auto-sources`, `[reuse]` helper lemmas, then a proof-ranking oracle.
- Every falsified lemma keeps its trace (text and graph) under `tamarin/results/`.

**XOR dispute (RQ2).** Hövelmanns et al.'s full protocol in all four settings. Each result is worded "under A1–A5, a symbolic attack was (or was not) found".

**Binding rule (RQ3):**
1. H3 first: the largest rule (all of C) without key confirmation, bound by MAC and by KDF, on all four designs.
2. The search runs on the Step 24 generic oracle model, where proofs take minutes rather than hours. It starts from all of C, bound by MAC and by KDF, with key confirmation if step 1 shows it is needed. Fields are removed one at a time in a fixed order. A removal is kept if every property still verifies; otherwise the lemma that breaks and its trace are recorded. Under monotonicity one pass is enough, and a second pass in another order shows whether the minimal rule is unique. This comes to a few dozen checks.
3. The final rule is re-verified on all four designs in all four settings. For each field in it, the deletion that broke the generic model is repeated on one design to confirm that the trace carries over.
4. The monotonicity assumption behind H3 is tested once, on one design, with a smaller rule.

**Validation, done before any new result:**
- **VA1, mutation tests.** Each sanity lemma (executability, at-most-once delivery without reuse, key secrecy without leak) must fail under a named mutation of the rule it checks. Each mutation and its result is recorded in a table.
- **VA2, Fig. 5 replay.** In the oracle-based model, the dependent-key attack must appear without MACs and disappear with them, for the right reason (executability still holds). The Semester VII toy model already shows the pattern: key secrecy is falsified for XOR, and agreement is verified only with key confirmation.
- **VA3, symbolic against concrete.** Every generic variant's verdict must match the attack demo in code. It did on 21 Nov 2026.

## 4. Track B: benchmark

**Testbed.**
- **Key server.** An emulated ETSI GS QKD 014 key server: FastAPI on 127.0.0.1, one process per latency setting. It has a finite pool with a refill rate, injected latency (`asyncio.sleep`), a failure probability and a key-reuse fault mode. The caller's identity comes from an `X-SAE-ID` header instead of mutual TLS.
- **Handshake.** Both parties run in one Python process and exchange serialized messages through an in-memory channel. Only the key-server calls go over HTTP, through one `httpx` client per party with keep-alive.
- **Primitives.** liboqs 0.16.0 for ML-KEM-768; `cryptography` 50.0.2 for X25519, HKDF-SHA256 and HMAC-SHA256.

**Implementations.** Each published design is implemented from its paper (Step 29) and comes with tests:
- both parties derive the same key;
- a tampered message fails;
- each QKD key is used once;
- swapped key IDs are caught when binding is on;
- a replayed key ID is refused.

Where the code of a design is available, a fixed-seed test vector must give the same session key in both implementations.

**Measurement.** As defined in Step 11. Latency covers the whole handshake call, from before any key generation to both parties holding the key, using `time.perf_counter_ns()`. Because both parties run one after the other in one process, this is compute plus key-fetch time, not network latency. The number of messages per design is recorded, so readers can add their own round-trip time. Key-fetch time, CPU time, bytes per direction, QKD bits, success and fallback are recorded per run. Per-component timers (key fetch, KEM, Diffie–Hellman, KDF and MAC) are added in Step 29, with a test that the parts add up to the total.

**Experiment E1 (RQ4, H4):**
- **Design.** 9 cells per latency setting (baseline plus four designs × binding on and off) × nominal key-server latency of 0, 10 and 50 ms, with unlimited refill.
- **Blocks.** Each latency setting is its own block of runs, with its own key-server process: 50 warm-up runs per cell, then 1,000 measured runs per cell, in random order with seed 2026. GC is disabled within each 200-run sub-block, with 5 s of cooldown between sub-blocks.
- **Comparisons only within a block.** The baseline never calls the key server, yet on 21 Nov it took 0.189 ms in the 0 ms block and 1.118 ms in the 10 ms block (0.57–0.67 ms in the 10 ms blocks of 3 Nov), most likely because the CPU idles while hybrid runs wait for the key server. Cross-block differences are therefore reported, but never tested.
- **Idle-effect mitigation.** A 1 ms busy-wait before each timed run will be tried in the pilot. It is kept only if it brings the baseline in the 10 ms block back within 10% of the 0 ms block. Pilot P0 (24 Nov 2026): not kept, 3.98× with it against 4.87× without (`logs/preregistration.md`). <!-- A-026 -->
- **Measured, not nominal, latency.** Results use the measured key-fetch time. A nominal 10 ms measured about 14 ms per call on 21 Nov.
- **Where H4 is informative.** At 10 and 50 ms most of the margin Δ (2% of the median) is injected delay, so the 0 ms cells carry the H4 result. The same TOST, with Δ set to 2% of the unbound median CPU time, is run on CPU time as a secondary analysis.
- **Sessions.** The full E1 matrix is run in three sessions on different days. Across the four M2 runs so far (three on 3 Nov, one on 21 Nov), the unbound median ranged from 26.0 to 30.0 ms at 10 ms, but only from 1.12 to 1.14 ms at 0 ms. Analysis stays within each session, and the spread between sessions is reported.

**Experiment E2 (RQ5, H5):** refill of 10 and 1 kbit/s × four designs × 30 replicates. Each replicate starts a fresh key server with an empty pool and runs back-to-back handshakes for 60 s at 0 ms injected latency, with one SAE pair. Under the fallback policy almost every handshake completes, so H5's success outcome is a session completed in QKD mode; PQ-only completions are reported as the fallback rate. Results are also reported against the ratio of refill rate to demand (the bits per second the observed handshake rate would need). One extra cell with a non-zero failure probability, fixed in the pilot, exercises wasted key, which designs that fetch one key per handshake may otherwise never show.

**Pilot P0.** 200 runs per cell on the M2 before E1. It estimates spread, the effect of the busy-wait, the recovery events per E2 replicate (at least 5 needed), and H4's power by the Step 11 simulation. H4 needs every TOST to pass (4 designs × 3 latencies × 3 sessions = 36), so the simulation targets 80% power for the whole set, not for one cell. The pilot results and Δ are committed to git before E1 starts.

**Run conditions:**
- Charger connected, Low Power Mode off, other apps closed, and `caffeinate -i` around each session.
- Thermal pressure logged per sub-block. A sub-block with a level above 0 is rerun (the rerun is added to the harness in Steps 15–16).
- No Tamarin proofs or other heavy work run during a benchmark session.

**Machine time.** About 40 minutes per E1 session (three sessions) and about 4 hours for E2. These are overnight runs, kept out of the days spent on Tamarin work.

## 5. Analysis and figures

| RQ | Hypothesis | Analysis (details in Step 11) | Table or figure |
|---|---|---|---|
| RQ1 | H1 | Decision rule on verdicts; inconclusive lemmas counted | Verdict matrix: design × property × setting |
| RQ2 | H2 | Decision rule on P5 per setting | Four-row table and the attack trace graph |
| RQ3 | H3 | Field deletion; re-verification | Binding rule; minimality table |
| RQ4a | — | Median, p95, p99, IQR, 95% bootstrap CI; exact bytes and QKD bits | Cost table; box plots and CDFs |
| RQ4b | H4 | TOST on the Hodges–Lehmann shift, per cell and session; intersection–union; CPU time as a secondary test | Equivalence plot: CI against ±Δ |
| RQ5 | H5 | Kruskal–Wallis on replicate values; pairwise Mann–Whitney U with Holm | Success rate and recovery time by refill rate |

- **Families for the Holm correction.** H5's six pairwise tests per metric and refill rate form one family. The superiority tests reported next to H4 form one family per session.
- **Outliers.** Flagged by the 1.5×IQR rule, never deleted. Results are reported with and without them.
- **Statistical against practical.** Every test is reported with its effect in ms and %, and with Cliff's delta. Example: on 21 Nov, key confirmation added 0.018 ms at 0 ms (1.6%, Cliff's delta 0.13, Holm-adjusted p < 0.001).

## 6. Threats to validity

| Kind | Threat | Mitigation |
|---|---|---|
| Internal | The timed interval includes Python overhead that can hide small crypto differences | One process, the same code path for every design; compare designs only within a block; report CPU time next to wall time |
| Internal | Garbage collection, thermal throttling on a fanless M2, CPU idle effects, run-order drift | GC off per sub-block; thermal level logged and hot sub-blocks rerun; randomised order; busy-wait if the pilot supports it; three sessions |
| Internal | HTTP keep-alive and connection reuse differ by design | One reused client per party for every design; key-fetch time recorded separately |
| External | Emulated key server, no mutual TLS, loopback only, both parties in one process | Report key-fetch time and message counts separately so readers can add their own server and network delays; state the limitation |
| External | One laptop, Python rather than C or Go | Report ratios as well as absolute times; cross-check one design against Clermont & Henrich's implementation if it is available |
| Construct | The baseline agrees a key but authenticates nobody, so cost over it includes authentication | Baseline named as key agreement only; per-component timers (Step 29) |
| Construct | Models may not match each paper or ETSI 014 | Modelling-choices table per design; oracle mismatch table against ETSI 014 and Hövelmanns et al.'s oracle; Fig. 5 replay |
| Construct | Abstractions (free-function KDF and MAC, XOR theory, KEM equation) can hide or invent attacks | Each falsified trace is checked by hand against the paper; attacks are confirmed in code where the generic variants allow |
| Construct | A lemma may not say what its name claims | Executability lemmas; mutation tests; lemma text reviewed against the paper's definitions (Step 25) |
| Construct | The fallback policy, Muckle#+B and the binding-off variants of the bound designs are my own | Labelled as such everywhere, and kept out of claims about the published protocols |
| Conclusion | Multiple comparisons; equivalence confused with non-significance; outliers | Holm families defined in advance; TOST for any "no cost" claim; analysis with and without outliers |
| Reproducibility | Versions, seeds, data | `requirements.txt` pinned; seed 2026; Tamarin 1.12.0 and Maude 3.5.1 with flags in `run_tamarin.sh`; raw CSV and environment JSON for every run; the git commit will be added to the environment JSON |

## 7. Reproducibility

- `./setup_mac.sh` builds the environment once. `./run_all.sh` reruns the tests, the attack demo, the prototype benchmark (0 and 10 ms), the analysis and the toy Tamarin proofs.
- Every benchmark run writes `data/raw/bench_<time>.csv` and `bench_<time>_env.json` (machine, OS, Python, library versions and arguments). The git commit, power source and Low Power Mode state are added in Steps 15–16.
- Every experiment has one command:

| Experiment | Command (repo root, inside `.venv`) | Output | Feeds |
|---|---|---|---|
| Unit tests | `python -m pytest -q tests` | Terminal | Validation B |
| Attack demo | `python -m attacks.dependent_key_demo` | `results/attack_demo.txt` | VA3 |
| Toy Tamarin models | `./tamarin/run_tamarin.sh` | `results/tamarin_summary.txt`, `tamarin/out_<variant>.txt` | VA2, VA3 |
| Oracle models | Added in Steps 23–25: one script runs every design × setting × lemma with the Section 3 flags | `tamarin/results/` | RQ1–RQ3 |
| Pilot P0 | `python -m bench.harness --protocols <names from Step 29> --latencies 0,10,50 --runs 200 --warmup 50 --block 200 --cooldown 5 --seed 2026 --kme-args="--seed 2026"` | `data/raw/bench_<time>.csv` and `_env.json` | Δ, power, busy-wait |
| E1 session | The same command with `--runs 1000` | As above | RQ4 |
| E2 | Added in Step 30 (starvation mode) | `data/raw/` | RQ5 |
| Tables and figures | `python -m analysis.analyze data/raw/bench_<time>.csv` | `results/summary.csv`, `results/tests.csv`, `results/figs/` | RQ4 |

- The artifact release (Step 35) adds a README tested on a fresh Ubuntu machine and a Zenodo DOI.

## 8. Ethics and disclosure

There are no human participants and no personal data. The AI assistance used for this project is logged in `logs/ai-use.md` and will be declared in the report and the paper.

If Track A finds an attack on a published protocol or on ETSI TS 104 146 that works inside the authors' own assumptions:
1. Within one week of confirming it, I send the trace and a short write-up to the paper's corresponding author. For TS 104 146 it goes through the ETSI CYBER secretariat. My supervisor is copied.
2. I then wait 45 days before any public posting (preprint, public repository, Zenodo). The wait is extended if the authors ask for time to respond.
3. Journal submission under confidential review can go ahead during the wait.
4. The paper says who was told, when, and what they replied.

Attacks that need a power outside the authors' assumptions, such as key reuse by the server, are reported as limits of those assumptions, without a disclosure delay. The authors still receive the write-up before it is published.

## 9. Schedule changes from Step 10

| Window | Work |
|---|---|
| Up to 4 Apr | Implementations (Step 29) |
| By 11 Apr | Pilot P0 and E1 session 1 |
| 12–25 Apr | Steps 26–27 during the day; E1 sessions 2–3 and E2 overnight on days without Tamarin runs |

This removes the April overload found in the Step 10 review.

<!-- AI-BEGIN A-040 -->
## 10. What was actually run (sprint, 22–27 Nov 2026)

The sprint (`logs/prompt-pack-v3-sprint.md`) moved Steps 19–38 into one week. This section lists where the work differs from Sections 1–9; everything not listed ran as written. Results: `report/results.ai-draft.md`.

**Track A**
- **Machines and limits.** Every model ran first as a triage in Claude's cloud workspace (Tamarin 1.12.0, Maude 3.5.1, 2 vCPUs, about 6 GB, Tamarin's heap capped at 5.4 GB), with 5–15 minutes per lemma. The final runs on the M2 used the Section 3 limits (4 h per lemma, 8 h for P4 and P5) with the same heap cap. Pass 1 reran the 262 runs that had a cloud verdict and reproduced every one; pass 2 ran between E1 sessions and is incomplete (`tamarin/results/mac-final.md`). On the 8 GB Mac, all 32 runs without a verdict ran out of memory, after a median of 29 minutes, long before their 4 or 8 h limit. The plan-B machine with more memory (fix 13) was not used. Both machines' runs are in `tamarin/results/verdicts.csv`.
- **Settings and reveals.** Besides the four settings, some lemmas ran with override and reuse together, and Hövelmanns et al.'s P5 also with leak and override or reuse. For Hövelmanns et al., override was also run with split keys (`-D=SPLIT_KEYS`: the attacker sets each part of a QKD key), and the reversed MAC order of the paper's p. 28 served as a positive control. Reveal rules are switched per lemma: P1 and P3 with long-term-key and KEM reveals (and Diffie–Hellman reveals in the two Muckle designs), P2 with long-term-key reveals, P4 and P5 with session-key reveals only.
- **Search aids.** Where a lemma had no verdict, pinned exists-trace lemmas were used; a trace they find that is also a trace of the lemma's configuration is reported as F\*. Hövelmanns et al.'s P5 also got helper lemmas and a bound (`BOUND2`), without a verdict.
- **Not modelled.** Multicast (`additional_slave_SAE_IDs`), so the multicast set left C; the mode or fallback flag; P6 and the downgrade lemma (cut first in the sprint).
- **P2.** The design lemmas ask for a partner that has already accepted, which the party that sends the last message can never have. S8 added the wording of this methodology, Lowe's injective agreement with Run events, in copies of the designs (`*_p2r`, `*_kc`). Which reading the report uses is a decision for my supervisor.
- **Binding rule (RQ3).** The generic model is the Step 24 handshake with four fields of C bindable by MAC or by KDF: the key ID, both SAE IDs, the protocol identifier and the transcript hash. H3's largest rule ran on the generic model; on the designs, H3 was checked with each design's own binding. Before the search, the KDF-bound key changed from KDF(q_s XOR k_pqc,s, F) to one multi-input KDF, because the XOR left a lemma without a verdict (`tamarin/results/binding-rule.md`, Section 1). KDF-bound, both deletion orders ran; MAC-bound, order A only. Monotonicity was tested once on the generic model, not on a design. The final rule was re-verified on copies of the designs with key confirmation both ways (`*_kc`), without P1 and P3.
- **Validation.** VA1 and VA2 as planned (`tamarin/results/sanity.md`, `fig5-replay.md`).

**Track B**
- **E1.** Three valid sessions on 24, 26 and 27 Nov, about 31 minutes each, 1,000 runs per cell, no busy-wait (pilot P0) and no re-warm. Session 2 was rerun: its first attempt on 25 Nov ran on battery power (invalid under rule (a)), and a second start the same day was stopped after a minute (deviation 2, `logs/preregistration.md`, Section 6). The analysis used the three valid files only.
- **H4's interval.** The rank-based interval is primary and the bootstrap a sensitivity analysis (`logs/preregistration.md`, Section 2), as the hypotheses document now says.
- **E2.** As planned: 240 main and 40 fault-cell replicates. The fault cell ran on battery power (deviation 1).
- **Not run:** the mutual-TLS sensitivity cell (fix 10), a two-pair E2 replicate (fix 11), the block bootstrap over sub-blocks (limitation L14), the cross-check against Clermont & Henrich's Go code (S10), and the box plots and CDFs of RQ4a for the three E1 sessions.
- **Analysis.** H4 and H5 by `analysis/h4.py` and `analysis/h5.py`, as pre-registered; effect sizes, sensitivity checks and figures by `analysis/s9.py`; decisions in `analysis/notes/02-decisions.md`.
<!-- AI-END A-040 -->

---

## Referee review (Step 12, 21 Nov 2026)

**Verdict: 32/40.** The done-when test, "an outsider could rerun every experiment from this section alone", is not met yet. The tests, attack demo, toy Tamarin models, prototype benchmark and analysis rerun from Section 7, but E2 and the oracle models have no command until Steps 23–25 and 30. Coverage is complete: every hypothesis has a test, and every RQ ends in a table or figure (Section 5).

| Area | Max | Score | Passage that earns marks | Passage behind the deductions |
|---|---|---|---|---|
| Verification | 15 | 13 | "Each power has its own action fact, so a trace shows which power it used." | "key-ID handling to confirm from the full text" (−1); "KEMs are modelled as encapsulation with a decapsulation equation" (−0.5); 8 GB RAM for XOR proofs (−0.5) |
| Benchmark | 12 | 9 | "Cross-block differences are therefore reported, but never tested." | "what PQ-only mode means is fixed per design in Step 29" (−1.5); "with one SAE pair" (−0.5); "instead of mutual TLS" (−0.5); thermal rerun, seed pass-through and busy-wait still to build (−0.5) |
| Analysis | 7 | 6 | "the simulation targets 80% power for the whole set, not for one cell" | "As defined in Step 11" and "by the Step 11 simulation", while Step 11 still disagrees on four points (−1) |
| Reproducibility and ethics | 6 | 4 | "Every experiment has one command" | "Added in Step 30 (starvation mode)" (−1); "I then wait 45 days before any public posting" against the 16 May artifact (−0.5); Homebrew versions float (−0.5) |
| **Total** | **40** | **32** | | |

### Fixes

**Major**
1. Define PQ-only mode per design before Step 29. Where a design keys its authentication with QKD material (check where Hövelmanns et al.'s one-time MAC keys come from), "continue without the QKD share" changes the protocol. P6 and RQ5 both rest on this definition.
2. Clermont & Henrich's key-ID carriage is still unknown, so one of the four models and its binding switch are undefined. Get the full text through the library login, or the authors' code.
3. The disclosure window collides with O5. An attack found by 25 Apr plus 45 days ends about 9 June, after the 16 May artifact. Agree with the supervisor on an embargoed Zenodo record for the attack-specific files, or leave them out of the first release.
4. The done-when test fails: E2 and the oracle models have no command, and P0 and E1 wait for protocol names from Step 29. Fill the Section 7 table as each piece lands and recheck at Step 30.

**Minor**
5. Align Step 11 (A-012) with this section: H5 success is QKD-mode completion; P4 and P5 get 8 h; GC is off per sub-block, not per run; the git commit goes in the environment JSON, not on every CSV row; power is for the whole intersection–union test; CPU time gets a secondary TOST.
6. The harness does not pass its seed to the key server (`--seed` defaults to None). Pass it by default (Steps 15–16).
7. The environment JSON lacks the git commit and dirty flag, the power source, the Low Power Mode state and the Tamarin and Maude versions. Add them (Steps 15–16).
8. Thermal pressure is read only at the start of each sub-block, and the rerun is not implemented. Read it at the end too, and add the rerun.
9. The 1 ms busy-wait is untested and may itself change the timing. Let the pilot decide, and report both versions if it is kept.
10. Without mutual TLS, key-fetch time understates a real ETSI 014 deployment. Add one mTLS sensitivity cell (uvicorn can serve TLS and require client certificates).
11. E2 has one SAE pair, so nothing competes for the pool, although Track A models a multi-tenant server. State this, or add a two-pair replicate.
12. A KEM modelled only by its decapsulation equation misses KEM binding properties. Read Cremers, Dax and Medinger, "Keeping Up with the KEMs" (ACM CCS 2024), before Step 25, and add it to Zotero if used. (Cited from general knowledge; verify.)
13. On 8 GB of RAM, XOR proofs may run out of memory before the time limit. Name a machine with more memory and the same tool versions as plan B, and record the machine in each results file.
14. Homebrew installs of Tamarin and Python move between versions. Record the exact versions and give a pinned fallback install in the setup notes.
15. ETSI's preferred channel for reporting a flaw in a published TS is unverified. Check it before relying on the TC CYBER secretariat.
16. Fix the exact field order and encoding of Muckle#+B and of each binding-off variant in Step 29, so the on/off contrast can be reproduced.

### Changes after the review
- 21 Nov 2026, during Step 13: P1 now tests the hybrid guarantee, with reveal rules for the KEM and Diffie–Hellman secrets (missed in the review above). The baseline is named as key agreement only, with per-component timers. E2 adds the refill-to-demand ratio and a fault-injection cell.
<!-- AI-BEGIN A-025 -->
- 24 Nov 2026, sprint S3: PQ-only mode per design (item 1) and the exact fields and encoding of every binding-on and binding-off variant (item 16) are fixed in `bench/protocols/DESIGNS.md`. Clermont & Henrich's key-ID carriage is confirmed from the full text (item 2): the key ID is in τ2, τ3 and c_QKD, so their binding-off variant removes it from all three.
<!-- AI-END A-025 -->
<!-- AI-END A-014 -->
