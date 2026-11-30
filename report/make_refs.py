# AI-BEGIN A-047
"""Build report/references.gen.bib for the report's IEEEtran bibliography.

Reads ../lit/references.bib (Zotero/Better BibTeX auto-export, never edited by hand)
and ../paper/extra-refs.bib (references still to verify) and writes one merged file
with five changes that IEEEtran.bst needs:

1. arXiv preprints (@misc with eprint and archiveprefix = arXiv) get howpublished = {arXiv:<id>}.
2. A howpublished field that holds a bare web address moves to url.
3. An entry with url and urldate gets "Accessed: <Mon. D, YYYY>" in its note.
4. A DOI (except arXiv's own DOIs) is added to the note, because IEEEtran.bst does not print doi.
5. A @techreport that is a standard (ETSI, NIST), an RFC or an IACR ePrint paper is labelled as such.

Run from report/ after every Zotero export:  python3 make_refs.py
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
SOURCES = [HERE.parent / "lit" / "references.bib", HERE.parent / "paper" / "extra-refs.bib"]
OUT = HERE / "references.gen.bib"
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]


def parse_entries(text):
    """Yield (type, key, [(field, raw value)]) for every @entry in a BibTeX file."""
    i = 0
    while True:
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").search(text, i)
        if not m:
            return
        depth, j = 1, m.end()
        while depth and j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        body = text[m.end():j - 1]
        yield m.group(1).lower(), m.group(2), parse_fields(body)
        i = j


def parse_fields(body):
    fields, k = [], 0
    while True:
        m = re.compile(r"\s*(\w+)\s*=\s*").match(body, k)
        if not m:
            return fields
        k = m.end()
        if body[k] == "{":
            depth, start = 0, k
            while True:
                depth += {"{": 1, "}": -1}.get(body[k], 0)
                k += 1
                if depth == 0:
                    break
            value = body[start:k]
        else:
            m2 = re.compile(r"[^,\n]+").match(body, k)
            value = m2.group(0).strip()
            k = m2.end()
        fields.append((m.group(1).lower(), value))
        m3 = re.compile(r"\s*,?").match(body, k)
        k = m3.end()


def unbrace(value):
    return value[1:-1] if value.startswith("{") and value.endswith("}") else value


def accessed(urldate):
    y, mo, d = (int(x) for x in unbrace(urldate).split("-"))
    return f"{{A}}ccessed: {MONTHS[mo - 1]} {d}, {y}"


# AI-BEGIN A-048
# References from ../paper/extra-refs.bib that Claude checked on 29 Nov 2026 against the record named
# here; for these the report drops the "[added by Claude; verify]" note. They still need importing
# into Zotero (and the paper's copy of the note stays until then).
CHECKED = {
    "schuirmann1987comparison": "Crossref: vol. 15, no. 6, pp. 657-680",
    "holm1979simple": "bibbase record: vol. 6, no. 2, pp. 65-70",
    "kruskal1952use": "scilit record: vol. 47, no. 260, from p. 583",
    "bradner1997key": "RFC Editor: RFC 2119, March 1997",
    "lowe1997hierarchy": "dblp record conf/csfw/Lowe97a (CSFW 1997); pages not shown",
    "hodges1963estimates": "Project Euclid identifier aoms/1177704172; pages not shown",
    "mann1947test": "Project Euclid identifier aoms/1177730491; pages not shown",
    # checked on 30 Nov 2026 (A-053)
    "efron1993introduction": "Crossref: Springer US record of the 1993 edition, print ISBN 9780412042317",
    "cliff1993dominance": "Crossref: vol. 114, no. 3, pp. 494-509, Nov. 1993",
    "leiba2017ambiguity": "RFC Editor: RFC 8174 (BCP 14), May 2017",
    "rejo2026orchestrating": "arXiv: 2610.27332v1, 21 Oct 2026, same title and authors",
}
# AI-END A-048


def fix(etype, fields, key=""):
    f = dict(fields)
    order = [name for name, _ in fields]

    def put(name, value):
        if name not in f:
            order.append(name)
        f[name] = value

    # 5. A @techreport that is a standard, an RFC or an ePrint paper gets the right label
    #    instead of IEEEtran's default "Tech. Rep."
    if etype == "techreport" and "type" not in f:
        inst, num = unbrace(unbrace(f.get("institution", ""))), unbrace(f.get("number", ""))
        if num.upper().startswith("RFC"):
            put("type", "{RFC}")
            f["number"] = "{" + num[3:].strip() + "}"
        elif "eprint" in inst.lower():
            put("type", "{Paper}")
        elif inst.startswith(("ETSI", "National Institute of Standards")):
            put("type", "{Standard}")
    notes = []
    is_arxiv = unbrace(f.get("archiveprefix", "")).lower() == "arxiv" and "eprint" in f
    if etype == "misc" and is_arxiv and "howpublished" not in f:
        put("howpublished", "{arXiv:" + unbrace(f["eprint"]) + "}")
    hp = unbrace(f.get("howpublished", ""))
    if hp.startswith("http"):
        put("url", "{" + hp + "}")
        del f["howpublished"]
        order.remove("howpublished")
    if "url" in f and "urldate" in f:
        notes.append(accessed(f["urldate"]))
    doi = unbrace(f.get("doi", ""))
    if doi and not doi.lower().startswith("10.48550/arxiv"):
        notes.append("doi: \\href{https://doi.org/" + doi + "}{\\nolinkurl{" + doi + "}}")
    if "note" in f:
        note = unbrace(f["note"])
        if key in CHECKED and note.startswith("[added by Claude"):
            note = ""  # checked on 29 Nov 2026 (A-048); see CHECKED
        if note:
            notes.append(note)
    if notes:
        put("note", "{" + "; ".join(notes) + "}")
    elif "note" in f:
        del f["note"]
        order.remove("note")
    return [(name, f[name]) for name in order]


def main():
    out, seen = [], set()
    for src in SOURCES:
        for etype, key, fields in parse_entries(src.read_text(encoding="utf-8")):
            if key in seen:
                raise SystemExit(f"duplicate key {key} in {src}")
            seen.add(key)
            body = ",\n".join(f"  {name} = {value}" for name, value in fix(etype, fields, key))
            out.append(f"@{etype}{{{key},\n{body}\n}}\n")
    header = ("% Generated by report/make_refs.py from ../lit/references.bib and ../paper/extra-refs.bib.\n"
              "% Do not edit: change the sources and run make_refs.py again.\n\n")
    OUT.write_text(header + "\n".join(out), encoding="utf-8")
    print(f"{OUT.name}: {len(out)} entries")


if __name__ == "__main__":
    main()
# AI-END A-047
