<!-- AI-BEGIN A-039 -->
# S9 (Step 31): one decision per hypothesis

27 Nov 2026. Inputs: the three valid E1 sessions (`data/raw/e1/bench_20261124-154614.csv`, `bench_20261126-092259.csv`, `bench_20261127-094203.csv`; the two files of 25 Nov are invalid and not analysed), E2 (`data/raw/e2/e2_20261124-162116*`, `e2_20261124-202318*`), and the Tamarin verdicts of the cloud triage and the Mac's final runs (`tamarin/results/verdicts.csv`). H4 and H5 were decided by the pre-registered scripts (`analysis/h4.py`, `analysis/h5.py`); `analysis/s9.py` only adds effect sizes, sensitivity checks and figures (`results/s9_supplement.txt`, `results/rq4a_descriptives.csv`, `results/figs/fig5`–`fig7`). Symbolic results hold under A1–A5 only.

## Decisions

| Hypothesis | Decision | Number behind it | Figure and file |
|---|---|---|---|
| H1 (RQ1) | **Supported** by its decision rule if split-key override does not count as the override setting; **refuted for Hövelmanns et al.** if it does. Decision for Aman and his supervisor | P4/P5 falsified with a trace: Muckle# 3 lemma × setting pairs, Muckle++-style 9; Hövelmanns et al. 0 (and one guided trace under split-key override); Clermont & Henrich 0 of 20 | `results/figs/fig7_h1_verdicts.png`; `results/s9_supplement.txt` |
| H2 (RQ2) | **Not decided**: not supported (no P5 failure under override or reuse), not refuted (P5 open for Bob under override and for both roles under reuse) | P5 for Hövelmanns et al. (Alice/Bob): honest V/V, leak V/V, override V/–, reuse –/– | Hövelmanns rows of fig7; `tamarin/results/hovelmanns.md`, Section 3 |
| H3 (RQ3) | **Supported**, under the monotonicity assumption and the Run-based reading of P2 | Largest rule without key confirmation: P2 for Bob falsified in all 4 settings, MAC- and KDF-bound | minimality table, `tamarin/results/binding-rule.md`, Sections 2–3 |
| H4 (RQ4b) | **Supported** | 36 of 36 cells pass; shifts −0.30% to +0.32% of the binding-off median; the widest interval end is 0.88%, 0.44 of the 2% margin | `results/figs/fig5_h4_tost.png`; `results/h4_summary.txt` |
| H5 (RQ5) | **Supported** at both refill rates, for both outcomes | Kruskal–Wallis p ≤ 1.3e−21, ε² 0.84–0.94 | `results/figs/fig6_h5_e2.png`; `results/h5_summary.txt` |

## H1: unbound designs fail P4/P5, bound designs do not (with one open call)

The decision rule looks only at P4 and P5 of the published designs, judged on lemmas with a verdict (cloud and Mac combined; no conflict between hosts):

- **Muckle#** (key ID unbound, our reading of its Section 4): `P4_same_key_same_kid` falsified under override and reuse, P5 for Bob under override. Five pairs have no verdict.
- **Muckle++-style** (index only): 9 pairs falsified, among them `P4_same_kid_same_key` in the honest setting.
- **Hövelmanns et al.** (MAC-bound): no P4/P5 lemma falsified in the four settings. But under override with split keys (the attacker sets each part of a QKD key), a guided trace (`override_split__split_key_partners_differ`, 16 steps) has two partners accept with the same key ID and different session keys: a counterexample to `P4_same_kid_same_key`, whose own run got no verdict. `hovelmanns.md`, Section 4, leaves the reading to Aman and his supervisor.
- **Clermont & Henrich** (KDF-bound): all 20 P4/P5 pairs verified, including override and reuse together.

H1's wording also says that the bound designs satisfy P1–P5. The decision rule does not test P1–P3, and Hövelmanns et al. does not meet that wording in our model: with long-term-key and KEM reveals, P1 and P3 for Alice are falsified under leak (24 steps each, Mac) and P1 and P3 for Bob under reuse (13 steps). Reuse breaks the paper's own oracle (`hovelmanns.md`, Section 2.5); the leak traces are not analysed yet (W1). They do not change H1's decision, but the results chapter must not repeat the wording "satisfy P1–P5".

## H2: no dependent-key attack found, and three P5 cells still open

H2 predicted that P5 holds in honest and leak and fails under override or reuse. P5 is verified in honest and leak for both roles and under override for Alice; it has no verdict for Bob under override, for both roles under reuse, and under override and reuse together, on both machines (the Mac ran out of memory at 8 GB). No P5 lemma of the published protocol was falsified. So H2 is not supported, and it is not refuted, because refutation needs P5 verified in all four settings. Report it as undecided, with the open cells.

## H3: key confirmation is needed (S8)

From `tamarin/results/binding-rule.md`: on the generic model, the largest rule without key confirmation gives no P2 for Bob in any setting, bound by MAC or by KDF. In the designs, P2 for the party that sends the last message fails without its peer's confirmation (Clermont & Henrich only under override). The decision rests on two assumptions that the note states: monotonicity (tested once, Section 6) and P2 read as Lowe's injective agreement with Run events.

## H4: binding does not move latency by 2% or more

All 36 cells (4 designs × 3 latencies × 3 sessions) pass TOST with the 90% rank-based interval inside ±2% of the binding-off median (`results/h4_summary.txt`). No rows were excluded (0 of 81,000), and the run conditions of all three sessions are met.

- **Size of the effect.** Shifts lie between −0.30% and +0.32%; the largest in absolute terms is 140 µs (session 3, Muckle++-style, 50 ms latency; 0.125%). Cliff's delta lies between −0.025 and 0.071.
- **Significant but negligible.** In 5 of the 36 cells the interval excludes zero, all with binding on slower: 2.1–3.0 µs at 0 ms latency (0.17–0.25%) and the 140 µs above. These are detectable, but each is under a sixth of the margin and none repeats in all three sessions.
- **Without 1.5×IQR outliers:** 36 of 36 pass; shifts −0.32% to +0.31%.
- **CPU time (reported, not deciding):** 32 of 36 pass. The four that miss are at 10 or 50 ms latency, where CPU time (5.0–5.8 ms off median) is noisy (IQR up to 30% of the median): shifts of −68, −66, +68 and +117 µs against margins of ±101–115 µs, two in each direction. Every 0 ms cell passes. Do not claim that binding costs no CPU time; claim only the latency result.
- **Bootstrap interval (sensitivity, 10,000 resamples):** 36 of 36 cells pass as well; the bootstrap interval ends lie between −0.83% and +0.88% of the off median, and each interval is 0.99–1.01 times as wide as the rank-based one (`results/h4-bootstrap/h4_summary.txt`, `h4_cells.csv`).
- **RQ4a descriptives** (median with 95% bootstrap interval, p95, p99, IQR, bytes, messages and QKD bytes per session, protocol and latency): `results/rq4a_descriptives.csv`. Bytes and QKD bytes are constant within each protocol.

## H5: the designs differ, for mechanical reasons

At 10 and 1 kbit/s, Kruskal–Wallis rejects for success rate and recovery time (p ≤ 1.3e−21, ε² 0.84–0.94; `results/h5_tests.csv`). Pairwise with Holm, every pair differs in success rate; in recovery time every pair differs except Clermont & Henrich against Hövelmanns et al. (Holm p 0.82 and 0.97). Without 1.5×IQR outliers (2–17 replicates flagged per test), all four tests still reject, with ε² 0.84–0.94 (`results/s9_supplement.txt`). The rerun of `analysis/h5.py` reproduces the committed results byte for byte.

The differences are mechanical (research log, 25 Nov): with back-to-back handshakes, every refilled key becomes one QKD-mode session, so success rate is keys per minute over handshakes per minute, and recovery time is about one handshake. H5 shows that the designs differ in speed and key size, not that they handle starvation differently.

## Review with the Step 31 questions

Verdict: the decisions follow from their numbers, and the tests fit the data. The risks are in the wording, not the statistics.

1. **Major: separate "detectable" from "important" in H4.** Five cells have intervals that exclude zero, so "binding has no effect" is false. The supported claim is "binding changes median latency by less than 2% (at most 0.32%) at 0, 10 and 50 ms on this machine and emulator". Report shifts in µs and Cliff's delta beside the percentages.
2. **Major: H5 is not a robustness ranking.** The effect sizes are huge because the outcome is set by key size and handshake speed. Report H5 with the refill-to-demand ratio and the mechanical explanation, or a reader will take it as one design coping better with starvation.
3. **Major: H1 and H2 depend on readings that are not yet settled.** H1 depends on whether split-key override counts, and the P1/P3 traces of Hövelmanns et al. contradict H1's wording, though not its rule. H2 is undecided, not refuted. Both go to the supervisor (Step 6 of the runbook).
4. **Minor: fit of the H4 test.** Runs within a session are not fully independent (one process, sequential sub-blocks), but they are randomised (seed 2026) and the decision repeats over three sessions on three days. Ties are rare at nanosecond resolution. The rank-based interval assumes a location shift with similar shapes; on and off have similar IQRs in every cell (on/off ratio 0.77–1.14, `results/rq4a_descriptives.csv`), while p99 differs in some 0 ms cells (for example Clermont & Henrich in session 1: 2.51 ms off against 3.08 ms on), so the result is about the bulk of the distribution, not its tail.
5. **Minor: multiplicity.** H4 needs every cell to pass (intersection–union), so no correction is needed. H5 corrects the 6 pairs per refill rate and outcome with Holm; the four Kruskal–Wallis tests are separate decisions, and at p < 1e−20 no correction could change them.
6. **Minor: outliers.** Removing 1.5×IQR outliers changes no decision (H4: 36 of 36; H5: all four still reject).
<!-- AI-END A-039 -->
