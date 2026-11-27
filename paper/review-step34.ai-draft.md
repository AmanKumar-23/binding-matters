<!-- AI-BEGIN A-044 -->
# Step 34 review of the paper draft (sprint W3)

27 Nov 2026. Reviewer: Claude, as a critical referee, with the Step 34 questions (`logs/prompt-pack-v2.md`): unclear claims, missing evidence or citations, over-claims, numbers that do not match the tables, notation that differs from the notation table (Table I), figures or tables never referenced, anything a reader could not reproduce, and, for the acknowledgment, whether the AI-use statement names the tool and the sections it helped with. Draft: `paper/main.ai-draft.tex` and `paper/sections/`.

**Verdict.** The draft can go to the supervisors as a draft. Every number was checked against its file, and two were wrong and are fixed. The other fixes are wording, citations and reproducibility. What is left open are decisions that only Aman and his supervisors can make, references to verify, and the IEEE Access class file, which Claude's workspace could not download.

**How the numbers were checked.** By script: Table III against `results/rq1_matrix.md` (all 24 rows identical); Table VII against `results/rq4a_descriptives.csv` (bytes, messages, QKD bits and every latency range, including the roundings at the boundary); the H4 numbers against `results/h4_cells.csv` (36 of 36, shifts −0.30% to +0.32%, interval ends −0.82% to +0.88%, 0.44 of the margin, 139.9 µs, Cliff's delta −0.025 to 0.071, the five cells whose interval excludes zero, 32 of 36 on CPU time); Table VIII and the H5 tests against `results/h5_replicates.csv` and `results/h5_tests.csv`; the run counts against `tamarin/results/verdicts.csv` (1,117 runs: 803 cloud, 314 laptop; 780 verified, 184 falsified, 153 without a verdict; the 32 laptop runs without a verdict all ran out of memory, median 28.5 minutes). By hand: the H1 counts against `results/s9_supplement.txt`, and the rule section against `tamarin/results/binding-rule.md`. Every table and figure is referenced in the text (checked by script).

## Abstract

1. **Major, fixed.** The Muckle# result rests on our reading of its Section 4, and the abstract did not say so. It now reads "Muckle# as we read it".
2. **Major, fixed.** "A minimal rule" had no scope. Now "a deletion search over the fields we modelled".
3. **Minor, fixed.** 251 words, over the 250 limit of IEEE Access. Now 248 (the run count moved to the Introduction).

## I. Introduction

1. **Minor, fixed.** QKD's need for an authenticated classical channel had no citation. Wegman and Carter added.
2. **Minor, fixed.** "An unaided replay" overstated the Fig. 5 replay, which used a two-party restriction. Now "found without hints about the attack".
3. **Major, open.** The novelty sentence ("found no work that checks …") is dated and names the search method, but rests on web and source searches only (limitation L18). The limitation is now stated in Section IX-B. Run the database searches before submission.
4. **Minor, open.** The artifact contribution has no URL or DOI yet (red placeholder).

## II. Background and Related Work

1. **Minor, open.** Rejo et al. (arXiv 2610.27332) is cited from the novelty log, not from Zotero (`extra-refs.bib`). Verify and import.
2. **Minor, open.** Two near misses of novelty check 2 are not cited: Spooren et al. (arXiv 2604.05599) and Clermont, Gansel and Struck (ePrint 2026/1095). They may also be the "Spooren et al." and "Gansel et al." that the literature review could not find. Decide whether to cite them.
3. **Minor, open.** Several descriptions of other papers come from the literature review, which read some of them from abstracts only (for example Ferreira, HDKEM, Abelard et al.). Check each against the full text before submission.

## III. System Model, Adversary and Properties

1. **Minor, fixed.** The text uses both "KME" and "key server". Table I now says they are the same.
2. **Minor, fixed.** In Fig. 1, the lifelines ran into the box of oracle powers. They are shorter now.
3. **Minor, open.** P1–P5 are paraphrases of the lemmas. A reader who wants the exact formulas needs the artifact; consider an appendix with the lemma text of one design.

## IV. The Four Designs

1. **Major, fixed.** "One variant of each design is the published one" was wrong for Muckle++-style, whose two variants are both our adaptation.
2. **Minor, fixed.** Clermont and Henrich's binding-off variant also empties c_QKD (the SAE IDs go too), as `bench/protocols/DESIGNS.md` says. The table and the text now say so.
3. **Minor, fixed.** Replacing Muckle++'s quantum-secure PRF by HKDF removes any information-theoretic property. The text now says that our variant makes no such claim.
4. **Minor, fixed.** The exact fields and encodings of every variant are now pointed to in the artifact.
5. **Major, open.** The Muckle# reading (`DESIGNS.md` 5.1, item 1) decides that design's results. Ask the authors before submission, or keep the caveat as written.

## V. Method

1. **Major, fixed.** Recovery time, an outcome of RQ5, was not defined. It is now defined in V-E.
2. **Minor, fixed.** The Mann–Whitney U test had no citation. Added in `extra-refs.bib` (to verify).
3. **Minor, fixed.** "A hot sub-block would have been rerun" implied that none was, which the files do not show. Reworded.
4. **Minor, fixed.** The busy-wait's purpose is now stated as in the methodology.
5. **Minor, fixed.** Reproducibility: a pointer to the models, run plans, scripts and the run table with model hashes.
6. **Minor, open.** The rank-based interval for the Hodges–Lehmann shift has no method citation. Add one from a verified source.
7. **Major, open.** Ten standard references were added by Claude from general knowledge (Lowe; Schuirmann; Hodges and Lehmann; Efron and Tibshirani; Cliff; Kruskal and Wallis; Mann and Whitney; Holm; RFC 2119 and RFC 8174). They are in `extra-refs.bib`, and each prints "[added by Claude; verify]". Check each against its DOI or publisher page, then import it into Zotero.

## VI. Verification Results (RQ1, RQ2)

1. **Major, checked.** Table III equals `results/rq1_matrix.md`; the H1 counts equal `results/s9_supplement.txt`.
2. **Major, fixed.** "In the honest and leak settings, P4 and P5 hold in both designs" was false: Muckle++-style fails P4b in every setting. Now "P4a and P5".
3. **Minor, fixed.** The paper's correctness notion and its counterexample on p. 28 now cite the paper.
4. **Major, open.** Two decisions: whether split-key override counts for H1, and the reading of Hövelmanns et al.'s P1/P3 traces, which rests on an argument, not on a rerun of a corrected lemma. Section VI-C states both, and claims neither P1 nor an attack for those cells.
5. **Minor, open.** Figs. 2–4 carry a title and a source line inside the image. Redraw them without these and at the journal's font size for the final version.

## VII. A Minimal Key-ID Binding Rule (RQ3)

1. **Major, checked.** Tables V and VI, the step counts and the run counts equal `tamarin/results/binding-rule.md`.
2. **Major, open.** The Run-based reading of P2 decides H3. The accepted-partner reading is given as the alternative.
3. **Minor, open.** The search and the re-verification are a 10-minute triage. MAC-bound order B and the open pairs can run on the Mac (`binding-rule.md`, Section 9).

## VIII. Cost and Key Scarcity (RQ4, RQ5)

1. **Major, fixed (number).** "The rest of the handshake takes roughly 0.3–0.5 ms" did not say for which latency. At 0 ms the file gives 0.30–0.45 ms; at 10 and 50 ms, 1.9–3.3 ms. The text now gives the 0 ms figure.
2. **Major, fixed (number).** Clermont and Henrich's recovery time at 10 kbit/s is 1.21 ms (median 1.2146 ms in `results/h5_replicates.csv`), not 1.22. The error came from the results chapter, whose Table 6.1 is corrected in the same commit, with the exact wasted-key medians (28,288; 29,184; 32,256; 31,744 bits).
3. **Minor, fixed.** "About 14 ms per call" is now 14–15 ms (28.3–29.8 ms for two calls).
4. **Major, checked.** "Less than 2%" is backed by TOST and is never worded as "no cost". The bootstrap, outlier and CPU-time results are given as sensitivity analyses.
5. **Minor, open.** The planned box plots and CDFs for RQ4a were not redrawn for the three sessions (results chapter, review item 4).

## IX. Discussion

1. **Minor, fixed.** "Long before their limits" is now "each before half of its limit" (the longest run stopped at 0.49 of its limit).
2. **Minor, fixed.** The limitation of the novelty search is added.
3. **Minor, fixed.** A sentence about the supervisors' choices is replaced by a pointer to the artifact; the pending decisions are in red.
4. **Minor, fixed.** The disclosure paragraph now also covers Clermont and Henrich's P2 for Bob, a property that their paper does not claim.

## X. Conclusion, Data Availability, Acknowledgment

1. **Major, checked (the acknowledgment question).** The AI-use statement names the tool: Claude by Anthropic, mainly the model Claude Opus 5.5, used through claude.ai from 2 to 27 November 2026. It names what Claude did: the text of every section, the models, the code, the analysis and all figures. It points to `logs/ai-use.md`. Update it after Aman's rewrite and the supervisors' agreement.
2. **Minor, open.** Red placeholders for the author list and order, affiliations, e-mail addresses, funding, biographies and photos, and the repository URL and DOI.
3. **Minor, open.** If the supervisors are co-authors, the "thanks for supervision" sentence changes.

## Template

1. **Major, open.** The official IEEE Access class file (`ieeeaccess.cls`) could not be downloaded from Claude's workspace, because IEEE's sites are not reachable from it. The source follows the class's conventions and switches to it when the file is in `paper/` (`paper/README.md`). Until then, the PDF is an IEEEtran preview. Layout and page count will change with the real class.

## Before submission (Aman and the supervisors)

- Decide: the reading of P2, split-key override for H1, the Muckle# key-ID reading (or ask its authors), the author list and order, the APC.
- Supply: affiliations, e-mail addresses, funding statement, biographies and photos, repository URL and Zenodo DOI.
- Verify and import into Zotero the 11 references in `extra-refs.bib`. Run the database searches, then repeat the novelty check.
- Add `ieeeaccess.cls` and rebuild. Redraw Figs. 2–4 without embedded titles.
- Rewrite the text, or agree in writing on how much AI-drafted text may stay, and update the AI-use statement to match.
<!-- AI-END A-044 -->
