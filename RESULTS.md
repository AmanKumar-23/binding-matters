<!-- AI-BEGIN A-013 -->
> **Note added 21 Nov 2026 (A-013 import):** the tables below are from the cloud run of 2 Nov 2026 (`data/raw/bench_20261102-183624.csv`, Linux x86_64, Python 3.13) and are kept only for the record. The current numbers come from the MacBook Air M2 run of 21 Nov 2026 (`data/raw/bench_20261121-200032.csv`, macOS 27.2.1, thermal level 0 throughout), summarised in `results/summary.csv` and `results/tests.csv`. Use those in the report and slides.
> **Update 22 Nov 2026 (A-019):** `results/` now holds the M2 run of 22 Nov 2026 (`data/raw/bench_20261122-140412.csv`, CSV schema 2), described in `analysis/notes/01-preliminary.md`. Do not reuse three phrases from this file: "at no measurable latency cost" and "Binding adds no detectable latency (H2's null is not rejected)" (no equivalence test was run, and binding cost is H4 since Step 11), and "the two ETSI 014 round trips" (this is the local emulator, not QKD).

# Preliminary results (Semester VII)

**Finding:** without key-ID binding, the XOR-combined hybrid leaks its session key through a dependent-key attack, both in the running code and in Tamarin. Binding the `key_ID` into key derivation stops the attack at no measurable latency cost, and adding key confirmation also makes every key-ID swap detectable.

Run of 2 November 2026 on a cloud Linux machine (x86_64, 2 vCPUs, Python 3.13, liboqs 0.16.0). It has to be repeated on the MacBook Air M2 with `./run_all.sh` before the numbers go into the report; only the ratios are expected to carry over.

## 1. Dependent-key attack, in code

`python -m attacks.dependent_key_demo`. Mallory swaps the `key_ID`s of two sessions and reveals three session keys that do not match the target. With the XOR combiner, the target key equals the XOR of those three.

| Protocol | Handshakes complete | Keys silently differ | Target key recovered | Aborted |
|---|---|---|---|---|
| `xor_fig5` | yes | yes | **yes** | no |
| `unbound` | yes | yes | no | no |
| `bound` | yes | yes | no | no |
| `bound_kc` | no | no | no | **yes** |

## 2. The same question in Tamarin

`./tamarin/run_tamarin.sh` (Tamarin 1.12.0, Maude 3.5.1; each variant proves in 1–12 s).

| Variant | `executable` | `key_secrecy` | `agreement` |
|---|---|---|---|
| XOR | verified | **falsified** (13-step trace) | falsified |
| UNBOUND | verified | verified | falsified |
| BOUND | verified | verified | falsified |
| BOUND_KC | verified | verified | **verified** |

The symbolic verdicts match the code exactly. The XOR trace Tamarin finds is a shorter member of the same attack class than Fig. 5. The attacker sends Alice's `key_ID` to Bob in a session where it chose the KEM key. It then reveals Bob's session key, strips off the KEM part to recover the QKD key, and finishes Alice's session itself. One revealed key is enough. Reproducing the paper's attack (the known result) is the validation step the method requires.

## 3. Cost of binding (benchmark)

1,000 measured runs per protocol per configuration after 50 warm-up runs, in random order. Key-server latency is injected per request.

| Key server latency | Protocol | Median ms (95% CI) | p95 ms | p99 ms | Of which key retrieval, ms |
|---|---|---|---|---|---|
| 0 ms | baseline | 0.281 (0.278–0.287) | 0.447 | 0.581 | 0 |
| 0 ms | unbound | 2.971 (2.939–3.005) | 3.899 | 4.449 | 2.494 |
| 0 ms | bound | 2.992 (2.969–3.018) | 3.971 | 4.724 | 2.508 |
| 0 ms | bound_kc | 3.008 (2.979–3.035) | 3.918 | 4.326 | 2.498 |
| 10 ms | baseline | 0.308 (0.301–0.316) | 0.613 | 1.060 | 0 |
| 10 ms | unbound | 24.279 (24.237–24.319) | 26.000 | 27.699 | 23.726 |
| 10 ms | bound | 24.283 (24.251–24.333) | 25.978 | 28.098 | 23.722 |
| 10 ms | bound_kc | 24.295 (24.233–24.351) | 25.949 | 28.402 | 23.672 |

Bytes on the wire: baseline 2,344; unbound and bound 2,382 (+38 for the `key_ID`); bound with key confirmation 2,450 (+68 for two tags). Each QKD session uses 32 bytes of key material.

**Hypothesis tests** (Mann–Whitney U, two-sided, Holm-corrected over 6 comparisons):

| Comparison | Key server latency | Median difference | Cliff's delta | Holm p | Decision |
|---|---|---|---|---|---|
| unbound vs baseline (QKD key added) | 0 ms | +2.690 ms | 1.00 | < 0.001 | reject H0 |
| bound vs unbound (H2, binding cost) | 0 ms | +0.021 ms | 0.03 | 0.91 | keep H0 |
| bound_kc vs unbound | 0 ms | +0.037 ms | 0.05 | 0.15 | keep H0 |
| unbound vs baseline | 10 ms | +23.971 ms | 1.00 | < 0.001 | reject H0 |
| bound vs unbound (H2) | 10 ms | +0.004 ms | −0.01 | 1.00 | keep H0 |
| bound_kc vs unbound | 10 ms | +0.016 ms | −0.01 | 1.00 | keep H0 |

Binding adds no detectable latency (H2's null is not rejected). Nearly all of the extra time in a QKD hybrid is the two ETSI 014 round trips: about 2.5 ms of the 3.0 ms median at 0 ms injected latency, and 23.7 of 24.3 ms at 10 ms.

![Latency by protocol](results/figs/fig1_latency_box.png)
![Latency distributions](results/figs/fig2_latency_cdf.png)
![Where the time goes](results/figs/fig3_time_breakdown.png)

## Limitations of this slice

- QKD is emulated; the key server is honest in the Tamarin model and runs without mutual TLS in the benchmark.
- The protocol variants are generic constructions that isolate the binding choice; the published protocols (Muckle family, Hövelmanns et al., Clermont & Henrich) are modelled in Semester VIII.
- These numbers come from a 2-vCPU cloud machine, not the MacBook Air M2.
- Symbolic results do not establish computational or information-theoretic security.

## Next (Semester VIII)

Leak, override, reuse and multi-tenant rules in the oracle; models of the four published protocols; the XOR-dispute experiment; the minimal binding rule; starvation and fallback runs; cross-check with Clermont & Henrich's Go code.
<!-- AI-END A-013 -->
