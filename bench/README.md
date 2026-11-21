<!-- AI-BEGIN A-013 -->
# Binding Matters: key-identifier handling in hybrid QKD–PQC key exchange

Symbolic verification (Tamarin) and reproducible benchmarking of how hybrid key exchanges handle the QKD key identifier (`key_ID`) delivered through the ETSI GS QKD 014 interface.

This repository is the Semester VII implementation slice: the benchmark platform, the first protocol variants, a working reproduction of the dependent-key attack of Hövelmanns et al. (ePrint 2025/1671), and the first Tamarin model.

## What is implemented

| Component | Status | Where |
|---|---|---|
| Emulated ETSI GS QKD 014 key manager: status, Get key, Get key with key IDs, one-time delivery, multicast, finite pool with refill rate, injected latency and failures, key-reuse fault mode | Done, 8 tests | `bench/kme/` |
| Baseline X25519 + ML-KEM-768 key exchange (IETF ECDHE-MLKEM order: ML-KEM secret first) | Done | `bench/protocols/hybrid.py` |
| Hybrid X25519 + ML-KEM-768 + QKD variants: unbound, bound, bound + key confirmation, XOR combiner (Fig. 5 pattern) | Done, 12 tests | `bench/protocols/hybrid.py` |
| Dependent-key attack reproduced against the running code | Done | `attacks/dependent_key_demo.py` |
| Benchmark harness: warm-up, randomised order, 1,000 runs per cell, per-run CSV, environment capture, macOS thermal logging | Done | `bench/harness.py` |
| Analysis: medians with bootstrap CIs, p95/p99, IQR outliers, Mann–Whitney U, Cliff's delta, Holm correction, three figures | Done | `analysis/analyze.py` |
| Tamarin model with an ETSI 014-style key oracle (honest KME), four variants, three lemmas each | Done | `tamarin/fig5_keyid.spthy` |
| Models of the published protocols (VMuckle or Muckle#, Muckle++-style, Hövelmanns et al., Clermont & Henrich) | Semester VIII | |
| Oracle leak, override, reuse and multi-tenant rules; XOR-dispute experiment; minimal binding rule | Semester VIII | |
| Key-pool starvation and fallback experiments; cross-check with Clermont & Henrich's Go code | Semester VIII | |

## Run it on a MacBook (Apple Silicon)

```bash
./setup_mac.sh      # once: Homebrew packages, Python 3.12 venv, builds liboqs (5-10 min)
./run_all.sh        # tests, attack demo, benchmark (~5 min), analysis, Tamarin if installed
```

Before the benchmark: plug in the charger, turn off Low Power Mode and close other apps. The MacBook Air has no fan, so the harness pauses between blocks and logs the thermal pressure level (0 = nominal) in every CSV row.

For the Tamarin part: `brew install tamarin-prover/tap/tamarin-prover`, then `./tamarin/run_tamarin.sh`. To see the attack as a graph: `cd tamarin && tamarin-prover interactive -D=XOR .` and open http://127.0.0.1:3001.

Individual steps:

```bash
source .venv/bin/activate
python -m pytest -q tests                      # 20 tests
python -m attacks.dependent_key_demo           # the attack, live
python -m bench.harness --runs 1000 --latencies 0,10
python -m analysis.analyze                     # newest CSV in data/raw -> results/
python -m bench.kme.server --port 8014         # run the key server on its own
```

## Protocol variants

The initiator (Alice) is the master SAE: she asks her KME for a key and sends its `key_ID` to the responder (Bob), the slave SAE, who fetches the same key by ID.

| Name | QKD key | `key_ID` + SAE IDs in key derivation | Key confirmation | Messages | Bytes on the wire |
|---|---|---|---|---|---|
| `baseline` | no | n/a | no | 2 | 2,344 |
| `unbound` | yes, HKDF input | no | no | 2 | 2,382 |
| `bound` | yes, HKDF input | yes | no | 2 | 2,382 |
| `bound_kc` | yes, HKDF input | yes | HMAC tags, both directions | 3 | 2,450 |
| `xor_fig5` | yes, XORed onto the KEM key | no | no | 2 | 2,382 |

## Design notes and deviations

- **Key server.** One process plays both KMEs of a link. The caller's SAE ID comes from an `X-SAE-ID` header instead of a mutual-TLS client certificate, and the server speaks plain HTTP on 127.0.0.1. Pool size, refill rate, latency, failures and the reuse fault are experiment controls the standard does not define.
- **Messages.** Handshake messages are passed in-process; only the key-server calls go over HTTP. Latency therefore measures cryptography plus key retrieval, not network transfer between the parties.
- **Timing.** `time.perf_counter_ns()` from the first message to both parties holding the key; garbage collection paused per block of 200 runs; 50 warm-up runs per protocol discarded; run order randomised with a fixed seed.
- **Tamarin abstractions.** The KEM is modelled as public-key encryption of a fresh secret, X25519 is omitted (it does not affect key-ID handling), and the key server is honest. Symbolic results say nothing about computational or information-theoretic security.

## References

- Hövelmanns, Planken, Schaffner, Verschoor, QKD Oracles for Authenticated Key Exchange, IACR ePrint 2025/1671
- ETSI GS QKD 014 V1.1.1, Protocol and data format of REST-based key delivery API
- IETF draft-ietf-tls-ecdhe-mlkem, Post-quantum hybrid ECDHE-MLKEM key agreement for TLS 1.3
- Garms et al., Experimental Integration of QKD and PQC in a Hybrid Quantum-Safe Cryptosystem, Adv. Quantum Technol. 2024
<!-- AI-END A-013 -->
