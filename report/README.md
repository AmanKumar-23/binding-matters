<!-- AI-BEGIN A-047 -->
# Report: final project report (sprint W4, Step 37)

Drafted by Claude (logs/ai-use.md, A-047; shortened in A-048) from `design/`, `results.ai-draft.md` and the paper draft in `../paper/`. The Declaration states the use of generative AI, and every use is in `logs/ai-use.md`. The Step 37 review is in `review-step37.ai-draft.md`.
<!-- AI-END A-047 -->
<!-- AI-BEGIN A-048 -->

## Structure

23 pages (22 before the Methodology summary was expanded in A-055), after the university's template (Aman's Semester V project report): cover, Certificate, Declaration, Acknowledgement, Contents, Abstract, Chapters 1–5 (Introduction, Literature Review, Methodology, Result, Conclusion and Future Scope) with the template's section headings where they fit, and Bibliography. Chapter titles are set on the left.

Changed on 29 Nov 2026 at Aman's request (A-048): no separate AI-declaration page (one sentence in the Declaration instead), no watermark or draft footer, no lists of figures and tables, no Appendix A, chapter titles on the left, and every chapter shortened to bring the report to 20–25 pages. The 62-page version is in commit `69c02c5`.

## Files

| File | What it is |
|---|---|
| `main.ai-draft.tex` | Document order and bibliography |
| `preamble.tex` | Page layout, chapter titles, macros |
| `front/*.ai-draft.tex` | Cover, certificate, declaration, acknowledgement, abstract |
| `chapters/0*.ai-draft.tex` | Chapters 1–5 |
| `make_refs.py` → `references.gen.bib` | Bibliography for IEEEtran, built from `../lit/references.bib` and `../paper/extra-refs.bib` (arXiv numbers, URLs, access dates, DOIs, labels for standards, RFCs and ePrint papers; drops the "verify" note of the eleven references checked on 29 and 30 Nov) |
| `similarity_check.py` | Step 37, question 3: share of the report's words in 8-word runs shared with the paper |
| `figs/system-methodology.png` | Figure 3.1, made by Aman with an AI image tool (A-046) |
| `figs/du-logo.png` | University logo for the cover, from the Semester V report; not in git (third-party). Without it the cover shows a box |
| `results.ai-draft.md` | Results chapter of sprint W1 (A-040), the source of Chapter 4 |
| `review-step37.ai-draft.md` | Step 37 review, with an addendum for the shortened version |
| `front/ai-declaration.ai-draft.tex`, `chapters/appendix-a-ai-log.ai-draft.tex`, `make_ai_table.py`, `generated/` | The AI-declaration page and Appendix A of the 62-page version; kept, not used |

Figures 4.1 and 4.2 come from `../results/figs/` (made by `analysis/s9.py`).

## Build

With MacTeX or TeX Live (pdfLaTeX and BibTeX), from the repository root:

```bash
cd report && python3 make_refs.py && latexmk -pdf main.ai-draft.tex
```

`make_refs.py` only needs rerunning after a Zotero export; its output is committed. On Overleaf, upload `report/` together with `results/figs/fig5_h4_tost.png` and `fig6_h5_e2.png` in the same folder layout. The PDF and the LaTeX build files are not committed.

## Before submission

- Fill in the supervisors' signatures and dates, and sign the Declaration.
- Agree with the supervisors how much AI-drafted text the report may contain, and keep the Declaration's AI sentence true to that agreement.
- Decide with the supervisors how to handle the overlap with the paper (review, addendum).
<!-- AI-END A-048 -->
