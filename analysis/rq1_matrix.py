# AI-BEGIN A-040
"""RQ1 verdict matrix for the results chapter (W1): one table per published design, a row per property
and role, a column per oracle setting.

A cell combines the cloud triage and the Mac's final runs of the lemma's own configuration (its reveal flags;
no search aids, no split keys) from tamarin/results/verdicts.csv, and the derived counterexamples (F*) of the
design note's Section 1.1 table (tamarin/results/<design>.md): F if a run falsified it, else F* if the note
gives a trace of this configuration that another run found, else V if a run verified it, else - (no verdict).
A V that meets an F or F* is reported as a conflict.

Run:  python -m analysis.rq1_matrix [--verdicts tamarin/results/verdicts.csv] [--out results/rq1_matrix.md]
"""
from __future__ import annotations

import argparse
import csv

DESIGNS = [("muckle_sharp", "Muckle# (published: key ID unbound)"),
           ("muckle_pp", "Muckle++-style (published: index only)"),
           ("hovelmanns", "Hövelmanns et al. (published: MAC-bound)"),
           ("clermont_henrich", "Clermont & Henrich (published: KDF-bound)")]
SETTINGS = [("honest", "Honest"), ("LEAK", "Leak"), ("OVERRIDE", "Override"), ("REUSE", "Reuse")]
ROWS = [("P1 secrecy", "P1_secrecy_alice", "P1_secrecy_bob"),
        ("P2 agreement", "P2_agreement_alice", "P2_agreement_bob"),
        ("P3 forward secrecy", "P3_forward_secrecy_alice", "P3_forward_secrecy_bob"),
        ("P4 same key ⇒ same key ID", "P4_same_key_same_kid", None),
        ("P4 same key ID ⇒ same key", "P4_same_kid_same_key", None),
        ("P5 no dependent keys", "P5_dependent_key_alice", "P5_dependent_key_bob")]
AIDS = ("SPLIT_KEYS", "HELPERS", "BOUND2", "MAC_REVERSED")


NOTE_ROWS = {"P1 secrecy, Alice / Bob": ("P1_secrecy_alice", "P1_secrecy_bob"),
             "P2 agreement, Alice / Bob": ("P2_agreement_alice", "P2_agreement_bob"),
             "P3 forward secrecy, Alice / Bob": ("P3_forward_secrecy_alice", "P3_forward_secrecy_bob"),
             "P4 same key ⇒ same kID": ("P4_same_key_same_kid",),
             "P4 same kID ⇒ same key": ("P4_same_kid_same_key",),
             "P5 no dependent keys, Alice / Bob": ("P5_dependent_key_alice", "P5_dependent_key_bob")}


def note_cells(design: str) -> dict:
    """{(lemma, setting): 'F*'} from the first table of Section 1.1 of the design note."""
    text = open(f"tamarin/results/{design}.md", encoding="utf-8").read()
    lines = [l for l in text.split("### 1.1 Summary", 1)[1].splitlines() if l.startswith("|")]
    head = [h.strip().lower() for h in lines[0].strip("|").split("|")]
    col = {i: s for i, h in enumerate(head) for s, label in SETTINGS
           if h == label.lower() or (s == "OVERRIDE" and h == "override (whole key)")}
    out = {}
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] not in NOTE_ROWS:
            break
        for i, s in col.items():
            for lem, v in zip(NOTE_ROWS[cells[0]], [p.strip() for p in cells[i].split("/")]):
                if v == "F*":
                    out[(lem, s)] = "F*"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verdicts", default="tamarin/results/verdicts.csv")
    ap.add_argument("--out", default="results/rq1_matrix.md")
    a = ap.parse_args()
    rows = [r for r in csv.DictReader(open(a.verdicts, encoding="utf-8"))
            if r["variant"] == "published" and not any(x in r["flags"] for x in AIDS)]
    out, conflicts = [], []
    for d, title in DESIGNS:
        star = note_cells(d)
        out += [f"**{title}**", "", "| Property (Alice / Bob) | " + " | ".join(l for _, l in SETTINGS) + " |",
                "|---|" + "---|" * len(SETTINGS)]
        for label, la, lb in ROWS:
            cells = []
            for s, _ in SETTINGS:
                vals = []
                for lem in [la, lb] if lb else [la]:
                    got = {r["verdict"] for r in rows if r["design"] == d and r["lemma"] == lem and r["setting"] == s}
                    v = ("F" if "falsified" in got else star.get((lem, s)) or
                         ("V" if "verified" in got else "–" if got else "·"))
                    if v in ("F", "F*") and "verified" in got:
                        conflicts.append(f"{d} {lem} {s}: verified and {v}")
                    vals.append(v)
                cells.append(" / ".join(vals))
            out.append(f"| {label} | " + " | ".join(cells) + " |")
        out.append("")
    out.append("V verified; F falsified (counterexample trace); F* falsified by a trace that another run found and "
               "that is also a trace of this configuration (design note, Section 1.1); – no verdict within the "
               "limits; · not run. Cloud triage and the Mac's final runs combined; each lemma in its own "
               "corruption setting (P1 and P3 with long-term-key and KEM reveals, and Diffie–Hellman reveals "
               "where the design has them; P2 with long-term-key reveals; P4 and P5 with session-key reveals).")
    if conflicts:
        out.append("")
        out += ["CONFLICT: " + c for c in conflicts]
    text = "\n".join(out) + "\n"
    open(a.out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
# AI-END A-040
