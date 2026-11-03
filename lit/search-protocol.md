<!-- AI-BEGIN A-004 -->
# Literature search protocol — Binding Matters (Step 5)

Fill in every `__` field when you run a search. Never edit a row after the day it was run; add a new row instead.

## 1. Questions the search serves
- Q1: Which hybrid QKD–PQC key exchanges exist, and how do they handle the QKD key ID? (Part 1 and Part 2)
- Q2: How have QKD key delivery and PQ/hybrid key exchanges been formally verified? (Part 1 method)
- Q3: How have hybrid QKD–PQC handshakes been implemented and measured? (Part 2 method)

## 2. Keyword groups
| Group | Concept | Terms (Scopus/WoS form) |
|---|---|---|
| G1 | QKD | "quantum key distribution", qkd, "quantum key exchange", "quantum cryptograph*" |
| G2 | Post-quantum and hybrid KE | "post-quantum", postquantum, pqc, "quantum-safe", "quantum-resistant", "ML-KEM", kyber, "key encapsulation", kem, "hybrid key*", muckle |
| G3 | AKE, combiners, key IDs | "key exchange", "key establishment", "key agreement", "authenticated key", ake, handshake, "key combiner*", "KEM combiner*", "key derivation", "key identifier*", "key ID", "key IDs", "key management", "key delivery", "ETSI GS QKD" |
| G4 | Formal verification | tamarin, proverif, cryptoverif, verifpal, easycrypt, scyther, avispa, "Maude-NPA", "formal verification", "formally verif*", "formal analysis", "symbolic analysis", "symbolic verification", "symbolic model*", "Dolev-Yao", "model checking" |
| G5 | Measurement (S4 only) | benchmark*, performance, latency, overhead, testbed, "experimental evaluation", implementation |

| Set | Combination | Serves |
|---|---|---|
| S1 | G1 AND G2 AND G3 | Q1: hybrid QKD–PQC key exchange |
| S2 | G1 AND G4 | Q2: formal models of QKD protocols and key delivery |
| S3 | G2 AND G3 AND G4 | Q2: formal models of PQ / hybrid key exchange |
| S4 | G1 AND G2 AND G5 | Q3: implementations and benchmarks |

## 3. Search strings

### Scopus — Advanced search
```
S1: TITLE-ABS-KEY("quantum key distribution" OR qkd OR "quantum key exchange" OR "quantum cryptograph*") AND TITLE-ABS-KEY("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "key encapsulation" OR kem OR "hybrid key*" OR muckle) AND TITLE-ABS-KEY("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key" OR ake OR handshake OR "key combiner*" OR "KEM combiner*" OR "key derivation" OR "key identifier*" OR "key ID" OR "key IDs" OR "key management" OR "key delivery" OR "ETSI GS QKD") AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)

S2: TITLE-ABS-KEY("quantum key distribution" OR qkd OR "quantum key exchange" OR "quantum cryptograph*") AND TITLE-ABS-KEY(tamarin OR proverif OR cryptoverif OR verifpal OR easycrypt OR scyther OR avispa OR "Maude-NPA" OR "formal verification" OR "formally verif*" OR "formal analysis" OR "symbolic analysis" OR "symbolic verification" OR "symbolic model*" OR "Dolev-Yao" OR "model checking") AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)

S3: TITLE-ABS-KEY("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "key encapsulation" OR kem OR "hybrid key*") AND TITLE-ABS-KEY("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key" OR handshake OR "key combiner*" OR "KEM combiner*") AND TITLE-ABS-KEY(tamarin OR proverif OR cryptoverif OR verifpal OR easycrypt OR "formal verification" OR "formally verif*" OR "symbolic analysis" OR "symbolic model*" OR "Dolev-Yao") AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)

S4: TITLE-ABS-KEY("quantum key distribution" OR qkd) AND TITLE-ABS-KEY("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "hybrid key*") AND TITLE-ABS-KEY(benchmark* OR performance OR latency OR overhead OR testbed OR "experimental evaluation" OR implementation) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND LANGUAGE(english)
```
Document-type filter (left panel): Article, Conference Paper, Review, Book Chapter.

### Web of Science Core Collection — Advanced search
```
S1: TS=("quantum key distribution" OR qkd OR "quantum key exchange" OR "quantum cryptograph*") AND TS=("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "key encapsulation" OR kem OR "hybrid key*" OR muckle) AND TS=("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key" OR ake OR handshake OR "key combiner*" OR "KEM combiner*" OR "key derivation" OR "key identifier*" OR "key ID" OR "key IDs" OR "key management" OR "key delivery" OR "ETSI GS QKD") AND PY=(2016-2026) AND LA=(English)

S2: TS=("quantum key distribution" OR qkd OR "quantum key exchange" OR "quantum cryptograph*") AND TS=(tamarin OR proverif OR cryptoverif OR verifpal OR easycrypt OR scyther OR avispa OR "Maude-NPA" OR "formal verification" OR "formally verif*" OR "formal analysis" OR "symbolic analysis" OR "symbolic verification" OR "symbolic model*" OR "Dolev-Yao" OR "model checking") AND PY=(2016-2026) AND LA=(English)

S3: TS=("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "key encapsulation" OR kem OR "hybrid key*") AND TS=("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key" OR handshake OR "key combiner*" OR "KEM combiner*") AND TS=(tamarin OR proverif OR cryptoverif OR verifpal OR easycrypt OR "formal verification" OR "formally verif*" OR "symbolic analysis" OR "symbolic model*" OR "Dolev-Yao") AND PY=(2016-2026) AND LA=(English)

S4: TS=("quantum key distribution" OR qkd) AND TS=("post-quantum" OR postquantum OR pqc OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR kyber OR "hybrid key*") AND TS=(benchmark* OR performance OR latency OR overhead OR testbed OR "experimental evaluation" OR implementation) AND PY=(2016-2026) AND LA=(English)
```
Document-type filter (Refine panel): Article, Proceedings Paper, Review Article, Book Chapter.

### IEEE Xplore — Advanced Search → Command Search (max 25 terms per search; ≤ 7 wildcards)
```
S1: ("quantum key distribution" OR QKD) AND ("post-quantum" OR "post quantum" OR PQC OR "quantum-safe" OR "quantum safe" OR "ML-KEM" OR Kyber OR KEM OR "hybrid key") AND ("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key" OR handshake OR "key combiner" OR "key derivation" OR "key identifier" OR "key ID" OR "key management" OR "key delivery")

S2: ("quantum key distribution" OR QKD) AND (Tamarin OR ProVerif OR CryptoVerif OR Verifpal OR EasyCrypt OR Scyther OR AVISPA OR "formal verification" OR "formal analysis" OR "formally verified" OR "symbolic analysis" OR "symbolic model" OR "Dolev-Yao" OR "model checking")

S3: ("post-quantum" OR PQC OR "ML-KEM" OR Kyber OR "hybrid key") AND ("key exchange" OR "key establishment" OR "key agreement" OR handshake) AND (Tamarin OR ProVerif OR CryptoVerif OR Verifpal OR EasyCrypt OR "formal verification" OR "formal analysis" OR "symbolic analysis" OR "Dolev-Yao")

S4: ("quantum key distribution" OR QKD) AND ("post-quantum" OR "post quantum" OR PQC OR "quantum-safe" OR "ML-KEM" OR Kyber OR "hybrid key") AND (benchmark* OR performance OR latency OR overhead OR testbed OR implementation)
```
Filters (left panel): Year 2016–2026; Conferences, Journals, Early Access.

### ACM Digital Library — search box (Abstract field; no proximity operators)
```
S1: Abstract:("quantum key distribution" OR QKD OR "quantum key exchange") AND Abstract:("post-quantum" OR "post quantum" OR PQC OR "quantum-safe" OR "quantum-resistant" OR "ML-KEM" OR Kyber OR KEM OR "hybrid key exchange" OR Muckle) AND Abstract:("key exchange" OR "key establishment" OR "key agreement" OR "authenticated key exchange" OR AKE OR handshake OR "key combiner" OR "KEM combiner" OR "key derivation" OR "key identifier" OR "key ID" OR "key management" OR "key delivery" OR ETSI)

S2: Abstract:("quantum key distribution" OR QKD OR "quantum key exchange") AND Abstract:(Tamarin OR ProVerif OR CryptoVerif OR Verifpal OR EasyCrypt OR Scyther OR AVISPA OR "formal verification" OR "formal analysis" OR "formally verified" OR "symbolic analysis" OR "symbolic model" OR "Dolev-Yao" OR "model checking")

S3: Abstract:("post-quantum" OR "post quantum" OR PQC OR "ML-KEM" OR Kyber OR KEM OR "hybrid key exchange") AND Abstract:("key exchange" OR "key establishment" OR "key agreement" OR handshake OR "key combiner") AND Abstract:(Tamarin OR ProVerif OR CryptoVerif OR Verifpal OR EasyCrypt OR "formal verification" OR "formal analysis" OR "symbolic analysis" OR "Dolev-Yao")

S4: Abstract:("quantum key distribution" OR QKD) AND Abstract:("post-quantum" OR "post quantum" OR PQC OR "quantum-safe" OR "ML-KEM" OR Kyber OR "hybrid key exchange") AND Abstract:(benchmark OR benchmarking OR performance OR latency OR overhead OR testbed OR implementation)
```
Filter: Publication Date 2016–2026. After running, open "View Query Syntax" and paste ACM's own rendering of the query into the log below.

### Preprints
- arXiv (open in a browser; the count is `<opensearch:totalResults>`):
  - S1: `http://export.arxiv.org/api/query?search_query=%28abs:%22quantum+key+distribution%22+OR+abs:QKD%29+AND+%28abs:%22post-quantum%22+OR+abs:PQC+OR+abs:%22ML-KEM%22+OR+abs:Kyber+OR+abs:hybrid%29+AND+%28abs:%22key+exchange%22+OR+abs:%22key+establishment%22+OR+abs:handshake%29&max_results=0`
  - S2: `http://export.arxiv.org/api/query?search_query=%28abs:%22quantum+key+distribution%22+OR+abs:QKD%29+AND+%28abs:Tamarin+OR+abs:ProVerif+OR+abs:CryptoVerif+OR+abs:Verifpal+OR+abs:%22formal+verification%22+OR+abs:symbolic%29&max_results=0`
- IACR ePrint (no Boolean search): run `QKD`, `quantum key distribution`, `hybrid key exchange`, `Muckle` separately and record each count.

## 4. Eligibility criteria
| ID | Criterion | Reason |
|---|---|---|
| I1 | Key exchange or establishment combining QKD with classical or post-quantum cryptography (design, proof, implementation or benchmark) | Core of Parts 1 and 2 |
| I2 | Formal (symbolic or computational) analysis of QKD key delivery, or of PQ/hybrid key exchange | Method precedents for the Tamarin models |
| I3 | QKD key-delivery or key-management interfaces (ETSI GS QKD 014/004, KMS) | Source of the key-ID oracle |
| I4 | Peer-reviewed journal or conference paper; arXiv/ePrint preprints allowed but flagged | This field often appears on ePrint before publication |
| I5 | English, published 2016–2026 | NIST PQC call (Dec 2016) starts the ML-KEM era; all hybrid QKD–PQC designs and ETSI GS QKD 014 (2019) fall after |
| E1 | QKD physics or hardware only (sources, detectors, finite-key proofs, channels) with no key-exchange or key-delivery protocol | Out of scope |
| E2 | PQC primitive design, cryptanalysis or side channels with no key-exchange protocol | Out of scope |
| E3 | "Quantum-safe" applications with no protocol detail, proof or measurement | Nothing to extract |
| E4 | Same words, other meaning (quantum key agreement schemes, Tamarin the animal, "key" in ML) | False hits |
| E5 | Duplicate version of the same work | Keep the published version; note the preprint |
| E6 | Full text unavailable after library access and an author request | Cannot be assessed |
| E7 | Editorials, abstract-only items, posters, slides | Too little content |
| E8 | Non-archival or withdrawn: code repository, blog, vendor documentation, withdrawn preprint | Not citable as evidence; mention as grey literature at most |
| E9 | Meets none of I1-I3 (same tools or words, but no key exchange or key delivery) | Out of scope |

Landmarks before 2016 (BB84, Wegman–Carter, Dolev–Yao, Bellare–Rogaway, Canetti–Krawczyk, Tamarin 2013), standards (FIPS 203/204, ETSI GS QKD 014/004, TS 104 146, RFC 8784/9370/9867) and policy (NSA, NCSC 2025, ANSSI–BSI–NLNCSA–Swedish NCSA 2024) are added by hand as "other sources" and are not screened through the databases.

## 5. Search log (one row per run)
| Date | DB | Set | Exact string ID | Filters applied | Hits | Export file |
|---|---|---|---|---|---|---|
| __ | Scopus | S1 | §3 Scopus S1 | year, language, doc type | __ | `scopus_S1_YYYY-MM-DD.ris` |
| __ | Scopus | S2 | | | __ | |
| __ | Scopus | S3 | | | __ | |
| __ | Scopus | S4 | | | __ | |
| __ | WoS | S1–S4 | | | __ | |
| __ | IEEE Xplore | S1–S4 | | | __ | |
| __ | ACM DL | S1–S4 | | | __ | |
| __ | arXiv | S1, S2 | | | __ | |
| __ | ePrint | 4 keywords | | | __ | |

## 6. Zotero workflow for counting
1. Import each export into **BM screening** and tag every imported item `src:<db>` (e.g. `src:scopus`).
2. Identified = items per `src:` tag, summed.
3. Duplicate Items → merge. Duplicates removed = items before merging − items after.
4. Title/abstract screening tags: `ta:in`, or `ta:out:E1` … `ta:out:E7`.
5. Full-text tags: `ft:in`, `ft:out:E1` … `ft:out:E7`, `ft:not-retrieved`.
6. Drag `ft:in` items into **Binding Matters**; they flow into `references.bib` automatically.

## 7. PRISMA-style flow (fill the counts)
```
IDENTIFICATION
  Records identified from databases ........ n = __
      Scopus __ | WoS __ | IEEE __ | ACM __ | arXiv __ | ePrint __
  Records removed before screening
      Duplicates ........................... n = __
      Outside years / language ............. n = __
SCREENING
  Records screened (title + abstract) ...... n = __     = identified − removed
  Records excluded ......................... n = __     (E1 __ E2 __ E3 __ E4 __ E5 __ E7 __)
ELIGIBILITY  (PRISMA 2020: "reports assessed for eligibility")
  Reports sought for retrieval ............. n = __     = screened − excluded
  Reports not retrieved (E6) ............... n = __
  Reports assessed in full text ............ n = __     = sought − not retrieved
  Reports excluded, with reasons ........... n = __     (E1 __ E2 __ E3 __ E4 __ E5 __ E7 __)
INCLUDED
  Studies from databases ................... n = __     = assessed − excluded
  Studies from other sources ............... n = __     (citation chaining, standards, policy)
  Total included ........................... n = __     (target ≥ 50)
```
<!-- AI-END A-004 -->
