# Research log — Binding Matters

Append only. One entry per working session, newest at the bottom.
Never edit an old entry; add a dated correction instead.

<!-- Template
## YYYY-MM-DD (Day) · HH:MM–HH:MM · X.X h · Step N
- Done:
- Evidence: commit `abc1234` · logs/shots/YYYY-MM-DD_step-NN_what.jpg
- AI: A-0NN (or none)
- Blockers:
- Next:

## Month summary — Mon YYYY
- Hours this month:
- Planned vs done:
- Plan for next month:
-->

## 2026-11-02 (Mon) · 19:05–20:20 · 1.25 h · Step 2
- Done: repo skeleton, `.gitignore`, README; research log + AI-use log started; Zotero 10 + Better BibTeX 9.0.76 installed; citekey formula `auth.lower + year + shorttitle(1,0).lower`; fields omitted from export: `abstract,file,keywords`; collections `Binding Matters` and `BM screening`; keep-updated Better BibTeX auto-export of `Binding Matters` → `lit/references.bib`; auto-update tested by adding Dowling et al. 2020 (`dowling2020many`) after the export was registered.
- Evidence: commit `step-02` (this commit) · `lit/references.bib` contains `garms2024experimental`, `dowling2020many`
- AI: A-001 (setup done by Claude on this Mac, with my approval)
- Blockers: Zotero's Save dialog kept saving to the default folder; the export was registered instead with BBT's JSON-RPC `autoexport.add` (path `lit/references.bib`)
- Next: Step 1 meeting: get the AI limit in writing → `logs/agreements/`, then update the Agreement section of `ai-use.md`

## 2026-11-03 (Tue) · __:__–__:__ · __ h · Steps 6–7
- Done: Step 6: 89 records found by other methods (roadmap list 38, web search 31, Semantic Scholar cited-by 4, reference lists 16); 4 not retrieved (E6), 12 excluded (E1 ×2, E7 ×1, E8 ×8, E9 ×1), 73 included (46 primary, 10 landmark, 9 standard, 5 review, 3 policy). Added E8, E9 to `lit/search-protocol.md` §4. Step 7: `lit/matrix.xlsx`, one row per included source (73); `lit/screening-log.csv` is a text copy of the Screening log.
- Evidence: commit `step-06/07` · `lit/matrix.xlsx` PRISMA sheet (Step 6 check: PASS) and Balance sheet
- AI: A-005, A-006
- Blockers: database branch (Scopus, WoS, IEEE, ACM, arXiv, ePrint) not run yet, needs library login; "Gansel et al." and "Spooren et al." not found; Zotero import of the new items pending
- Next: import into Zotero (`references.bib` should reach 73 entries); run the database searches and fill PRISMA section A; fill the 39 TO FILL cells while reading; ask supervisor for the Gansel and Spooren references

## 2026-11-04 (Wed) · __:__–__:__ · __ h · Step 8
- Done: AI draft of the literature review and gap table (A-007) with examiner review against the rubric
- Evidence: commit `step-08` · `design/02-literature.ai-draft.md`
- AI: A-007
- Blockers: database searches still not run, so absence-based gaps (G1, G6) rest on non-systematic search; several Table 1 cells "to check"
- Next: work through the numbered fixes, read P02/P04/P05/P07 full texts, write my own `design/02-literature.md`

## 2026-11-04 (Wed) · Claude session · Step 9
- Done: problem statement and scope drafted (A-010); prompt pack v2.1 filled; RQ numbering made consistent across the Step 8 and Step 9 drafts
- Decision: core scope only (RQ1–RQ5, four published designs, laptop + emulated key server); no IoT/biomedical implementation; edge-gateway benchmark only as a stretch goal after the four Tamarin models verify
- Evidence: commit `step-09` · `design/03-statement-scope.ai-draft.md` · `logs/prompt-pack-v2.md`
- AI: A-008, A-009, A-010
- Blockers: database searches need a library login; prototype from the Sem VII slides not yet in the repo; Clermont & Henrich full text not yet read
- Next: Step 10 (aim, objectives, research questions, alignment matrix)

## 2026-11-04 (Wed) · Claude session · Step 10
- Done: aim, objectives O1–O5, RQ1–RQ5, working hypotheses and alignment matrix drafted and reviewed against the Step 10 rubric (A-011); context block updated to v2.2
- Decision: Muckle# fills the unbound slot instead of VMuckle; ETSI TS 104 146 is a stretch model after Step 27
- Evidence: commit `step-10` · `design/04-objectives-rqs.ai-draft.md`
- AI: A-011
- Blockers: AI-drafted report text is now about 5,900 words (Steps 4, 8, 9, 10), close to the 20% limit for a report of about 25,000 words
- Next: Step 11 (hypotheses, variables, operational definitions); fixes 1–3 of the Step 10 review

## 2026-11-04 (Wed) · Claude session · Step 11
- Done: hypotheses with nulls and decision rules, variables with measurement rules, analysis plan (A-012); context block v2.3
- Evidence: commit `step-11` · `design/05-hypotheses.ai-draft.md`
- AI: A-012
- Blockers: AI-drafted report text now about 7,200 words across Steps 4 and 8–11; needs the supervisor's written AI agreement
- Next: Step 12 (methodology)

## 2026-11-21 (Sat) · Claude session · Steps 14–18 (prototype)
- Done: found the Sem VII prototype in Downloads and imported it into the repo with AI markers (A-013); context block v2.4 with real tool versions
- Finding: Steps 14–17 (environment, key-server emulator, baseline, first hybrid and plots) and the optional Step 18 (toy Tamarin model) already exist as AI-written code; the M2 run of 3 Nov is in data/raw; RESULTS.md and the review slides show the cloud run, not the M2 run
- Evidence: commit `import-prototype`
- AI: A-013
- Blockers: supervisor's written AI agreement still missing; AI share is now about 7,200 words of text plus about 1,480 lines of code
- Next: run ./setup_mac.sh and ./run_all.sh inside the repo; review the emulator and harness (Steps 15–16 prompts); Steps 12–13

## 2026-11-21 (Sat) · ~19:55–20:10 · Steps 14–18 rerun on the M2 (run by me; committed by Claude)
- Done: `./setup_mac.sh` in the repo (Python 3.12.16, liboqs 0.16.0, ML-KEM-768 enabled); `./run_all.sh`: 20 tests passed, dependent-key attack reproduced on `xor_fig5`, 8,000 handshakes benchmarked (thermal level 0 throughout), analysis and figures regenerated, Tamarin 1.12.0 verdicts unchanged
- Results (0 ms injected latency, medians): baseline 0.189 ms, unbound 1.116 ms, bound 1.113 ms, bound + key confirmation 1.134 ms; key retrieval about 0.90 ms of the hybrid handshake
- Observations to resolve in the Step 15–16 review: the baseline makes no key-server calls yet slows from 0.189 ms to 1.118 ms in the 10 ms block (CPU idle and frequency effects between runs); the nominal 10 ms latency measures about 14 ms per key-server call; at 0 ms key confirmation now adds a significant +0.018 ms (Cliff's delta 0.13); the 10 ms medians moved about 9% between the 3 Nov and 21 Nov runs
- Evidence: commit `rerun-m2` · `data/raw/bench_20261121-200032.csv`
- AI: none for the run itself (code is A-013)
- Next: Step 15–16 review of the emulator and harness; Steps 12–13

## 2026-11-21 (Sat) · Claude session · Step 12
- Done: methodology draft with threats to validity, validation (mutation tests, Fig. 5 replay, symbolic–code cross-check), one command per experiment and a disclosure plan (A-014); referee review 32/40 with 4 major and 12 minor fixes; context block v2.5
- Correction to the rerun entry above: across the four M2 runs (three on 3 Nov, one on 21 Nov), the unbound median at 10 ms ranged from 26.0 to 30.0 ms (about 15%), not about 9%; at 0 ms it stayed within 1.12–1.14 ms
- Evidence: commit `step-12` · `design/06-methodology.ai-draft.md`
- AI: A-014
- Blockers: AI-drafted report text is now about 10,100 words (Steps 4 and 8–12), about 40% of a 25,000-word report against a 20% limit; the supervisor's written agreement is still missing
- Next: Step 13 (limitations); major fixes 1–2 need the full texts of Hövelmanns et al. and Clermont & Henrich; fix 3 needs the supervisor

## 2026-11-21 (Sat) · Claude session · Step 13
- Done: limitations table with 18 rows (9 symbolic, 7 benchmark, 2 process), each with affected RQs, effect, mitigation and what remains (A-015); examiner review of missed limitations and weak mitigations; viva question 1 of 5 asked
- Finding: the methodology tested the hybrid guarantee only against QKD compromise (leak); P1 now needs reveal rules for the KEM and Diffie–Hellman secrets. Also found: the baseline authenticates nobody, and wasted key can be zero by construction in E2. All three synced into the methodology; P1 synced into the objectives
- Evidence: commit `step-13` · `design/07-limitations.ai-draft.md`
- AI: A-015
- Blockers: AI-drafted report text is now about 11,800 words (Steps 4 and 8–13), close to half of a 25,000-word report against a 20% limit; the supervisor's written agreement is still missing
- Next: answer viva questions 1–5; Steps 15–16 review of the emulator and harness; Step 19 (November report)

## 2026-11-21 (Sat) · Claude session · Step 14 check
- Done: no setup error to diagnose; the 21 Nov setup and run had already succeeded (macOS 27.2.1 arm64, Python 3.12.16, liboqs 0.16.0 with ML-KEM-768 enabled, 20 tests passed). Added `scripts/check_mlkem.py` (A-016) for the Step 14 done-when
- Evidence: commit `step-14-check` · `data/raw/bench_20261121-200032_env.json`
- AI: A-016
- Next: run the one-line environment check on the Mac; its output goes to `logs/env-check-20261121.txt`

## 2026-11-21 (Sat) · Claude session · Step 15
- Done: reviewed the key-server emulator against ETSI GS QKD 014 V1.1.1; fixed 5 bugs and 4 experiment controls; added 16 tests (24 cases). Before the fixes 12 of the new cases failed. After them all 32 key-server tests pass (Linux VM, Python 3.10), and the full suite passes in a cloud Linux check (44 tests, liboqs 0.16.0, Python 3.13); the attack demo output is unchanged; a 20-run harness smoke test completed 160 of 160 handshakes
- Finding: on that Linux machine a nominal 10 ms gave 11.6 ms per key-server call (1.0 ms at 0 ms), against about 14 ms on the M2, so most of the M2's extra delay comes from macOS timing, not from the emulator code
- Note: the 21 Nov data came from the server before these fixes; do not mix runs from before and after commit `step-15` in one analysis
- Evidence: commit `step-15`
- AI: A-017
- Next: run the full test suite on the Mac (`logs/mac-check-20261121.txt`); Step 16 (harness: a seed per E2 replicate, pool-event timestamps, wasted-key accounting, a `taskpolicy` test of the timing overshoot)

## 2026-11-22 (Sun) · Claude session · Step 14 done-when; working rule
- Done: the environment check ran on the Mac on 21 Nov (`logs/env-check-20261121.txt`): macOS 27.2.1 (26B131) arm64, Command Line Tools, Homebrew 7.0.15, cmake 4.5.1, venv Python 3.12.16, liboqs 0.16.0, liboqs-python 0.16.0.2, cryptography 50.0.2; ML-KEM-768 round trip OK (1184/1088/32 bytes, same secret on both sides, tampered ciphertext gives another secret). Step 14 done-when met
- Note: `which python3.12` finds Anaconda's Python because conda base is active; the project always uses `.venv/bin/python` (Homebrew Python), so this does not affect results
- Rule added to the context block (v2.7): every code block is labelled [Terminal], [VS Code: file, line] or [Read only], after I pasted a read-only Python snippet into the Terminal
- Next: run the test suite on the Mac (expect 44 passed), then `git push`

## 2026-11-22 (Sun) · Claude session · Steps 15–16
- Step 15 done-when met: 44 tests passed on the Mac (`logs/pytest-20261122.txt`); pushed to GitHub
- Step 16: baseline checked against draft-ietf-tls-ecdhe-mlkem-05, published as RFC 10024 in August 2026; key shares 1216 and 1120 bytes and the ML-KEM-first order are correct; on the wire each message carries 4 extra bytes of length framing (1220 and 1124)
- Findings: the old timed interval included object set-up and result building (6.6 µs median in a cloud check, 2.6% of the baseline, the size of the H4 margin); uvicorn's default keep-alive (5 s) equals the 5 s cooldown, so the first key fetch after each cooldown opened a new connection; library input checks raised uncaught errors instead of aborting the handshake
- Done: fixes and 10 tests (A-018); 54 tests pass in the cloud check; 1,000 baseline runs there took 21 s
- Note: CSV schema 2 starts here, and `latency_ns` now means the Step 11 interval; do not pool schema-1 and schema-2 files
- AI: A-018
- Next: on the Mac, run the tests and 1,000 baseline runs into `data/raw/` (Step 16 done-when); add RFC 10024 to Zotero

## 2026-11-22 (Sun) · ~13:26 · Step 16 done-when on the M2 (run by me; committed by Claude)
- Done: 54 tests passed; 1,000 baseline runs at 0 ms saved as `data/raw/bench_20261122-132605.csv` (schema 2, commit 0c96df2, clean tree, AC power, Low Power Mode off, thermal level 0 at the start and end of every sub-block, no reruns). Timer: `mach_absolute_time()`, resolution 41.7 ns
- Results: latency median 244 µs (p5 190, p25 216, p75 314, p95 430, p99 543), CPU time median 247 µs; the harness call adds a median 3.3 µs on top of the timed interval; 1220 and 1124 bytes on the wire (1216 and 1120 bytes of key shares)
- Finding: sub-block 0 had a median of 201 µs, sub-blocks 1–4 had 257–279 µs, and the 21 Nov baseline (interleaved with the hybrids) had 189 µs. The process was CPU-bound (CPU time about equal to latency), so the slowdown after each 5 s pause most likely comes from CPU frequency or core placement, not from waiting. Absolute baseline times depend on the run structure; compare protocols only within a sub-block
- Next: in the pilot, compare cooldown 5 s with 0 s, the busy-wait, and a few discarded re-warm runs after each pause; Step 17 run with all four variants at 0 and 10 ms

## 2026-11-22 (Sun) · ~14:04 run by me; Claude session · Step 17
- Done: Step 17 data on the M2 (`data/raw/bench_20261122-140412.csv`: 8,000 runs at 0 and 10 ms, harness commit d6c951e, AC power, Low Power Mode off, thermal level 0 at the start and end of all 40 sub-blocks, no reruns); analysis updated and results regenerated; preliminary note (A-019)
- Results: at 0 ms the baseline took 0.189 ms and the unbound hybrid 1.122 ms (both within 0.6% of 21 Nov); key confirmation +1.66% (90% interval +1.34 to +1.98%); binding +0.27% (−0.05 to +0.61%) at 0 ms and −0.03% at 10 ms; a nominal 10 ms gave about 13.6 ms per key-server call; the baseline took 0.74 ms in the 10 ms block
- Note: `results/` now comes from this run. The analysis ran in the cloud check with the pinned versions (`results/source.json` records where); `python -m analysis.analyze data/raw/bench_20261122-140412.csv` reproduces it on the Mac
- Next: a pre-registered 0 ms equivalence run (bound vs unbound, three sessions) once the published designs exist; decide the H4 interval method (bootstrap or rank-based) before E1; have the harness record the key server's /stats per sub-block

## 2026-11-22 (Sun) · Claude session · Step 18 (toy Tamarin model)
- Done: walkthrough and review of the toy model (A-020). All four variants already prove on the M2 with Tamarin 1.12.0 in 0.5–4.4 s, and all well-formedness checks pass
- Finding: the XOR secrecy attack Tamarin finds is not the Fig. 5 attack. The initiator accepts any ciphertext for its public key, so the attacker can play the responder and needs only one reveal. The Fig. 5 replay (VA2) needs an authenticated responder or an equivalent assumption, checked against Hövelmanns et al. Also: key confirmation is modelled one way only, and there is no one-time-delivery sanity lemma yet
- Next: open the XOR trace in interactive mode; Step 19 (November report)

## 2026-11-22 (Sun) · Claude session · Sprint plan
- Decision (mine): finish all experiments, models and drafts by 28 Nov 2026, practicals first and writing after
- Done: sprint pack v3 and context block v2.8 (A-021). Cut now: downgrade lemma and multicast. Items tied to dates (monthly reports, Sem VII and VIII evaluations, viva, journal review, disclosure window) will be prepared, not completed
- Risks: Tamarin proofs that do not terminate (reported as inconclusive); the Clermont & Henrich full text; the supervisor's emails (AI-use agreement, pre-registration hash before E1 session 1); the AI share, which the sprint pushes to most of the work
- Next: S0

## 2026-11-22 (Sun) · Claude session · Sprint S0 (setup)
- Done: Tamarin 1.12.0 and Maude 3.5.1 in Claude's cloud workspace; the toy model gives the same 12 verdicts and step counts as on the M2 (`tamarin/results/cloud-check-20261122.txt`). Harness ready for E1 (schema 3) and E2 (`--e2`); 66 tests pass in the cloud (A-022)
- Finding: in a 10 s trial per cell in the cloud, the generic variants ran about 500 handshakes per second. QKD-mode sessions were limited exactly by the refill (390 at 10 kbit/s and 39 at 1 kbit/s, i.e. refill × time / 256 bits), and the median recovery time was 3.3–3.6 ms, about one and a half handshakes. Under the uniform fallback with back-to-back handshakes, recovery time mostly re-measures handshake time; check in the pilot whether H5's recovery-time comparison adds anything to E1
- Finding: adding the keys still pending at the end to the keys of failed handshakes would count some bits twice (a key the slave never fetched belongs to a handshake that failed). Now wasted key = key taken by handshakes that did not complete (the 05-hypotheses definition), pending is reported as the part of it the slave never fetched, and the key server's own count must agree (unaccounted = 0)
- Decision (Claude's, for me to confirm): E2 writes a row only for QKD-mode and failed handshakes and counts the PQ-only ones per replicate (a row for every handshake would be about 2 GB on the M2; `--e2-all-rows` keeps them). Baseline is refused in E2
- Papers: none could be downloaded from the cloud or from the Mac's sandbox (publisher, arXiv, IACR ePrint and ETSI sites are blocked there); I download them into `lit/pdfs/` (not in git)
- Next: run the tests on the Mac (`logs/pytest-s0-20261122.txt`); download the papers; S1

## 2026-11-22 (Sun) · ~18:49 run by me; committed by Claude · S0 done-when on the M2
- Done: 66 tests passed on the Mac in 8.6 s (`logs/pytest-s0-20261122.txt`). All nine papers are in `lit/pdfs/` (not in git); Claude checked each title page: Hövelmanns et al. (64 pages), Clermont & Henrich, Battarbee et al. (Muckle#), Garms et al. (Muckle++), Buruaga et al. (VMuckle), Shakib et al. (HDKEM, arXiv v2), ETSI GS QKD 014 V1.1.1, ETSI TS 104 146 V1.1.1 (2026-08), RFC 10024
- Next: S1 (key-ID oracle and sanity lemmas)

## 2026-11-22 (Sun) · Claude session · Sprint S1 (Step 23, ETSI 014 oracle)
- Done: oracle library, sanity theory and run script (A-023). In the cloud all 71 verdicts were as expected (four settings with 14 or 15 lemmas each, and nine mutations, each breaking its lemma); 13 runs, about 90 s, at most 164 MB
- Decision (Claude's, for me to confirm): the oracle is one include file (`tamarin/models/oracle.splib`) shared by every protocol model, which talks to it only through request and answer facts (A3). OVERRIDE has two forms (at issue; while pending) and REUSE has two forms (delivered again; the same key under a new key ID)
- Finding: in Hövelmanns et al. Fig. 4 the responder is the master SAE (it calls Get key), so the oracle must not tie the master to the initiator; it does not
- Finding: Hövelmanns et al.'s override can deliver an erased key again; in this model that needs REUSE. Before H2 is decided, run a combined -D=OVERRIDE -D=REUSE check in S2 and S5
- Finding: ETSI GS QKD 014 clause 5.4 requires only the slave check (the master ID is in the URL but its check is not stated). The model, the emulator and Hövelmanns et al. check both; a KME that ignores the master is mutation M9
- Finding: ETSI TS 104 146 V1.1.1 (clause 6.5) fetches several keys per Get key and says each key ID shall be used and queried only once
- Next: rerun on the Mac (`bash tamarin/run_oracle.sh`); S2 (Fig. 5 replay on the oracle)

## 2026-11-23 (Mon) · ~22:50 run by me; committed by Claude · S1 done-when on the M2
- Done: `bash tamarin/run_oracle.sh` on the M2 (Tamarin 1.12.0, Maude 3.5.1): all 71 verdicts as expected, with the same verdicts and step counts as the cloud run; 13 runs in 34 s, at most 205 MB; no well-formedness warnings (`tamarin/results/oracle_summary_mac.txt`, `tamarin/results/oracle-mac/`). Every sanity lemma holds and fails under its mutation
- Next: S2 (Fig. 5 replay on the oracle)

## 2026-11-24 (Tue) · Claude session, 23 Nov night to 24 Nov · Sprint S2 (Step 24, Fig. 5 replay)
- Done: VA2 passes in the cloud (A-024). Without the MACs Tamarin finds the Fig. 5 attack: unaided by the all-traces lemma with a two-party search aid (30 steps, 279 s, 4.8 GB), and as an exists-trace replay of the exact shape (47 s). With the two MACs it disappears: Alice never accepts a key ID from another exchange, executability holds, and both dependent-key lemmas are verified, with both KEM models and with a leaking oracle. All 21 checks as expected
- Finding: the first model (KEM key = the encapsulated value) gave a different first attack: one reveal and no key-ID swap, by encapsulating Bob's ephemeral key again to Alice (key replication). It needs a KEM whose key does not depend on the public key; ML-KEM's does. The model now uses the binding KEM by default and keeps the other as -D=KEM_NOBIND
- Finding: with the binding KEM, three reveals are the minimum (`no_key_replication` verified, plus an XOR argument), and a three-reveal attack must have the Fig. 5 shape. The all-traces lemma that would check this directly ran out of memory at 5.8 GB
- Finding: memory is the limit. The unguided searches need about 5–5.6 GB; the MAC version under OVERRIDE (Bob side), REUSE and OVERRIDE+REUSE ran out of memory at 5.8 GB with no verdict. S5 needs helper lemmas or the Mac's memory for these settings
- Decision (Claude's, for me to confirm): the binding KEM (as ML-KEM) is the default KEM model for all four designs; the non-binding KEM stays as a sensitivity setting
- Next: rerun on the Mac (`bash tamarin/run_oracle.sh && bash tamarin/run_fig5.sh`); S3 (the four implementations)

## 2026-11-24 (Tue) · ~11:00 run by me; committed by Claude · S1 and S2 rerun on the M2
- Done: `bash tamarin/run_oracle.sh`: 71 of 71 verdicts as expected, with the same verdicts and step counts as the cloud (34 s, at most 195 MB). `bash tamarin/run_fig5.sh`: a full run and then a `QUICK=1` run; the saved summary (`tamarin/results/fig5_summary_mac.txt`, 19 rows) is from the second. Every verdict and step count matches the cloud, including the two heavy runs, which finished on the M2 (two-party search: 30 steps, 126 s, 1.9 GB; non-binding KEM: 15 steps, 144 s, 3.4 GB; outputs in `tamarin/results/fig5-mac/`)
- S2 done-when met: the attack appears without the MACs, disappears with them, and both traces are saved
- Next: S3 (the four implementations)

## 2026-11-24 (Tue) · Claude session · Sprint S3 (Step 29, the four designs)
- Done: Muckle#, Muckle++-style, Hövelmanns et al. and Clermont & Henrich in `bench/protocols/`, each with binding off and on, ML-KEM-768 and X25519, and a PQ-only mode (A-025; details in `bench/protocols/DESIGNS.md`). In the cloud all 158 tests passed (1 skipped), and a smoke run of the E1 matrix (9 cells x 200 runs) completed every run with equal keys; the per-component times add up to the latency in every row
- Decision (Claude's, for me to confirm): `muckle_sharp_off` sends the key ID next to m1 but not inside it, so it is in no hash (Section 4 does not say); Hövelmanns et al.'s MACs are Poly1305 with one-time keys and take a 512-bit QKD key; Clermont & Henrich's binding-off removes the key ID from τ2, τ3 and c_QKD; Muckle# and Muckle++ run every handshake as a first stage; the harness default list stays the generic variants until S4 updates the analysis (`--protocols e1` runs the E1 matrix)
- Finding (tests, not yet a result): with an honest key server, the key confirmation of Muckle#, Hövelmanns et al. and Clermont & Henrich catches a key-ID swap whether or not the key ID is bound (Muckle++ ends with different keys). When the key server hands out one key under two IDs, every binding-off variant accepts the same key under different key IDs, and every binding-on variant does not. S5 should test this in Tamarin under the oracle settings
- Finding: in Muckle#, Fig. 1 and Table 2 disagree on labels l6–l8, RATS comes from dAHS, and the responder's encapsulation names pk_R where pk_I is meant. Followed as printed except the last
- Finding: Clermont & Henrich's Go code is public (GitLab, Section 5) but Claude's workspace cannot reach it, so there is no test vector yet; Muckle#, Muckle++ and Hövelmanns et al. publish no code
- Next: run `bash scripts/s3_check.sh` on the Mac; S4 (pilot and pre-registration)

## 2026-11-24 (Tue) · ~12:55 run by me; committed by Claude · S3 done-when on the M2
- Done: `bash scripts/s3_check.sh` on the M2: 158 tests passed and 1 skipped (the Clermont & Henrich test-vector placeholder) in 10.2 s (`logs/pytest-s3-20261124.txt`). Smoke run of the E1 matrix at 0 ms: 1,800 runs, every one completed with equal keys, and in every row the parts add up to the latency (`logs/smoke-s3-20261124.txt`; the CSV stays in `data/smoke/`, not in git). Medians: baseline 0.19 ms; the eight design cells 1.21–1.36 ms, of which about 0.91 ms is the two key-server calls. Binding on against off: +0.2 to +0.4 % (difference of medians, 200 runs per cell; not the H4 test)
- S3 done-when met: all Step 29 checks pass for the four designs on the Mac. Pushed: origin/main at 6fb725a
- Next: S4 (pilot P0 and pre-registration)

## 2026-11-24 (Tue) · 13:18–13:59 run by me; Claude session · Sprint S4 (pilot P0 and pre-registration)
- Done: `bash scripts/pilot_p0.sh` on the M2 (commit 9bb576d, clean tree, AC power, Low Power Mode off): 21,600 E1 runs (9 cells x 200 runs x 3 latencies x 4 configurations), all completed with equal keys, every design run in QKD mode, thermal level 0 at the start and end of every sub-block; E2 pilot (1 replicate per design and refill rate) and the fault-cell candidate (`data/raw/pilot-p0/`, `logs/pilot-p0-20261124.txt`). Tables: `results/pilot/summary.md` (A-026)
- The H4 and H5 analysis code and the pilot decision rules were committed (9bb576d) before the pilot ran
- Decision (rules fixed before the data): no busy-wait (baseline at 10 ms against 0 ms: 3.98x with it, 4.87x without; the rule needs 1.10x); no re-warm (post-pause slowdown at 0 ms 1.5% without it, 3.0% with it); 1,000 runs per cell (joint power of the 36 TOSTs 1.000 at n = 1,000, also with the pilot's own on-off differences); fault cell at 5% injected failures, 10 replicates (59-138 failed handshakes and 28-35 kbit of wasted key per replicate)
- Decision (Claude's, for me to confirm before the email): the rank-based interval is H4's primary interval and the bootstrap a sensitivity analysis (same width on the pilot: ratio 0.97-1.05 over 48 cells; the bootstrap makes the power simulation impossible); E2 uses the published variant of each design (Muckle++-style: index only)
- Finding: at n = 200 every H4 cell already lies inside the 2% margin; shifts were between -0.4% and +1.2%. The baseline is 4-7.5x slower in the 10 and 50 ms blocks than at 0 ms, so cross-block numbers stay descriptive. One block (10 ms, re-warm) ran about 10% slower with three times the spread, probably because of other activity on the Mac
- Estimates: E1 about 31 minutes per session; E2 about 4.7 hours (4.0 main and 0.7 fault cell)
- Next: send the pre-registration email; S5 (Tamarin, Hövelmanns et al. first); E2 overnight (S7); E1 session 1 (S6)

## 2026-11-24 (Tue) · 15:46–16:18 run by me; checked and committed by Claude · E1 session 1 (S6)
- Done: `bash scripts/e1_session.sh 1` on the M2 at commit e65d115 (the pre-registration commit): 27,000 runs, 1,000 per cell and latency (`data/raw/e1/bench_20261124-154614.csv`, `logs/e1-session1-20261124.txt`)
- Check (`python -m analysis.e1_check`, no H4 test before all three sessions): AC power, Low Power Mode off, clean tree; no exclusions; thermal level 0 at the start and end of all 135 sub-blocks, no sub-block reruns; every design run in QKD mode; constant bytes and QKD bits per protocol. Session valid, no rerun (`results/e1-session1-check.txt`)
- Note: the 10 ms block ran slower than in the pilot (designs about 31.3 ms against 27.4 ms), a reminder that sessions are analysed separately
- Next: sessions 2 and 3 on Wed 25 and Thu 26

## 2026-11-24 (Tue) · 16:21–21:04 run by me; checked and committed by Claude · E2 (S7)
- Done: `bash scripts/e2_run.sh` on the M2 at commit e65d115: 240 main replicates (4 designs x 10 and 1 kbit/s x 30 x 60 s) and 40 fault-cell replicates (10 kbit/s, 5% injected failures, 10 per design) (`data/raw/e2/e2_20261124-162116*`, `e2_20261124-202318*`, `logs/e2-20261124.txt`). Every replicate's key accounting balances (unaccounted 0); thermal level 0 throughout
- Deviation: the fault cell ran on battery power (its environment file, 20:23); the main run started on AC at 16:21. Low Power Mode stayed off. Handshake rates show no step from it; during replicates 11-25 (about 17:50-19:50) some cells ran up to 5% fewer handshakes, probably other activity on the Mac. Cells are shuffled within each replicate, so all designs were affected alike. Recorded in `logs/preregistration.md`, Section 6; nothing rerun
- Result (pre-registered `analysis/h5.py`, `results/h5_summary.txt`): H5 supported at both refill rates for both outcomes (Kruskal-Wallis p < 1e-20, epsilon^2 0.84-0.94). Every pair of designs differs in success rate; in recovery time every pair differs except Clermont & Henrich against Hövelmanns et al. (both 1.22 ms)
- Finding (important for the report): the differences are mechanical. With back-to-back handshakes every refilled key becomes exactly one QKD-mode session (2,343 per minute at 10 kbit/s; 1,171 for Hövelmanns et al., whose key is 512 bits), so the success rate is keys per minute over handshakes per minute, and recovery time is about one handshake (1.2-1.6 ms). H5 shows that the designs differ in speed and key size, not that they cope differently with starvation. Report it with the refill-to-demand ratio
- Fault cell: 5% injected failures waste about 28-32 kbit per replicate (about 5% of the delivered key) in every design

## 2026-11-25 (Wed) · Claude session (24 Nov ~21:30 to 25 Nov ~05:50 IST) · Sprint S5 (Steps 25–26), Hövelmanns et al.
- Done: Tamarin model of the full protocol (Fig. 4, Fig. 9) on the S1 oracle, message by message, with the modelling-choices table; P1–P5 in the honest, leak, override and reuse settings, binding on and off, plus a positive control (the reversed MAC order of p. 28) and search aids. Cloud triage: 102 runs on the final model, each lemma at most 15 min with a 5.4 GB heap (A-028). Note: `tamarin/results/hovelmanns.md`; verdicts: `tamarin/results/verdicts.csv`
- Result: published protocol. P4 verified in all four settings (whole-key override). P5 verified in honest and leak for both roles, and under override for Alice; no verdict for Bob under override or for either role under reuse; no dependent-key attack found. P2 fails for Bob everywhere (two messages, no key confirmation; expected and outside the paper's claims). P1 and P3 verified in the honest setting, no verdict in the others within 5 min
- Result: binding off (key ID and party IDs out of the MACs): P4 and P5 fail under override and reuse and hold in honest and leak. Positive control: Tamarin finds the paper's own p. 28 attack on the reversed MAC order
- RQ2/H2: no dependent-key attack on the full protocol; H2 not supported, not yet refuted (open P5 cells). The Mac's 8 h runs decide
- Finding: when the override attacker sets each part of a QKD key ("split keys"), two partner sessions accept with the same key ID but different session keys, because τ1 authenticates only k_qkd,m. No key leaks; outside the paper's claims (its correctness excludes Corrupt keys). This refutes H1 for this design if split-key override counts as the override setting (my and my supervisor's call). For S8: the binding rule has to cover the whole QKD key, not only the key ID
- Finding: under reuse, P3 for Bob (and P1 by the same trace) fails with a trace that breaks both key sources, because our lemmas count only leak and override as a broken QKD source; a reuse-aware P1/P3 would be a model change (my call)
- Decision (Claude's, for me to confirm): split keys as a separate flag (the equations make most override proofs run out of memory); partners by transcript in P1 and P3, as in the paper; GHC heap capped at 5.4 GB on both machines; the Mac run gives full limits in a fixed order and can be stopped and resumed; the search aids are not rerun on the Mac
- Disclosure: not triggered (no trace is an attack on the published protocol inside the paper's assumptions)
- Next: the Mac run of the final proofs, today and tonight (stopped before the next E1 session); S5 for the Muckle++-style design

## 2026-11-25 (Wed) · 06:01–06:33 run by me; checked and committed by Claude · E1 session 2, attempt 1 (S6): invalid, battery power
- Done: `bash scripts/e1_session.sh 2` on the M2 at commit 3396147 (clean tree; since the pre-registration commit e65d115 only `analysis/e1_check.py` was added, the bench code is unchanged): 27,000 runs (`data/raw/e1/bench_20261125-060153.csv`, `logs/e1-session2-20261125.txt`)
- Check (`python -m analysis.e1_check`, no H4 test; `results/e1-session2-attempt1-check.txt`): the environment file shows battery power ("Now drawing from 'Battery Power'"). Everything else met: no exclusions, thermal level 0 at the start and end of every sub-block, every design run in QKD mode, constant bytes and QKD bits per protocol
- Decision (pre-registered rule (a), `logs/preregistration.md` Section 2): session 2 is invalid and is rerun in full on another day. This attempt stays in `data/raw/e1/` and is reported; the H4 analysis (S9) must be given only the valid files, not this one
- Plan: Thu 26 session 2 again, Fri 27 session 3 (three different days), so the H4 test moves to Fri 27, after session 3. Before each session, `pmset -g batt` must show AC Power (the command now checks it)
- Note: the second run on battery after E2's fault cell (deviation 1); check the charger and the cable <!-- A-029 -->

## 2026-11-25 (Wed) · Claude session (~10:00–13:45 IST) · Sprint S5 (Steps 25–26), Muckle++-style
- Done: Tamarin model of the Muckle++-style handshake (Fig. 2, pre-shared-key branch, adapted to ETSI 014 as in `bench/protocols/muckle_pp.py`) on the S1 oracle, message by message, with the modelling-choices table; P1–P5 in the honest, leak, override and reuse settings for the published key handling ("index only", binding off) and for our binding-on extension. Cloud triage: 97 runs, 5–15 min each, heap capped at 5.4 GB (A-030). Note: `tamarin/results/muckle_pp.md`; verdicts: `tamarin/results/verdicts.csv`
- Result: the key ID rides outside τ0 and there is no key confirmation, so Mallory can swap key IDs between two sessions without anyone noticing, in every setting and with either binding: `P4_same_kid_same_key` and P2 for Alice fail (no key leaks). P2 for Bob fails everywhere (two messages)
- Result: index only. Under override and reuse one QKD key ends up under two key IDs, a non-partner Bob session holds Alice's key, and revealing it gives her key: `P4_same_key_same_kid`, P5, and through the same trace P1 and P3 fail. In the honest and leak settings P1, P3, P5 and `P4_same_key_same_kid` are verified
- Result: binding on (key ID and SAE IDs in k2). `P4_same_key_same_kid` and P5 verified in all four settings; P1 and P3 verified in honest, leak and override, and for Bob under reuse (Alice under reuse: no verdict in 10 min). `P4_same_kid_same_key` and P2 still fail (the swap of 2.1)
- H1: the Muckle++-style part is supported (P4 and P5 falsified with traces for the index-only design). For S8: binding the key ID only in the key derivation fixes P5 and the first half of P4, not the second; that needs the key ID under τ0 or key confirmation (H3)
- Decision (Claude's, for me to confirm): no PSK for an SAE with itself (no benchmark run has one; without the restriction Tamarin's first override counterexample was such a run, and `P4_same_kid_same_key` got no verdict in 5 min); the receiver checks the header, as the implementation does; P1's PSK exception also needs the QKD key broken, because k2 needs it
- Disclosure: not triggered (every trace is on our ETSI 014 adaptation; Fig. 2 has no key ID on the wire)
- Next: the Mac run of the final proofs (`caffeinate -dimsu bash tamarin/run_final.sh`, all designs, resumable); S5 for Clermont & Henrich and Muckle# (cloud triage running) <!-- A-030 -->

## 2026-11-25 (Wed) · Claude session (~13:45–15:55 IST) · Sprint S5 (Steps 25–26), Clermont and Henrich
- Done: Tamarin model of Π_HAKE (Fig. 3, combiner inputs of Section 3.1) on the S1 oracle, message by message, with the modelling-choices table; P1–P5 in the honest, leak, override and reuse settings, binding on (as published) and off (our variant), plus override and reuse together for P4 and P5. Cloud triage: 92 runs, 5–15 min each, heap capped at 5.4 GB (A-031). Note: `tamarin/results/clermont_henrich.md`; verdicts: `tamarin/results/verdicts.csv`
- Result: published protocol. P4 and P5 verified in all four settings and with override and reuse together; P2 for Alice verified everywhere; P1 and P3 verified everywhere except for Bob under override (no verdict in 10 min). P2 for Bob fails everywhere: the key confirmation runs one way, Bob to Alice, as the paper says (p. 15)
- Result: binding off (key ID out of τ2, τ3 and c_QKD). P4 and P5 hold in honest and leak and fail under override and reuse (one QKD key under two key IDs, then a non-partner's reveal gives Alice's key), and P1, P2 for Alice and P3 fail with them; the same pattern as Hövelmanns et al. with binding off
- H1: holds for this design (every P4 and P5 lemma of the published protocol verified, none open)
- Decision (Claude's, for me to confirm): P1's KEM clause is left out because c_KEM carries the static KEM keys k1 and k2, so only the peer's long-term key (with the QKD key broken) lets the attacker in; the hybrid ephemeral KEM is one KEM, as in the Hövelmanns model
- Disclosure: not triggered
- Next: S5 for Muckle# (cloud triage running); the Mac run of the final proofs covers this design too (`tamarin/run_final.sh`) <!-- A-031 -->

## 2026-11-25 (Wed) · 10:08–10:09 run by me, stopped by me with Ctrl-C; checked and committed by Claude · E1 session 2, extra start (aborted): deviation 2
- Done: `bash scripts/e1_session.sh 2` on the M2 at commit 5840ad2, on AC power, on the same day as attempt 1; I stopped it with Ctrl-C after about a minute, at 2,400 of 27,000 runs (`data/raw/e1/bench_20261125-100824.csv`; log `logs/e1-session2-20261125-1008.txt`)
- Check (`python -m analysis.e1_check`, no H4 test; `results/e1-session2-attempt2-check.txt`): incomplete (2,400 rows) and git_dirty = True. The tree was clean when the script started (its own check passed); the flag comes from the log: its name was `logs/e1-session2-20261125.txt`, the committed log of attempt 1, so the new log changed a tracked file before the harness looked. Attempt 1's log was restored from git and this run's log kept under a new name
- Decision (Claude's, for me to confirm with my supervisor): not the pre-registered rerun of session 2, which has to be "in full on another day": it ran on the same day as attempt 1 and I stopped it on purpose. Recorded as deviation 2 (`logs/preregistration.md`, Section 6), kept in `data/raw/e1/`, reported, not analysed. If my supervisor counts it as the one rerun, session 2 has no valid attempt left and H4 is reported as not decided, so this needs an answer before S9
- Fix: `scripts/e1_session.sh` now puts the start time in the log name and refuses to overwrite a log; no measurement setting changed
- Plan unchanged: Thu 26 session 2 again (`pmset -g batt` must show AC Power), Fri 27 session 3, then the H4 test (S9) on the valid files only, without `bench_20261125-060153.csv` (attempt 1) and `bench_20261125-100824.csv` (this start) <!-- A-033 -->

## 2026-11-25 (Wed) · Claude session (~15:55–23:30 IST) · Sprint S5 (Steps 25–26), Muckle#
- Done: Tamarin model of Muckle# (Fig. 1, one stage; the key ID as in Section 4) on the S1 oracle, message by message, with the modelling-choices table; P1–P5 in the honest, leak, override and reuse settings, with the published key handling (key ID in no hash, KDF or MAC input: binding off) and with binding on (Muckle#+B, our extension), plus override and reuse together for P4 and P5 with binding on. Cloud triage: 76 runs, 5–15 min each, heap capped at 5.4 GB (A-032). Note: `tamarin/results/muckle_sharp.md`; verdicts: `tamarin/results/verdicts.csv`
- Result: published key handling. P4 (same key ⇒ same kID) and P5 verified in honest and leak. Under override and reuse, one QKD key under two key IDs: both sides run the whole protocol, key confirmation included, to the same key under different key IDs, so P4 and P5 fail, and P1, P2 for Alice and P3 with them (guided traces where the triage run had no verdict), and two swaps that cross falsify `P4_same_kid_same_key` under override (the reuse form was not found in 15 min). P2 for Bob fails everywhere: he accepts as he sends m8. Open in the triage (largest model): P1, P3 and P2 for Alice in honest and leak, and `P4_same_kid_same_key` (honest, leak, reuse)
- Result: binding on. P4 (same key ⇒ same kID) verified in all four settings and with override and reuse together; P5 for Bob in all of them, for Alice in honest and leak (open under override and reuse); P2 for Bob fails, P2 for Alice open (5 min) in every setting; P1 and P3 left to the Mac
- H1: supported for Muckle# with the key ID outside H1, which rests on our reading of Section 4 (DESIGNS.md 5.1, item 1): to settle with the authors
- Decision (Claude's, for me to confirm): two modelling choices to make the model tractable: KEM_c as a generic KEM (X25519 as Diffie–Hellman was about three times slower), and transcript hashes over the plaintexts of m3–m8 (with the ciphertexts, `executable` did not finish in 400 s); argued in Section 6 of the note
- For S8 (to decide with my supervisor): as defined, P2 cannot hold for the party that sends the last message, in any design (Bob here and in the other three), so H3 needs to be read on the side that receives the last confirmation
- Disclosure: not triggered
- Next: S8 (binding rule); the Mac run of the final proofs (`tamarin/run_final.sh`): its first pass is short, its second pass needs far more hours than the nights left before the report <!-- A-032 -->

## 2026-11-26 (Thu) · 09:22–09:54 run by me; checked and committed by Claude · E1 session 2, rerun (S6): valid
- Done: `bash scripts/e1_session.sh 2` on the M2 at commit 20fa9fc, on AC power (clean tree; since the pre-registration commit e65d115 the bench code is unchanged and `scripts/e1_session.sh` changed only in how it names its log, A-033): 27,000 runs (`data/raw/e1/bench_20261126-092259.csv`, `logs/e1-session2-20261126-0922.txt`). The Tamarin runs on the Mac (`tamarin/run_final.sh`) were stopped with Ctrl-C before the session started, so nothing else ran during it
- Check (`python -m analysis.e1_check`, no H4 test; `results/e1-session2-rerun-check.txt`): AC power, Low Power Mode off, clean tree; no exclusions; thermal level 0 at the start and end of every sub-block, no sub-block reruns; every design run in QKD mode; constant bytes and QKD bits per protocol. Session valid, no rerun
- This is session 2's one pre-registered rerun ("in full on another day"). It counts unless my supervisor counts the aborted start of 25 Nov 10:08 as the rerun (deviation 2); then H4 is reported as not decided
- Plan: Fri 27 session 3 (stop `run_final.sh` with Ctrl-C first), then the H4 test (S9) on sessions 1, 2 (this file) and 3, without `bench_20261125-060153.csv` and `bench_20261125-100824.csv` <!-- A-034 -->

## 2026-11-26 (Thu) · ~00:50–09:20 IST run by me; checked and committed by Claude · Final Tamarin runs on the Mac (S5): pass 1 and the start of pass 2
- Done: `caffeinate -dimsu bash tamarin/run_final.sh` on the M2, stopped with Ctrl-C before E1 session 2. Pass 1 (the 262 runs that reached a verdict in the cloud, all four designs) in about 2 h; pass 2: all 10 runs of Muckle++-style and 4 of 9 of Clermont and Henrich (A-035). Note: `tamarin/results/mac-final.md`; Mac runs in `tamarin/results/<design>-mac/`, collected in `tamarin/results/verdicts.csv`
- Result: every one of the 262 pass-1 verdicts is the same as in the cloud; the Mac is about 2.2 times as fast
- Result: pass 2 gave 12 new verdicts, none against the notes: Muckle++-style with binding on now verifies P1, P3, P4 (same key ⇒ same kID) and P5 in every setting tested; Clermont and Henrich's published protocol now verifies P1 and P3 for Bob under override too; seven F* cells became F. Two Muckle++-style runs (`P4_same_kid_same_key` under reuse, both bindings) reached the 5.4 GB heap cap and stay F*
- H1: unchanged
- Next: the rest of pass 2, Hövelmanns et al. first (its open P5 lemmas bear on H1): `bash tamarin/run_final.sh hovelmanns clermont_henrich muckle_sharp`, between E1 sessions only <!-- A-035 -->

## 2026-11-26 (Thu) · Claude session (~10:45–20:24 IST) · Sprint S8 (Step 27): binding rule
- Done: H3 test, deletion search and re-verification, in Claude's cloud workspace (one Tamarin at a time, 10 min per lemma: a triage), on a generic model (the Step 24 Fig. 4 handshake with each field of C bindable by MAC or by KDF, with or without key confirmation) and on copies of the designs with the rule applied (A-036). Note: `tamarin/results/binding-rule.md`
- Result, H3: supported. The largest rule without key confirmation gives no P2 for Bob in any setting, MAC- or KDF-bound; in the designs, P2 for the party that sends the last message fails without its peer's key confirmation (Clermont and Henrich only under override, where nothing Bob checks depends on Alice's QKD key)
- Result, search: KDF-bound, both orders give the key ID alone (with key confirmation); MAC-bound, order A gives the key ID (needed) and the transcript hash (undecided); SAE IDs and protocol identifier always removable; the only break is the S5 swap (one QKD key under two key IDs under override), even with key confirmation
- Result, rule: R1 bind the key ID (MAC or KDF) MUST; R2 key confirmation both ways MUST; R3 SAE IDs and transcript hash SHOULD; R4 protocol identifier MAY
- Result, re-verification: generic KDF-bound final rule verified for P1–P5 everywhere except three pairs with no verdict; Clermont and Henrich + key confirmation verified in every setting; Muckle++-style + key confirmation verified wherever Tamarin decided; Muckle#+B verifies P2 for Bob (Run-based) in honest and leak; Hövelmanns et al. + KC verified in every run so far (honest and leak in full, 4 of 7 under override; its other runs were still going at this commit); nothing falsified
- Decision (Claude's, for me to confirm with my supervisor): P2 read as Lowe's injective agreement with Run events (the methodology's wording), because the S5 lemma's "partner that has accepted" can never hold for the sender of the last message; the generic model's KDF-bound key is one multi-input KDF (no XOR), so that its proofs finish
- Note: the Mac's run of 26 Nov found Hövelmanns et al.'s P1 for Alice falsified under leak with long-term-key and KEM reveals (24 steps; a non-partner's KEM secret gives Alice's post-quantum part); to analyse in W1 before any claim
- Next: E1 session 3 (stop Tamarin first, commit its results, clean tree); S9; W1 <!-- A-036 -->
- Update (`s8-binding-rule-2`, ~21:40 IST): the cloud runs finished. Hövelmanns et al. + KC: 23 of 28 runs verified, 5 open (P2 for Bob and P5 for Bob under override and reuse, P5 for Alice under reuse: the P5 cells S5 left open too), none falsified; Muckle# P2 for Bob (Run-based) with binding off: no verdict under override and reuse. `tamarin/results/binding-rule.md` updated <!-- A-036 -->

## 2026-11-27 (Fri) · Claude session (~09:40 IST) · Mac Tamarin pass 2 stopped for E1 session 3
- Done: `run_final.sh` (pass 2) stopped before E1 session 3 and its results committed: 38 runs since `tamarin-mac-pass1` (Hövelmanns et al. 27, now complete; Clermont and Henrich 5; Muckle# 6): 2 verified, 30 no verdict (mostly out of memory on the 8 GB M2), 6 falsified. `tamarin/results/verdicts.csv` regenerated with these runs and the S8 rows (A-037)
- Falsified with binding on (Hövelmanns et al., long-term-key and KEM reveals): P1 and P3 for Alice under leak (24 steps each), P1 for Bob under reuse (13 steps). The KEM-reveal finding of 26 Nov, now for both roles; to analyse in W1 before any claim
- Falsified with binding off (S5's negative variant; no verdict in the cloud triage, decided on the Mac): Hövelmanns et al. P5 for Bob under reuse (16 steps); Clermont and Henrich P3 for Bob under override with long-term-key and KEM reveals (19 steps); Muckle# `P4_same_key_same_kid` under reuse (17 steps)
- Next: E1 session 3 (clean tree), then S9 <!-- A-037 -->

## 2026-11-27 (Fri) · E1 session 3 on the Mac; check by Claude (~10:20 IST) · Sprint S6
- Done: `bash scripts/e1_session.sh 3` on the M2 at commit ac86f90, 09:42–10:13 IST (27,000 runs; `data/raw/e1/bench_20261127-094203.csv`, `logs/e1-session3-20261127-0942.txt`)
- Check (`python -m analysis.e1_check`, no H4 test; run by Claude in its cloud workspace on byte-identical copies, SHA-256 checked; `results/e1-session3-check.txt`): AC power, Low Power Mode off, clean tree (git_dirty false); no exclusions; thermal level 0 at the start and end of every sub-block, no sub-block reruns; every design run in QKD mode; constant bytes and QKD bits per protocol. Session valid: no rerun
- E1 is complete: three valid sessions on three different days (24, 26 and 27 Nov). The two files of 25 Nov (`bench_20261125-060153.csv`, battery; `bench_20261125-100824.csv`, stopped start) stay in `data/raw/e1/` and are reported, not analysed
- Next: S9, H4 on sessions 1, 2 (26 Nov) and 3 <!-- A-038 -->

## 2026-11-27 (Fri) · Claude session (~10:20–10:35 IST) · Sprint S9 (Step 31): hypothesis decisions
- Done: H4 by the pre-registered `analysis/h4.py` on sessions 1, 2 (26 Nov) and 3, not on the two invalid files of 25 Nov; `analysis/h5.py` rerun (byte-identical to the committed results); `analysis/s9.py` for effect sizes, sensitivity checks, RQ4a descriptives and figures 5–7; all in Claude's cloud workspace on byte-identical copies (A-039). Note: `analysis/notes/02-decisions.md`
- Result: H1 supported by its decision rule if split-key override is not counted as the override setting (refuted for Hövelmanns et al. if it is); H2 undecided (no P5 failure under override or reuse, three P5 cells open on both machines); H3 supported (S8); H4 supported: 36 of 36 cells inside ±2%, shifts −0.30% to +0.32%, the largest 140 µs; H5 supported (Kruskal–Wallis p ≤ 1.3e−21, ε² 0.84–0.94), for mechanical reasons (key size and handshake speed)
- Sensitivity: H4 without outliers 36 of 36, on CPU time 32 of 36 (four cells at 10 or 50 ms, shifts in both directions); H5 without outliers unchanged; the bootstrap interval for H4 was still running (follow-up commit)
- Decision (for me and my supervisor): whether split-key override counts for H1; H1's wording "satisfy P1–P5" is not met by Hövelmanns et al. with KEM reveals (to analyse in W1); H5 to be reported as mechanical, not as robustness
- Next: W1 (results chapter), W2, W3 <!-- A-039 -->

## 2026-11-27 (Fri) · Claude session (~10:50–11:30 IST) · Sprint W1: results chapter
- Done: draft of the results chapter, one section per RQ, every number traced to a file (`report/results.ai-draft.md`); the RQ1 verdict matrix from the cloud and Mac runs (`analysis/rq1_matrix.py`, `results/rq1_matrix.md`); key-fetch and CPU time added to `results/rq4a_descriptives.csv`; methodology Section 10 (what was actually run) and limitations after the sprint, L19–L25 (A-040)
- Finding: Hövelmanns et al.'s P1/P3 traces (leak and reuse, with KEM reveals) compromise both of the attacked session's key sources. They fall in two gaps of our lemmas (a KEM reveal counts only for the session or its partner by transcript; reuse does not count as a broken QKD source), so they are not a break of the hybrid guarantee. The corrected lemma has not been run
- Check: Table 2.1 equals `results/rq1_matrix.md` (by script); the other numbers checked by hand against their files. On the Mac, all 32 runs without a verdict ran out of memory (median 29 min)
- Decision (for me and my supervisor): the readings that decide H1 (split keys) and H3 (P2); "P1 holds" is not claimed for Hövelmanns et al.'s leak and reuse cells
- Next: W2 (novelty check), W3 (paper draft) <!-- A-040 -->

## 2026-11-27 (Fri) · Claude session (~11:10–11:40 IST) · Sprint W2: novelty check (Step 33, U3)
- Done: novelty check 2 with utility prompt U3 for work posted since 2 Nov 2026: 25 web searches, the relevant ePrint, arXiv and conference pages opened (A-041). Note: `lit/novelty-log.md`, Check 2
- Result: nothing posted since 2 Nov overlaps with the project (no new symbolic model of a hybrid QKD–PQC handshake, nothing new on ETSI 014 key IDs or dependent keys, no new side-by-side benchmark, no key-ID binding rule). From before the window, not in Check 1: Rejo et al., arXiv 2610.27332 (key scarcity in hybrid QKD–PQC networks, at key-management level; partial overlap with RQ5's context) and six near misses
- Versions: Hövelmanns et al. (ePrint 2025/1671) unrevised since 15 Sep 2025, the version modelled, and presented at QCrypt 2026; Clermont & Henrich (ePrint 2026/1231) unrevised since 10 Jun 2026 (Africacrypt 2026)
- Claims: no further narrowing; RQ5's related work adds Rejo et al.
- To do by hand: arXiv 2611.27735 (page not readable), arXiv 2503.07196, GitHub code search, GitLab, Google Scholar "Cited by"
- Next: W3 (paper draft); next novelty check at Step 33 (26 Apr 2027) and on submission day <!-- A-041 -->

## 2026-11-27 (Fri) · Claude session (~11:32 IST) · S9 follow-up: H4 bootstrap sensitivity
- Done: the pre-registered bootstrap interval for H4 (`analysis/h4.py --bootstrap`, 10,000 resamples per cell), the sensitivity analysis still running at the S9 commit, in Claude's cloud workspace on byte-identical copies of the three valid E1 sessions (A-042)
- Result: 36 of 36 cells pass with the bootstrap interval as well; interval ends −0.83% to +0.88% of the off median; each bootstrap interval is 0.99–1.01 times as wide as the rank-based one; the primary columns are identical to `results/h4_cells.csv`. H4's decision is unchanged
- Files: `results/h4-bootstrap/h4_cells.csv`, `h4_summary.txt`; the bootstrap line of `analysis/notes/02-decisions.md` and Section 5.2 of `report/results.ai-draft.md` updated
- Next: W3 (paper draft) <!-- A-042 -->

## 2026-11-27 (Fri) · Claude session (~11:38 IST) · Context block v2.9
- Done: context block v2.9 (`logs/context-block-v2.9.txt`) for a new chat: sprint status, H1–H5 decisions, open items and supervisor decisions; H4's rank-based interval as pre-registered; Clermont & Henrich's key-ID carriage (A-043). The finish runbook now points to v2.9 and its supervisor email lists split-key override for H1 and our reading of Muckle#'s key ID
- Next: push; W3 (paper draft) <!-- A-043 -->

## 2026-11-27 (Fri) · Claude session (~12:20–14:50 IST) · Sprint W3: paper draft (Step 34)
- Done: IEEE Access paper draft in `paper/`, one file per section, from the design documents, the results chapter and the result files (A-044); every section reviewed with the Step 34 questions and fixed (`paper/review-step34.ai-draft.md`); a 14-page preview PDF built with IEEEtran
- Check: Table III equals `results/rq1_matrix.md` (script); Tables II, VII and VIII, the H4 and H5 numbers and the Tamarin run counts checked by script against their files; every table and figure is referenced
- Correction: Clermont & Henrich's recovery time at 10 kbit/s is 1.21 ms (median 1.2146 ms), not 1.22; fixed in the paper and in `report/results.ai-draft.md`, Table 6.1, with the exact wasted-key medians
- Template: the official IEEE Access class could not be downloaded (IEEE sites not reachable from Claude's workspace or from the Mac shell); the source follows its conventions and switches to it when `ieeeaccess.cls` is in `paper/`
- Open (for me and my supervisors): author list and order, affiliations, e-mail, funding, biographies; the readings of P2, split-key override and Muckle#'s key ID; 11 references added by Claude to verify and import into Zotero; the database searches behind the novelty sentence
- Next: W4 (report) <!-- A-044 -->

## 2026-11-27 (Fri) · Claude session (~17:45–17:51 IST) · Paper in the elsarticle template
- Done: the W3 draft converted to Elsevier's elsarticle template (Harvard references) for Overleaf, with my affiliation and e-mail addresses; package and PDF sent in chat, not committed (A-045)
- Decision (Claude's): the declaration of generative AI use stays in the paper, since journals require it; Claude did not rewrite the text to get past AI detectors
- Open: the target journal (set to Computers & Security), the supervisors' written agreement on AI use, my own rewrite of the text
- Next: W4 (report) <!-- A-045 -->
- Follow-up (same evening): references switched to Elsevier's numbered style (elsarticle-num, with linked DOIs and URLs) at my request; package and PDF sent in chat again <!-- A-045 -->

## 2026-11-27 (Fri) · Claude session (~22:03 IST) · Figures from an AI image tool
- Done: the two-panel system-model and methodology figure replaces the TikZ Fig. 1 in the elsarticle package, on a landscape page, with the tool disclosed in its caption; package and PDF sent in chat (A-046)
- Decision (Claude's, from Elsevier's policy): the AI-made graphical abstract is not submitted to the journal; if the journal wants one, I redraw it in PowerPoint or draw.io and upload it separately
- Open: the tool's name in the Fig. 1 caption (red placeholder) <!-- A-046 -->

## 2026-11-28 (Sat) · Claude session (~11:15 IST) · Sprint W4: final report
- Done: the final report assembled in `report/` in the university's structure, with my Semester V report as the template (62 pages; cover, certificate, declaration, AI declaration from `logs/ai-use.md`, acknowledgement, abstract, Chapters 1–5, bibliography, Appendix A with the AI-use log); every number checked against its file; Step 37 review in `report/review-step37.ai-draft.md`; the stale "0.3–0.5 ms" in the results chapter corrected to 0.30–0.45 ms (A-047)
- Decisions (Claude's, for me to confirm): template headings that only fit the Semester V machine-learning project renamed (3.1.3–3.1.5); AI declaration, list of figures, list of tables and Appendix A added; table captions below the tables as in the template; the university logo taken from my Semester V report and kept out of git
- Open: my supervisors' written agreement on AI use (the declaration says the use is far above the 20% limit); 38.5% of the report's words are in 8-word runs shared with the paper (Chapters 3–5: 47–57%), so either the preprint is excluded from the similarity check or I rewrite those chapters; 12 red placeholders; 11 references to verify <!-- A-047 -->

## 2026-11-29 (Sun) · Claude session (~14:19 IST) · Report shortened
- Done: report shortened to 22 pages at my request: no separate AI-declaration page, no watermark, no lists of figures and tables, no Appendix A, chapter titles on the left; 31 references; seven references that Claude had added were checked; addendum to the Step 37 review (A-048)
- Decision: the Declaration keeps one sentence on the use of generative AI (Claude would not remove it, because the report is AI-drafted)
- Open: my supervisors' written agreement on AI use; overlap with the paper now 20.0% (Abstract 38.7%, Ch. 4 28.4%); signatures <!-- A-048 -->

## 2026-11-29 (Sun) · Claude session (~14:25 IST) · Report LaTeX for Overleaf
- Done: the 22-page report as an Overleaf zip (one `main.tex`, `references.bib`, `figs/`), sent in chat; builds to the same PDF (A-049) <!-- A-049 -->

## 2026-11-29 (Sun) · Claude session (~14:52 IST) · Turnitin AI report of the paper
- Done: Claude explained the Turnitin AI writing report of the elsarticle paper (submitted under Dr. Jatin Sharma's name, 27 Nov): "*%", i.e. below Turnitin's 20% threshold, no score or highlights shown (A-050)
- Open: the written agreement on AI use with my supervisors; the tool name in the Fig. 1 caption <!-- A-050 -->

## 2026-11-29 (Sun) · Claude session (~15:02 IST) · Turnitin similarity report of the paper
- Done: Claude explained the similarity report of the elsarticle paper: 3% overall, no source above 1%, no integrity flags (A-051)
- Open: when the report goes through Turnitin, its text shared with the paper may match this stored submission; ask Dr. Jatin Sharma about excluding it <!-- A-051 -->

## 2026-11-29 (Sun) · Claude session (~15:08 IST) · Do the scores meet the standard?
- Done: Claude checked the paper's 3% similarity and "*%" AI score against Elsevier's policies and the UGC regulations (A-052)
- Open: Elsevier's June 2026 policy requires my own intellectual contribution to every AI-drafted section and an AI declaration that states my oversight; to settle with my supervisors before submission <!-- A-052 -->

## 2026-11-30 (Mon) · Claude session (~19:55 IST) · What the paper still needs for submission
- Done: Claude found that Computers & Security does not review cryptology papers and moved the elsarticle draft to the Journal of Information Security and Applications; added a CRediT statement and the AI declaration under Elsevier's June 2026 heading, cut the abstract to 247 words and the keywords to six; drafted a cover letter and a Highlights file; checked the last four references that Claude had added (A-053)
- Open: the journal, with my supervisors (JISA proposed, IACR Communications in Cryptology as the alternative); my own review and rewrite, then the extent-of-oversight sentence; the Fig. 1 tool name; the supervisors' approval and CRediT roles; the Scopus, Web of Science, IEEE Xplore and ACM DL searches; three to five suggested reviewers; the split-key override and P2 decisions <!-- A-053 -->

## 2026-12-01 (Tue) · Claude session (~18:57 IST) · Table captions above the tables
- Done: table captions moved above the tables in my Overleaf copy of the report and in `report/`; still 22 pages (A-054) <!-- A-054 -->

## 2026-12-01 (Tue) · Claude session (~19:19 IST) · Methodology summary expanded
- Done: Section 3.1.8 now summarises the method per research question (new Table 3.2), its safeguards and its limits; the report has 23 pages (A-055) <!-- A-055 -->

## 2026-12-01 (Tue) · Claude session (~19:26 IST) · Page number at the bottom right
- Done: the report's page numbers moved from the top right to the bottom right, in my Overleaf copy and in `report/` (A-056) <!-- A-056 -->

## 2026-12-01 (Tue) · Claude session (~21:47 IST) · Project presentation (8 slides)
- Done: Claude built an eight-slide presentation in my Slides artifact: title, executive summary, problem, solution, how it works, proof and metrics, advantage, next steps (A-057)
- Open: the presentation date on the title slide; my additions to the deck <!-- A-057 --> 

## 2026-12-01 (Tue) · Claude session (~22:47 IST) · Presentation: University template and figures
- Done: the deck now uses the University of Delhi's purple and gold with its seal, and shows the graphical abstract, the system-model and methodology figure and the H1, H4 and H5 figures; 12 slides (A-058)
- Open: the presentation date; whether fig1–fig4 (prototype plots) go in as backup slides <!-- A-058 -->

## 2026-12-01 (Tue) · Claude session (~23:08 IST) · Presentation cover
- Done: the cover now reads like a university title page; presentation date 2 December 2026 (A-059) <!-- A-059 -->

## 2026-12-01 (Tue) · Claude session (~23:20 IST) · Presentation cover, second version
- Done: white cover after my reference image, with "Session 2026–2027" (A-060) <!-- A-060 -->

## 2026-12-01 (Tue) · Claude session (~23:24 IST) · Presentation: centred cover, backup slides
- Done: cover details centred; the Semester VII prototype figures (fig1–fig4) added as four backup slides after the closing slide (A-061) <!-- A-061 -->

## 2026-12-01 (Tue) · Claude session (~23:32 IST) · Presentation: cover, removals
- Done: banded cover with the seal as a medallion; backup slides and the thank-you line removed; 12 slides (A-062) <!-- A-062 -->

## 2026-12-01 (Tue) · Claude session (~23:37 IST) · Presentation: one template for all slides
- Done: all slides now follow the cover's look (plum and gold bands, the seal in the header, serif titles) (A-063) <!-- A-063 -->

## 2026-12-02 (Wed) · Claude session (~00:14 IST) · Presentation: 10 slides with references
- Done: the University seal and name now appear on the cover only; 10 slides (system-model figure merged into How It Works, verdict matrix into Proof and Metrics); seven key references on the last slide; gold frame on every slide (A-064)
- Open: check the seven references and the new step and card wording before presenting <!-- A-064 -->

## 2026-12-02 (Wed) · Claude session (~11:41 IST) · 30-second explainer video
- Done: a 30-second animated video of the whole project with the final numbers (A-065); the 2 November explainer still shows pilot numbers (12 checks, +0.02 ms, 20 tests)
- Open: watch it once before showing it; replace the old video in the claude.ai Project <!-- A-065 -->

## 2026-12-02 (Wed) · Claude session (~12:07 IST) · Explainer video, light theme
- Done: the 30-second explainer redrawn on a light background in the deck's colours (A-066) <!-- A-066 -->

## 2026-12-02 (Wed) · Claude session (~12:19 IST) · Explainer video, enhanced contrast
- Done: the 30-second explainer redrawn with bold plum, gold, red/green and blue colour blocks on the light background (A-067) <!-- A-067 -->

## 2026-12-03 (Thu) · Claude session (~17:05 IST) · Presentation script, about 25 minutes
- Done: a spoken script for recording the 10-slide deck: one page per slide with timings (25:05 in total at 118 words a minute), action cues and a pronunciation guide (A-068)
- Open: rehearse once against a timer and check every number against the deck before recording <!-- A-068 -->
