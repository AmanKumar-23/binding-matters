<!-- AI-BEGIN A-032 -->
# Muckle# on the ETSI 014 oracle (S5, Steps 25–26)

Model: `tamarin/models/muckle_sharp.spthy` (SHA-256 727713d37628…), on the shared oracle `tamarin/models/oracle.splib`. Plans: `tamarin/plans/muckle_sharp.txt` (methodology limits; the Mac uses it) and `tamarin/plans/muckle_sharp-triage.txt` (the same runs with the cloud triage limits). Runner: `tamarin/prove.py`. Tamarin 1.12.0, Maude 3.5.1. Paper: Battarbee, Striecks, Perret, Ramacher and Verhaeghe, *Quantum-safe hybrid key exchanges with KEM-based authentication*, EPJ Quantum Technology 12 (2025) 128: Fig. 1 (p. 13), Tables 1–2 (p. 12), Theorem 1 and the cleanness predicate (pp. 15–16), and the key-ID paragraph of Section 4 (p. 23). Implementation: `bench/protocols/muckle_sharp.py` and `bench/protocols/DESIGNS.md`, Section 5.1.

The published key handling is binding off (`-D=BIND_OFF`): the key ID travels next to m1, in no hash, KDF or MAC input. Where exactly the authors put it is open (DESIGNS.md 5.1, item 1): Section 4 says only that the ID "needs to be included in the initial message". Binding on (no flag, "Muckle#+B") is our extension: the key ID and both SAE IDs in the k2 input.

All results are symbolic: Dolev–Yao, under A1–A5 and the modelling choices in Section 6. "Verified" means Tamarin found no attack in that model; it is not a computational proof.

**Status of these results.** This is the cloud triage of 25 Nov 2026 (2 vCPUs, about 6 GB of memory, Tamarin's heap capped at 5.4 GB), with these limits per run: 5 min for `executable`, P1, P2 and P3, 10 min for P4 and P5, and 10 or 15 min for the guided lemmas (shorter than for the other designs, because this model is larger and slower: `executable` alone takes about a minute). The methodology gives each lemma 4 h, and P4 and P5 8 h; the Mac run in Section 9 does that. Until it has run, "inconclusive" means "no verdict within the triage limit". The triage ran in parts on 25 Nov, each resuming where the last stopped; no other Tamarin run shared the machine with it.

## Verdict

- **Step 25.** The model follows Fig. 1 message by message (m1 to m8, the whole key schedule, the certificate checks and the MAC exchange), with the key ID carried as Section 4 describes (Section 5). Two choices make it tractable for Tamarin: the classical KEM is a generic KEM (as in Fig. 1), and the transcript hashes take the plaintexts of m3–m8 (Section 6, choices 1–2).
- **Published key handling (key ID next to m1, in no input): one QKD key under two key IDs (2.2).** Under override and reuse, Mallory swaps the key ID on the way to Bob, the key server gives both sides the same key, and the two sessions run the whole protocol, key confirmation included, to the same session key under different key IDs. Revealing the Bob session's key gives Alice's. This falsifies `P4_same_key_same_kid` and P5 for both roles, and, through the same trace, P1, P2 for Alice and P3 (marked F* where the triage run itself had no verdict). In the honest and leak settings `P4_same_key_same_kid` and P5 are verified: with different QKD keys the swapped run stops at m3. Two such swaps that cross (2.3) leave one key ID with two different keys, with no reveal at all: `P4_same_kid_same_key` is falsified under override as well (under reuse the same trace is expected but Tamarin did not find it within 15 minutes).
- **P2 for Bob fails in every setting, with either binding (2.1):** Bob accepts when he sends m8, before Alice receives it. The paper claims that the partner is "live", which P2 asks more than.
- **No verdict within the triage limits** (this model is the largest of the four): P1, P3 and P2 for Alice in the honest and leak settings, and `P4_same_kid_same_key` in the honest and leak settings and under reuse. The Mac's 4 h and 8 h runs decide them (Section 8).
- **Binding on (Muckle#+B, our extension):** `P4_same_key_same_kid` is verified in all four settings and with override and reuse together, P5 for Bob in all of them, and P5 for Alice in the honest and leak settings (no verdict under override and reuse within 10 minutes). The key ID in k2 stops the swaps of Section 2 at m3. P2 for Bob still fails (2.1); P2 for Alice and `P4_same_kid_same_key` got no verdict in any setting, and P1 and P3 were left to the Mac run.
- **H1 (Section 3).** For Muckle# with the key ID outside H1, H1 is supported: P4 and P5 are falsified with traces. This rests on our reading of where the key ID goes (DESIGNS.md 5.1, item 1).
- **Disclosure (Section 4).** Not triggered.

## 1. Results (cloud triage)

### 1.1 Summary

V = verified; F = falsified (Tamarin found a counterexample); – = no verdict within the triage limit; F* = falsified by a trace that another run found and that is also a trace of this configuration (each oracle setting and each reveal flag only adds rules). The F* entries come from the guided traces of 2.2: under override `override__swap_same_key_alice_pinned` and `_bob_pinned`, under reuse `reuse__swap_same_key_alice_reuse_pinned` and `_bob_reuse_pinned`. Each is a run of the whole protocol in which a Bob session holds Alice's key under another key ID; with no long-term-key reveal and a non-partner's key revealed, it falsifies P5, `P4_same_key_same_kid`, P1, P3 and P2 for Alice. The F* entry for `P4_same_kid_same_key` under override comes from the crossed swap of 2.3 (`override__cross_kid_pinned`). Each lemma ran in the corruption setting it needs: P1 and P3 with long-term-key, KEM_pq-secret and KEM_c-secret reveals, P2 with long-term-key reveals, P4 and P5 with session-key reveals only.

**Published key handling (binding off)**

| Property | Honest | Leak | Override | Reuse |
|---|---|---|---|---|
| P1 secrecy, Alice / Bob | – / – | – / – | F* / F* | F* / F* |
| P2 agreement, Alice / Bob | – / F | – / F | F* / F | F* / F |
| P3 forward secrecy, Alice / Bob | – / – | – / – | F* / F* | F* / F* |
| P4 same key ⇒ same kID | V | V | F | F* |
| P4 same kID ⇒ same key | – | – | F* | – |
| P5 no dependent keys, Alice / Bob | V / V | V / V | F* / F | F* / F* |

**Binding on (Muckle#+B, our extension)**

| Property | Honest | Leak | Override | Reuse | Override + reuse |
|---|---|---|---|---|---|
| P1 secrecy, Alice / Bob | Mac | Mac | Mac | Mac | not run |
| P2 agreement, Alice / Bob | – / F | – / F | – / F | – / F | not run |
| P3 forward secrecy, Alice / Bob | Mac | Mac | Mac | Mac | not run |
| P4 same key ⇒ same kID | V | V | V | V | V |
| P4 same kID ⇒ same key | – | – | – | – | not run |
| P5 no dependent keys, Alice / Bob | V / V | V / V | – / V | – / V | – / V |

Mac = not in the cloud triage, only in the Mac plan (Section 9); not run = in neither plan.

### 1.2 All runs

Generated by `python3 tamarin/tables.py muckle_sharp` from `tamarin/results/verdicts.csv` (latest run of each configuration). Each cell gives the verdict, Tamarin's proof steps, wall time and peak memory. "published" is binding off (the runs carry `-D=BIND_OFF`); "bind_on" is Muckle#+B.

**published** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE |
|---|---|---|---|---|---|
| `executable` | - | verified (17 steps; 66 s; 1,418 MB) | verified (17 steps; 74 s; 1,386 MB) | verified (17 steps; 91 s; 1,684 MB) | verified (17 steps; 114 s; 1,925 MB) |
| `P1_secrecy_alice` | LTK, KEMREV, DHREV | inconclusive (time; 300 s; 4,494 MB) | inconclusive (time; 300 s; 4,525 MB) | inconclusive (time; 300 s; 4,492 MB) |  |
| `P1_secrecy_bob` | LTK, KEMREV, DHREV | inconclusive (time; 300 s; 4,523 MB) | inconclusive (time; 300 s; 4,542 MB) |  |  |
| `P2_agreement_alice` | LTK | inconclusive (time; 300 s; 4,524 MB) | inconclusive (time; 300 s; 4,511 MB) | inconclusive (time; 300 s; 5,393 MB) | inconclusive (time; 300 s; 4,549 MB) |
| `P2_agreement_bob` | LTK | falsified (16 steps; 25 s; 755 MB) | falsified (16 steps; 23 s; 763 MB) | falsified (16 steps; 62 s; 1,325 MB) | falsified (16 steps; 160 s; 2,914 MB) |
| `P3_forward_secrecy_alice` | LTK, KEMREV, DHREV | inconclusive (time; 300 s; 4,501 MB) | inconclusive (time; 300 s; 4,491 MB) |  |  |
| `P3_forward_secrecy_bob` | LTK, KEMREV, DHREV | inconclusive (time; 300 s; 4,494 MB) | inconclusive (time; 300 s; 4,491 MB) |  |  |
| `P4_same_key_same_kid` | - | verified (4 steps; 5 s; 383 MB) | verified (4 steps; 5 s; 401 MB) | falsified (17 steps; 177 s; 2,770 MB) | inconclusive (time; 10 min; 4,504 MB) |
| `P4_same_kid_same_key` | - | inconclusive (time; 10 min; 4,537 MB) | inconclusive (time; 10 min; 4,521 MB) | inconclusive (time; 10 min; 4,804 MB) | inconclusive (time; 10 min; 5,837 MB) |
| `P5_dependent_key_alice` | - | verified (483 steps; 289 s; 4,047 MB) | verified (483 steps; 276 s; 4,074 MB) | inconclusive (time; 10 min; 4,973 MB) | inconclusive (time; 10 min; 5,039 MB) |
| `P5_dependent_key_bob` | - | verified (61 steps; 29 s; 938 MB) | verified (61 steps; 28 s; 921 MB) | falsified (18 steps; 364 s; 4,494 MB) | inconclusive (time; 10 min; 4,590 MB) |
| `cross_kid_pinned` | - |  |  | trace exists (32 steps; 143 s; 3,016 MB) |  |
| `cross_kid_reuse_pinned` | - |  |  |  | inconclusive (time; 15 min; 5,808 MB) |
| `swap_same_key_alice_pinned` | - |  |  | trace exists (20 steps; 196 s; 3,391 MB) | inconclusive (time; 10 min; 4,638 MB) |
| `swap_same_key_alice_reuse_pinned` | - |  |  |  | trace exists (25 steps; 463 s; 4,496 MB) |
| `swap_same_key_bob_pinned` | - |  |  | trace exists (20 steps; 201 s; 3,318 MB) | inconclusive (time; 10 min; 4,497 MB) |
| `swap_same_key_bob_reuse_pinned` | - |  |  |  | trace exists (25 steps; 443 s; 4,507 MB) |

**bind_on** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE | OVERRIDE+REUSE |
|---|---|---|---|---|---|---|
| `executable` | - | verified (17 steps; 65 s; 1,454 MB) | verified (17 steps; 62 s; 1,466 MB) | verified (17 steps; 96 s; 1,719 MB) | verified (17 steps; 107 s; 2,019 MB) |  |
| `P2_agreement_alice` | LTK | inconclusive (time; 300 s; 4,521 MB) | inconclusive (time; 300 s; 4,515 MB) | inconclusive (time; 300 s; 5,639 MB) | inconclusive (time; 300 s; 5,724 MB) |  |
| `P2_agreement_bob` | LTK | falsified (16 steps; 24 s; 781 MB) | falsified (16 steps; 24 s; 807 MB) | falsified (16 steps; 44 s; 1,188 MB) | falsified (16 steps; 94 s; 2,023 MB) |  |
| `P4_same_key_same_kid` | - | verified (4 steps; 6 s; 362 MB) | verified (4 steps; 5 s; 359 MB) | verified (7 steps; 8 s; 606 MB) | verified (8 steps; 10 s; 897 MB) | verified (12 steps; 14 s; 1,303 MB) |
| `P4_same_kid_same_key` | - | inconclusive (time; 10 min; 4,487 MB) | inconclusive (time; 10 min; 4,491 MB) | inconclusive (time; 10 min; 4,834 MB) | inconclusive (time; 10 min; 5,775 MB) |  |
| `P5_dependent_key_alice` | - | verified (483 steps; 324 s; 4,194 MB) | verified (483 steps; 305 s; 4,190 MB) | inconclusive (time; 10 min; 4,508 MB) | inconclusive (time; 10 min; 4,887 MB) | inconclusive (time; 10 min; 4,561 MB) |
| `P5_dependent_key_bob` | - | verified (61 steps; 29 s; 964 MB) | verified (61 steps; 31 s; 954 MB) | verified (144 steps; 96 s; 1,923 MB) | verified (238 steps; 189 s; 3,039 MB) | verified (380 steps; 408 s; 4,341 MB) |

Raw outputs, `.dot` graphs and `.json` traces are in `tamarin/results/muckle_sharp-cloud/`; the traces are gzip-compressed (`.json.gz`), since uncompressed they reach about 54 MB each. `runs.csv` holds every run, on three versions of the model file with the same rules and the same earlier lemmas, so no earlier result changes: the first 26 runs on SHA-256 295a7ce3710a…, the next 48 on 284118358417… (adds the two `_reuse_pinned` lemmas), the last 2 on the current file, 727713d37628… (adds the two `cross_kid` lemmas and corrects a section number in a comment). One run, P1 for Bob under override (published key handling), was cut short by the queue's own time limit and is not recorded; the triage plan was then trimmed (its header lists what it leaves to the Mac), and this run is among those. Two runs on an earlier version of the model (with the ciphertexts in the transcript hashes, choice 2) got no verdict and are not kept.

## 2. Falsified lemmas and traces, in plain words

Three kinds of trace, explained once each; the other falsified runs repeat one of them (Section 1.2 names the run each falsified lemma comes from, and `python3 tamarin/trace_steps.py <trace.json.gz>` lists the steps). The traces are drawn in `tamarin/results/muckle_sharp-traces/`.

### 2.1 `P2_agreement_bob`: Bob accepts before Alice can (every setting, both bindings)

Trace: `honest_ltk__P2_agreement_bob` (16 steps; with binding on, `honest_on_ltk__P2_agreement_bob`, the same run). An honest run up to m8: Alice and Bob exchange m1 to m7, Bob checks IF in m7, sends m8 and accepts. Mallory drops m8, so Alice never accepts, and no Alice session has Bob's transcript (which includes m8). Bob does know that Alice is "live" (she made IF over H3), which is what the paper claims (p. 11); P2 asks for more, an Alice session that accepted with his whole transcript and key, and the sender of the last message cannot know that. Not an attack: Mallory learns nothing.

### 2.2 Binding off (published key handling), under override and reuse: one QKD key under two key IDs (P4, P5, and P1 and P3 through them)

**Override,** `override__swap_same_key_alice_pinned` (guided, 20 steps, 196 s):
1. Alice starts two sessions with Bob, S1 and S2, and each asks the key server for a key.
2. Mallory overrides both keys at issue. S1, the master, gets a key q of Mallory's choice under kID1; for kID2 the key server will give the slave the same q.
3. S1 sends m1 with kID1 next to it. Mallory replaces kID1 by kID2 on the way to Bob's session T1; nothing covers the key ID.
4. T1 fetches kID2 and gets q, S1's key. From here on S1 and T1 compute exactly the same keys: the key ID is in no hash, KDF or MAC input. They exchange m2 to m8, every AEAD message decrypts, IF and RF verify, and both accept with the same session key.
5. T1 is not S1's partner: its transcript has kID2, S1's has kID1. Mallory reveals T1's session key, which is S1's key.

**Reuse,** `reuse__swap_same_key_alice_reuse_pinned` (guided, 25 steps, 463 s): the same trace, except that the key server hands S1's honest key q out again under kID2 (key reuse, issue form). Mallory needs no key of her own.

What fails: `P4_same_key_same_kid` (S1 and T1: one key, two key IDs); `P5_dependent_key_alice` and, with the reveal on S1, `P5_dependent_key_bob` (`swap_same_key_bob_pinned`); and P1 and P3 in the same way as for the other designs, since session-key reveals are allowed there too. Tamarin's own P4 and P5 searches found the override form unaided: the `P4_same_key_same_kid` counterexample (`override__P4_same_key_same_kid`, 17 steps, 177 s) is the run above without the reveal, and the `P5_dependent_key_bob` counterexample (`override__P5_dependent_key_bob`, 18 steps, 364 s) reveals S1's key instead of T1's. P2 for Alice fails because no Bob session has her transcript with her key ID: T1's has kID2, and no other Bob session can have her m2, which T1 made.

The key confirmation does its job here, in the sense that both sides end with the same key; what it cannot do is notice that they name that key with different key IDs, because the key ID never enters what they confirm. With an honest key server the swap gives the two sides different keys, Alice cannot decrypt m3 and the run stops there; this is why `P4_same_key_same_kid` and P5 are verified in the honest and leak settings.

Capability: QKD-OVERRIDE (whole keys) or key reuse, a key-ID swap on the network, and one session-key reveal. Inside or outside the paper: outside its model, whose QKD component is out of band and never overrides or reuses keys; and it depends on item 1 of DESIGNS.md 5.1 (whether the authors' key ID enters H1).

**Why binding on prevents it.** With the key ID and both SAE IDs in k2, T1 derives every key from kID2 and S1 from kID1, so the AEAD messages fail and nobody accepts. Tamarin confirms this for `P4_same_key_same_kid`, verified under override, reuse and both together, and for P5 for Bob in each of them; P5 for Alice there got no verdict within 10 minutes. In the symbolic model a derived key determines its inputs, so once the key ID is one of them, one key under two key IDs is impossible by construction; in a real implementation the same argument rests on the key derivation being collision resistant.

### 2.3 Binding off, under override: two swaps that cross (`P4_same_kid_same_key`)

**Override,** `override__cross_kid_pinned` (guided, 32 steps, 143 s):
1. Alice starts two sessions with Bob, S1 and S2. Mallory overrides both keys at issue: S1 gets q under kID1 and S2 gets k under kID2, and for Bob's side she sets them the other way round: k under kID1 and q under kID2.
2. Mallory swaps the key IDs next to both first messages: Bob's session T1 gets S1's m1 with kID2, and his session T2 gets S2's m1 with kID1.
3. T1 fetches kID2 and gets q, S1's key; T2 fetches kID1 and gets k, S2's key. Each pair then runs the whole protocol, key confirmation included, as in 2.2: S1 with T1, S2 with T2. All four sessions accept, and no key is revealed.
4. S1 and T2 accepted under the same key ID, kID1, with different session keys.

What fails: `P4_same_kid_same_key`. Nothing leaks, and each pair agrees on its key; what breaks is the key ID as a name for the key: at Bob's end, S1's key ID names T2's session, whose key is not S1's.

**Reuse.** The same crossed runs should exist under key reuse with one honest key q handed out under both key IDs (issue form): T1 and T2 then both get q, and Mallory needs no key of her own. `cross_kid_reuse_pinned` describes this trace, but Tamarin did not find it within 15 minutes (5,808 MB at the limit), so `P4_same_kid_same_key` under reuse has no verdict yet; the Mac run (4 h) will tell.

With an honest or a leaking key server we expect no such trace, since a swap then gives the two sides different QKD keys and the run stops at m3; Tamarin has not decided this yet (Section 8).

Capability: QKD-OVERRIDE (or, as expected, key reuse) and two key-ID swaps on the network; no reveal. Inside or outside the paper: outside, as in 2.2, and it depends on item 1 of DESIGNS.md 5.1 in the same way.

**Why binding on prevents it.** As for 2.2: with the key ID in k2, each swapped pair derives different keys and stops at m3.

## 3. H1 for this design

H1 predicts that Muckle# with the key ID outside H1 (unbound) violates P4 or P5 in at least one oracle setting. Its decision rule counts a design as "violating" when it has at least one falsified P4 or P5 lemma with a trace.

- **Published key handling (binding off).** `P4_same_key_same_kid` and P5 for Bob are falsified under override by Tamarin's own searches (17 and 18 steps), and `P4_same_key_same_kid` and P5 for both roles under override and reuse by the guided traces of 2.2 (F*); `P4_same_kid_same_key` is also falsified under override, by the crossed swap of 2.3. So **the Muckle# part of H1 is supported**, with the caveat below. With all four designs triaged, H1 as a whole is decided in S9: both unbound designs (Muckle++-style and Muckle#) violate P4 and P5; of the bound designs, Clermont and Henrich has every P4 and P5 lemma verified, and Hövelmanns et al. turns on whether split-key override counts (`hovelmanns.md`, Section 4).
- **Binding on (Muckle#+B, our extension, not part of H1).** With the key ID and both SAE IDs in k2, `P4_same_key_same_kid` is verified in all four settings and with override and reuse together, and P5 for Bob in all of them; P5 for Alice is verified in the honest and leak settings and has no verdict under override and reuse within 10 minutes, and `P4_same_kid_same_key` has none in any setting (Section 1.1). No P4 or P5 lemma is falsified. It is our extension, not one of the four published designs, so it does not enter H1; it matters for S8 as a binding with key confirmation.
- **P1–P3 are outside the decision rule.** They are reported in Section 1. P2 for Bob fails in every setting with either binding (2.1), even with Muckle#'s key confirmation, because Bob sends the last message. This bears on H3 (S8): as defined, P2 cannot hold for the party that sends the last message, in any design, so S8 has to say on which side H3 is read (we propose the side that receives the last confirmation, here Alice, for the supervisor to confirm).
- **Caveat (DESIGNS.md 5.1, item 1).** "Unbound" rests on our reading of Section 4: the paper does not say whether the key ID enters H1. If the authors hash the whole first flight, their Muckle# is bound and the binding-on rows are the ones that describe it. Settle this with the authors before any claim about the published Muckle#.

## 4. Disclosure plan

The plan (methodology, Section 8) starts when Track A finds an attack on the published protocol that works inside the authors' own assumptions. No trace here does:

| Trace | On the published protocol? | Inside the paper's assumptions and claims? |
|---|---|---|
| P2 for Bob (2.1) | Yes: the same messages as Fig. 1 | Outside its claims: the paper says the MAC exchange shows that the partner is "live" (p. 11), which holds here (Alice made IF); P2 asks for a partner that has accepted |
| One QKD key under two key IDs (2.2) and the crossed swap (2.3) | Only if the key ID is outside H1 (DESIGNS.md 5.1, item 1) | No: it needs a key server that overrides or reuses keys, and the paper's QKD component is out of band and never does |

So the disclosure plan is not triggered. If the authors confirm that the key ID is outside H1 (item 1 above), the override and reuse traces of Section 2 become observations about the published protocol under a misbehaving key server, which the paper's QKD component (a black box, provided out of band) does not consider; the write-up then goes to the authors as the methodology asks (Section 8).

## 5. Step 25: the model against Fig. 1 and Section 4, message by message

| Fig. 1 | Paper | Model | Difference | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| Key ID (Sec. 4, p. 23) | The initiator gets the key and its ID over ETSI 014; "this ID needs to be included in the initial message" | `A_1`/`A_2`: Get key before m1; the key ID is sent next to m1, in no H, F or MAC input (binding off) | Where exactly the ID goes is not specified (DESIGNS.md 5.1, item 1). If the authors hash the whole first flight into H1, their Muckle# is bound and behaves like our binding-on variant | Yes, in the other direction: if the real Muckle# is bound, our "published" results are too pessimistic | Yes: the traces in Section 2 need the unbound key ID. That is why they are reported as properties of Muckle# with the key ID outside H1, pending item 1 |
| m1 | n_I; (pk_c, sk_c) ← KEM_c.KGen; (pk_pq, sk_pq) ← KEM_pq.KGen; m1 = (pk_c, pk_pq, n_I) | `A_2` | KEMs as in choice 1 | See choice 1 | No |
| m2 | n_R; (c_c, ss_c) ← KEM_c.Enc(pk_c); (c_pq, ss_pq) ← KEM_pq.Enc(pk_pq); m2 = (c_c, c_pq, n_R) | `B_2` | Bob fetches the QKD key before his KEM work (`B_1`); nothing is sent in between | No | No |
| Handshake keys | k_c, k_pq, k0, k1 from H1 = H(m1, m2); k_q ← GetKey; k2 = F(k_q, l4‖k1); k3 = F(SecState, l5‖k2); IHTS = F(k3, l7‖H1), RHTS = F(k3, l8‖H1), dHS = F(k3, l6‖H0) | `B_2`, `A_3`: the same chain; binding on adds kID, master and slave to k2 | Labels as Fig. 1 prints them (DESIGNS.md 5.1, item 2). SecState = 'empty' (choice 4) | No | No |
| m3 | {cert_R[pk_R]}_RHTS; the initiator verifies cert_R | `B_2` sends senc(<'m3', cert_R>, RHTS); `A_3` decrypts by pattern and checks the certificate against Bob's pinned key | Certificates without a CA (choice 3) | No | No |
| m4 | (c_I, ss_I) ← KEM_s.Enc(pk_R); {c_I}_IHTS | `A_3`; `B_3` decrypts and decapsulates | None | No | No |
| Authenticated keys | AHS = F(dHS, l9‖ss_I); IAHTS, RAHTS from H2; dAHS = F(AHS, l12‖H0) | `A_3`, `B_3` | H2 over the plaintexts of m3 and m4, chained (choice 2) | See choice 2 | No |
| m5 | {cert_I[pk_I]}_IAHTS; the responder verifies cert_I | `A_3`; `B_3` checks against Alice's pinned key | Choice 3 | No | No |
| m6 | (c_R, ss_R) ← KEM_s.Enc(pk_R) as printed; {c_R}_RAHTS | `B_3`: encapsulates to pk_I | Fig. 1 writes pk_R; the initiator decapsulates with sk_I, so pk_I is meant (DESIGNS.md 5.1, item 4) | No | No |
| Finished keys | MS = F(dAHS, l13‖ss_R); fk_I, fk_R from H3 | `B_3`, `A_4` | None | No | No |
| m7 | IF = MAC(fk_I, H3); {IF}_IAHTS; the responder aborts unless it verifies | `A_4`; `B_4` by pattern | None | No | No |
| m8 | IATS = F(MS, l16‖H4); RF = MAC(fk_R, H4); {RF}_RAHTS; the initiator aborts unless it verifies | `B_4` (Bob accepts as he sends m8); `A_5` by pattern | None | No | No |
| Session key | RATS = F(dAHS, l17‖H5), as printed (from dAHS, not MS); SecState ← F(MS, l18‖H5) | k = <IATS, RATS>; the next SecState is not kept | Choice 4 | No | No |

Fields left out: none. Key-derivation inputs that differ: none for binding off; binding on adds the key ID and both SAE IDs to k2. Authentication weakened or strengthened: none. Assumptions added: A1–A5, a static key pair per party, the ETSI 014 oracle of S1.

## 6. Modelling choices

| # | Paper element | Model element | Simplification | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| 1 | KEM_c, KEM_pq (ind-cpa), KEM_s (ind-cca); the implementation uses X25519 as KEM_c and ML-KEM-768 for the others | aenc(r, pk), key kemkey(r, pk), for all three | KEM keys depend on the public key; a bad ciphertext ends the session. X25519 is not modelled as Diffie–Hellman here (`muckle_pp.spthy` does): for honest keys both give the attacker the same powers, and Diffie–Hellman made this key schedule about three times slower in a first test | Attacks that need a KEM key that ignores the public key, or algebraic properties of X25519 | No |
| 2 | Transcript hashes H_i = H(m1‖…‖m_i) over the messages as sent; m3–m8 are AEAD ciphertexts | H1 = h(<m1, m2>); the later hashes chained and over the plaintexts: H2 = h(<H1, cert_R, c_I>), H3 = h(<H2, cert_I, c_R>), H4 = h(<H3, IF>), H5 = h(<H4, RF>) | With the ciphertexts inside, every derived key contains every earlier ciphertext, and each ciphertext contains an earlier key; Tamarin then did not finish even `executable` within 400 s, against 57 s this way, and found none of the guided traces in 10–15 minutes. Why the change is safe here: (a) each AEAD ciphertext is fixed by its plaintext and its key, and each key is itself derived from the earlier transcript, so two sessions with the same plaintext transcript and the same secrets have the same ciphertexts, and different secrets give different keys anyway; (b) every H_i is used only inside F or MAC under a key derived from the session's secrets (AHS, MS), and whoever knows those keys can also decrypt m3–m8, so the attacker can compute an H_i that matters in this model exactly when it can in the paper's | Not that we can see, by (a) and (b). An attack that needs a hash of ciphertexts without the plaintexts would need it outside F and MAC, where no H_i is used | No |
| 3 | Certificates in a PKI (two-layer CA in their benchmark) | <'cert', ID, pk>, checked against the pinned key, as `muckle_sharp.py` does | No CA | No | No |
| 4 | Multi-stage protocol with SecState | One stage, SecState = 'empty' | As the implementation (DESIGNS.md 5.1, item 8) | Attacks across stages (post-compromise security is not tested) | No |
| 5 | F a dual PRF, H, MAC (EUF-CMA), AEAD | Free functions f, h, mac; senc with the message number standing for the associated data "Message i" and the nonce counter | Perfect primitives | No | No |
| 6 | QKD component out of band (GetKey_qkd) | `oracle.splib` (S1) | See `oracle-mismatch.md` | Combined powers other than `override_reuse_on` | Multi-tenancy and leak-after-delivery (rows 6, 7): no trace here uses either |
| 7 | HAKE adversary with cleanness predicate clean_Muckle# (Corrupt, Reveal, state reveals) | Network; RevealKey; RevealLtk (-D=LTK); RevealKEM, RevealDH (-D=KEMREV, -D=DHREV: the KEM_pq and KEM_c secrets of a session) | No reveal of ss_I or ss_R | Attacks that need them | No |
| 8 | Security notion: HAKE key indistinguishability; explicit authentication from the MAC exchange | P1–P5 as trace properties; partners = intended peers, different roles, same transcript (m1, kID, m2, …, m8) | Symbolic secrecy; P2 asks for injective agreement on the full transcript for both roles | Attacks on indistinguishability only | For P2 for Bob only: he accepts before Alice receives m8 |
| 9 | Parties, sessions | Any number of registered parties, one static key pair each, unbounded sessions (A5) | | No | No |

## 7. The lemmas against the paper's claims (Step 25)

The paper proves HAKE security (key indistinguishability) with its cleanness predicate clean_Muckle# (pp. 15–16), and says the final MAC exchange gives explicit authentication: "it provides a proof that the partner is 'live'" (p. 11). Theorem 1: Muckle# is secure if F, MAC, KEM_pq and KEM_s are, or if QKD is.

| Lemma | Paper | Same, stronger or weaker? |
|---|---|---|
| `executable` | Correctness | Weaker: one honest run exists |
| P1 `P1_secrecy_alice/bob` | Theorem 1 with clean_Muckle#: passive case, clean while the QKD key or the ephemeral secrets are intact; active case, clean while the peer's long-term key is not corrupted before acceptance or the ephemeral secrets are intact | Stronger in the active case: P1 lets the attacker reveal the ephemeral secrets and the peer's long-term key and still asks for secrecy unless the QKD key is broken too. The ephemeral KEM reveals need no clause of their own, because ss_I and ss_R (encapsulated to the long-term keys) enter the key schedule |
| P2 `P2_agreement_alice/bob` | Explicit authentication through the MAC exchange (the partner is "live") | Alice: same idea, with injectivity. Bob: stronger, since he accepts before Alice receives m8 |
| P3 `P3_forward_secrecy_alice/bob` | Forward security of past sessions (Sec. 1) and the "before the stage accepts" timing of the active case | Same idea |
| P4 `P4_same_key_same_kid`, `P4_same_kid_same_key` | No counterpart (no key ID in Fig. 1) | Our own property |
| P5 `P5_dependent_key_alice/bob` | Implied by key indistinguishability with Reveal on non-matching sessions | Same idea; session-key reveals only, partners by transcript including the key ID |

The guided lemmas (`swap_same_key_alice_pinned`, `swap_same_key_bob_pinned`, `swap_same_key_alice_trace`, `swap_same_key_bob_trace`, `swap_same_key_alice_reuse_pinned`, `swap_same_key_bob_reuse_pinned`, `cross_kid_pinned`, `cross_kid_reuse_pinned`) are search aids: each describes one trace by which P4 or P5 fails, so that a trace Tamarin finds quickly also settles the lemma.

## 8. Lemmas without a verdict, and what was tried

Published key handling: every inconclusive run under override, and every one under reuse except `P4_same_kid_same_key`, is settled by a guided trace of Section 2 (F* in Section 1.1): P5 and P2 for Alice under override; `P4_same_key_same_kid`, P5 and P2 for Alice under reuse; P1 and P3 under both (of these, only P1 for Alice under override ran in the triage); and `P4_same_kid_same_key` under override, by the crossed swap of 2.3. Still open: P1, P2 for Alice and P3 in the honest and leak settings (5 minutes each, about 4.5 GB at the limit), `P4_same_kid_same_key` there and under reuse (10 minutes, 4.5–5.8 GB), and the crossed swap under reuse (`cross_kid_reuse_pinned`, 15 minutes, 5.8 GB). With binding on: P2 for Alice in every setting (5 minutes, 4.5–5.7 GB at the limit), `P4_same_kid_same_key` in every setting (10 minutes, 4.5–5.8 GB), P5 for Alice under override, reuse and both (10 minutes, 4.5–4.9 GB), and P1 and P3 everywhere (not in the triage). Also open are the guided `swap_same_key_alice_pinned` and `_bob_pinned` under reuse (10 minutes), which the `_reuse_pinned` traces made unnecessary. The Mac's runs (4 h for P1–P3, 8 h for P4 and P5) decide what is open.

**What to expect.** Unlike in Muckle++ (`muckle_pp.md`, 2.1), a swapped key ID with an honest or a leaking key server gives the two sides different QKD keys, so the run stops at m3, and finishing a handshake with one side alone needs that session's ss_I or ss_R, that is, a long-term key, which the P4 runs never reveal. So we expect `P4_same_kid_same_key` to be verified in the honest and leak settings and with binding on, and P2 for Alice in the honest and leak settings and, with binding on, in all four (whoever sends her m6 and m8 must know ss_I, so it is the Bob session that decapsulated her c_I). Only the Mac runs can say. Under reuse with binding off we expect `P4_same_kid_same_key` to fail by the crossed swap of 2.3, as under override.

Aids used while building the model and during the triage (methodology, Section 3):
1. **Sources.** Tamarin reports no partial deconstructions for this model: with every flag on, for either binding, `--precompute-only` gives 31 raw and 31 refined source cases with deconstructions complete, so a sources lemma or `--auto-sources` has nothing to fix.
2. **A generic KEM for KEM_c** (choice 1). With X25519 modelled as Diffie–Hellman, as in `muckle_pp.spthy`, this key schedule ran about three times slower in a first test.
3. **Plaintext transcript hashes** (choice 2). With the ciphertexts of m3–m8 inside H2–H5, Tamarin did not finish even `executable` within 400 s; with the plaintexts it takes about a minute (Section 1.2).
4. **Guided trace lemmas** (exists-trace, Section 7). The unpinned `swap_same_key_alice_trace` and `_bob_trace` got no verdict within 10 minutes under override on the earlier version of the model (the two runs not kept, Section 1.2). With the transcript pinned (`_pinned`: Bob's session saw exactly Alice's m1 to m8), Tamarin found both traces under override on this version in about 200 s. Under reuse the pinned lemmas still got no verdict within 10 minutes, so the key server's reuse was pinned as well (`_reuse_pinned`: 25 steps, 443–463 s). Last, the crossed swaps of 2.3 were written as `cross_kid_pinned` and `cross_kid_reuse_pinned` once `P4_same_kid_same_key` had no verdict anywhere; Tamarin found the override form in 143 s, but not the reuse form within 15 minutes. The unpinned lemmas are left to the Mac run. All of these are search aids, not properties.
5. **Heap cap** (`--heap 5400m`), as for the other designs.

## 9. Rerun on the Mac

The cloud results are a triage. `tamarin/run_final.sh` (see `muckle_pp.md`, Section 9) runs the final proofs of every design with a cloud triage, this one included, with full limits and the same 5.4 GB heap cap:

```bash
cd ~/Projects/binding-matters && caffeinate -dimsu bash tamarin/run_final.sh
```

For this design, the first pass is the 41 runs that reached a verdict in the cloud (about 1 h 26 min there); the second pass is the other 62 runs of `tamarin/plans/muckle_sharp.txt` (the triage's inconclusive runs and the runs the triage left out), up to 308 h if each used its full limit. That is far more than the nights left before the report. The Mac runs what it can between E1 sessions (the second pass takes P4, P5 and P2 of the published protocols first); every run it finishes replaces the triage's result, and a run still open at the report deadline is reported with the limit it actually had. Its `.json` traces will be as large as the cloud's: compress them with `gzip -n -9` before committing, as here. Stop with Ctrl-C at any time; the same command resumes. On AC power, between E1 sessions only.
<!-- AI-END A-032 -->
