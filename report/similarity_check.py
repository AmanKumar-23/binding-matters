# AI-BEGIN A-047
"""Step 37, question 3: how much of the report's text also appears in the paper draft.

Counts the report's words that lie inside runs of at least 8 consecutive words that also
occur in the paper, for the abstract and each chapter (page ranges from the .toc file), and
lists the longest shared runs. The paper text comes from ../paper/sections/*.ai-draft.tex
with the LaTeX stripped, or from a PDF given with --paper-pdf (for example the Overleaf
version). This is not Turnitin's algorithm; it shows where shared wording sits.

Run from report/ after building the PDF:
    python3 similarity_check.py main.ai-draft.pdf main.ai-draft.toc [--paper-pdf FILE]
"""
import pathlib
import re
import subprocess
import sys

N = 8
HERE = pathlib.Path(__file__).resolve().parent
MACROS = {r"\mkb": "Muckle#+B", r"\mk": "Muckle#", r"\mpp": "Muckle++-style", r"\hpsv": "Hövelmanns et al.",
          r"\ch": "Clermont and Henrich", r"\PA": "P4a", r"\PB": "P4b", r"\Fs": "F*", r"\kid": "kID"}


def pdf_text(pdf, first=None, last=None):
    cmd = ["pdftotext", "-q"] + (["-f", str(first), "-l", str(last)] if first else []) + [str(pdf), "-"]
    t = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    t = re.sub(r"AI draft \(logs/ai-use\.md, A-0\d\d\).*", " ", t)  # footer line of the draft
    return re.sub(r"-\n(?=[a-z])", "", t)                            # words hyphenated at line ends


def tex_text(paths):
    out = []
    for p in paths:
        t = re.sub(r"(?<!\\)%.*", "", p.read_text(encoding="utf-8"))
        for k in sorted(MACROS, key=len, reverse=True):
            t = re.sub(re.escape(k) + r"(?![A-Za-z])(\{\})?", MACROS[k], t)
        t = re.sub(r"\\(cite|ref|label|includegraphics|begin|end)(\[[^\]]*\])?\{[^}]*\}", " ", t)
        t = re.sub(r"\$[^$]*\$", " ", t)
        t = re.sub(r"\\[A-Za-z]+\*?", " ", t)
        out.append(t)
    return "\n".join(out)


def words(t):
    return re.findall(r"[a-z0-9]+(?:['’][a-z]+)?", t.lower())


def parts_from_toc(toc):
    entries = re.findall(r"\\contentsline \{chapter\}\{(?:\\numberline \{(\w+)\})?([^}]*)\}\{(\d+)\}",
                         pathlib.Path(toc).read_text(encoding="utf-8"))
    starts = [(num, title, int(page)) for num, title, page in entries]
    parts = {}
    for i, (num, title, page) in enumerate(starts):
        if title == "Abstract" or num in {"1", "2", "3", "4", "5"}:
            end = starts[i + 1][2] - 1 if i + 1 < len(starts) else page
            parts[(f"Ch. {num} " if num else "") + title] = (page, max(page, end))
    return parts


def main():
    report_pdf, toc = sys.argv[1], sys.argv[2]
    if "--paper-pdf" in sys.argv:
        paper = words(pdf_text(sys.argv[sys.argv.index("--paper-pdf") + 1]))
        source = sys.argv[sys.argv.index("--paper-pdf") + 1]
    else:
        files = sorted((HERE.parent / "paper" / "sections").glob("*.ai-draft.tex"))
        paper = words(tex_text(files))
        source = "paper/sections/*.ai-draft.tex"
    grams = {tuple(paper[i:i + N]) for i in range(len(paper) - N + 1)}
    print(f"Paper text: {source} ({len(paper)} words); shared runs of at least {N} words\n")
    total = shared = 0
    runs = []
    for part, (a, b) in parts_from_toc(toc).items():
        w = words(pdf_text(report_pdf, a, b))
        hit = [False] * len(w)
        for i in range(len(w) - N + 1):
            if tuple(w[i:i + N]) in grams:
                hit[i:i + N] = [True] * N
        m = sum(hit)
        total, shared = total + len(w), shared + m
        print(f"{part:32s} pages {a:>2}-{b:<2} {len(w):6d} words {m:6d} shared ({100 * m / max(1, len(w)):4.1f}%)")
        i = 0
        while i < len(w):
            if hit[i]:
                j = i
                while j < len(w) and hit[j]:
                    j += 1
                runs.append((j - i, part, " ".join(w[i:j])))
                i = j
            else:
                i += 1
    print(f"{'Abstract and Chapters 1-5':32s} {'':11s} {total:6d} words {shared:6d} shared ({100 * shared / total:4.1f}%)")
    print("\nLongest shared runs (words, part, start of the run):")
    for n, part, s in sorted(runs, reverse=True)[:20]:
        print(f"{n:4d} | {part} | {s[:110]} ...")


if __name__ == "__main__":
    main()
# AI-END A-047
