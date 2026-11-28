<!-- AI-BEGIN A-047 -->
# Report: final project report (sprint W4, Step 37)

**AI draft** (logs/ai-use.md, A-047). Drafted by Claude from `design/`, `results.ai-draft.md` and the paper draft in `../paper/`. Not Aman's own text: nothing here goes into the submitted report as his own work before his supervisors' written agreement (`logs/agreements/`). Every page of the PDF carries an AI-draft watermark and footer until then. The Step 37 review is in `review-step37.ai-draft.md`.

## Structure

The report follows the university's template (Aman's Semester V project report): cover, Certificate, Declaration, Acknowledgement, Contents, Abstract, Chapters 1–5 (Introduction, Literature Review, Methodology, Result, Conclusion and Future Scope) and Bibliography, with the same section headings where they fit this project. Added: a Declaration on the Use of Generative AI (built from `logs/ai-use.md`), the List of Figures and the List of Tables, and Appendix A, which lists the AI-use log.

## Files

| File | What it is |
|---|---|
| `main.ai-draft.tex` | Document order, bibliography, appendix |
| `preamble.tex` | Page layout as in the template, macros, the AI-draft switch (`\aidrafttrue`) |
| `front/*.ai-draft.tex` | Cover, certificate, declaration, AI declaration, acknowledgement, abstract |
| `chapters/*.ai-draft.tex` | Chapters 1–5 and Appendix A |
| `make_refs.py` → `references.gen.bib` | Bibliography for IEEEtran, built from `../lit/references.bib` and `../paper/extra-refs.bib` (arXiv numbers, URLs, access dates, DOIs, labels for standards, RFCs and ePrint papers) |
| `make_ai_table.py` → `generated/ai-log-table.tex` | Appendix A table, built from `../logs/ai-use.md` |
| `similarity_check.py` | Step 37, question 3: share of the report's words in 8-word runs shared with the paper |
| `figs/system-methodology.png` | Figure 3.1, made by Aman with an AI image tool (A-046); its caption names the tool |
| `figs/du-logo.png` | University logo for the cover, taken from the Semester V report; not in git (third-party). Without it the cover shows a box |
| `results.ai-draft.md` | Results chapter of sprint W1 (A-040), the source of Chapter 4 |
| `review-step37.ai-draft.md` | Step 37 review of this draft |

Figures 4.1–4.3 come from `../results/figs/` (made by `analysis/s9.py`).

## Build

With MacTeX or TeX Live (pdfLaTeX and BibTeX), from the repository root:

```bash
cd report && python3 make_refs.py && python3 make_ai_table.py && latexmk -pdf main.ai-draft.tex
```

The two scripts only need rerunning after a Zotero export or a new AI-use log entry; their outputs are committed. On Overleaf, upload `report/` together with `results/figs/fig5_h4_tost.png`, `fig6_h5_e2.png` and `fig7_h1_verdicts.png` in the same folder layout. The PDF and the LaTeX build files are not committed.

## Before submission

- Rewrite the text, or agree in writing with the supervisors how much AI-drafted text may stay; update the AI declaration to match; then set `\aidrafttrue` to `\aidraftfalse` in `preamble.tex`.
- Fill every red placeholder (the review lists them) and get both signatures on the certificate.
<!-- AI-END A-047 -->
