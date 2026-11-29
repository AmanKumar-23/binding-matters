<!-- AI-BEGIN A-047 -->
# Step 37 review of the final report (sprint W4)

28 Nov 2026. Reviewer: Claude, with the three Step 37 questions of `logs/prompt-pack-v2.md` (structure, references, integrity). Draft: `report/main.ai-draft.tex`, built to a 62-page PDF. Step 37 says "Do not rewrite text", so this review flags problems; the few fixes made while the report was being assembled are listed at the end.

**Verdict.** The report can go to the supervisors as a draft. The university's structure is complete, every number was checked against its file, and the AI declaration matches the log. Three things stand between this draft and submission: the supervisors' written agreement on AI use (the declaration says the use is far above the 20% limit); the overlap with the paper, which is far above 10% in Chapters 3–5; and the references still to verify.

## How the report was assembled

| Report part | Sources |
|---|---|
| Front matter | Template (Semester V report); names, roll number and supervisors from the project; AI declaration from `logs/ai-use.md` |
| Abstract | Paper abstract and results chapter, newly worded |
| Ch. 1 Introduction | `design/01`, `03`, `04`, `05`, `07` |
| Ch. 2 Literature Review | `design/02`, `lit/novelty-log.md`, paper Section II |
| Ch. 3 Methodology | `design/04`–`06` (incl. Section 10), `bench/protocols/DESIGNS.md`, paper Sections III–V |
| Ch. 4 Result | `report/results.ai-draft.md`, `tamarin/results/*.md`, `results/`, paper Sections VI–IX |
| Ch. 5 Conclusion | Results chapter Section 7, `design/07` ("After the sprint"), paper Sections IX–X |
| Appendix A | Generated from `logs/ai-use.md` by `make_ai_table.py` |

Where the template's headings are specific to its machine-learning project, they were renamed for this one: 3.1.3 "Dataset" became "Designs Under Study", 3.1.4 "Data Preprocessing" became "Symbolic Models and Their Validation", 3.1.5 "Model Architecture" became "Implementations and Testbed". The template's numbering 2.0.1–2.0.5 and 5.0.1–5.0.4 (subsections without a section) became 2.1–2.5 and 5.1–5.4.

**Numbers.** Checked by script against `results/rq4a_descriptives.csv` (every cell of Table 4.6, the key-server times, the 0.30–0.45 ms rest of the handshake, 14–15 ms per call, the baseline's 0.19 and 0.87–1.35 ms, the ratios to the baseline), `results/h4_cells.csv` (36 of 36; shifts −0.297% to 0.317%; interval ends −0.824% to 0.882%; 0.44 of the margin; 5 intervals that exclude zero; Cliff's delta −0.025 to 0.071; 36 without outliers; 32 on CPU time), `results/h5_replicates.csv` (Table 4.7, 2,343 and 1,171 recovery events, 240 + 40 replicates, no failures, no unaccounted bits), and on the Mac against `tamarin/results/verdicts.csv` (1,117 runs: 803 cloud, 314 laptop; 780 verified, 184 falsified, 153 without a verdict; 32 laptop runs out of memory, median 28.5 minutes, at most 0.49 of the limit). Tables 4.2–4.5 are those of the paper and the results chapter, which W3 checked against `results/rq1_matrix.md` and `tamarin/results/binding-rule.md`. All match.

## Question 1: Structure

1. **Present and in order.** Aim (1.4), literature review (Chapter 2), methodology (Chapter 3), results (Chapter 4), discussion (4.1.5), conclusions (Chapter 5) and references (Bibliography) are all present, in the template's order. As in the template, the abstract comes after the contents.
2. **Added to the template's structure:** the Declaration on the Use of Generative AI (required by W4), the List of Figures and the List of Tables, and Appendix A. Drop the two lists if the department does not want them (two lines in `main.ai-draft.tex`).
3. **Minor: chapters that repeat each other.**
   - Key delivery through GS QKD 014 is explained in 1.1 and again in 2.3.
   - The measurement studies appear in 1.2, in 2.1 ("Benchmarks and emulators"), in Table 2.2 and in gaps G4–G5 of Table 2.3.
   - "A single-use rule does not replace binding" is made in 4.1.1, 4.1.5 and 5.1.
   - The planned work that was not run is listed in 3.1.8, in 5.1 (objectives) and in 5.3.
4. **Minor: results with no discussion.**
   - Table 4.6 shows Muckle# as the slowest design at every key-server latency, and the report does not say why. It is the only design with eight messages and key confirmation in both directions, but no per-component timing was analysed, so the cause is not shown.
   - The open cells of the re-verification (4.1.1) appear only as numbers and as a limitation.

   Every research question and hypothesis has a discussion (4.1.5 and the interpretation in 4.1.2).

## Question 2: References

**Format problems.**
1. **Fixed in the build, not in Zotero:** IEEEtran printed standards, RFCs and ePrint papers as "Tech. Rep.", left out the arXiv numbers of preprints and every DOI, and printed three web addresses as plain text. `make_refs.py` now writes a corrected copy of the bibliography. To fix the source, change the item types in Zotero (Standard, Report with "RFC", Preprint).
2. **Open, minor:** title capitalisation is mixed. Some titles are in title case (for example [22] "Sentinel-Based Failover for QKD-Augmented IPsec Tunnels"), others in sentence case. IEEE style uses sentence case for article titles.
3. **Open, minor:** four arXiv entries give a month that does not match their arXiv number, probably because Zotero took the date of a later version: Sanz et al. (2511.22416, given as Feb. 2026), Chen (2510.02379, Sep. 2025), Vieira Giestinhas and Spiller (2603.26907, Aug. 2026), and Barral et al. (journal version with an arXiv number). Decide which version is cited and give its number (for example "v2").
4. **Open:** eleven entries print "[added by Claude; verify]". Remove the note once each is verified and imported into Zotero.
5. **Note:** two footnotes in 2.5 point to GitHub repositories found by the novelty check. Neither is peer-reviewed.

**Citations to re-check before submission.**
1. **The eleven references in `paper/extra-refs.bib`:** Lowe; Schuirmann; Hodges and Lehmann; Efron and Tibshirani; Cliff; Kruskal and Wallis; Mann and Whitney; Holm; RFC 2119; RFC 8174; Rejo et al. Claude added them from general knowledge or from the novelty log.
2. **Descriptions of related work that the literature review took from abstracts.** Check the rows of Table 2.2 and the sentences on Ferreira, HDKEM, Abelard et al., Blanco-Romero et al., Sanz et al., Lauterbach et al., Abouelkheir and Alhalangy, and Hillary et al. against the full texts.
3. **Section- and figure-level claims about the four designs:**
   - Muckle#: Section 4 and Fig. 1 (where the key ID goes).
   - Hövelmanns et al.: Fig. 5 (the attack) and p. 28 (the reversed MAC order).
   - Clermont & Henrich: Fig. 3 (τ2, τ3, c_QKD).

   Confirm that the versions cited are the versions modelled. The bibliography cites Muckle# as the 2025 EPJ Quantum Technology article and Hövelmanns et al. as arXiv:2509.12478, while the novelty log names arXiv 2411.04030 and ePrint 2025/1671.
4. **Figures quoted from other papers:** Garms et al. (about one hybrid key per second for more than 18 hours) and Hernandez-Hernandez et al. (about 103 against 61 ms, about 7 ms for the QKD key).
5. **ETSI TS 104 146:** check that it is VMuckle-based and that it requires each key ID to be used only once, against the standard's own text.
6. **The agency statements (NSA, NCSC, and ANSSI with its partners).** They are web pages accessed on 2 Nov 2026; check that they still say the same.

## Question 3: Integrity

### The AI declaration against the log

| Claim in the declaration | Log | Match |
|---|---|---|
| Claude, mainly Opus 5.5 (briefly Opus 5), claude.ai, 2–28 Nov 2026 | A-001 (Opus 5 briefly) to A-047 | Yes. A-013 came from an earlier chat whose model the log does not name; "mainly" covers it |
| Fig. 3.1 made by me with an AI image tool from Claude's prompt | A-046 | Yes; the tool's name is still a red placeholder |
| Literature: novelty checks, search protocol, screening, matrix | A-002, A-004–A-006, A-041 | Yes |
| Design documents and their update | A-003, A-007, A-008, A-010–A-012, A-014, A-015, A-040 | Yes |
| Code: prototype, setup check, key server and harness, implementations, run scripts and analyses, analysis scripts | A-013, A-016–A-019, A-022, A-025–A-027, A-039, A-040 | Yes |
| Tamarin models; triage and the binding-rule runs in the cloud; check of the Mac runs | A-023, A-024, A-028, A-030–A-032, A-035–A-037 | Yes. A-036: "all runs are Claude's, in the cloud" |
| Benchmark checks and hypothesis decisions | A-027, A-029, A-033, A-034, A-038, A-039, A-042 | Yes |
| Results chapter, manuscript, this report, Figs. 4.1–4.3 | A-040, A-044, A-045, A-047; figures by `analysis/s9.py` (A-039) | Yes |
| Process documents; one explanation-only entry | A-001, A-009, A-021, A-043 (and context notes with A-011, A-012, A-014, A-015); A-020 | Yes |
| What I did: pilot, E1, E2, final Tamarin runs, one matrix row, Fig. 3.1 | A-026 ("my own run"), A-027, A-029, A-033, A-034 ("the run is mine"), A-028, A-031, A-035, A-037 (Mac runs), A-006 (row P03), A-046 | Yes |
| 8,962 of 8,978 code lines (99.8%) inside AI markers at `39d1de5` | Computed by the log's own rule ("marked AI lines ÷ total lines") over tracked `.py`, `.sh`, `.spthy` and `.splib` files outside `lit/` and `data/` | Computed for this review |
| Limit of 20% until the written agreement; none recorded | Log, "Agreement"; `logs/agreements/` holds only `.gitkeep` | Yes |

The declaration has to change when the supervisors' agreement exists, after Aman's own rewrite, and once the image tool is named. After every new log entry, `make_ai_table.py` must run again so that Appendix A stays complete.

### Overlap with the paper (similarity above 10%)

`similarity_check.py` counts the report's words that lie in runs of at least 8 consecutive words that also occur in the paper draft (`paper/sections/`). This is not Turnitin's algorithm, but it shows where the shared wording sits.

| Part | Words | In shared runs |
|---|---|---|
| Abstract | 473 | 34.5% |
| Ch. 1 Introduction | 2,563 | 11.1% |
| Ch. 2 Literature Review | 3,463 | 9.6% |
| Ch. 3 Methodology | 4,434 | 55.0% |
| Ch. 4 Result | 4,852 | 56.8% |
| Ch. 5 Conclusion | 1,331 | 46.8% |
| **Abstract and Chapters 1–5** | **17,116** | **38.5%** |

Against the Overleaf PDF of the paper, the total is 41.4%. If the paper or a preprint is public before the report's similarity check, the report will score far above 10% unless the preprint is excluded. The passages taken from the paper are, in order of length:
1. 3.1.5, the implementations and the 93 design tests (148 words).
2. 4.1.3, "Binding changes no size" and "The key server dominates" (115 words).
3. 3.1.2, the definitions of P3–P5 (107 words).
4. 4.1.1, the first RQ1 finding on unbound designs (106 words).
5. 4.1.1, rule R1–R4 (95 words).
6. 5.3, the benchmark limitation (78 words).
7. 4.1.4, H4's five cells that exclude zero (73 words).
8. 3.1.6, the design of E1 (65 words).
9. Table 3.1, notation (64 words).
10. 4.1.2, the H1 decision (61 words).

Beyond these, most of 3.1.2–3.1.4 and 4.1.1–4.1.4 is shared in shorter runs. The tables (verdicts, cost, E2) will match the paper however the text is worded.

**Decision for Aman and the supervisors:**
1. Cite the manuscript where 1.8 has a red placeholder, and ask the supervisors to exclude the preprint from the similarity check.
2. Or rewrite Chapters 3–5 in your own words, which the AI-use agreement may require anyway.
3. If the Semester VII design document went through a similarity check, Chapters 1–3 will match it too, because they reuse `design/`.

## Fixed during assembly

- **The "rest of the handshake" time:** the report uses the corrected figure (0.30–0.45 ms at 0 ms latency). The results chapter still said "roughly 0.3–0.5 ms"; it is corrected in `results.ai-draft.md` (A-047 note).
- **The 1,117 runs:** they include the 336 runs of the binding-rule search on the generic model. The report says so in the abstract and in 5.2. The paper's contribution list (Section I) still attributes all 1,117 runs to the verdicts of the four designs; fix it there.
- **Novelty claim:** stated with the narrowing of novelty check 1 (Buruaga et al., Hernandez-Hernandez et al., an open-source starvation testbed, a combiner-level model). The paper does not mention the testbed or the combiner model.
- **Table 2.1:** the design table no longer has "to check" cells. Cells that the sources do not settle were left out rather than guessed.

## Open items for Aman and the supervisors

Red placeholders in the PDF (12):
- Figure 3.1 tool name (caption and AI declaration).
- The supervisors' written agreement on AI use (AI declaration, Appendix A).
- Your own words of thanks (Acknowledgement).
- Citation of the manuscript (1.8).
- The supervisors' decisions on split-key override and the reading of P2 (3.1.8, 5.3).
- Interpretation of the secrecy traces (4.1.2).
- Sharing the traces with the authors (4.1.5).
- The artifact release (5.1).
- The supervisors' review of the lemma statements and one model (5.3).

Also before submission:
- Signatures on the certificate and the declarations.
- The university logo file (`report/figs/du-logo.png`, kept out of git).
- The database searches for the novelty claim.
- The reference checks above.
<!-- AI-END A-047 -->

<!-- AI-BEGIN A-048 -->
## Addendum, 29 Nov 2026: the shortened report (A-048)

At Aman's request the report was changed: no separate AI-declaration page, no watermark, chapter titles on the left, and 20–25 pages. The result has 22 pages and 31 references. The three questions again, for what changed:

1. **Structure.** Aim (1.4), literature review, methodology, results, discussion (4.1.5), conclusions and references are still present, in the template's order. The repetitions listed under Question 1 went with the cuts. The lists of figures and tables and Appendix A were removed.
2. **References.** Seven of the eleven entries in `paper/extra-refs.bib` are cited. Claude checked them on 29 Nov:
   - Schuirmann against Crossref, Holm against bibbase, Kruskal and Wallis against scilit, and RFC 2119 against the RFC Editor.
   - Lowe, Hodges and Lehmann, and Mann and Whitney against their dblp and Project Euclid identifiers only, because those pages did not show page numbers.

   The report no longer prints their "verify" note (`make_refs.py`); import them into Zotero. The other points of Question 2 (title case, arXiv dates, section-level claims, the agency pages) still apply to the references that remain.
3. **Integrity.**
   - The use of AI is now stated in one sentence of the Declaration (the tools, what they did, where the log is) and in the process limitation of 5.3. The entry-by-entry account is in `logs/ai-use.md`, not in the report.
   - The sentence agrees with the log in substance. It does not give the share, which the 62-page version did (99.8% of the code lines and all of the text). Whether the report should give it, and how much AI-drafted text the report may contain, are for the supervisors' written agreement, which is still not recorded.
   - Overlap with the paper, measured the same way: Abstract 38.7%, Ch. 1 12.4%, Ch. 2 5.4%, Ch. 3 20.9%, Ch. 4 28.4%, Ch. 5 11.0%. Overall it is 20.0% (24.2% against the Overleaf PDF), still above 10% if the paper or a preprint is public first, so the decision under Question 3 stands.
   - The red placeholders went with the cut, but their questions remain open:
     - the supervisors' decisions on split-key override and on the reading of P2 (now stated as conditions in Table 4.1 and in 4.1.2);
     - sharing the traces with the authors;
     - the artifact release;
     - an independent review of the lemmas (5.3).
<!-- AI-END A-048 -->
