<!-- AI-BEGIN A-044 -->
# Paper: IEEE Access draft (sprint W3)

**AI draft** (logs/ai-use.md, A-044). Not Aman's own text: nothing here goes into the submitted paper as his own work before his supervisors' written agreement (`logs/agreements/`), and any use is declared in the acknowledgment. The review of every section with the Step 34 questions is in `review-step34.ai-draft.md`.

## Files

| File | What it is |
|---|---|
| `main.ai-draft.tex` | Front matter, section order, bibliography |
| `preamble.tex` | Packages, notation macros, the AI-draft watermark |
| `sections/00-abstract.ai-draft.tex` … `11-biographies.ai-draft.tex` | One file per section |
| `extra-refs.bib` | References that are not yet in Zotero (`lit/references.bib`); each prints "[added by Claude; verify]" |
| `review-step34.ai-draft.md` | Step 34 review, section by section, with what was fixed and what is open |

Figures come from `../results/figs/` (fig5–fig7, made by `analysis/s9.py`); Fig. 1 is TikZ inside `sections/03-model.ai-draft.tex`. References come from `../lit/references.bib` and `extra-refs.bib`. Red text in the PDF marks what Aman or his supervisors must supply or decide.

## Template

The official IEEE Access LaTeX template is not in git (third-party files; see `.gitignore`), and Claude's workspace could not download it. `main.ai-draft.tex` follows its conventions (`\history`, `\doi`, `\address`, `\tfootnote`, `\corresp`, the `keywords` environment, `\titlepgskip`, `\EOD`) and chooses the class at build time:

- with `ieeeaccess.cls` in this folder, the paper builds in the IEEE Access class;
- without it, it builds as an IEEEtran journal preview with the same text (the header says so).

To switch: download the IEEE Access LaTeX template from the IEEE Author Center, unzip it, and copy `ieeeaccess.cls` together with the style and image files it loads into this folder (not a subfolder). Layout and page count will change, so look at every table and figure again.

## Build

With a TeX distribution (MacTeX, TeX Live) or on Overleaf (upload `paper/`, `results/figs/fig5_h4_tost.png`, `fig6_h5_e2.png`, `fig7_h1_verdicts.png` and `lit/references.bib` with the same folder layout):

```bash
cd ~/Projects/binding-matters/paper && latexmk -pdf main.ai-draft.tex
```

The PDF (`main.ai-draft.pdf`) and the LaTeX build files are not committed.
<!-- AI-END A-044 -->
