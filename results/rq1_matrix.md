**Muckle# (published: key ID unbound)**

| Property (Alice / Bob) | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy | – / – | – / – | F* / F* | F* / F* |
| P2 agreement | – / F | – / F | F* / F | F* / F |
| P3 forward secrecy | – / – | – / – | F* / F* | F* / F* |
| P4 same key ⇒ same key ID | V | V | F | F |
| P4 same key ID ⇒ same key | V | V | F* | – |
| P5 no dependent keys | V / V | V / V | F* / F | F* / F* |

**Muckle++-style (published: index only)**

| Property (Alice / Bob) | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy | V / V | V / V | F / F | F / F |
| P2 agreement | F / F | F / F | F / F | F / F |
| P3 forward secrecy | V / V | V / V | F / F | F / F |
| P4 same key ⇒ same key ID | V | V | F | F |
| P4 same key ID ⇒ same key | F | F | F | F* |
| P5 no dependent keys | V / V | V / V | F / F | F / F |

**Hövelmanns et al. (published: MAC-bound)**

| Property (Alice / Bob) | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy | V / V | F / – | – / – | – / F |
| P2 agreement | V / F | V / F | V / F | V / F |
| P3 forward secrecy | V / V | F / – | – / – | – / F |
| P4 same key ⇒ same key ID | V | V | V | V |
| P4 same key ID ⇒ same key | V | V | V | V |
| P5 no dependent keys | V / V | V / V | V / – | – / – |

**Clermont & Henrich (published: KDF-bound)**

| Property (Alice / Bob) | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy | V / V | V / V | V / V | V / V |
| P2 agreement | V / F | V / F | V / F | V / F |
| P3 forward secrecy | V / V | V / V | V / V | V / V |
| P4 same key ⇒ same key ID | V | V | V | V |
| P4 same key ID ⇒ same key | V | V | V | V |
| P5 no dependent keys | V / V | V / V | V / V | V / V |

V verified; F falsified (counterexample trace); F* falsified by a trace that another run found and that is also a trace of this configuration (design note, Section 1.1); – no verdict within the limits; · not run. Cloud triage and the Mac's final runs combined; each lemma in its own corruption setting (P1 and P3 with long-term-key and KEM reveals, and Diffie–Hellman reveals where the design has them; P2 with long-term-key reveals; P4 and P5 with session-key reveals).
