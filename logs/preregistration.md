<!-- AI-BEGIN A-026 -->
# Pre-registration: E1 (H4) and E2 (H5)

Binding Matters, version 1, 24 November 2026. Written after Pilot P0 and before any E1 or E2 data exist. The commit that adds this file is sent to the supervisors before E1 session 1. Any later change is listed in Section 6 with its date and reason, and the analysis below is still reported.

## 1. Fixed before the data

| What | Where | Commit |
|---|---|---|
| Protocols, emulated key server, harness | `bench/` | 6fb725a (unchanged since) |
| Analysis of H4 and H5 | `analysis/h4.py`, `analysis/h5.py` (with the A-022 helpers in `analysis/e2.py`) | 9bb576d, committed before the pilot data existed |
| Pilot decision rules | `analysis/pilot.py` (docstring) | 9bb576d, before the pilot data |
| Pilot data and tables | `data/raw/pilot-p0/`, `results/pilot/summary.md` | 05ed921 |
| Run commands | `scripts/e1_session.sh`, `scripts/e2_run.sh` | 9bb576d |

## 2. E1 and H4

**Hypothesis H4** (`design/05-hypotheses.ai-draft.md`). For every design with a binding switch, at unlimited refill and each key-server latency (0, 10 and 50 ms), binding changes median handshake latency by less than Δ.

**Design.**
- Cells: the baseline and Muckle#, Muckle++-style, Hövelmanns et al. and Clermont & Henrich, each with binding off and on: 9 cells (`--protocols e1`; definitions in `bench/protocols/DESIGNS.md`).
- Latency blocks: 0, 10 and 50 ms nominal key-server latency, unlimited refill, failure probability 0, one key-server process per block.
- Per block: 50 discarded warm-up runs per cell, then 1,000 measured runs per cell in random order (seed 2026), in sub-blocks of 200 runs with garbage collection off and 5 s pauses between them. No busy-wait and no re-warm (Section 4).
- Sessions: three, on three different days, each started with `bash scripts/e1_session.sh <1|2|3>` (about 31 minutes).
- Conditions: charger connected, Low Power Mode off, other apps closed, `caffeinate`. The script refuses to start with uncommitted changes. The harness records the power source, Low Power Mode, git commit and dirty flag, and the thermal level at the start and end of each sub-block, and reruns a sub-block that ends hot (up to three times).

**Outcome.** `latency_ns`, the Step 11 interval (from before any key generation until both parties hold the key), in ms.

**Test.** For each of the 36 cells (4 designs × 3 latencies × 3 sessions):
- shift: the Hodges–Lehmann estimate, the median of all on − off differences;
- interval: its 90% distribution-free interval from the Mann–Whitney null distribution, normal approximation (`analysis/h4.py`, the same interval as `analysis/analyze.py`, A-019);
- margin: Δ = 2% of the binding-off median in the same cell;
- decision: the cell passes (TOST, α = 0.05) if the whole interval lies inside (−Δ, +Δ).

H4 is **supported** only if all 36 cells pass (intersection–union test, so no multiplicity correction), and **not supported** if any cell fails.

**Interval method: change from the hypotheses document.** That document names a 90% bootstrap interval with 10,000 resamples. The rank-based interval above is primary instead, for two reasons. First, the pre-registered power simulation (1,000 repetitions of 36 tests) cannot be run with a bootstrap inside every test. Second, on the pilot both intervals had the same width: bootstrap width / rank width had a median of 1.00 (range 0.97–1.05) over 48 configuration × latency × design cells (`results/pilot/interval_compare_n200.csv`). The bootstrap interval (10,000 resamples, `--bootstrap`) is reported as a sensitivity analysis.

**Reported, not deciding.**
- The same test without 1.5×IQR outliers (per group).
- The same test on CPU time, with Δ = 2% of the off median CPU time.
- The bootstrap interval.
- Cliff's delta.
- RQ4a descriptives: median, p95, p99, IQR, bytes and QKD bits per cell.

**Exclusions.** Excluded rows are counted per cell and reported:
1. A run that failed or ended with different keys.
2. A design run not in QKD mode.
3. The rows of a sub-block that still ended hot after the harness's three reruns.

Nothing else is removed, and outliers stay in the primary analysis.

**Reruns.** A session is invalid, and is rerun in full on another day, if:
- (a) its environment file shows battery power, Low Power Mode on or uncommitted changes;
- (b) more than 1% of the runs of any of its cells are excluded; or
- (c) it stops before writing all its rows.

`analysis/h4.py` checks (a) and (b) and names the session. A valid session is never rerun, and each session is rerun at most once. Every attempt stays in `data/raw/e1/` and is reported; the analysis uses the valid attempt. If the rerun is also invalid, H4 is reported as not decided.

**Sample size and power.** 1,000 runs per cell per session, fixed, with no interim looks. The pre-registered simulation on the pilot (on and off runs pooled, so the true shift is zero; 1,000 runs drawn per side; 1,000 repetitions of all 36 tests) gave a joint power of 1.000 at n = 1,000. Every one of the 12 design × latency cells passed in every repetition. Drawing on and off from their own pilot runs, which keeps the pilot's observed differences, also gave 1.000.

**Analysis command.** `python -m analysis.h4 data/raw/e1/bench_*.csv`; with `--bootstrap` for the sensitivity interval.

## 3. E2 and H5

**Hypothesis H5.** At refill rates of 10 and 1 kbit/s, the four designs differ in success rate and in recovery time.

**Design.**
- Designs: the published variant of each, or the closest. These are `muckle_sharp_off` (Muckle#, Section 4), `muckle_pp_off` (Muckle++-style, index only), `hovelmanns_on` and `ch_on`. Binding does not change key use.
- Main cells: 4 designs × refill 10,000 and 1,000 bit/s × 30 replicates × 60 s.
- Each replicate starts a fresh key server with an empty pool (capacity 1 Mbit), at 0 ms latency, with one SAE pair, and runs back-to-back handshakes; seed 2026 + replicate.
- Fault cell (descriptive only): the same four designs at 10,000 bit/s with 5% injected key-server failures, 10 replicates × 60 s.
- Command: `bash scripts/e2_run.sh`, about 4.7 hours (4.0 main and 0.7 fault cell), overnight under `caffeinate`.

**Outcomes per replicate.**
- Success rate: handshakes completed in QKD mode / all handshakes.
- Recovery time: the median over the replicate's recovery events (`analysis/e2.py`). A replicate without events has none.

**Tests** (`analysis/h5.py`). Per refill rate and outcome, Kruskal–Wallis across the four designs at α = 0.05, with ε². If it rejects, pairwise two-sided Mann–Whitney U with Holm correction across the six pairs, with Cliff's delta. H5 is supported for a refill rate and outcome when Kruskal–Wallis rejects.

**Reported, not tested.**
- The fallback (PQ-only) rate and failed handshakes.
- Key accounting per replicate (used, wasted and pending; unaccounted must be 0).
- The fault cell's wasted key.
- The outcomes against the ratio of refill rate to demand.

**Exclusions and reruns.** No replicate is excluded. A replicate whose key accounting does not balance, or a harness stop, is a bug. In that case E2 is stopped, the bug fixed and E2 rerun in full, and both attempts are reported.

**Analysis command.** `python -m analysis.h5 data/raw/e2/e2_<tag>.csv [...]`.

## 4. Pilot P0 decisions (24 Nov 2026, M2)

Pilot P0 covered 200 runs per cell for the 9 E1 cells at 0, 10 and 50 ms in four configurations: 21,600 runs, all completed with equal keys, all design runs in QKD mode, thermal level 0 at the start and end of every sub-block. It also ran one E2 replicate per design and refill rate, and a fault-cell candidate. The rules were fixed in `analysis/pilot.py` before the data existed; the tables are in `results/pilot/summary.md`.

| Question | Rule | Pilot result | Decision |
|---|---|---|---|
| Busy-wait (1 ms before each timed run) | Kept only if, with it, the baseline's 10 ms median is within 10% of its 0 ms median | Baseline at 10 ms against 0 ms: 3.98× with the busy-wait, 4.87× without | Not kept |
| Re-warm (50 discarded runs after each pause) | Kept only if it closes at least half of the post-pause slowdown at 0 ms and costs at most 1 point of joint power | Slowdown after pauses: 1.5% without re-warm, 3.0% with it; joint power with the pilot's differences 1.000 without, 0.951 with | Not kept |
| Runs per cell | 1,000 if the joint power is at least 80% | 1.000 | 1,000 |
| E2 recovery events | At least 5 per replicate | About 2,340 (Hövelmanns et al. 1,170) at 10 kbit/s and 234 (117) at 1 kbit/s | E2 as planned |
| Fault cell | Failure probability that makes wasted key visible | At 5%: 59–138 failed handshakes and 28–35 kbit of wasted key per replicate; unaccounted 0 | 5%, 10 replicates |

The baseline runs 4–7.5× slower in the 10 and 50 ms blocks than in the 0 ms block (0.94 and 1.46 ms against 0.19 ms), with or without the busy-wait. Cross-block differences therefore stay descriptive (methodology, Section 4). H4 compares on with off inside a block, so this does not affect it.

One pilot block (10 ms, re-warm, 13:22–13:24) ran about 10% slower with three times the usual spread, probably because of other activity on the Mac. It still passed, and the run conditions above are meant to prevent it.

## 5. Not pre-registered

- Tamarin results: these are deterministic verdicts, reported as found.
- RQ4a figures.
- The generic variants of `hybrid.py`, which are validation controls.

## 6. Deviations

1. 24 Nov 2026, E2. The main run started on AC power at 16:21. The fault cell's environment file (20:23) shows battery power, so the charger was disconnected at some point in between. Low Power Mode stayed off and the thermal level was 0 throughout. Section 3 sets no power rule for E2, but Section 2's conditions were meant for every run. The handshake rate per replicate shows no step at any point: the fault cell's rates match the main cells' within 1%. Between replicates 11 and 25 (about 17:50–19:50) some cells ran up to 5% fewer handshakes, most likely because of other activity on the Mac. Cells are shuffled within each replicate, so this affected all designs alike. Nothing is rerun. <!-- A-027 -->
2. 25 Nov 2026, E1 session 2. After attempt 1 (battery power, invalid under rule (a); rerun planned for 26 Nov), the session script was started again on the same day at 10:08 IST, on AC power, and I stopped it with Ctrl-C after about a minute (2,400 of 27,000 runs; `data/raw/e1/bench_20261125-100824.csv`). It is not the pre-registered rerun, which has to be in full and on another day: it is kept and reported, and not analysed. Its environment file shows git_dirty = True because the script's log name, `logs/e1-session2-20261125.txt`, was the committed log of attempt 1, so the new log changed a tracked file before the harness looked; that log is kept as `logs/e1-session2-20261125-1008.txt` and attempt 1's log was restored from git. The script now puts the start time in the log name and refuses to overwrite a log; no measurement setting changed. Whether this start counts as session 2's one rerun is for me and my supervisor to decide; if it does, session 2 has no valid attempt left and H4 is reported as not decided. <!-- A-033 -->
<!-- AI-END A-026 -->
