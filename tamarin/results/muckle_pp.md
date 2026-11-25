<!-- AI-BEGIN A-030 -->
# Muckle++-style on the ETSI 014 oracle (S5, Steps 25–26)

Model: `tamarin/models/muckle_pp.spthy` (SHA-256 ff2b76ec60d3…), on the shared oracle `tamarin/models/oracle.splib`. Plans: `tamarin/plans/muckle_pp.txt` (one line per run with the methodology's limits; the Mac uses it) and `tamarin/plans/muckle_pp-triage.txt` (the same runs with the cloud triage limits). Runner: `tamarin/prove.py`. Tamarin 1.12.0, Maude 3.5.1. Paper: Garms, Paraïso, Hanley, Khalid, Rafferty, Grant, Newman, Shields, Cid and O'Neill, *Experimental Integration of Quantum Key Distribution and Post-Quantum Cryptography in a Hybrid Quantum-Safe Cryptosystem*, Adv. Quantum Technol. 7 (2024) 2300304: Fig. 2 (p. 4) and Section 2.1. Adaptation: `bench/protocols/muckle_pp.py` and `bench/protocols/DESIGNS.md`, Section 5.2.

"Muckle++-style" is our adaptation of Muckle++ to ETSI 014 (limitation L9): the QKD key comes from a key server with a key ID that travels in the handshake, and the QPRF and IMAC use no QKD key material. Every result here describes the adaptation, not Toshiba's system. Its published key handling is "index only" (binding off, `-D=BIND_OFF`): the key ID only selects the key. Binding on (no flag) is our extension: the key ID and both SAE IDs go into the k2 input.

All results are symbolic: Dolev–Yao, under A1–A5 and the modelling choices in Section 6. "Verified" means Tamarin found no attack in that model; it is not a computational proof.

**Status of these results.** This is the cloud triage of 25 Nov 2026 (2 vCPUs, about 6 GB of memory, Tamarin's heap capped at 5.4 GB). Each run had a triage limit: 5 min for `executable`, P2 and the lemmas whose counterexample a guided trace lemma already gives; 10 min for P1, P3 and the guided lemmas; 15 min for the other P4 and P5 runs. The methodology gives each lemma 4 h, and P4 and P5 8 h; the Mac run in Section 9 does that. Until it has run, "inconclusive" means "no verdict within the triage limit". Between about 05:25 and 06:20 UTC, short checks of the next two models ran beside the triage at the lowest CPU priority, so the published runs of that hour (from the honest P1 runs to the reuse P2 runs) may be somewhat slower than they would be alone.

## Verdict

- **Step 25.** The model follows Fig. 2's pre-shared-key branch message by message, with the adaptation's changes (QPRF = PRF; one QKD key from an ETSI 014 key server, its key ID sent next to (m0, τ0); first session only) and two details from the implementation (the receiver checks the header; one PSK per pair of SAEs). Section 5.
- **The key ID can be swapped without anyone noticing, in every setting and with either binding (2.1).** τ0 does not cover the key ID and there is no key confirmation, so the attacker can hand Bob another session's key ID. Both sides accept, with different keys. This falsifies `P4_same_kid_same_key` (one key ID, two keys) and P2 for Alice. No key leaks.
- **P2 for Bob fails in every setting (2.2)**, as in any two-message protocol: Bob accepts when he sends m1. Not an attack; the paper claims no explicit agreement.
- **Published key handling (index only): one QKD key under two key IDs (2.3).** Under override and reuse, the swap gives a Bob session that is not Alice's partner the same session key as hers, and revealing it gives Alice's key. This falsifies `P4_same_key_same_kid`, P5 for both roles, and, through the same trace, P1 and P3 for both roles. In the honest and leak settings all of these are verified.
- **The hybrid combination itself holds where it was tested without key confusion.** P1 and P3 are verified in the honest and leak settings (index only and binding on) and under override with binding on: the session key stays secret unless the QKD key is broken and either the PSK is revealed or both the X25519 and the ML-KEM secrets are. Under reuse with binding on, P1 and P3 are verified for Bob; for Alice they got no verdict within 10 minutes.
- **Binding on (our extension)** verifies `P4_same_key_same_kid` and P5 in all four settings, and under override and reuse together `P4_same_key_same_kid` and P5 for Bob (P5 for Alice: no verdict within 15 minutes). It does not fix 2.1: `P4_same_kid_same_key` and P2 still fail, because nothing checks that both sides used the same key ID before they accept.
- **H1 (Section 3).** For the index-only design H1 is supported: P4 and P5 lemmas are falsified with traces.
- **Disclosure (Section 4).** Not triggered: every trace concerns our ETSI 014 adaptation; Fig. 2 has no key ID on the wire.
- **RQ2 and H2** are about Hövelmanns et al. (`hovelmanns.md`, Section 3) and are not repeated here.

## 1. Results (cloud triage)

### 1.1 Summary

V = verified; F = falsified (Tamarin found a counterexample); – = no verdict within the triage limit; F* = falsified by a trace that another run found and that is also a trace of this configuration. Each oracle setting only adds rules to the honest model, so a trace found in a weaker setting is also a trace in a stronger one, and the reveal flags (LTK, KEMREV, DHREV) only add rules too. The F* entries come from: the honest-setting counterexamples to `P4_same_kid_same_key` (2.1; one for each binding) for that lemma under override and reuse, and the guided `swap_same_key_alice_trace` under reuse (2.3) for P5, P1 and P3 for Alice there. Each lemma ran in the corruption setting it needs: P1 and P3 with PSK, KEM-secret and X25519-secret reveals, P2 with PSK reveals, P4 and P5 with session-key reveals only.

**Published key handling (index only, binding off)**

| Property | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy, Alice / Bob | V / V | V / V | F / F | F* / F |
| P2 agreement, Alice / Bob | F / F | F / F | F / F | F / F |
| P3 forward secrecy, Alice / Bob | V / V | V / V | F / F | F* / F |
| P4 same key ⇒ same kID | V | V | F | F |
| P4 same kID ⇒ same key | F | F | F* | F* |
| P5 no dependent keys, Alice / Bob | V / V | V / V | F / F | F* / F |

**Binding on (our extension)**

| Property | Honest | Leak | Override | Reuse | Override + reuse |
|---|---|---|---|---|---|
| P1 secrecy, Alice / Bob | V / V | V / V | V / V | – / V | not run |
| P2 agreement, Alice / Bob | F / F | F / F | F / F | F / F | not run |
| P3 forward secrecy, Alice / Bob | V / V | V / V | V / V | – / V | not run |
| P4 same key ⇒ same kID | V | V | V | V | V |
| P4 same kID ⇒ same key | F | F | F* | F* | not run |
| P5 no dependent keys, Alice / Bob | V / V | V / V | V / V | V / V | – / V |

### 1.2 All runs

Generated by `python3 tamarin/tables.py muckle_pp` from `tamarin/results/verdicts.csv` (latest run of each configuration). Each cell gives the verdict, Tamarin's proof steps, wall time and peak memory. For exists-trace lemmas, "trace exists" means Tamarin found the trace the lemma asks for. "published" is index only (the runs carry `-D=BIND_OFF`); "bind_on" is our extension.

**published** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE |
|---|---|---|---|---|---|
| `executable` | - | verified (12 steps; 4 s; 112 MB) | verified (12 steps; 6 s; 113 MB) | verified (12 steps; 10 s; 155 MB) | verified (12 steps; 17 s; 220 MB) |
| `P1_secrecy_alice` | LTK, KEMREV, DHREV | verified (874 steps; 57 s; 785 MB) | verified (1086 steps; 78 s; 1,057 MB) | falsified (14 steps; 392 s; 2,985 MB) | inconclusive (time; 10 min; 3,352 MB) |
| `P1_secrecy_bob` | LTK, KEMREV, DHREV | verified (186 steps; 10 s; 203 MB) | verified (316 steps; 20 s; 320 MB) | falsified (15 steps; 39 s; 544 MB) | falsified (14 steps; 103 s; 1,653 MB) |
| `P2_agreement_alice` | LTK | falsified (12 steps; 6 s; 209 MB) | falsified (12 steps; 9 s; 204 MB) | falsified (12 steps; 35 s; 730 MB) | falsified (12 steps; 244 s; 1,948 MB) |
| `P2_agreement_bob` | LTK | falsified (9 steps; 3 s; 109 MB) | falsified (9 steps; 5 s; 107 MB) | falsified (9 steps; 16 s; 267 MB) | falsified (9 steps; 94 s; 599 MB) |
| `P3_forward_secrecy_alice` | LTK, KEMREV, DHREV | verified (874 steps; 59 s; 807 MB) | verified (1086 steps; 78 s; 1,116 MB) | falsified (14 steps; 394 s; 2,972 MB) | inconclusive (time; 10 min; 4,246 MB) |
| `P3_forward_secrecy_bob` | LTK, KEMREV, DHREV | verified (186 steps; 9 s; 204 MB) | verified (316 steps; 21 s; 333 MB) | falsified (15 steps; 40 s; 552 MB) | falsified (14 steps; 102 s; 1,668 MB) |
| `P4_same_key_same_kid` | - | verified (10 steps; 1 s; 83 MB) | verified (10 steps; 3 s; 85 MB) | falsified (12 steps; 16 s; 187 MB) | falsified (12 steps; 74 s; 420 MB) |
| `P4_same_kid_same_key` | - | falsified (18 steps; 38 s; 645 MB) | falsified (18 steps; 48 s; 650 MB) | inconclusive (time; 300 s; 3,493 MB) | inconclusive (time; 300 s; 3,098 MB) |
| `P5_dependent_key_alice` | - | verified (212 steps; 10 s; 225 MB) | verified (236 steps; 15 s; 232 MB) | falsified (12 steps; 95 s; 1,035 MB) | inconclusive (time; 300 s; 1,787 MB) |
| `P5_dependent_key_bob` | - | verified (62 steps; 3 s; 116 MB) | verified (86 steps; 6 s; 123 MB) | falsified (13 steps; 13 s; 316 MB) | falsified (13 steps; 66 s; 745 MB) |
| `kid_swap_trace` | - | trace exists (20 steps; 13 s; 199 MB) |  |  |  |
| `swap_same_key_alice_trace` | - |  |  | trace exists (14 steps; 13 s; 218 MB) | trace exists (14 steps; 55 s; 530 MB) |
| `swap_same_key_bob_trace` | - |  |  | trace exists (14 steps; 13 s; 213 MB) | trace exists (14 steps; 57 s; 524 MB) |

**bind_on** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE | OVERRIDE+REUSE |
|---|---|---|---|---|---|---|
| `executable` | - | verified (12 steps; 4 s; 113 MB) | verified (12 steps; 4 s; 113 MB) | verified (12 steps; 8 s; 156 MB) | verified (12 steps; 12 s; 225 MB) |  |
| `P1_secrecy_alice` | LTK, KEMREV, DHREV | verified (874 steps; 56 s; 805 MB) | verified (1086 steps; 75 s; 1,094 MB) | verified (4394 steps; 516 s; 4,246 MB) | inconclusive (time; 10 min; 4,332 MB) |  |
| `P1_secrecy_bob` | LTK, KEMREV, DHREV | verified (186 steps; 9 s; 205 MB) | verified (316 steps; 20 s; 327 MB) | verified (858 steps; 102 s; 871 MB) | verified (1488 steps; 232 s; 1,427 MB) |  |
| `P2_agreement_alice` | LTK | falsified (12 steps; 6 s; 211 MB) | falsified (12 steps; 7 s; 210 MB) | falsified (12 steps; 37 s; 746 MB) | falsified (12 steps; 169 s; 1,991 MB) |  |
| `P2_agreement_bob` | LTK | falsified (9 steps; 3 s; 106 MB) | falsified (9 steps; 4 s; 109 MB) | falsified (9 steps; 17 s; 264 MB) | falsified (9 steps; 80 s; 598 MB) |  |
| `P3_forward_secrecy_alice` | LTK, KEMREV, DHREV | verified (874 steps; 56 s; 832 MB) | verified (1086 steps; 78 s; 1,143 MB) | verified (4394 steps; 511 s; 4,332 MB) | inconclusive (time; 10 min; 4,280 MB) |  |
| `P3_forward_secrecy_bob` | LTK, KEMREV, DHREV | verified (186 steps; 9 s; 204 MB) | verified (316 steps; 20 s; 333 MB) | verified (858 steps; 102 s; 893 MB) | verified (1488 steps; 243 s; 1,440 MB) |  |
| `P4_same_key_same_kid` | - | verified (2 steps; 0 s; 38 MB) | verified (2 steps; 0 s; 39 MB) | verified (2 steps; 0 s; 38 MB) | verified (2 steps; 0 s; 38 MB) | verified (2 steps; 0 s; 38 MB) |
| `P4_same_kid_same_key` | - | falsified (18 steps; 42 s; 661 MB) | falsified (18 steps; 43 s; 657 MB) | inconclusive (time; 300 s; 3,900 MB) | inconclusive (time; 300 s; 3,605 MB) |  |
| `P5_dependent_key_alice` | - | verified (212 steps; 11 s; 229 MB) | verified (236 steps; 14 s; 235 MB) | verified (1228 steps; 108 s; 996 MB) | verified (3470 steps; 544 s; 2,772 MB) | inconclusive (time; 15 min; 4,446 MB) |
| `P5_dependent_key_bob` | - | verified (62 steps; 3 s; 117 MB) | verified (86 steps; 5 s; 126 MB) | verified (266 steps; 22 s; 281 MB) | verified (496 steps; 51 s; 545 MB) | verified (988 steps; 170 s; 913 MB) |
| `kid_swap_trace` | - | trace exists (20 steps; 15 s; 210 MB) |  |  |  |  |

Raw outputs, `.dot` graphs and `.json` traces are in `tamarin/results/muckle_pp-cloud/` (`runs.csv` holds every run, all on the model file with SHA-256 ff2b76ec60d3…; `wellformed.csv` the well-formedness checks, all passed). The traces in Section 2 are drawn as SVG in `tamarin/results/muckle_pp-traces/`.

## 2. Falsified lemmas and traces, in plain words

Three kinds of trace, explained once each below; the other falsified runs repeat one of them (the run each falsified lemma comes from is in Section 1.2, and `python3 tamarin/trace_steps.py <trace.json>` lists the steps of any of them). The traces are drawn in `tamarin/results/muckle_pp-traces/`. Every trace is on our ETSI 014 adaptation; Fig. 2 has no key ID on the wire.

### 2.1 The key-ID swap with an honest key server: one key ID, two different keys (every setting, binding on and off)

Trace: `honest__kid_swap_trace` (guided, 20 steps, 13 s). Configuration: published key handling (binding off), honest key server, no reveal.

1. Alice and Bob share a PSK.
2. Alice starts two sessions with Bob, S1 and S2. For each, her key server gives her a fresh QKD key and its key ID: (kID1, q1) and (kID2, q2).
3. S1 sends (m0, τ0, kID1) and S2 sends (m0', τ0', kID2). τ0 covers m0 only, so the key ID next to it is not protected.
4. Mallory swaps the key IDs: Bob's session T1 gets (m0, τ0, kID2) and Bob's session T2 gets (m0', τ0', kID1). τ0 still verifies in both.
5. T1 fetches the key for kID2 and gets q2; T2 fetches kID1 and gets q1. The key server's checks pass: each key ID was issued for the pair (Alice, Bob) and has not been fetched yet.
6. T1 answers S1's m0 with m1; T2 answers S2's m0'. Both accept.
7. S1 receives T1's m1. τ1 verifies (it covers m1 only) and the KEM ciphertext is for her key, so she accepts with kID1 and a key derived from q1.

Result: T1 holds S1's messages but key q2 and kID2; S1 holds q1 and kID1. With no key confirmation, nobody notices: S1 and T1 hold different session keys. And T2 holds kID1, the same key ID as S1, with a different key. That falsifies `P4_same_kid_same_key` (S1 and T2) and `P2_agreement_alice` (no Bob session has S1's transcript and key).

Tamarin also finds these counterexamples on its own: `P4_same_kid_same_key` in 18 steps (with three Alice sessions: the Bob session that answers the first gets the second one's key ID, and the first one's key ID goes to a Bob session that answers the third) and `P2_agreement_alice` in 12 steps (one Bob session answers Alice's session with the key ID of a second Alice session, which then never finishes). An honest-setting trace is a trace in every setting, because each oracle setting only adds rules; so both lemmas fail in all four settings (marked F* where the triage run itself got no verdict).

What the attacker does not get: any session key. Secrecy holds (P1, P5 verified in this setting).

Capability needed: the network only. Inside or outside the paper: outside, since the paper has no key ID on the wire and claims no explicit agreement. Why binding on does not help here: binding on puts kID1 into S1's k2 and kID2 into T1's, which makes their keys differ even more; it does not make anyone check that both sides used the same key ID. Only covering the key ID with τ0, or key confirmation, would stop the swap from going unnoticed (H3).

### 2.2 `P2_agreement_bob`: Bob accepts before Alice can (every setting)

Trace: `honest_ltk__P2_agreement_bob` (9 steps).

1. Alice and Bob share a PSK. An Alice session gets a key and sends (m0, τ0, kID).
2. A Bob session receives it, fetches the key, sends m1 and τ1, and accepts.
3. Mallory drops m1. Alice never accepts.

Bob has accepted, but no Alice session has his transcript. This is the same situation as P2 for Bob in Hövelmanns et al. (hovelmanns.md, 2.1): in a two-message protocol the responder accepts when it sends its only message. It is not an attack: Mallory learns nothing, and `P1_secrecy_bob` is verified in the honest and leak settings. It is the case behind H3: only a confirmation message from Alice would give Bob agreement.

### 2.3 Index only, under override and reuse: one QKD key under two key IDs (P4, P5, and P1 and P3 through them)

**Override,** `override__swap_same_key_alice_trace` (guided, 14 steps, 13 s):
1. Alice starts two sessions with Bob, S1 and S2, and each asks the key server for a key.
2. Mallory overrides both keys at issue (QKD-OVERRIDE). S1, the master, gets a key q of Mallory's choice under kID1. For kID2, the key server will give the slave the same q.
3. S1 sends (m0, τ0, kID1). Mallory replaces kID1 by kID2 on the way to Bob's session T1.
4. T1 fetches kID2 and gets q, the same key as S1's. It answers with m1, τ1 and accepts.
5. Mallory reveals T1's session key. T1 is not S1's partner: its transcript has kID2, S1's has kID1.
6. S1 receives T1's m1 and accepts. Her key is derived from q, m0 and m1, exactly as T1's: the key ID is not in the derivation. So the key Mallory revealed in step 5 is S1's key.

**Reuse,** `reuse__swap_same_key_alice_trace` (guided, 14 steps, 55 s): the same trace, except that step 2 is the key server handing out S1's honest key q again, under a new key ID kID2, for S2 (key reuse, issue form). Mallory needs no key of her own.

What fails: `P4_same_key_same_kid` (S1 and T1: one key, two key IDs), `P5_dependent_key_alice` (S1's key leaks through a non-partner) and, with the reveal moved to S1, `P5_dependent_key_bob` (`swap_same_key_bob_trace`). Tamarin finds most of these on its own too (Section 1.2). In the P1 and P3 configurations the attacker can also reveal session keys, so the same trace falsifies `P1_secrecy_alice/bob` and `P3_forward_secrecy_alice/bob` under override, and for Bob under reuse (14 or 15 steps, found by Tamarin directly; for Alice under reuse the guided trace settles them): the hybrid combination is not broken, the key simply sits in a second session that is not Alice's partner.

Capability: QKD-OVERRIDE (whole keys) or key reuse by the key server, a key-ID swap on the network and one session-key reveal. Inside or outside the paper: not applicable, since this is our adaptation's key-ID handling. This is the "same key, different key IDs" outcome of the S3 test table (DESIGNS.md, Section 6), now as a Tamarin trace.

**Why binding on prevents it.** With the key ID and both SAE IDs in k2, T1 derives its key with kID2 and S1 with kID1, so the two keys differ even though q is the same; there is no second session holding S1's key. Tamarin confirms this: with binding on, `P4_same_key_same_kid` and P5 are verified under override and under reuse, and P1 and P3 under override (Section 1.1).

## 3. H1 for this design

H1 predicts that the index-only design violates P4 or P5 in at least one oracle setting. Its decision rule counts a design as "violating" when it has at least one falsified P4 or P5 lemma with a trace.

- **Published key handling (index only).** `P4_same_kid_same_key` is falsified in the honest setting with a trace (2.1), and `P4_same_key_same_kid` and P5 are falsified under override and reuse with traces (2.3). So **the Muckle++-style part of H1 is supported**. H1 as a whole also needs Muckle# (S5, next) and the bound designs.
- **Binding on (our extension, not part of H1).** With the key ID and both SAE IDs in k2, `P4_same_key_same_kid` and P5 are verified in all four settings (Section 1.1), but `P4_same_kid_same_key` still fails, by the swap of 2.1. Under H1's decision rule this variant would count as violating P4. It is our extension, not one of the four published designs, so it does not enter H1; it matters for S8: putting the key ID into the key derivation fixes P5 and the first half of P4, not the second.
- **P1–P3 are outside the decision rule.** They are reported in Section 1. P2 fails for both roles in every setting and with either binding (2.1, 2.2). This bears on H3, which S8 tests: here, binding the key ID in the key derivation gives no agreement without key confirmation.

## 4. Disclosure plan

The plan (methodology, Section 8) starts when Track A finds an attack on the published protocol that works inside the authors' own assumptions. No trace here does:

| Trace | On the published protocol? | Inside the paper's assumptions and claims? |
|---|---|---|
| Key-ID swap, honest key server (2.1) | No: on our ETSI 014 adaptation. Fig. 2 has no key ID on the wire (the index into the QKD key array is implicit) | Not applicable. Secrecy is not broken; the paper claims no explicit agreement |
| P2 for Bob (2.2) | Same messages as Fig. 2 | Outside its claims: Bob accepts when he sends m1, and the paper claims key indistinguishability, not explicit agreement |
| One QKD key under two key IDs (2.3) | No: our adaptation, and it needs a key server that overrides or reuses keys | Not applicable |

So the disclosure plan is not triggered. The write-up still goes to the authors before anything is published (methodology, Section 8), with the traces worded as properties of an ETSI 014 adaptation, not of Muckle++.

## 5. Step 25: the model against Fig. 2, message by message

| Fig. 2 (PSK branch) | Paper | Model | Difference | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| KEM key pair generation | (cpk_A, csk_A) ← KEM.KeyGen; (qpk_A, qsk_A) ← PQ-KEM.KeyGen | `A_2`: cpk_A = 'g'^~x (X25519 as Diffie–Hellman), qpk_A = pk(~qa) | None in the messages; KEMs as in choices 2–3 | See choices 2–3 | No |
| Message 0 | m0 ← (header_A, qpk_A, cpk_A); mkey_A ← QPRF(QPRF(SecState, PSK), label_A); τ0 ← IMAC(mkey_A, m0); σ0, σ0' ← 0 | `A_2`: m0 = <<'kems', A>, qpk_A, cpk_A>, τ0 = imac(prf(prf('0', psk), 'labelA'), m0); sends (m0, τ0, kID) | QPRF = PRF, IMAC without QKD key material (choice 1). The zero signatures are left out. **The key ID is sent next to (m0, τ0), in no MAC input** (adaptation, DESIGNS.md 5.2 item 3) | Choice 1: yes, see there | The key ID on the wire is what 2.1 and 2.3 use; that is the point of the index-only design, not an artefact |
| QKD key | qkm[ind]: a shared array, ind implicit | `A_1`/`A_2`: Get key (Alice is the master SAE); `B_1`/`B_2`: Get key with key IDs | ETSI 014 key delivery instead of a shared array (L9) | No | Yes, by design: the key ID can now be swapped (2.1) |
| Message 0 verification | Check τ0 = IMAC(mkey_A, m0) | `B_1`: pattern match on τ0, and the header must name Bob's intended peer | The header check is the implementation's (choice 5) | No | No: it only removes reflection traces |
| KEM encapsulation | (cpk_B, k) ← KEM.Encaps(cpk_A); (qpk_B, qsk) ← PQ-KEM.KeyGen(qpk_A) | `B_2`: cpk_B = 'g'^~y, k = cpk_A^~y; qpk_B = aenc(~r, qpk_A), qsk = kemkey(~r, qpk_A) | Fig. 2 writes PQ-KEM.KeyGen(qpk_A) for the encapsulation; Encaps is meant (it outputs a ciphertext and a key) | No | No |
| Message 1 | m1 ← (header_B, qpk_B, cpk_B); mkey_B ← QPRF(QPRF(SecState, PSK), label_B); τ1 ← IMAC(mkey_B, m1) | `B_2`, as for message 0 | As for message 0. Bob fetches the QKD key before his KEM work here (after it in `muckle_pp.py`); nothing is sent in between | No | No |
| Message 1 verification | Check τ1 = IMAC(mkey_B, m1) | `A_3`: pattern match on τ1; header must name Bob | As for message 0 | No | No |
| KEM decapsulation | k ← KEM.Decaps(csk_A, cpk_B); qsk ← PQ-KEM.Decaps(qsk_A, qpk_B) | `A_3`: k = cpk_B^~x; qpk_B must be aenc(r, pk(~qa)) | A ciphertext for another public key ends the session (choice 3) | Unlikely | No |
| KDF | ck ← PRF(k, label_ck); qk ← PRF(qsk, label_qk); k0 ← PRF(qk, m0‖m1); k1 ← PRF(ck, k0); k2 ← QPRF(qkm[ind], k1); k3 ← QPRF(SecState, k2); SecState', sk_A, sk_B ← QPRF(k3, m0‖m1‖ctr) | `B_2`, `A_3`: the same chain with prf; k2 = prf(q, k1) with -D=BIND_OFF, prf(q, <k1, kID, A, B>) without it; session key = prf(k3, <m0, m1, '0'>) | Binding on is our extension. SecState' and ctr + 1 are not kept (choice 6) | No | No |
| Acceptance | Bob after sending m1; Alice after τ1 and decapsulation | `B_Accept` in `B_2`, `A_Accept` in `A_3` | None | No | No |

Fields left out: the zero signatures σ0, σ0', σ1, σ1' of the PSK branch. Key-derivation inputs that differ: none for binding off; binding on adds the key ID and both SAE IDs to k2. Authentication weakened or strengthened: weakened against the paper, since the MACs use no QKD key material (choice 1). Assumptions added: A1–A5, one PSK per pair of SAEs, no SAE talks to itself, the ETSI 014 oracle of S1.

## 6. Modelling choices

| # | Paper element | Model element | Simplification | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| 1 | QPRF (HKDF with QKD key material XORed in) and IMAC (Poly1305-AES with QKD key material), Table 1 and Notes S1, S4 | prf/2 and imac/2, free functions; one QKD key per handshake, in k2 only | As the adaptation (DESIGNS.md 5.2, items 1–2): no QKD key material in the MACs or the other PRFs | No attack on the adaptation is hidden. For the paper's design it is the other way round: with QKD key material in the IMAC, forging τ0 or τ1 would also need the QKD key, so P1–P3's PSK exceptions and P2's would need QKD broken as well | Yes, for the paper's design only: an attacker with the PSK alone can make Alice or Bob accept here. Every lemma lists the PSK reveal as an exception, so no trace here uses it |
| 2 | KEM (X25519 in the implementation) | Diffie–Hellman, 'g'^x | Exact for X25519 symbolically | No | No |
| 3 | PQ-KEM (Kyber in the paper, ML-KEM-768 in the implementation) | aenc(r, qpk), key kemkey(r, qpk) | KEM keys depend on the public key; a bad ciphertext ends the session (implicit rejection would give a key nobody shares) | As in hovelmanns.md, choice 1: attacks that need a KEM whose key ignores the public key. None is known to matter here: qpk_A and the ciphertext are both in m0‖m1, which k0 hashes | No |
| 4 | PSK ("combines the pre-shared keys of both parties", p. 3) | One fresh PSK per unordered pair of SAEs, for both directions (`framework.py` does the same); restrictions `OnePSKPerPair` and `NoSelfPSK` | No SAE runs a handshake with itself, as in every benchmark run | Reflection attacks on one SAE talking to itself. Two sessions of one pair in opposite roles are still modelled | No |
| 5 | Header (KEM types and the sender's identifier, p. 3) | <'kems', sender>; the receiver checks that it names its intended peer, as `muckle_pp.py` does | Fig. 2 does not show the check | Yes: without the check, a session's own m0 could be reflected to a session of the same SAE in the other role (both use one PSK). Not tested | No |
| 6 | SecState and ctr chain sessions (post-compromise security, p. 3) | Every handshake is a first session: SecState = '0', ctr = '0'; the next state is not kept | As the adaptation (5.2, item 5) | Yes: attacks across sessions that use the chained state, and post-compromise security, are not modelled. With the chained state the paper's design would also stop replays of m0 across sessions | No |
| 7 | QKD oracle | `oracle.splib` (S1): ETSI 014 delivery, one attacker power at a time | See `oracle-mismatch.md` | Combined powers other than `override_reuse_on` | Multi-tenancy and leak-after-delivery (rows 6, 7): no trace here uses either |
| 8 | Adversary of the HAKE framework (Notes S2–S3, not available to me) | Network; RevealKey; RevealPSK (-D=LTK); RevealDH, RevealKEM (-D=DHREV, -D=KEMREV: Alice's csk_A and qsk_A, Bob's exponent and qsk) | No other state reveal | Attacks that need other state | No |
| 9 | Security notion: key indistinguishability with partnering (HAKE) | P1–P5 as trace properties; partners = intended peers, different roles, same transcript (m0, τ0, kID, m1, τ1) | Symbolic secrecy; P2 asks for explicit agreement, which the paper does not claim | Yes: attacks on indistinguishability only | For P2 only |
| 10 | Parties, sessions | Any number of parties and sessions (A5) | | No | No |

Combinations of the attacker's powers are used one oracle setting at a time, plus `override_reuse_on` for P4 and P5 with binding on.

## 7. The lemmas against the paper's claims (Step 25)

The paper claims, for its HAKE framework with proofs in Notes S2–S3 (Supporting Information, not available to me): the key exchange "remains secure, provided at least any one of three ingredients: QKD, classical key exchange and quantum resistant key exchange, remains secure"; post-compromise security through SecState; and forward security (p. 3). It claims no explicit authentication or key confirmation.

| Lemma | Paper | Same, stronger or weaker? |
|---|---|---|
| `executable` | Correctness | Weaker: one honest run exists |
| P1 `P1_secrecy_alice/bob` | Claim 1 (any one ingredient secure) | Close for the adaptation: the key is secret unless the QKD key is broken AND either the PSK is revealed or both the X25519 and the ML-KEM secrets are broken. Stronger than the methodology's general wording, which lets a long-term-key reveal alone excuse a session; here the PSK alone is not enough, because k2 still needs the QKD key |
| P2 `P2_agreement_alice/bob` | Not claimed | Stronger than the paper for both sides |
| P3 `P3_forward_secrecy_alice/bob` | Claim 3 (forward security) | As P1, with a PSK revealed after the session accepted no longer an excuse |
| — | Claim 2 (post-compromise security) | Not tested: every session is a first session (choice 6) |
| P4 `P4_same_key_same_kid`, `P4_same_kid_same_key` | No counterpart (the paper has no key ID on the wire) | Our own property |
| P5 `P5_dependent_key_alice/bob` | Implied by key indistinguishability with partnering, if REVEAL is allowed on non-partners | Same idea; session-key reveals only, partners by transcript including the key ID |

The guided lemmas (`kid_swap_trace`, `swap_same_key_alice_trace`, `swap_same_key_bob_trace`) are search aids: each describes a trace that one of the lemmas above can only fail by, so that a trace Tamarin finds quickly also settles the lemma (Section 1).

## 8. Lemmas without a verdict, and what was tried

Every inconclusive run of the published key handling is settled by a trace from another run (F* in Section 1.1): `P4_same_kid_same_key` under override and reuse by the honest-setting counterexample, and P5, P1 and P3 for Alice under reuse by `swap_same_key_alice_trace`. With binding on, `P4_same_kid_same_key` under override and reuse is settled the same way (the `honest_on` counterexample). Open after the triage: P1 and P3 for Alice under reuse with binding on (10 minutes each, 4.3 GB at the limit), and P5 for Alice under override and reuse together with binding on (15 minutes, 4.4 GB). The Mac's runs (4 h for P1 and P3, 8 h for P5) decide them; the verified Bob cells and the verified override cells point to verified.

Aids used while building the model, before the triage (methodology, Section 3):
1. **Sources.** Tamarin reports no partial deconstructions for this model, so a sources lemma or `--auto-sources` has nothing to fix.
2. **Self-sessions.** In a first version an SAE could hold a PSK with itself. `P4_same_kid_same_key` then got no verdict within 5 minutes in the honest setting (with depth-first search, breadth-first search and the C heuristic alike), and the first counterexample Tamarin found for `P4_same_key_same_kid` under override was a run of one SAE with itself, which no benchmark run has. The restriction `NoSelfPSK` (choice 4) was added before the triage; with it, the honest-setting counterexample to `P4_same_kid_same_key` takes 38 s.
3. **Guided trace lemmas** (exists-trace, Section 7): written for the traces that the all-traces searches did not find quickly in first tests (the swap of 2.1, and the same-key traces of 2.3), so that each falsified lemma has a trace within the triage. They are aids, not properties.
4. **Heap cap** (`--heap 5400m`), as for Hövelmanns et al.

## 9. Rerun on the Mac

The cloud results are a triage. The Mac run gives every lemma its full limit (4 h; 8 h for P4 and P5), with the same 5.4 GB heap cap. One script runs the final proofs of all four designs that have a cloud triage (`tamarin/run_final.sh`): first, in every design, the runs that reached a verdict in the cloud, quickest first; then the remaining runs of every design, each up to its full limit (P4, P5 and P2 first, the published protocol before its variants).

```bash
cd ~/Projects/binding-matters && caffeinate -dimsu bash tamarin/run_final.sh
```

- **Stop and resume.** Stop it with Ctrl-C at any time; the same command resumes (`--skip-done` skips every run already in a design's `tamarin/results/<design>-mac/runs.csv` for its model file).
- **For this design**, the first pass is the 87 runs that reached a verdict in the cloud (about 1 h 37 min there); the second pass is the 10 runs without one (Section 8), up to 64 h if each used its full limit.
- **On AC power, between E1 sessions only**, so that it never runs during a benchmark session.
<!-- AI-END A-030 -->
