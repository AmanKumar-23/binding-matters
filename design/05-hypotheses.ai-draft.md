<!-- AI-BEGIN A-012 -->
<!-- AI draft for Step 11 (logged as A-012). If any of this text goes into the report, declare it as AI-assisted. -->

# Hypotheses, Variables and Operational Definitions

Properties P1–P6, the oracle settings, assumptions A1–A5 and the candidate field set C are defined in `design/04-objectives-rqs.ai-draft.md`.

## Hypotheses

| ID | RQ | Hypothesis | Null | Kind | Decision rule |
|---|---|---|---|---|---|
| H1 | RQ1 | Muckle# (unbound) and the Muckle++-style design (index only) each violate P4 or P5 in at least one oracle setting. Hövelmanns et al. (MAC-bound) and Clermont and Henrich (KDF) satisfy P1–P5 in all four settings. | Bound and unbound designs get the same P4 and P5 verdicts in every setting. | Deterministic (Tamarin) | **Supported** if each unbound or index-only design has at least one falsified P4 or P5 lemma with a trace, and no bound design has one. **Refuted** if a bound design has a falsified P4 or P5 lemma, or an unbound design verifies both in all settings. Judged only on lemmas with a verdict; inconclusive lemmas are counted and reported. |
| H2 | RQ2 | In Hövelmanns et al.'s full protocol, P5 holds in the honest and leak settings and fails in override or reuse. | P5 holds in all four settings. | Deterministic | **Supported** if P5 is verified in honest and leak and falsified in override or reuse. **Refuted** if P5 is verified in all four settings (the null), or falsified in honest or leak. A failure in honest or leak is an attack inside the authors' own model and triggers the disclosure plan. |
| H3 | RQ3 | No binding rule without key confirmation gives P2 in all four handshakes. | Some rule without key confirmation gives P2 in all four. | Deterministic | Test the largest rule (every field in C), bound by MAC and by KDF, without key confirmation. If neither gives P2 in all four handshakes, no smaller rule can either, so H3 is **supported**. This assumes that binding fewer fields never strengthens agreement (monotonicity). **Refuted** if either variant gives P2 in all four. |
| H4 | RQ4b | For every design with a binding switch, at unlimited refill and each key-server latency (0, 10, 50 ms), binding changes median handshake latency by less than Δ. | In at least one cell the shift is Δ or more. | Statistical (equivalence) | TOST per cell at α = 0.05: equivalence if the 90% interval of the Hodges–Lehmann shift lies inside (−Δ, +Δ) (rank-based interval, pre-registered 24 Nov 2026 in `logs/preregistration.md`; the bootstrap interval is a sensitivity analysis) <!-- A-026: was "the 90% bootstrap CI of the Hodges–Lehmann shift" -->. **Supported** only if every cell passes (intersection–union test, so no correction for multiple cells). |
| H5 | RQ5 | At refill rates of 10 and 1 kbit/s, the four designs differ in success rate and in recovery time. | Both metrics have the same distribution across the four designs. | Statistical | Kruskal–Wallis per refill rate and metric on replicate-level values, α = 0.05. If significant, pairwise Mann–Whitney U with Holm correction across the 6 pairs. |

- **H2 rationale.** Hövelmanns et al.'s oracle removes a key once it has been delivered and serves a single tenant [@hovelmanns2025qkd], so the reuse setting breaks its assumptions. Whether it also excludes override must be checked in their Section 2.5.
- **H3 rationale.** The preliminary toy model in the Sem VII review shows the KDF-bound variant failing agreement until key confirmation is added.
- **Δ.** Δ is 2% of the unbound variant's median latency in the same cell. It is a practical-relevance margin, not a noise estimate, and it is committed to git before the main runs.
- **Dropped hypothesis.** The roadmap's starting hypothesis "QKD key use differs by protocol" is dropped. QKD bits per successful session are fixed by each design, so they are reported exactly and checked for constancy; any variation between runs would reveal a bug.

## Variables

### Independent

| Variable | Levels | Used in |
|---|---|---|
| Protocol | baseline (X25519 + ML-KEM-768), Muckle#, Muckle++-style, Hövelmanns et al., Clermont and Henrich | Benchmark; Tamarin (all except the baseline) |
| Binding | on, off (only where the design has a meaningful switch; defined per protocol in Step 29) | Both |
| Key-server latency | 0, 10, 50 ms added to every key-server response | Benchmark |
| Refill rate | unlimited, 10 kbit/s, 1 kbit/s | Benchmark |
| Oracle setting | honest, leak, override, reuse | Tamarin |
| Binding rule | subset of C; MAC or KDF; key confirmation on or off | Tamarin (Step 27) |

### Dependent

| Variable | Unit | Measurement rule |
|---|---|---|
| Lemma verdict | verified / falsified / inconclusive | `tamarin-prover --prove=<lemma>` on Tamarin 1.12, with the flags recorded in the results file. Inconclusive if there is no verdict within 4 h, or if the process runs out of memory |
| Proof cost | s, MB | Wall time and maximum resident set size from `/usr/bin/time -l` |
| Attack trace | rule count, oracle rules used | For each falsified lemma: the number of rule instances in the trace, and which leak, override or reuse rules it uses |
| Handshake latency | ms (stored in ns) | Both parties run in one Python process and pass serialized messages through an in-memory channel. t0 = `time.perf_counter_ns()` when the initiator starts the handshake, before any key generation or key-server call. t1 = the later of the two parties' "session key derived" timestamps. Latency = t1 − t0, so key-server calls (HTTP to 127.0.0.1) fall inside it |
| Key-fetch time | ms | Sum of the durations of all key-server calls in one handshake, timed the same way |
| Bytes on the wire | bytes, per direction | Sum of `len()` over the serialized handshake messages in each direction. Key-server HTTP bytes are recorded separately |
| QKD key per successful session | bits | Key size × number of distinct QKD keys the session consumes. The master's and the slave's fetch of one key count once |
| Wasted key | bits | Key bits removed from the pool by handshakes that do not complete |
| Success | 0/1, plus cause | 1 if both parties derive the same session key without aborting within 5 s. Otherwise 0, with the cause: empty pool, time-out, MAC failure or key mismatch |
| Fallback | 0/1 | 1 if the session completed with the mode flag set to PQ-only |
| Recovery time | ms | Within a starvation replicate: from the moment the pool first again holds enough key for one session, to the end of the next successful QKD-mode handshake. Both the emulator and the harness timestamp with `time.clock_gettime_ns(time.CLOCK_UPTIME_RAW)`, a system-wide clock on macOS, because they run in separate processes |

### Controlled

- **Machine.** MacBook Air M2, plugged in, Low Power Mode off, other apps closed. Thermal pressure (`notifyutil -g com.apple.system.thermalpressurelevel`) is logged before each block, and blocks above 0 are flagged.
- **Software.** Python 3.12, liboqs 0.16 through liboqs-python, and `cryptography`. Versions and the git commit are written on every CSV row.
- **Cryptographic parameters.** ML-KEM-768 and X25519 in every design, HKDF-SHA256, HMAC-SHA256, and 256-bit QKD keys.
- **Harness.**
  - One process per block, restarted between blocks.
  - 50 warm-up runs discarded, then 1,000 measured runs, in random order within each block under a recorded seed.
  - `gc.disable()` during the timed interval and `gc.collect()` between runs.
  - One reused `httpx.Client` per party, with keep-alive on.
- **Emulator.** A separate process on 127.0.0.1. Pool size, refill rate, injected latency and failure probability are set per block and logged. Failure probability is 0 except in fault tests.
- **Fallback policy (RQ5).** If a key request fails, the handshake continues without the QKD share and sets the mode flag to PQ-only. Every design uses the same policy.

## Analysis plan

| Hypothesis | Data | Unit of analysis | Test | Effect size | α / margin | Figure |
|---|---|---|---|---|---|---|
| H1 | Tamarin verdicts | Lemma × design × setting | Decision rule | — | — | Verdict matrix |
| H2 | P5 verdicts | Setting | Decision rule | — | — | Four-row table with traces |
| H3 | P2 verdicts under the largest rules | Rule × design | Decision rule | — | — | Minimality table |
| H4 | Latency, binding on versus off | Run (1,000 per cell), unlimited refill only | TOST on the Hodges–Lehmann shift, 90% rank-based interval per cell (bootstrap with 10,000 resamples as sensitivity; `logs/preregistration.md`) <!-- A-026: was "90% bootstrap CI with 10,000 resamples" -->; intersection–union across cells | Shift in ms and %; Cliff's delta | α = 0.05; Δ = 2% | CI per cell against ±Δ |
| H5 | Success rate, recovery time | Replicate: 30 per design × refill rate, each a fresh emulator with an empty pool and 60 s of back-to-back handshakes | Kruskal–Wallis; pairwise Mann–Whitney U with Holm | ε², Cliff's delta | α = 0.05 | Success rate and recovery time by refill rate |
| RQ4a | Latency, bytes, QKD bits | Cell | Descriptive | Median, p95, p99, IQR, 95% bootstrap CI | — | Box plots and CDFs for latency; table for bytes and bits |

- **Outliers.** Flagged by the 1.5×IQR rule within each cell and never deleted. H4 and RQ4a are reported with and without them.
- **Power.** Before the main runs, a 200-run pilot per cell on the M2 feeds a simulation:
  1. Resample the pilot data with a true shift of zero.
  2. Run TOST at n = 1,000.
  3. Repeat 1,000 times.

  If fewer than 80% of the simulated runs show equivalence, the run count goes up before data collection. Δ does not change. The pilot result and Δ are committed to git before the main runs.
<!-- AI-END A-012 -->
