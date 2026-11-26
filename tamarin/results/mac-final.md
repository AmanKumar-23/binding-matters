<!-- AI-BEGIN A-035 -->
# Final Tamarin runs on the Mac: pass 1 and the start of pass 2

Runner: `tamarin/run_final.sh` (A-030) on the MacBook Air M2 (8 GB): Tamarin 1.12.0, Maude 3.5.1, heap capped at 5.4 GB as in the cloud, the methodology's limits (4 h per lemma, 8 h for P4 and P5), and the same model files as the cloud's latest runs (SHA-256 prefixes: hovelmanns b2fb18663d16, muckle_pp ff2b76ec60d3, clermont_henrich 851e597e7111, muckle_sharp 727713d37628). It ran from about 00:50 IST on 26 Nov until I stopped it with Ctrl-C before E1 session 2 (09:22 IST); pass 1 took about 2 h. Results: `tamarin/results/<design>-mac/runs.csv`, collected with the cloud's in `tamarin/results/verdicts.csv` (host = mac); `python3 tamarin/tables.py <design> --host mac` prints the tables.

## Pass 1: every cloud verdict reproduced

Pass 1 reruns, in each design, the runs that reached a verdict in the cloud triage.

| Design | Pass 1 runs | Same verdict as the cloud | Different | Mac time / cloud time (median) |
|---|---|---|---|---|
| Hövelmanns et al. | 51 | 51 | 0 | 0.49 |
| Muckle++-style | 87 | 87 | 0 | 0.43 |
| Clermont and Henrich | 83 | 83 | 0 | 0.45 |
| Muckle# | 41 | 41 | 0 | 0.45 |

All 262 verdicts are the same on both machines. The Mac is a little over twice as fast as the cloud workspace (median over the runs that took more than 5 s in the cloud).

## Pass 2 so far: 14 runs, 12 new verdicts

Pass 2 runs the rest of each plan with full limits, P4, P5 and P2 first and the published protocol before its variants. Muckle++-style is complete; Clermont and Henrich has 4 of its 9 runs. The cells refer to Section 1.1 of each design's note.

| Design | Variant | Configuration | Lemma | Cloud triage (note) | Mac: verdict (steps; time; peak memory) |
|---|---|---|---|---|---|
| Muckle++-style | published | override | `P4_same_kid_same_key` | – (F*) | falsified (18; 526 s; 3,564 MB) |
| Muckle++-style | published | reuse | `P5_dependent_key_alice` | – (F*) | falsified (12; 168 s; 2,866 MB) |
| Muckle++-style | published | reuse, all reveals | `P1_secrecy_alice` | – (F*) | falsified (13; 863 s; 3,928 MB) |
| Muckle++-style | published | reuse, all reveals | `P3_forward_secrecy_alice` | – (F*) | falsified (13; 923 s; 4,065 MB) |
| Muckle++-style | binding on | override | `P4_same_kid_same_key` | – (F*) | falsified (18; 506 s; 4,064 MB) |
| Muckle++-style | binding on | override + reuse | `P5_dependent_key_alice` | – | verified (7,032; 829 s; 4,064 MB) |
| Muckle++-style | binding on | reuse, all reveals | `P1_secrecy_alice` | – | verified (14,406; 5,434 s; 4,016 MB) |
| Muckle++-style | binding on | reuse, all reveals | `P3_forward_secrecy_alice` | – | verified (14,406; 6,214 s; 4,106 MB) |
| Muckle++-style | published | reuse | `P4_same_kid_same_key` | – (F*) | no verdict: heap cap reached after 2,147 s |
| Muckle++-style | binding on | reuse | `P4_same_kid_same_key` | – (F*) | no verdict: heap cap reached after 1,147 s |
| Clermont and Henrich | published | override, all reveals | `P1_secrecy_bob` | – | verified (5,136; 413 s; 4,194 MB) |
| Clermont and Henrich | published | override, all reveals | `P3_forward_secrecy_bob` | – | verified (10,175; 2,379 s; 4,067 MB) |
| Clermont and Henrich | binding off | reuse, LTK reveals | `P2_agreement_alice` | – (F*) | falsified (17; 462 s; 4,009 MB) |
| Clermont and Henrich | binding off | override, all reveals | `P1_secrecy_bob` | – (F*) | falsified (18; 345 s; 4,037 MB) |

"All reveals" is the corruption setting each design's P1 and P3 use (Section 1.1 of its note); "– (F*)" is a cell the note already counts as falsified through another run's trace, which the Mac has now found directly.

What this changes:
- **Muckle++-style** (`muckle_pp.md`). Five F* cells become F (four published, one with binding on). With binding on, P1 and P3 for Alice under reuse and P5 for Alice under override and reuse together are now verified, so binding on verifies P1, P3, P4 (same key ⇒ same kID) and P5 in every setting tested. No "–" cell is left in its tables; the two `P4_same_kid_same_key` runs under reuse that reached the heap cap stay F* through the honest-setting trace (2.1 of the note).
- **Clermont and Henrich** (`clermont_henrich.md`). P1 and P3 for Bob under override are verified, so the published protocol is verified for P1, P3, P4 and P5 in every setting tested and for P2 for Alice; P2 for Bob fails everywhere, as before. Two binding-off F* cells become F.
- **H1** is unchanged by these runs: they decide no P4 or P5 lemma of a published bound design differently.

## What is left

| Design | Runs left in pass 2 | At most |
|---|---|---|
| Clermont and Henrich | 5 (P1 and P3 with binding off under override and reuse, all F* already; one was cut by the Ctrl-C and reruns) | 20 h |
| Hövelmanns et al. | 27 (P5 under override and reuse, published and binding off; the split-key and reversed-MAC variants; P1 and P3) | 160 h |
| Muckle# | 62 (see `muckle_sharp.md`, Section 8) | 308 h |

Hövelmanns et al. comes first in the next runs: its open P5 lemmas under override and reuse and the split-key variant bear on how H1 reads for a bound design (`hovelmanns.md`, Section 4), while the open Muckle# lemmas do not change H1. On AC power, between E1 sessions only:

```bash
cd ~/Projects/binding-matters && caffeinate -dimsu bash tamarin/run_final.sh hovelmanns clermont_henrich muckle_sharp
```

`run_final.sh` now takes the designs, in the order to run, as arguments (A-035); without them it keeps its old order. Muckle#'s `.json` traces are committed gzip-compressed (`gzip -k -n -9`); the uncompressed files stay on the Mac and are ignored by git.
<!-- AI-END A-035 -->
