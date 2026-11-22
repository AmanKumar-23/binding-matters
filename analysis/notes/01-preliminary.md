<!-- AI-BEGIN A-019 -->
<!-- AI draft for Step 17 (logged as A-019). If any of this text goes into the report, declare it as AI-assisted. -->

# Preliminary results 01: baseline and the generic QKD hybrids (22 Nov 2026)

## Setup

- **Data:** `data/raw/bench_20261122-140412.csv` (CSV schema 2, harness at commit `d6c951e`, clean tree).
- **Machine:** MacBook Air M2 (Mac14,2, 8 GB), macOS 27.2.1, Python 3.12.16, liboqs 0.16.0, cryptography 50.0.2.
- **Variants:** baseline (X25519 + ML-KEM-768, no key server) and three generic QKD hybrids: unbound, bound (key ID and SAE IDs in HKDF), and bound with key confirmation. These are the Semester VII test variants, not the four published designs.
- **Settings:** injected key-server delay of 0 and 10 ms per request on the local emulator. 50 warm-up runs and 1,000 measured runs per cell, in random order (seed 2026), in 200-run sub-blocks with 5 s pauses.
- **Conditions:** AC power, Low Power Mode off, thermal level 0 at the start and end of all 40 sub-blocks, no reruns. The Claude desktop app was open; other apps were not recorded.
- **Analysis:** `python -m analysis.analyze data/raw/bench_20261122-140412.csv`. Median intervals are percentile bootstrap, 10,000 resamples. p95 and p99 use NumPy's linear interpolation. Shifts are Hodges–Lehmann with a 90% rank-based interval.

## Summary

| Delay | Variant | n | Median ms (95% CI) | p95 | p99 | IQR | Bytes out / back | QKD bytes | Flagged (1.5×IQR) |
|---|---|---|---|---|---|---|---|---|---|
| 0 ms | baseline | 1,000 | 0.189 (0.189–0.190) | 0.335 | 0.458 | 0.025 | 1,220 / 1,124 | 0 | 134 |
| 0 ms | unbound | 1,000 | 1.122 (1.120–1.125) | 1.695 | 2.484 | 0.090 | 1,258 / 1,124 | 32 | 154 |
| 0 ms | bound | 1,000 | 1.127 (1.124–1.130) | 1.704 | 2.543 | 0.093 | 1,258 / 1,124 | 32 | 158 |
| 0 ms | bound + KC | 1,000 | 1.140 (1.137–1.144) | 1.745 | 2.415 | 0.105 | 1,292 / 1,158 | 32 | 151 |
| 10 ms | baseline | 1,000 | 0.735 (0.725–0.753) | 1.173 | 1.365 | 0.214 | 1,220 / 1,124 | 0 | 53 |
| 10 ms | unbound | 1,000 | 28.68 (28.61–28.75) | 30.14 | 30.96 | 1.22 | 1,258 / 1,124 | 32 | 10 |
| 10 ms | bound | 1,000 | 28.70 (28.63–28.77) | 30.08 | 30.85 | 1.16 | 1,258 / 1,124 | 32 | 22 |
| 10 ms | bound + KC | 1,000 | 28.76 (28.69–28.82) | 30.17 | 30.66 | 1.17 | 1,292 / 1,158 | 32 | 19 |

Shifts against the unbound variant (Hodges–Lehmann, % of the unbound median, 90% interval):

| Comparison | 0 ms | 10 ms |
|---|---|---|
| bound − unbound | +0.27% (−0.05 to +0.61) | −0.03% (−0.26 to +0.21) |
| bound + KC − unbound | +1.66% (+1.34 to +1.98) | +0.20% (−0.04 to +0.44) |

## What these runs show

- **Sizes, exactly.** The baseline sends 1,216 and 1,120 bytes of key shares, which matches RFC 10024. Each share also carries 4 bytes of length framing. The key ID adds 38 bytes, key confirmation adds 34 bytes each way, and every QKD session uses 32 bytes of key.
- **Key-server calls.** At 0 ms injected delay, the two calls to the local emulator raised the median from 0.19 to 1.12 ms. The calls themselves took 0.91 ms. This is the cost of the emulator and of Python's HTTP client on this laptop, not a cost of QKD.
- **Key confirmation** added 0.019 ms (+1.66%) at 0 ms. The difference is detectable (Holm-adjusted p < 0.001), and its interval ends just inside the 2% margin.
- **Binding the key ID** into HKDF moved the median by +0.27% at 0 ms and −0.03% at 10 ms. Both intervals lie inside ±2% in this session.

## What they do not show

- They say nothing about real QKD devices or networks: the key server is an emulator on the same laptop, with plain HTTP and no TLS.
- They are not the H4 test. H4 needs the published designs, three sessions, and an analysis fixed in advance; this is one session of test variants.
- Absolute times do not carry over between blocks. The baseline never calls the key server, yet it took 0.74 ms in the 10 ms block and 0.19 ms in the 0 ms block. A nominal 10 ms also measured about 13.6 ms per call.
- The 1.5×IQR rule flagged 13–16% of the 0 ms runs. On right-skewed timings this marks the tail, not faulty runs, so none were removed.

## Figures

- Fig. 1 `results/figs/fig1_latency_box.png`: handshake time by variant (box plots, log scale).
- Fig. 2 `results/figs/fig2_latency_cdf.png`: distributions of the same runs.
- Fig. 3 `results/figs/fig3_time_breakdown.png`: mean time in key-server calls and in everything else.
- Fig. 4 `results/figs/fig4_binding_shift.png`: binding shifts against the ±2% margin.
<!-- AI-END A-019 -->
