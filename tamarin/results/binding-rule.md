<!-- AI-BEGIN A-036 -->
# Binding rule (Step 27, sprint S8): H3, the deletion search and re-verification

Files: the generic model `tamarin/models/rq3_generic.spthy` and its driver `tamarin/rq3_search.py`; the design copies `tamarin/models/<design>_kc.spthy` (`make_kc.py`) and `<design>_p2r.spthy` (`make_p2r.py`), with their plans in `tamarin/plans/`; results in `tamarin/results/rq3-cloud/`, `rq3-search-mac.csv`, `rq3-search-kdf.csv` and `<design>_kc-*`, `<design>_p2r-*`. Tamarin 1.12.0, Maude 3.5.1, one Tamarin at a time, heap capped at 5.4 GB, 10 minutes per lemma: this is a triage, as in S5, and a lemma with no verdict within 10 minutes is "open" and is not part of any claim. All results are symbolic (Dolev–Yao, A1–A5).

## Verdict

- **H3 is supported** (its pre-registered decision rule). On the generic model, the largest rule without key confirmation gives no P2 for Bob in any setting, bound by MAC or by KDF (and, KDF-bound, no P2 for Alice either): the party that sends the last message cannot know that its peer holds the same key. In the designs, P2 for that party fails without a confirmation from its peer: in every setting in Muckle++-style and Hövelmanns et al., and under override in Clermont and Henrich, whose MAC from Alice covers the key ID but not the QKD key, so Mallory can give the two sides different keys under one key ID (Section 2). So the minimal rule includes key confirmation.
- **P2 is read as Lowe's injective agreement** (the methodology's wording: a partner session that agrees on the key, the key ID and both identities), with Run events, not as S5's "partner that has accepted", which the sender of the last message can never have (Section 1). **Decision for Aman and his supervisor.**
- **Deletion search** (generic model, with key confirmation; Section 3): KDF-bound, both field orders end at **the key ID alone**, so the minimal rule is unique there. MAC-bound, order A keeps the key ID (needed) and the transcript hash (undecided: one lemma got no verdict); order B was not run. The SAE IDs and the protocol identifier can go in every pass. The only break is the S5 swap: without the key ID in the binding, one QKD key ends up under two key IDs under override, even with key confirmation.
- **The rule** (Section 4): R1 the key ID MUST be bound, by MAC or by KDF; R2 key confirmation both ways MUST be done before accepting; R3 both SAE IDs and a transcript hash SHOULD be bound; R4 a protocol identifier MAY be bound.
- **Re-verification** (Section 5): on the generic model, the KDF-bound final rule verifies every lemma (P1–P5, both roles) in every setting except three pairs with no verdict, the same three the largest rule leaves open. On the designs, with the rule applied: Clermont and Henrich verifies every lemma of its plan in every setting; Muckle++-style verifies everything where Tamarin reached a verdict; Hövelmanns et al. verifies everything where Tamarin reached a verdict (its open cells, under override and reuse, are P2 for Bob and the P5 cells that S5 left open too); Muckle#+B (which already follows the rule) adds P2 for Bob in the honest and leak settings. No lemma is falsified.
- **Monotonicity** held in its one test (Section 6). **Not decided in the triage**: the MAC-bound transcript hash and the pairs listed in Section 9.

## 1. Set-up

**The generic model** (`tamarin/models/rq3_generic.spthy`). The methodology runs the search on "the Step 24 generic oracle model, where proofs take minutes rather than hours" (Section 3, binding rule). That model is the Fig. 4 handshake of Hövelmanns et al. on the shared ETSI 014 oracle (`hovelmanns_fig5_replay.spthy`, Step 24). The RQ3 model is the same handshake with the binding made configurable:

| Choice | Flag | What it does |
|---|---|---|
| Key ID | `-D=DROP_KID` drops it | the key ID in the bound fields F |
| Both SAE IDs | `-D=DROP_IDS` | A and B in F |
| Protocol identifier | `-D=DROP_PROTO` | a constant name of this protocol in F |
| Transcript hash | `-D=DROP_TH` | h(c_b, pk_e, c_a, c_e), the messages without the key ID (as the designs that leave the key ID out of their transcript) |
| MAC-bound (default) | — | Bob sends tau1 = MAC(q_m, F) and tau2 = MAC(k_pqc,m, <tau1, F>), which Alice checks; the session key is q_s XOR k_pqc,s, the Fig. 4 combiner (as in Hövelmanns et al.) |
| KDF-bound | `-D=KDF_BOUND` | no tags; the session key is one multi-input KDF over q_s, k_pqc,s and F (as in Clermont and Henrich), so XOR plays no part |
| Key confirmation | `-D=KC` | both ways: conf_B = MAC(kc(k), 'B') with m2, conf_A = MAC(kc(k), 'A') in a third message; Alice accepts after conf_B, Bob after conf_A |

Two fields of C are not modelled: the multicast set and the mode or fallback flag. Multicast and P6 were cut in the sprint (sprint pack v3, "If a day slips"), so the model has no field for them and cannot test them (limitation L6).

**P2, as the methodology defines it.** The methodology's P2 is "each accepted session has exactly one partner session agreeing on the session key, the key ID and both identities" (Section 3, properties). The design models of S5 asked for more: a partner that had *accepted* with the same transcript. The party that sends the last message can never have that (`muckle_sharp.md`, 2.1), so with that lemma no design, however bound, could give P2 for both roles, and H3 would hold by construction. Here P2 is Lowe's injective agreement: each role records a Run event when it has computed the key and sent its last message (Bob: m2; Alice: her check of m2, and with key confirmation conf_A), and P2 for a role asks that, when it accepts, a peer session with the same identities, key ID and key reached its Run event before, and that no other session of the same role accepts the same data. The exceptions are those of the design models (the peer's long-term key revealed before acceptance, and the QKD key leaked or chosen). **Decision (Claude's, for Aman and his supervisor to confirm):** H3 and the search use this P2; the design models' stricter lemma stays as it was in S5.

**Lemmas and settings.** As in the design models: `executable`; P1 secrecy and P3 forward secrecy (long-term-key reveals; P3 does not excuse a reveal after acceptance); P2 as above (long-term-key reveals); `P4_same_key_same_kid`, `P4_same_kid_same_key`; P5 for both roles (session-key reveals; partners by identities, key ID and transcript). Every rule is checked in the honest, leak, override and reuse settings of the shared oracle. Runs: `tamarin/rq3_search.py` (one Tamarin at a time; 10 minutes per lemma, heap capped at 5.4 GB), all of them in `tamarin/results/rq3-cloud/runs.csv`.

**Model versions and runs that do not count.** In the first version of the model (sha `7312a415395c`), the KDF-bound key was KDF(q_s XOR k_pqc,s, F). With key confirmation, `P4_same_kid_same_key` got no verdict there in any setting (3.1–3.4 GB at 10 minutes). XOR is expensive for Tamarin, so before the search the KDF-bound key became one multi-input KDF over q_s, k_pqc,s and F (sha `3fe6db01e3b5`). The change is in macros used only under `-D=KDF_BOUND`, so the MAC-bound runs on the first version count and its 55 KDF-bound runs do not. Another 18 runs were killed by the container's memory limit while two queues ran side by side; they were rerun one at a time. Both sets are kept in `rq3-cloud/runs-superseded.csv`; `runs.csv` holds the 336 runs that count. The search-aid lemma `kc_without_th_trace` was appended last (sha `9f27fbab605e`); the rules and the other lemmas are unchanged by it.

## 2. H3: the largest rule without key confirmation

H3 (`design/05-hypotheses.ai-draft.md`): "No binding rule without key confirmation gives P2 in all four handshakes." Its test: the largest rule (every field of C), bound by MAC and by KDF, without key confirmation; if neither gives P2 in all four handshakes, H3 is supported (under monotonicity, no smaller rule can either).

**Generic model.** P2 for Alice and for Bob in the four settings (V verified, F falsified, – no verdict within 10 minutes):

| Rule | Bound by | Key confirmation | P2 for Alice (honest, leak, override, reuse) | P2 for Bob |
|---|---|---|---|---|
| all modelled fields of C | MAC | no | V V V V | F F F F |
| all modelled fields of C | KDF | no | F F F F | F F F F |
| all modelled fields of C | MAC | yes | V V V V | V V – – |
| all modelled fields of C | KDF | yes | V V – – | V V V V |
| key ID only (monotonicity check, Section 6) | MAC | no | F F F F | F F F F |

Without key confirmation, neither binding gives P2 for Bob in any setting: he accepts as he sends m2, before Alice has the key, so no Alice session can have reached its Run event (trace `mac_all_honest_ltk__P2_agreement_bob`, 7 steps: Bob sends m2 and accepts, and m2 never reaches Alice). KDF-bound, Alice has no P2 either: nothing in m2 is checked, so Mallory can send her an m2 put together from other sessions' ciphertexts under a real key ID, and Alice accepts a key that no Bob session has (`kdf_all_honest_ltk__P2_agreement_alice`, 12 steps). With key confirmation both ways, P2 holds for both roles in the honest and leak settings with either binding; under override and reuse, P2 for Bob (MAC-bound) and P2 for Alice (KDF-bound) got no verdict within 10 minutes, at 4.7–5.5 GB.

**The four designs.** With the published key handling and with binding on, P2 for Bob fails in all four designs in every setting (S5; the Mac's runs agree). That was the stricter lemma; under the agreement used here:
- *Muckle++-style* and *Hövelmanns et al.*: Alice computes her key only from Bob's last message, and Bob accepts as he sends it, so in every run Bob accepts before Alice could reach a Run event: any trace in which Bob accepts falsifies the Run-based P2, the S5 traces among them. No run is needed.
- *Clermont and Henrich*: Alice computes her key before her last message (tau2), so a Run-based P2 for Bob could hold even without confirmation from Alice: with binding on, as published, it is verified in the honest, leak and reuse settings and falsified under override (`clermont_henrich_p2r-cloud/override_ltk__P2r_agreement_bob`, 12 steps). There Mallory has the key server hand Alice and Bob two different keys of her choice under one key ID. tau2, keyed by k2, covers the key ID but not the QKD key, so Bob accepts a key that Alice does not have. Alice then rejects tau3, so S5's `P4_same_kid_same_key`, which asks about two accepted sessions, still holds; Bob alone is left with a key nobody shares. With binding off, P2 for Bob fails in all four settings (16 steps): tau2 no longer covers the key ID, so Mallory gives Bob the key ID of another of Alice's sessions and he fetches a different QKD key from hers.
- *Muckle#*: Alice confirms her key (IF, m7) before Bob accepts, so Muckle# is the one design with key confirmation both ways; without it (no m7 and m8) Bob would accept as he sends m6, before Alice has the key, as in the generic model. With it: P2 for Bob (Run-based) is verified in the honest and leak settings, with binding on (our variant, Muckle#+B; `muckle_sharp_p2r-cloud`, 765 and 803 steps, about 6 minutes each) and with binding off, as published. Under override and reuse it got no verdict within 10 minutes either way, so here the Run-based P2 does not separate binding on from binding off; S5's P4 and P5 traces under override and reuse (binding off) do.

These are the designs' own bindings with binding on, not every field of C added to each design. The reasons do not depend on which fields are bound (in Muckle++-style and Hövelmanns et al., the order of the messages; in Clermont and Henrich, that nothing Bob checks before accepting depends on Alice's QKD key), so the largest rule would fail in the same way, unless the MAC that binds it were sent by Alice under a key derived from both the QKD key and the post-quantum secret, which would make it key confirmation. That is an argument: the largest rule itself was run only on the generic model.

**Decision: H3 is supported.** No handshake gives P2 for both roles in all four settings without key confirmation from each side: on the generic model, the largest rule gives no P2 for Bob in any setting, by MAC or by KDF; Muckle++-style and Hövelmanns et al. give none in any setting; and Clermont and Henrich gives it in three settings but not under override. Muckle# confirms keys both ways, so it is outside H3's claim. Under the monotonicity assumption (Section 6), no smaller rule does better. Clermont and Henrich narrows what key confirmation is for: Alice's tau2 already authenticates her, her transcript and the key ID before Bob accepts, and what Bob still lacks is a check that depends on Alice's QKD key. A MAC keyed by the QKD key alone would not give it under override, where Mallory chose both keys and can compute such a MAC for either; a MAC keyed by material from the whole key, which is key confirmation, would (that is an argument; the verdict is Clermont and Henrich's `_kc` copy, Section 5).

## 3. The deletion search (generic model, with key confirmation)

Since H3 shows that key confirmation is needed, the search starts from the largest rule with key confirmation both ways, bound by MAC and by KDF (methodology, binding rule, item 2). Fields are removed one at a time, in order A (key ID, SAE IDs, protocol identifier, transcript hash) and in order B (the reverse). A removal is kept if the smaller rule still verifies every (lemma, setting) pair that the largest rule verifies; the search lemmas are P2, P4 and P5 for both roles, in all four settings, and P1 and P3 are checked on the final rule (Section 5). Pairs with no verdict for the largest rule within 10 minutes cannot show a break and are listed as open. A trial that falsifies a pair keeps the field (needed); one with no verdict keeps it too (undecided). Steps: `tamarin/results/rq3-search-mac.csv` and `rq3-search-kdf.csv`.

| Binding | Order | Field removed | Result | Breaking or open run | Kept after the step |
|---|---|---|---|---|---|
| KDF | A | KID | needed | `kdf_kc_nokid_override`: P4_same_key_same_kid (OVERRIDE), falsified | KID IDS PROTO TH |
| KDF | A | IDS | removed | `kdf_kc_noids` | KID PROTO TH |
| KDF | A | PROTO | removed | `kdf_kc_noids-proto` | KID TH |
| KDF | A | TH | removed | `kdf_kc_noids-proto-th` | KID |
| KDF | B | TH | removed | `kdf_kc_noth` | KID IDS PROTO |
| KDF | B | PROTO | removed | `kdf_kc_noproto-th` | KID IDS |
| KDF | B | IDS | removed | `kdf_kc_noids-proto-th` | KID |
| KDF | B | KID | needed | `kdf_kc_nokid-ids-proto-th_override`: P4_same_key_same_kid (OVERRIDE), falsified | KID |
| MAC | A | KID | needed | `mac_kc_nokid_override`: P4_same_key_same_kid (OVERRIDE), falsified | KID IDS PROTO TH |
| MAC | A | IDS | removed | `mac_kc_noids` | KID PROTO TH |
| MAC | A | PROTO | removed | `mac_kc_noids-proto` | KID TH |
| MAC | A | TH | undecided | `mac_kc_noids-proto-th_honest_ltk`: P2_agreement_alice (honest), inconclusive | KID TH |

**KDF-bound:** both orders end at the same rule, the key ID alone (with key confirmation): the SAE IDs, the protocol identifier and the transcript hash can each go, in either order, and the key ID cannot. The search used the 21 pairs that the largest rule verifies; three pairs had no verdict for it (P2 for Alice under override and reuse, `P4_same_kid_same_key` under reuse) and could not show a break.

**MAC-bound:** order A keeps the key ID (needed) and the transcript hash (undecided): with the key ID only, P2 for Alice in the honest setting got no verdict within 10 minutes (6.1 GB), where the largest rule verifies it in seconds, and a search aid for the counterexample that would make the transcript hash needed (`kc_without_th_trace`, an Alice session that accepts a key no Bob session ran with, while her QKD key is intact) found none within 15 minutes, with the SAE IDs and protocol identifier dropped or kept. The SAE IDs and the protocol identifier could go. Order B was not run for MAC-bound (time; Section 9). The search used the 18 pairs that the largest rule verifies; six had no verdict for it (P2 for Bob and P5 for both roles under override and reuse: the Fig. 4 XOR combiner makes these the most expensive lemmas of the model).

We expect the transcript hash to be removable MAC-bound too: forging conf_B for a session whose ciphertexts Mallory chose needs that session's key, hence the QKD key part, which no reveal gives while the key is neither leaked nor chosen and while the Bob session holding it has not accepted (Bob accepts only after conf_A). That is an argument, not a verdict.

### 3.1 Minimality table

For each field: the deletion and the trace that shows it is needed, or why it can go (methodology: "for each field kept, the breaking trace is shown").

| Field | KDF-bound, with key confirmation | MAC-bound, with key confirmation |
|---|---|---|
| Key ID | **needed** (orders A and B): `P4_same_key_same_kid` falsified under override, `kdf_kc_nokid_override` (13 steps) | **needed** (order A): `P4_same_key_same_kid` falsified under override, `mac_kc_nokid_override` (15 steps) |
| Both SAE IDs | removed (A and B) | removed (A) |
| Protocol identifier | removed (A and B) | removed (A) |
| Transcript hash (without the key ID) | removed (A and B) | **undecided** (A): P2 for Alice (honest) with the key ID only, no verdict at 10 minutes; no counterexample found at 15 minutes |
| Multicast set, mode or fallback flag | not modelled (cut) | not modelled (cut) |

The key-ID traces are the S5 swap in the generic model: under override, Mallory has the key server give two Bob sessions' key IDs crossed keys, so that the key Alice fetches under one key ID is the key a Bob session holds under the other; she changes the key ID in m2, both sides derive the same key (the key ID is in neither the tags nor the KDF), key confirmation succeeds both ways, and Alice and Bob accept one key under two key IDs.

## 4. The rule

Scope: the four designs as we model them, the ETSI GS QKD 014 oracle of this project with leak, override and reuse, and properties P1–P5, symbolically (Dolev–Yao, assumptions A1–A5). The key words are those of RFC 2119 (Section 7).

> **R1.** The key ID of each QKD key that enters the session key MUST be bound into the handshake, in one of two ways:
> (a) *KDF-bound*: the key ID is an input of the key derivation that derives the session key from the QKD key and the post-quantum secret; or
> (b) *MAC-bound*: the key ID is covered by message authentication codes that the peer checks before accepting, keyed with material derived from the QKD key and from the post-quantum secret.
> A field that covers the key ID, such as a hash of every message including the key ID, binds it as well.
>
> **R2.** Each party MUST receive key confirmation from its peer before it accepts: a MAC, under a key derived from the session key, that the peer can only compute if it holds the same session key. The party that sends the last message needs a message after it from its peer, so key confirmation runs both ways.
>
> **R3.** Both SAE IDs and a transcript hash SHOULD also be bound. Neither was needed in the generic model once R1 and R2 hold (Section 3), but for reasons a design may lack: the SAE IDs were implied because the KEM-based authentication puts both static keys into the key (c_b is encapsulated to pk_B, c_a to pk_A), and the transcript hash because the key confirmation of R2 is keyed by the session key. Without key confirmation, a MAC-bound tag that does not cover the transcript can be replayed between sessions once the long-term keys are compromised (Section 6). All four designs bind the SAE IDs already, with binding on.
>
> **R4.** A protocol identifier MAY be bound. With one protocol in the model it cannot matter here; cross-protocol use of the same keys is outside our scope.

R1 and R2 are the deletion-minimal rule of Section 3 (the key ID, with key confirmation both ways, bound by MAC or by KDF). R3 and R4 are not needed for P1–P5 in the generic model. The rule says nothing about the multicast set or the mode flag, which were not modelled, and TS 104 146's single-use rule for key IDs is not part of it (Section 7).

## 5. Re-verification

**Generic model, the final rule** (key ID only, with key confirmation both ways), every lemma in every setting:

KDF-bound (`kdf_kc_noids-proto-th`):

| Lemma | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| `executable` | V | V | V | V |
| `P1_secrecy_alice` | V | V | V | V |
| `P1_secrecy_bob` | V | V | V | V |
| `P2_agreement_alice` | V | V | – | – |
| `P2_agreement_bob` | V | V | V | V |
| `P3_forward_secrecy_alice` | V | V | V | V |
| `P3_forward_secrecy_bob` | V | V | V | V |
| `P4_same_key_same_kid` | V | V | V | V |
| `P4_same_kid_same_key` | V | V | V | – |
| `P5_dependent_key_alice` | V | V | V | V |
| `P5_dependent_key_bob` | V | V | V | V |



**The four designs.** The rule applied to each design is its own key-ID binding with binding on (Muckle++-style and Muckle#: our variant; Hövelmanns et al. and Clermont and Henrich: as published) plus key confirmation both ways: added in the copies `<design>_kc.spthy` for the three designs without it, and already present in Muckle# (IF and RF), so Muckle#+B is the rule applied to Muckle#. V verified, – no verdict within 10 minutes.

| Design with the rule | Lemma | Honest | Leak | Override | Reuse |
|---|---|---|---|---|---|
| Muckle++-style + KC (`muckle_pp_kc`) | executable | V | V | V | V |
|  | P2 for Alice (Run-based) | V | V | V | – |
|  | P2 for Bob (Run-based) | V | V | V | V |
|  | P4 same key ⇒ same kID | V | V | V | V |
|  | P4 same kID ⇒ same key | V | V | – | – |
|  | P5 for Alice | V | V | V | – |
|  | P5 for Bob | V | V | V | V |
| Hövelmanns et al. + KC (`hovelmanns_kc`) | executable | V | V | V | V |
|  | P2 for Alice (Run-based) | V | V | V | V |
|  | P2 for Bob (Run-based) | V | V | – | – |
|  | P4 same key ⇒ same kID | V | V | V | V |
|  | P4 same kID ⇒ same key | V | V | V | V |
|  | P5 for Alice | V | V | V | – |
|  | P5 for Bob | V | V | – | – |
| Clermont and Henrich + KC (`clermont_henrich_kc`) | executable | V | V | V | V |
|  | P2 for Alice (Run-based) | V | V | V | V |
|  | P2 for Bob (Run-based) | V | V | V | V |
|  | P4 same key ⇒ same kID | V | V | V | V |
|  | P4 same kID ⇒ same key | V | V | V | V |
|  | P5 for Alice | V | V | V | V |
|  | P5 for Bob | V | V | V | V |
| Muckle#+B (`muckle_sharp`, binding on; `muckle_sharp_p2r`) | P2 for Bob (Run-based) | V | V | – | – |
| | P4 same key ⇒ same kID (S5) | V | V | V | V |
| | P4 same kID ⇒ same key (S5) | – | – | – | – |
| | P5 for Alice (S5) | V | V | – | – |
| | P5 for Bob (S5) | V | V | V | V |

With the rule applied, Clermont and Henrich verifies every lemma of its plan in every setting, P2 for Bob included, which without Alice's key confirmation fails under override in the Run-based form (Section 2) and failed everywhere in S5's stricter form. Muckle++-style, which with binding on still failed P2 for Bob and `P4_same_kid_same_key` in every setting (S5), now verifies P2 for both roles, both P4 lemmas and P5 for both roles in the honest and leak settings and wherever else Tamarin reached a verdict; the cells with no verdict (–) are open, not failures. Muckle#+B already had the rule (S5: P4 same key ⇒ same kID and P5 for Bob verified in every setting): P2 for Bob in the Run-based form, which S5 could not state, is verified in the honest and leak settings. Hövelmanns et al. + KC, which with binding on failed P2 for Bob in every setting (S5; Section 2), verifies every lemma of its plan in the honest and leak settings, P2 for Bob included, and 9 of the 14 cells under override and reuse. Its 5 open cells (P2 for Bob under override and reuse, P5 for Bob under override and reuse, P5 for Alice under reuse) had no verdict within 10 minutes at 5.5–6.0 GB; the three P5 cells are exactly the ones S5 left open for the design with binding on. No lemma of the rule's re-verification is falsified.

**Each kept field on a design.** The one field the rule keeps is the key ID. The deletion that broke the generic model (the key ID out of the binding, then one QKD key under two key IDs under override and reuse) is the S5 binding-off variant of every design, and it breaks all four there in the same way (`hovelmanns.md`, `muckle_pp.md`, `clermont_henrich.md`, `muckle_sharp.md`, Section 2): the trace carries over.

## 6. Monotonicity (methodology, binding rule, item 4)

H3's step from "the largest rule fails" to "every rule fails" assumes that binding fewer fields never strengthens agreement (limitation L7). Tested once, on the generic model: MAC-bound, no key confirmation, key ID only (`mac_noids-proto-th`). P2 for Bob still fails in every setting, and P2 for Alice, verified with every field bound, now fails in every setting too (`mac_noids-proto-th_honest_ltk__P2_agreement_alice`, 24 steps). With the transcript hash and the identities out of tau1, a tag keyed by the QKD key no longer depends on the session: with both long-term keys revealed (but the QKD key intact, so P2's exception does not apply), Mallory reuses Bob's tau1 under his key ID, forges tau2 for ciphertexts of her choice, and Alice accepts a key that no Bob session has. Fewer fields gave weaker agreement, never stronger, as the assumption needs; the designs agree (Clermont and Henrich with binding off loses P2 for Alice under override and reuse, which binding on keeps; S5 and the Mac). One test does not prove monotonicity in general.

The trace also suggests why the transcript hash matters without key confirmation: a MAC-bound tag keyed by the QKD key has to cover the session for Alice to get agreement once the long-term keys are compromised, and the SAE IDs would not help, since Mallory replays Bob's tag between sessions of the same two parties. This run dropped three fields together, so it does not isolate the transcript hash. With key confirmation the transcript hash is not needed (Section 3): conf_B is keyed by the session key, which depends on both key parts.

## 7. The wording against RFC 2119, and the rule against other bindings

**RFC 2119** (BCP 14; with RFC 8174, the key words have their special meaning only in capitals). MUST is an absolute requirement; SHOULD means there may be valid reasons to ignore an item in particular circumstances, but the full implications must be understood and weighed first; MAY is truly optional. Checked against that:
- R1 and R2 are MUST: within the scope, leaving either one out falsifies a property in some setting (Sections 2 and 3), so there is no valid exception inside it; outside the scope (another oracle, a fifth design) no claim is made.
- R3 is SHOULD: our runs show it is not needed where a design has what made it redundant here (identities bound through KEM-based authentication, key confirmation keyed by the session key). Those are the "particular circumstances" RFC 2119 allows; a design without them should treat R3 as required.
- R4 is MAY: binding a protocol identifier had no effect we could observe.
- Elsewhere in this note, "must" and "should" in lower case are ordinary English (RFC 8174).

**Other bindings** (as the literature review describes them, `design/02-literature.ai-draft.md` and `design/01-problem.ai-draft.md`; not rechecked against the papers here):
- *Hövelmanns et al.* include the key ID in the transcript that both one-time MACs cover, and the MACs also cover both identities. That is the MAC-bound form of the rule's first requirement; their handshake has no key confirmation from Alice, so P2 for Bob fails there (S5, `hovelmanns.md`), which the rule's second requirement addresses.
- *Clermont and Henrich* feed the QKD key, the key ID and both identities into their multi-input KDF (`cq(A, B, kID)` in our model): the KDF-bound form. Their tau3 confirms Bob's key to Alice; nothing confirms Alice's to Bob, so P2 for Bob fails under override (Section 2), which the rule's second requirement addresses.
- *HDKEM* binds the QKD key identifier, when present, into authentication and key derivation, which is both forms at once; whether it confirms keys both ways is not in our notes.
- *ETSI TS 104 146* requires that each key ID "shall be only used once". That rule constrains key IDs, not key material: in our reuse setting the key server hands one key out under two different key IDs, each used once, so the rule does not exclude it, and it says nothing about override (keys of the attacker's choice). It is still worth keeping, since it rules out replaying a key ID, but it does not replace binding the key ID into the handshake, which our results need in the reuse and override settings.

## 8. Review with the Step 27 questions

1. **Necessity (major).** Each trial differs from the rule before it in exactly one flag (`-D=DROP_<field>`); the model file, the oracle setting, the reveals and the limits are the same, so a break comes from that field. The one break, for the key ID, is the swap of S5: one QKD key under two key IDs, which only the key ID in the binding prevents (Section 3.1). One caution: the KDF-bound key was changed once, before the search (Section 1), and all search runs are on that version.
2. **Redundancy (major).** Here the transcript hash leaves the key ID out by construction (Section 1). If it covered the key ID, as a hash of every message would, it would bind the key ID itself, and {transcript hash} would be a second minimal rule: the rule's first requirement is about the key ID being bound, by whatever field carries it. The SAE IDs are implied by the KEM-based authentication of this model (c_b is encapsulated to pk_B and c_a to pk_A, and both enter the key), and the protocol identifier cannot matter in a model with one protocol. Removing several fields together is covered by the greedy passes, which remove them cumulatively: the final rule is the largest rule minus all three. MAC-bound, the transcript hash stays undecided (Section 3) and order B was not run, so the minimal rule is shown unique only KDF-bound. Pairs of fields that can each go alone are covered by the cumulative passes; any pair that includes the key ID breaks anyway.
3. **Sufficiency (major).** On the generic model, KDF-bound, the final rule verifies every lemma, P1–P5 for both roles, in every setting where Tamarin decided: every pair but the three that the largest rule leaves open too (Section 5). MAC-bound, the final rule was not run with every lemma (Section 9), so on the generic model sufficiency is shown KDF-bound only. On the designs with the rule applied, P2 (Run-based), P4 and P5 hold wherever Tamarin decided, and nothing is falsified: Clermont and Henrich in every setting, Muckle++-style in the honest and leak settings and in 8 of the 12 cells under override and reuse (the other 4 open), Hövelmanns et al. in the honest and leak settings and in 9 of the 14 cells under override and reuse (the other 5 open), and Muckle#+B, P2 for Bob, in the honest and leak settings. P1 and P3 were not rerun on the `_kc` copies (their plans leave them to the Mac). The rule adds only key confirmation, a MAC under a key derived from the session key, so it should not weaken secrecy; that is an argument, not a verdict, and one result of the Mac's final runs needs analysis first: Hövelmanns et al.'s P1 for Alice, falsified under leak with long-term-key and KEM reveals (W1). Sufficiency for P1 and P3 on the designs is not claimed.
4. **Scope (major).** Suggested wording: "For the four designs as we model them, the ETSI GS QKD 014 oracle with leak, override and reuse, and properties P1–P5, symbolically (Dolev–Yao, A1–A5), the rule below is deletion-minimal among the key ID, both SAE IDs, a protocol identifier and a transcript hash; the multicast set and the mode flag were not modelled." Every result above is a triage at 10 minutes per lemma; the open pairs (Sections 3 and 5) are not part of the claim.
5. **Other bindings and RFC 2119 (minor).** Section 7.

## 9. What is left, and how to run it

Every result here is a cloud triage at 10 minutes per lemma (15 for the search aid). Left open:
- generic model, MAC-bound: order B of the search; P2 for Alice with the key ID only and key confirmation (honest, no verdict), which decides whether the transcript hash can go; the final rule with every lemma; the pairs the largest rule leaves open (P2 for Bob and P5 under override and reuse);
- generic model, KDF-bound: P2 for Alice under override and reuse and `P4_same_kid_same_key` under reuse, for the largest and for the final rule;
- the design copies: the cells marked – in Section 5 (Muckle++-style + KC: P2 for Alice and P5 for Alice under reuse, `P4_same_kid_same_key` under override and reuse; Hövelmanns et al. + KC: P2 for Bob and P5 for Bob under override and reuse, P5 for Alice under reuse; Muckle#: P2 for Bob under override and reuse, with binding on and off); and P1 and P3 of the three KC copies, which their plans leave to the Mac.

On the Mac, between E1 sessions and on AC power (each run up to its plan's limit; the commands resume):

```bash
cd ~/Projects/binding-matters && caffeinate -dimsu bash tamarin/run_s8_designs.sh
```

```bash
cd ~/Projects/binding-matters && RQ3_LIMIT=14400 caffeinate -dimsu python3 tamarin/rq3_search.py search mac
```

The second command reruns the MAC-bound search with the methodology's 4 h per lemma (runs already in `tamarin/results/rq3-mac/` are not repeated).
<!-- AI-END A-036 -->
