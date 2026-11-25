<!-- AI-BEGIN A-028 -->
# Hövelmanns et al. on the ETSI 014 oracle (S5, Steps 25–26)

Model: `tamarin/models/hovelmanns.spthy` (SHA-256 b2fb18663d16…), on the shared oracle `tamarin/models/oracle.splib`. Plan: `tamarin/plans/hovelmanns.txt`, one line per run (configuration, lemma, limit). Runner: `tamarin/prove.py`. Tamarin 1.12.0, Maude 3.5.1. Paper: Hövelmanns, Planken, Schaffner and Verschoor, *QKD Oracles for Authenticated Key Exchange*, ePrint 2025/1671, version of 15 Sep 2025 (Fig. 4, Fig. 6, Fig. 9, Sec. 3–5).

All results are symbolic: Dolev–Yao, under A1–A5 and the modelling choices in Section 7. "Verified" means Tamarin found no attack in that model; it is not a computational proof.

**Status of these results.** This is the cloud triage of 24–25 Nov 2026 (2 vCPUs, about 6 GB of memory): each lemma got at most 15 minutes (5 or 10 minutes for the search aids and for P1 and P3 in the heavier settings), with Tamarin's heap capped at 5.4 GB. The methodology gives each lemma 4 h, and P4 and P5 8 h; the Mac run in Section 10 does that. Until it has run, every "inconclusive" below means "no verdict within the triage limit", not "no verdict within 4 or 8 h".

## Verdict

- **Step 25.** The model follows Fig. 4 and Fig. 9 message by message, with no field left out and no key-derivation input changed (Section 6). The differences are in the attacker model: there is no state reveal, the oracle settings are used one at a time, and the attacker chooses an overridden key either whole or part by part (Section 7).
- **P2 for Bob fails in every setting (2.1).** This is expected and is not an attack: Bob accepts when he sends his only message, and the paper does not claim agreement. Mallory does not learn Bob's key.
- **P4 holds for the published protocol** in the honest, leak, override and reuse settings. The exception is when the attacker chooses each part of an overridden QKD key ("split keys", 2.3). Then two partners can end with the same key ID but different session keys, because τ1 authenticates only the MAC part of the QKD key. Secrecy is not affected.
- **P5 (no dependent keys) was never falsified for the published protocol.** It is verified in the honest and leak settings for both roles, and under override for Alice. The override (Bob), split-key and reuse cells had no verdict within the triage limits, also with the helper lemmas and with the BOUND2 aid (Section 9).
- **Removing the key ID and the party IDs from the MACs brings the attacks back** (2.4). P4 and P5 fail under override and reuse (P5 under reuse: no verdict in the triage, but the P4 trace extends to it) and still hold in the honest and leak settings.
- **Positive control (2.2).** With the MAC order reversed, as in the paper's own counter-example on p. 28, Tamarin finds the attack the paper describes: non-partner sessions with the same key under QKD-OVERRIDE. So the model can find override attacks of this kind.
- **RQ2 and H2 (Section 3).** No dependent-key attack was found on the full protocol in any setting. H2 is therefore not supported. It is not formally refuted either, because the override (Bob) and reuse cells of P5 have no verdict yet.
- **H1 (Section 4).** For this MAC-bound design, H1 fails on `P4_same_kid_same_key` under override with split keys. Binding off behaves as H1 predicts for unbound designs.
- **Disclosure (Section 5).** Not triggered: no trace is an attack on the published protocol inside the paper's assumptions and claims.
- **P1 and P3** are verified in the honest setting for both roles. In the leak, override and reuse settings, only one of the twelve got a verdict within the triage's 5 minutes: P3 for Bob under reuse is falsified, by a trace that breaks both key sources and fails only because our lemmas do not count reuse as a broken QKD source (2.5). P3 for Bob is also expected to fail under leak and override, by the known limit of two-message protocols that the paper itself points out (Sec. 3.2), but the triage did not get there.

## 1. Results (cloud triage)

### 1.1 Summary for the published protocol

V = verified; F = falsified (Tamarin found a counterexample); – = no verdict within the triage limit; F* = falsified by a trace that another run found, which is also a trace of this configuration: the guided split-key trace (2.3) for P2 and P4, the 5-step network trace (2.1) for P2 for Bob, and the P3 trace (2.5) for P1 for Bob. Each lemma ran in the corruption setting it needs: P1 and P3 with long-term-key and KEM-secret reveals, P2 with long-term-key reveals, P4 and P5 with session-key reveals only.

| Property | Honest | Leak | Override (whole key) | Override (split keys) | Reuse |
|---|---|---|---|---|---|
| P1 secrecy, Alice / Bob | V / V | – / – | – / – | not run | – / F* |
| P2 agreement, Alice / Bob | V / F | V / F | V / F | F* / F* | V / F |
| P3 forward secrecy, Alice / Bob | V / V | – / – | – / – | not run | – / F |
| P4 same key ⇒ same kID | V | V | V | – | V |
| P4 same kID ⇒ same key | V | V | V | F* | V |
| P5 no dependent keys, Alice / Bob | V / V | V / V | V / – | – / – | – / – |

Override + reuse (combined, as the paper's override can deliver a key twice): P5 got no verdict for either role within 5 minutes.

### 1.2 All runs

Generated by `python3 tamarin/tables.py hovelmanns` from `tamarin/results/verdicts.csv` (latest run of each configuration). Each cell gives the verdict, Tamarin's proof steps, wall time and peak memory. For exists-trace lemmas, "trace exists" means Tamarin found the trace the lemma asks for. Rows marked HELPERS, BOUND2 or SPLIT_KEYS are search aids or the split-key setting (Section 9).

**published** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE | OVERRIDE+REUSE | LEAK+OVERRIDE | LEAK+REUSE |
|---|---|---|---|---|---|---|---|---|
| `executable` | - | verified (13 steps; 3 s; 125 MB) | verified (13 steps; 3 s; 113 MB) | verified (13 steps; 4 s; 170 MB) | verified (13 steps; 4 s; 206 MB) |  |  |  |
| `executable` | SPLIT_KEYS |  |  | verified (13 steps; 50 s; 1,921 MB) |  |  |  |  |
| `P1_secrecy_alice` | LTK, KEMREV | verified (238 steps; 14 s; 317 MB) | inconclusive (time; 300 s; 5,105 MB) | inconclusive (time; 300 s; 4,488 MB) | inconclusive (time; 300 s; 4,509 MB) |  |  |  |
| `P1_secrecy_bob` | LTK, KEMREV | verified (1206 steps; 102 s; 1,405 MB) | inconclusive (time; 300 s; 4,534 MB) | inconclusive (time; 300 s; 2,653 MB) | inconclusive (time; 300 s; 4,511 MB) |  |  |  |
| `P2_agreement_alice` | LTK | verified (92 steps; 6 s; 181 MB) | verified (160 steps; 10 s; 292 MB) | verified (488 steps; 42 s; 780 MB) | verified (570 steps; 58 s; 828 MB) |  |  |  |
| `P2_agreement_bob` | LTK | falsified (5 steps; 2 s; 103 MB) | falsified (5 steps; 2 s; 106 MB) | falsified (5 steps; 2 s; 144 MB) | falsified (5 steps; 3 s; 188 MB) |  |  |  |
| `P3_forward_secrecy_alice` | LTK, KEMREV | verified (238 steps; 14 s; 315 MB) | inconclusive (time; 300 s; 5,057 MB) | inconclusive (time; 300 s; 4,715 MB) | inconclusive (time; 300 s; 4,504 MB) |  |  |  |
| `P3_forward_secrecy_bob` | LTK, KEMREV | verified (1206 steps; 104 s; 1,436 MB) | inconclusive (time; 300 s; 4,535 MB) | inconclusive (time; 300 s; 2,800 MB) | falsified (13 steps; 300 s; 4,490 MB) |  |  |  |
| `P4_same_key_same_kid` | - | verified (6 steps; 2 s; 103 MB) | verified (6 steps; 2 s; 98 MB) | verified (29 steps; 4 s; 151 MB) | verified (33 steps; 5 s; 201 MB) |  |  |  |
| `P4_same_key_same_kid` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 5,979 MB) |  |  |  |  |
| `P4_same_kid_same_key` | - | verified (38 steps; 4 s; 119 MB) | verified (90 steps; 8 s; 166 MB) | verified (356 steps; 38 s; 451 MB) | verified (271 steps; 38 s; 449 MB) |  |  |  |
| `P4_same_kid_same_key` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 5,897 MB) |  |  |  |  |
| `P5_dependent_key_alice` | - | verified (109 steps; 7 s; 169 MB) | verified (237 steps; 16 s; 284 MB) | verified (3552 steps; 453 s; 4,412 MB) | inconclusive (time; 15 min; 6,056 MB) | inconclusive (time; 300 s; 4,221 MB) | inconclusive (time; 15 min; 6,057 MB) | inconclusive (time; 15 min; 6,057 MB) |
| `P5_dependent_key_alice` | HELPERS |  |  | verified (3413 steps; 450 s; 4,470 MB) | inconclusive (time; 15 min; 6,064 MB) |  |  |  |
| `P5_dependent_key_alice` | HELPERS, BOUND2 |  |  | inconclusive (time; 300 s; 3,958 MB), bounded | inconclusive (time; 300 s; 4,109 MB), bounded |  |  |  |
| `P5_dependent_key_alice` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 6,041 MB) |  |  |  |  |
| `P5_dependent_key_bob` | - | verified (206 steps; 14 s; 253 MB) | verified (461 steps; 37 s; 464 MB) | inconclusive (time; 15 min; 6,036 MB) | inconclusive (time; 15 min; 6,055 MB) | inconclusive (time; 300 s; 4,529 MB) | inconclusive (time; 15 min; 6,057 MB) | inconclusive (time; 15 min; 6,057 MB) |
| `P5_dependent_key_bob` | HELPERS |  |  | inconclusive (time; 15 min; 5,863 MB) | inconclusive (time; 15 min; 5,980 MB) |  |  |  |
| `P5_dependent_key_bob` | HELPERS, BOUND2 |  |  | inconclusive (time; 300 s; 3,480 MB), bounded | inconclusive (time; 300 s; 3,747 MB), bounded |  |  |  |
| `P5_dependent_key_bob` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 6,041 MB) |  |  |  |  |
| `kp_at_most_two` | HELPERS |  |  | verified (291 steps; 8 s; 425 MB) | verified (362 steps; 12 s; 592 MB) |  |  |  |
| `kp_at_most_two` | HELPERS, BOUND2 |  |  | verified (291 steps; 8 s; 454 MB), bounded | verified (398 steps; 13 s; 663 MB), bounded |  |  |  |
| `kp_secret` | HELPERS |  |  | verified (28 steps; 4 s; 142 MB) | verified (32 steps; 5 s; 189 MB) |  |  |  |
| `kp_secret` | HELPERS, BOUND2 |  |  | verified (28 steps; 4 s; 158 MB), bounded | verified (32 steps; 5 s; 215 MB), bounded |  |  |  |
| `kp_shared_means_partners` | HELPERS |  |  | verified (185 steps; 10 s; 307 MB) | verified (220 steps; 14 s; 373 MB) |  |  |  |
| `kp_shared_means_partners` | HELPERS, BOUND2 |  |  | verified (185 steps; 11 s; 327 MB), bounded | verified (204 steps; 12 s; 389 MB), bounded |  |  |  |
| `nonpartners_same_key` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 6,042 MB) |  |  |  |  |
| `split_key_partners_differ` | SPLIT_KEYS |  |  | trace exists (16 steps; 37 s; 1,513 MB) |  |  |  |  |
| `split_partners_differ_pinned` | SPLIT_KEYS |  |  | inconclusive (time; 10 min; 6,057 MB) |  |  |  |  |

**bind_off** (cloud)

| Lemma | Other flags | honest | LEAK | OVERRIDE | REUSE |
|---|---|---|---|---|---|
| `P4_same_key_same_kid` | - | verified (6 steps; 2 s; 96 MB) | verified (6 steps; 2 s; 95 MB) | falsified (14 steps; 21 s; 877 MB) | falsified (14 steps; 61 s; 3,170 MB) |
| `P4_same_kid_same_key` | - | verified (38 steps; 4 s; 114 MB) | verified (90 steps; 8 s; 143 MB) | falsified (14 steps; 21 s; 397 MB) | falsified (14 steps; 17 s; 517 MB) |
| `P5_dependent_key_alice` | - | verified (109 steps; 7 s; 154 MB) | verified (237 steps; 16 s; 255 MB) | falsified (15 steps; 42 s; 784 MB) | inconclusive (time; 10 min; 5,055 MB) |
| `P5_dependent_key_bob` | - | verified (206 steps; 14 s; 220 MB) | verified (461 steps; 36 s; 417 MB) | falsified (15 steps; 80 s; 867 MB) | inconclusive (time; 10 min; 4,562 MB) |

**mac_reversed** (cloud)

| Lemma | Other flags | honest | OVERRIDE |
|---|---|---|---|
| `executable` | - | verified (13 steps; 3 s; 124 MB) |  |
| `executable` | SPLIT_KEYS |  | verified (13 steps; 49 s; 2,053 MB) |
| `P5_dependent_key_alice` | - | verified (109 steps; 7 s; 185 MB) |  |
| `P5_dependent_key_alice` | SPLIT_KEYS |  | inconclusive (time; 10 min; 6,041 MB) |
| `P5_dependent_key_bob` | - | verified (206 steps; 15 s; 262 MB) |  |
| `P5_dependent_key_bob` | SPLIT_KEYS |  | inconclusive (time; 10 min; 6,042 MB) |
| `nonpartners_same_key` | SPLIT_KEYS |  | inconclusive (time; 10 min; 4,444 MB) |
| `rev_nonpartners_same_key_pinned` | SPLIT_KEYS |  | trace exists (16 steps; 25 s; 1,182 MB) |

Raw outputs, `.dot` graphs and `.json` traces are in `tamarin/results/hovelmanns-cloud/`; the traces below are also drawn as SVG in `tamarin/results/hovelmanns-traces/`. `runs.csv` holds every final run on this model; `runs-no-heap-cap.csv` holds 20 earlier runs on the same model without the heap cap, which ran out of the cloud's ~6 GB instead of reaching the time limit. Model provenance: `prove.py` records the model file's hash with every run. Runs before 25 Nov 01:51 IST used the file with SHA-256 f549dbb29474…; the current file (b2fb18663d16…) only adds the two `_pinned` lemmas at the end, which changes no other lemma's result. The first 21 runs of the night used earlier versions of the file; they were rerun and are not kept.

## 2. Falsified lemmas and traces, in plain words

Two of the traces are on the published protocol (2.1 and 2.3), and 2.5 is on the published protocol under key reuse. The others come from runs that change the protocol on purpose: the reversed MAC order (2.2) and binding off (2.4). For each one: what the attacker does, which power it needs, and whether it is inside the paper's model. The traces are drawn in `tamarin/results/hovelmanns-traces/`, and `python3 tamarin/trace_steps.py <trace.json>` lists the steps of any of them.

### 2.1 `P2_agreement_bob`: Bob finishes a session that Alice never ran (every setting)

Trace: `honest_ltk__P2_agreement_bob` (5 steps). The other settings give the same trace.

1. Alice and Bob register their static KEM key pairs. Their public keys are public.
2. An Alice session starts a run with Bob and sends m1 = (c_b, pk_e). Tamarin only uses it as a source of a valid c_b: the attacker could also make one, because c_b is an encapsulation to Bob's public key.
3. Mallory sends Bob (c_b, pk_e'), with an ephemeral key of her choice, in Alice's name.
4. Bob asks the key server for a key for the pair (Bob, Alice) and gets (kID, q).
5. Bob encapsulates k_a to Alice's static key and k_e to pk_e', computes k_pqc, both tags and the session key, sends m2 and accepts.

No Alice session has Bob's transcript, so Bob has no partner. Bob accepts as soon as he sends m2, and nothing in m1 shows that Alice made it.

What the attacker does not get is Bob's session key: it needs k_a, which is encapsulated to Alice's static key, and the QKD key. `P1_secrecy_bob` holds in the same setting.

Inside or outside the paper: outside. The paper claims key indistinguishability (implicit authentication), not explicit agreement for the responder, and a two-message protocol cannot give the responder agreement. This is the case behind H3: only key confirmation, a third message from Alice, would give P2 on Bob's side. No new power is needed: the network alone suffices.

### 2.2 Positive control: the reversed MAC order under QKD-OVERRIDE (the paper's p. 28 attack)

Trace: `override_rev__rev_nonpartners_same_key_pinned` (16 steps, 25 s). Configuration: `-D=OVERRIDE -D=SPLIT_KEYS -D=MAC_REVERSED`. This is not the published protocol: here Bob makes the PQC tag first, τ2 = MAC_{k_pqc,m}(t, A, B), and then the QKD tag over it, τ1 = MAC_{k_qkd,m}(t, τ2, A, B).

1. Alice starts a run with Bob and sends m1 = (c_b, pk_e); Mallory passes it on unchanged.
2. Bob asks the key server for a key. Mallory overrides it at issue (QKD-OVERRIDE): the master, Bob, gets the key (M1 ∥ 0) and the slave, Alice, will get (M2 ∥ 0). The two keys share their session part (Tamarin picked the all-zero value; any value works) and differ in their MAC part.
3. Bob computes τ2, then τ1 with M1, and his session key 0 ⊕ k_pqc,s. He sends m2 = (c_a, c_e, kID, τ1, τ2) and accepts.
4. Mallory replaces τ1 by MAC_{M2}(t, τ2, A, B). She can: she chose M2, and t and τ2 are public.
5. Alice fetches the key for kID and gets (M2 ∥ 0). Both tags check out with her key: τ2 is Bob's own, and τ1 is the one Mallory made with M2. She accepts with 0 ⊕ k_pqc,s, the same key as Bob.
6. Alice's transcript has Mallory's τ1 and Bob's has his own, so they are not partners. Revealing Bob's session is allowed, and it gives Mallory Alice's key: P5 fails for Alice.

Capability needed: QKD-OVERRIDE with control of each part of the key (split keys), plus one session-key reveal. This is the attack the paper describes on p. 28 for this order: "both parties accept with the same session key, but their sessions are non-matching". Finding it shows that the model, with split keys, can find override attacks of this kind. In the published order, τ2 covers τ1, so step 4 would also need a new τ2, and that needs k_pqc,m. The same guided search on the published order (`nonpartners_same_key` with split keys) found no trace within 10 minutes; that rules nothing out, but it fits this argument.

### 2.3 Split keys on the published protocol: partners that end with different keys

Trace: `override_split__split_key_partners_differ` (16 steps, 37 s). Configuration: `-D=OVERRIDE -D=SPLIT_KEYS`, published MAC order, binding on.

1. Alice starts a run with Bob and sends m1; Mallory passes it on unchanged.
2. Bob asks the key server for a key. Mallory overrides it at issue: Bob (the master) gets a key whose MAC part is some value M and whose session part is 0; Alice (the slave) will get a key q of Mallory's choice with the same MAC part M and a different session part S.
3. Bob computes τ1 with M, τ2 over it, and his session key 0 ⊕ k_pqc,s. He sends m2 and accepts.
4. Mallory passes m2 on unchanged. Alice fetches the key for kID and gets q.
5. Both of Alice's checks pass: τ1 uses only the MAC part, which is M on both sides, and τ2 then matches too. Alice accepts with S ⊕ k_pqc,s.
6. Alice and Bob are partners (same transcript, same key ID) but hold different session keys. No session key was revealed.

What fails: P2 for Alice (her partner does not agree on the key) and `P4_same_kid_same_key` (one key ID, two session keys). What does not fail: secrecy. Mallory knows both QKD session parts, but not k_pqc,s, so she learns neither key.

Why: τ1 is keyed with k_qkd,m only, so the handshake checks that both sides hold the same MAC part, the same key ID and the same transcript, but never that they hold the same session part k_qkd,s. A key server that hands out two keys with the same MAC part therefore goes unnoticed until the two parties try to use their keys.

Capability needed: QKD-OVERRIDE with control of each part of the key (a Corrupt key in the paper's terms). Inside or outside the paper: outside its claims. The paper's correctness (Def. 4.1) explicitly excludes Corrupt keys, and it claims no explicit agreement; its security claim is about secrecy, which this trace does not break. With whole-key override (`-D=OVERRIDE` alone) the same trace is impossible, and both P4 lemmas are verified there.

Why it matters for this project: the key ID is bound, but the key behind it is only half-authenticated. A binding rule (S8) that should give P4 under override has to authenticate the whole QKD key, for example by deriving the MAC key from all of k_qkd, or by key confirmation on the final session key. This also bears on H3.

### 2.4 Binding off: the key-ID swap comes back under reuse and override

Configuration: `-D=BIND_OFF`. This is our variant, not the published protocol: the key ID and both party IDs are left out of both MAC inputs (as in `bench/protocols/DESIGNS.md`, Section 3). In the honest and leak settings, P4 and P5 are still verified. Under reuse and override, all four lemmas fail or would fail.

**Reuse,** `reuse_off__P4_same_key_same_kid` (14 steps):
1. Two Bob sessions run with Alice. The first gets a fresh key q under key ID kID. The second, which got Alice's real m1, is handed the same q again under a new key ID kID' (the key server reuses a key).
2. The second Bob session sends m2 with kID'. Mallory replaces kID' by kID on the way to Alice.
3. Alice fetches the key for kID and gets q. The key server's checks pass: kID was issued for (Bob, Alice) and has not been fetched yet.
4. Her tags check out, because they use the same q and no longer cover the key ID. She accepts with the same key as the second Bob session, but under kID, while that Bob session holds kID'.

Fails: `P4_same_key_same_kid` (one key, two key IDs) and `P4_same_kid_same_key` (14 steps, the same swap seen from the first Bob session). P5 got no verdict within 10 minutes, but this trace extends to a P5 attack with one reveal: Alice and the second Bob session hold the same key and are not partners, because their transcripts differ in the key ID. Capability: key reuse by the key server and a key-ID swap on the network; Mallory needs no secret. This is the S3 test finding ("one key under two IDs"), now in Tamarin.

**Override,** `override_off__P5_dependent_key_alice` (15 steps):
1. Alice's test session sends m1. It goes to a Bob session SB; another Alice session's m1 goes to a Bob session SB'.
2. Mallory overrides both keys at issue: SB' (key ID kID) gets some key, and the key Alice will receive under kID is set to q; SB (key ID kID') gets q as its own key.
3. SB accepts with q ⊕ k_pqc,s. Mallory reveals SB's key.
4. Mallory sends Alice SB's message with kID instead of kID'. Alice fetches kID, gets q, and her tags check out, as above.
5. Alice accepts with SB's key. SB is not her partner (its transcript has kID'), so the reveal in step 3 was allowed, and it is her key: P5 fails.

The P4 lemmas fail the same way (14 steps), and so does P5 for Bob (15 steps). Capability: QKD-OVERRIDE with whole keys, the network and one session-key reveal.

**Why binding prevents it.** With the key ID inside τ1, as published, the swap changes Alice's τ1 input. Under reuse Mallory cannot make a new τ1, because she does not know q. Under override she can, but τ2 covers τ1 and needs k_pqc,m, so Alice aborts. This is why P4 holds for the published protocol in both settings (Section 1).

### 2.5 P3 for Bob under reuse: both key sources compromised, and our lemma does not count reuse

Trace: `reuse_ltk_kem__P3_forward_secrecy_bob` (13 steps). Configuration: `-D=REUSE -D=LTK -D=KEMREV`, published protocol.

1. Bob's test session (with Alice) gets a fresh QKD key q under kID and accepts with q_s ⊕ k_pqc,s.
2. Mallory reveals the test session's KEM secret k_pqc (RevealKEM). The PQC source of this session is now broken.
3. The key server hands the same q to another pair of parties, under a new key ID (key reuse across tenants).
4. That other session accepts with q_s ⊕ k'_pqc,s. Mallory reveals both its session key and its KEM secret, and XORs them to get q_s.
5. Mallory now holds q_s and k_pqc,s, so she knows the test key.

Both of the test session's key sources are broken: the PQC part by the reveal in step 2, and the QKD part by the reuse and the reveals in step 4. So this does not break the hybrid guarantee (secrecy while at least one source is intact). It breaks our lemma, because P1 and P3 count only QKD-LEAK and QKD-OVERRIDE as a broken QKD source, not reuse. The same trace also falsifies `P1_secrecy_bob` in this configuration (marked F* in Section 1.1), and the mirror trace for Alice's sessions is expected.

Capability: key reuse across SAE pairs (outside the paper's model, which deletes keys after delivery and has a single tenant: Sec. 2.5 and 4.1), a KEM-secret reveal of the test session, and two reveals in another session. What it does show is a practical point: a key server that reuses keys turns a reveal in one tenant's session into a QKD-key leak for another tenant. A version of P1 and P3 that also counts reuse of the session's QKD key as a broken source would test the hybrid guarantee itself under reuse. It is not in the model yet: adding it is a model change, so it is your call (and it would go in before the Mac run).

## 3. RQ2 and H2: the XOR-combiner dispute (Step 26)

RQ2: under A1–A5, does the XOR combination in Hövelmanns et al.'s full protocol, protected by its two one-time MACs, satisfy P5 in each of the four oracle settings? H2 predicted that P5 holds in the honest and leak settings and fails under override or reuse.

| Setting | P5, Alice's session | P5, Bob's session | Dependent-key attack found? |
|---|---|---|---|
| Honest | verified | verified | No |
| Leak | verified | verified | No |
| Override, whole keys | verified | no verdict | No |
| Override, split keys | no verdict | no verdict | No |
| Reuse | no verdict | no verdict | No |
| Override + reuse | no verdict | no verdict | No |

No trace exists to explain here: no P5 lemma on the published protocol was falsified. The traces that do exist come from runs that change something: the binding-off variant (2.4) needs override or reuse and a key-ID swap; the reversed-order control (2.2) needs override with split keys.

**H2 decision.** By its pre-registered rule, H2 is supported only if P5 fails under override or reuse; no such failure was found, so H2 is **not supported**. It is refuted only if P5 is verified in all four settings; P5 has no verdict for Bob under override or for either role under reuse, so it is **not refuted yet** either. Every verdict obtained so far points to refuted, and the verified helper lemmas give an argument (Section 9, not a proof) that P5 holds in the open cells too. The Mac's 8-hour runs decide.

### Clermont and Henrich's claim

Clermont and Henrich write that Hövelmanns et al. "use an XOR-based combiner that introduces a dependent-key vulnerability" (Section 1.1, citing Backendal, Clermont, Fischlin and Günther, EUROCRYPT 2025, for the fix: a combiner that binds context to the final key).

- **For the XOR of the two keys on its own, our results support the claim.** Without the MACs, Tamarin finds the Dependent-Key attack of Fig. 5 (S2, `fig5-replay.md`). With the key ID out of the MACs, it finds dependent keys under override and reuse (2.4). Hövelmanns et al. make the same point themselves: they advise against "simply XORing the keys" (Sec. 1.1) and add the MACs for that reason (Sec. 3.3).
- **For the full protocol with its MACs, our results do not support the claim**, in the settings where P5 has a verdict: honest, leak, and override (Alice). The MACs bind the context (transcript, key ID, both identities) to the session rather than to the key. The session key is still k_qkd,s ⊕ k_pqc,s, but a session whose transcript differs from its peer's aborts, so no two non-partner sessions end with keys related through the XOR.
- **This does not contradict the claim in general.** A symbolic result says nothing about attacks outside the model: some bits of a key leaking, a KEM whose key does not depend on the public key, state reveals, or a computational attack on the MACs. Clermont and Henrich do not say which attack they have in mind.
- **The split-key trace (2.3) is not a dependent-key attack:** no session key leaks. But it shows the binding's limit: the MACs authenticate only the MAC part of the QKD key, so the context is bound to the session but not to all of the key. Clermont and Henrich's remedy, binding context into the final key, would close it, and so would deriving the MAC key from the whole QKD key.

### What can and cannot be claimed

Can be claimed, worded as the methodology asks:
- "Under A1–A5, no symbolic dependent-key attack on Hövelmanns et al.'s full protocol was found; P5 was verified in the honest and leak settings, and for the initiator under override."
- "Under A1–A5, a symbolic dependent-key attack was found when the key ID and the party IDs are left out of the MACs, under QKD-OVERRIDE (and a key-ID-confusion trace under key reuse)."
- "Under A1–A5, with an attacker who sets each part of an overridden QKD key, two partner sessions can accept with different session keys under one key ID."

Cannot be claimed:
- That the protocol is secure. "Verified" means no Dolev–Yao attack with perfect primitives under A1–A5. It gives no bound on an attacker's advantage and does not confirm the paper's computational proof (limitation L1).
- Anything for the cells without a verdict: no verdict is not a proof.
- Anything about state reveals (not modelled) or partial key leakage.
- That a bounded result holds for more sessions than the bound.

## 4. H1 for this design

H1 predicts that the MAC-bound design satisfies P1–P5 in all four settings. Its decision rule looks only at P4 and P5: it is refuted if a bound design has a falsified P4 or P5 lemma.

- **Published protocol, binding on.** P4 is verified in the honest, leak, override (whole keys) and reuse settings, and no P5 lemma was falsified (Section 3). Under override with split keys, the trace in 2.3 falsifies `P4_same_kid_same_key`. Counting the split-key setting as the override setting (the paper's QKD-OVERRIDE sets the whole bit string, so it is the more faithful one), **H1 is refuted for Hövelmanns et al.** Read with H1's intent: the key ID is bound, but only half of the QKD key is authenticated, so the bound key ID does not determine the session key when the key server is corrupt. If only whole-key override counted, the P4 part of H1 would hold for this design, and the P5 part would wait for the open cells.
- **Binding off** (our variant). P4 and P5 fail under override and reuse and hold in the honest and leak settings (2.4). This is what H1 predicts for designs that leave the key ID unbound, and it shows where the binding does its work: against a misbehaving key server, not an honest one.
- **P1–P3 are outside the decision rule.** P2 fails for Bob in every setting, as it must in a two-message protocol without key confirmation (2.1). This is the case H3 is about.

Which reading of H1 to report (split keys counted or not) is a decision for me and my supervisor. The split-key equations were added before any result in the override setting existed (Section 9).

## 5. Disclosure plan

The plan (methodology, Section 8) starts when Track A finds an attack on the published protocol that works inside the authors' own assumptions. No trace here does:

| Trace | On the published protocol? | Inside the paper's assumptions and claims? |
|---|---|---|
| P2 for Bob (2.1) | Yes | Outside its claims: the paper claims key indistinguishability, not explicit agreement, and no two-message protocol can give the responder agreement |
| Reversed MAC order (2.2) | No: the variant the paper itself shows to be insecure (p. 28) | Not applicable |
| Split-key partners with different keys (2.3) | Yes | Outside its claims: it needs a Corrupt QKD key, which the paper's correctness excludes (Def. 4.1); the paper claims no agreement on keys; secrecy is not broken |
| Binding off, override and reuse (2.4) | No: our variant without the key ID and party IDs in the MACs | Not applicable |
| P3 for Bob under reuse (2.5) | Yes | Outside: needs key reuse, across tenants, which the paper's oracle rules out (it deletes keys after delivery and has one tenant); both key sources are broken, so the paper's claim is not contradicted |

So the disclosure plan is not triggered. As Section 8 asks for attacks outside the authors' assumptions, the authors still get the write-up before anything is published, with the split-key observation (2.3) worded as a remark about correctness under QKD-OVERRIDE, not as an attack. Oracle-mismatch rows 6 and 7 (leak after delivery, multi-tenancy) play no part in any trace here: none uses QKD-LEAK, and each involves a single pair of SAEs.

## 6. Step 25: the model against Fig. 4 and Fig. 9, message by message

| Fig. 9 lines | Paper | Model | Difference | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| 01–05 (Init, Alice) | (c_b, k_b) ← Encaps_stat(pk_B); (pk_e, sk_e) ← KeyGen_eph(); m1 = (c_b, pk_e) | `A_1`: c_b = aenc(~rb, pk_B), k_b = kemkey(~rb, pk_B), pk_e = pk(~ske); Out(m1) | None in the messages. KEM as in choice 1 below | See choice 1 | No |
| 06–07 (SendM1, Bob) | Parse m1, k_b' ← Decaps_stat(sk_B, c_b) | `B_1`: decapsulation by pattern matching on aenc(rb, pk(skB)) | A ciphertext that does not decapsulate stops the session (choice 2) | Unlikely | No |
| 08–10 | (c_a, k_a) ← Encaps_stat(pk_A); (c_e, k_e) ← Encaps_eph(pk_e); k_pqc = KDF(k_b', k_a, k_e) | `B_2`: c_a = aenc(~ra, pk_A), c_e = aenc(~re, pk_e), k_pqc = kdf(<k_b, k_a, k_e>) | None | No | No |
| 11 | (kID, k_qkd) ← QKD-GET-KEY(sID, ℓ) | `B_1` sends GetKeyReq; `B_2` takes GetKeyResp | Bob asks for the QKD key before his two encapsulations, not after. Nothing is sent in between | No | No |
| 12–15 | t = (m1, (c_a, c_e, kID)); Combine(j, i, t, k_qkd, k_pqc), with i_I = Alice and i_R = Bob; m2 = (c_a, c_e, kID, τ1, τ2); Bob outputs k_sess | `B_2`: t = <c_b, pk_e, c_a, c_e, kID>, τ1 = tq(...), τ2 = tp(...), k = qs(q) ⊕ ps(k_pqc); `B_Accept`; Out(m2) | None. Bob accepts when he sends m2, as in the paper | No | No |
| 16–20 (SendM2, Alice) | Parse m2 and state; k_a' ← Decaps_stat(sk_A, c_a); k_e' ← Decaps_eph(sk_e, c_e); k_pqc = KDF(k_b, k_a', k_e') | `A_2`: pattern matching on both ciphertexts | As lines 06–07 | Unlikely | No |
| 21–22 | k_qkd ← QKD-GET-KEY-WITH-ID(sID, kID); abort if ⊥ | `A_2` sends GetKeyWithIDReq; `A_3` takes GetKeyWithIDResp. A refused request gets no answer and the session stops | None | No | No |
| 23–26 | t as Bob's; Combine(i, j, t, ...); abort unless both tags equal Alice's own; output k_sess | `A_3`: `Eq(τ1, tq(...))`, `Eq(τ2, tp(...))` with Alice's own keys and t; `A_Accept` | None. Both tags are recomputed from scratch, as in line 24 | No | No |
| 27–32 (Combine) | k_qkd = k_qkd,m ∥ k_qkd,s; k_pqc = k_pqc,m ∥ k_pqc,s; k_sess = k_qkd,s ⊕ k_pqc,s; τ1 = MAC(qkd)_{k_qkd,m}((t, i_I, i_R)); τ2 = MAC(pqc)_{k_pqc,m}((t, τ1, i_I, i_R)) | qm/qs and pm/ps; macq, macp; XOR built-in | Choices 3–5 | See choices 3–5 | No |

Fields left out: none. Key-derivation inputs that differ: none. Authentication weakened or strengthened: none in the protocol; the attacker model differs (choices 6–8). Assumptions added: A1–A5, a static key pair per party (`OneStaticKeyPerParty`), and the ETSI 014 oracle of S1.

## 7. Modelling choices

| # | Paper element | Model element | Simplification | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|---|
| 1 | Generic KEMs Encaps_stat, Encaps_eph (Def. 2.3); the implementation uses ML-KEM-768 and X25519MLKEM768 | aenc(r, pk) with key kemkey(r, pk), which depends on the public key | KEM keys are bound to the public key, for honest and malicious key pairs alike | Yes: attacks that need a KEM whose key does not depend on the public key. S2 found one on the protocol without MACs; with the MACs τ2 covers pk_e, and S2 verified P5's predecessor with both KEM models. ML-KEM gives this binding only for honestly generated keys (LEAK-BIND-K-PK, not MAL-BIND-K-PK; Krämer, Weishäupl and Struck, ePrint 2024/1233) | No |
| 2 | ML-KEM decapsulation with implicit rejection | Pattern matching: a bad ciphertext stops the session | | Unlikely: a rejected session computes a key nobody knows | No |
| 3 | MAC(qkd) information-theoretic, MAC(pqc) canonical (p. 27–28) | Free functions macq/2, macp/2 | Symbolic MACs are unforgeable and deterministic | No: the paper assumes both MACs unforgeable and canonical | No |
| 4 | Key splitting k = k_m ∥ k_s (l. 27–28) | qm/qs and pm/ps, free functions. With `-D=OVERRIDE -D=SPLIT_KEYS`: qm(<x, y>) = x and qs(<x, y>) = y | Honest QKD keys are fresh names whose two parts are independent; k_pqc's parts are free functions of a KDF output. In the main OVERRIDE runs the attacker chooses a whole key, so it cannot keep one part and change the other | Yes in the main OVERRIDE runs: attacks that need different parts, such as the paper's own example on the reversed MAC order (p. 28). The `override_split` and `override_rev` runs give the attacker that power (the equations make most all-traces proofs run out of memory, so they are a flag, not the default). Attacks on some bits of a key are not modelled (L3) | No |
| 5 | XOR of k_qkd,s and k_pqc,s | Tamarin's built-in XOR | Exact for the XOR | No | No |
| 6 | KDF in the QROM | Free function kdf/1 | Perfect KDF | No | No |
| 7 | QKD oracle, Fig. 6 (single tenancy; Honest and Revealed keys delivered once, Corrupt keys possibly more than once) | `oracle.splib` from S1 (ETSI 014: any number of SAE pairs, one-time delivery, one attacker power at a time) | See `oracle-mismatch.md`. Three rows matter here: (row 5) an overridden key is delivered once unless REUSE is also on, so the combined run `override_reuse` stands in for the paper's repeated delivery; (row 6) LEAK reads the log after delivery; (row 7) multi-tenancy is more attack surface than the paper's single tenancy | Row 5: yes in principle, hence the combined run | Rows 6 and 7: attacks outside the paper's model. Every trace is checked for both before it is called "inside the authors' model" |
| 8 | Adversary: SEND, REVEAL, CORRUPT, REVEAL-STATE, QKD-LEAK, QKD-OVERRIDE (Sec. 4.2) | Network; `RevealKey`; `RevealLtk` (-D=LTK); `RevealKEM` (-D=KEMREV, reveals k_pqc after the session accepts); oracle rules | No REVEAL-STATE. RevealKEM stands for "the PQC part of this session is broken" | Yes: attacks that need a state reveal, including the paper's own AttackPQC (reveal Alice's state to get k_b, break QKD, complete Bob's session; p. 24) and the MEX cases | No: RevealKEM is an extra power, and every lemma lists it as a way to break the PQC source |
| 9 | Security notion: key indistinguishability (IND-AA-PQC, IND-StAA-PQC, IND-AA-QKD), cleanness predicates, matching sessions | P1–P5 as trace properties; partners = intended peers of each other, different roles, same transcript (c_b, pk_e, c_a, c_e, kID, τ1, τ2) | Symbolic secrecy instead of indistinguishability. P2 asks for explicit agreement, which the paper does not claim | Yes: attacks on indistinguishability that never reveal the key symbolically | For P2 only: P2 for Bob is stronger than any claim in the paper (Section 2) |
| 10 | Parties and sessions | Any number of registered parties, one static key pair each, unbounded sessions (A5) | | No | No |

Combinations of the attacker's powers are used one oracle setting at a time, plus `override_reuse` for P5.

## 8. The lemmas against the paper's claims (Step 25)

The paper proves key indistinguishability in three games (Sec. 4.3, Thm 5.2 and Thm 5.5): the session key is secure if its PQC part is not trivially broken, or if it used an Honest QKD key. It claims no explicit authentication. Partners ("matching sessions") have the same owner and peer the other way round, the same transcript and different roles.

| Lemma | Paper | Same, stronger or weaker? |
|---|---|---|
| `executable` | Correctness (Def. 4.1, Thm 5.1) | Weaker: one honest run exists. `P4_same_kid_same_key` in the honest setting adds that partners always end with the same key |
| P1 `P1_secrecy_alice/bob` | Thm 5.2 (PQC-based) and Thm 5.5 (QKD-based): secure if either part is clean | Close. QKD broken = its key ID leaked or overridden (TrivialQKD). PQC broken = the KEM secret of the session or its partner revealed, or the peer's long-term key revealed at any time. That last exception is broader than TrivialPQC case 4, which applies only when there is no matching session, so P1 claims a little less than the paper there. There is no state reveal, so the attacker is weaker than the paper's (choice 8). Under REUSE, which is outside the paper's model, reuse does not count as QKD broken |
| P2 `P2_agreement_alice/bob` | Not claimed. The rule that an attacker who creates two matching sessions wins (Sec. 4.3, p. 23) is the injectivity part | Stronger than the paper for both sides. For Bob it cannot hold in any two-message protocol |
| P3 `P3_forward_secrecy_alice/bob` | Sec. 3.2 "Forward secrecy": full forward secrecy against active attackers while QKD is secure; only weak forward secrecy when QKD is broken, because no two-message KEM protocol can do better [Kra05] | P3 asks for full forward secrecy in every setting, so it is stronger than the paper whenever QKD is broken (LEAK, OVERRIDE). A P3 failure there that needs an active impersonation is the known limit, not an attack |
| P4 `P4_same_key_same_kid`, `P4_same_kid_same_key` | No counterpart. Closest: correctness for non-Corrupt keys, and the Fig. 5 discussion of swapped key IDs | Our own property (key-ID handling) |
| P5 `P5_dependent_key_alice/bob` | The Dependent-Key attack of Sec. 3.3: learn a session key by revealing sessions that do not match it. Thm 5.2 covers this when QKD is broken (REVEAL on non-matching sessions keeps the PQC part clean) and Thm 5.5 when it is not | Same idea, symbolically. Only session-key reveals, no oracle exception, partners by transcript. The paper's claims imply P5 in the honest, LEAK and OVERRIDE settings; REUSE is outside its model |

The guided lemmas (`split_key_partners_differ`, `nonpartners_same_key`) and the helper lemmas (`kp_secret`, `kp_at_most_two`, `kp_shared_means_partners`) are search aids, not properties of the paper.

## 9. Lemmas without a verdict, and what was tried

The methodology (Section 3) lists the aids in this order: a sources lemma or `--auto-sources`, then `[reuse]` helper lemmas, then a proof-ranking oracle. Here is what was tried, in the order it happened:

1. **Sources.** Tamarin reports no partial deconstructions for this model, so a sources lemma or `--auto-sources` has nothing to fix.
2. **Memory.** Without a cap, P5 under override (Bob) and reuse used up the cloud's ~6 GB in 2–8 minutes (`runs-no-heap-cap.csv`). With GHC's heap capped at 5.4 GB (`+RTS -M5400m`, `--heap 5400m`), the garbage collector compacts instead of copying near the cap, and the same runs keep going until the time limit instead. Every result in Section 1 uses the cap.
3. **Helper lemmas** (`-D=HELPERS`):
   - `kp_secret`: no session's k_pqc is ever known.
   - `kp_at_most_two`: at most two sessions hold the same k_pqc.
   - `kp_shared_means_partners`: an Alice and a Bob session that hold the same k_pqc are partners.

   All three are verified under reuse and override in 4–14 s. They did not bring P5 under reuse, or for Bob under override, within 15 minutes. P5 for Alice under override takes 3,413 steps with them and 3,552 without.
4. **A stronger attacker.** P5 says nothing about the oracle, so a proof with QKD-LEAK added to a setting would also prove the setting alone (adding a rule only adds traces). LEAK alone is quick (237 and 461 steps), but reuse + leak and override + leak both ran out of time (15 min).
5. **Bounded runs** (`-D=BOUND2`: at most two Alice and two Bob sessions; results labelled "bounded", A5): the three helper lemmas are verified under the bound too (4–13 s), but P5 got no verdict within 5 minutes, for either role, under reuse or under override. Bounding the sessions does not tame the XOR search here.
6. **Split keys.** With qm(<x, y>) = x and qs(<x, y>) = y always on under override, even `executable` took 47 s and 1.9 GB (4 s and 0.2 GB without), and P4 and P5 ran out of memory. So the equations are a separate flag (`-D=SPLIT_KEYS`) for the runs that need them. They were added for fidelity to the paper's QKD-OVERRIDE, before any result in the override setting existed. The split-key traces were found with guided exists-trace lemmas: the unpinned `split_key_partners_differ` in 37 s, and the pinned `rev_nonpartners_same_key_pinned` in 25 s. Two other guided lemmas found nothing within 10 minutes: `nonpartners_same_key` on the published order, and `split_partners_differ_pinned` (a pinned version of `split_key_partners_differ`, added after the first runs; Section 1.2).
7. **Not tried:** a proof-ranking oracle, the last aid in the methodology. It is the next step if the Mac runs leave P5 under reuse open.

**An argument, not a proof, for P5 in the cells without a verdict.** In the P5 runs the attacker has session-key reveals only. Then:
1. No session's k_pqc is ever known to the attacker (`kp_secret`, verified in REUSE and OVERRIDE in seconds): k_pqc is a KDF of three KEM keys, and one of them is always encapsulated by an honest party to an honest static key (k_b in Alice's sessions, k_a in Bob's).
2. So the session part ps(k_pqc) of a key reaches the attacker only inside revealed session keys of sessions that hold that k_pqc.
3. At most two sessions hold a given k_pqc (`kp_at_most_two`, verified), and an Alice and a Bob session that hold the same one are partners (`kp_shared_means_partners`, verified): Alice checks τ2, which only a holder of k_pqc can make, and τ2 covers the transcript, τ1 and both identities.
4. So the only session keys that contain ps(k*_pqc) are the test session's and its partner's, and P5 rules out revealing either. An XOR of other revealed keys never contains ps(k*_pqc), whatever QKD keys those sessions share through reuse or override, so it never equals the test key.

Step 4 is the XOR reasoning that Tamarin did not finish within the triage limits. Until a run finishes it, the cells stay inconclusive; the argument only says which verdict to expect.

## 10. Rerun on the Mac

The cloud results above are a triage: every lemma got at most 15 minutes (5 or 10 minutes for the search aids and for P1 and P3 in the heavier settings) and a 5.4 GB heap. The methodology gives each lemma 4 h, and P4 and P5 8 h. The Mac run gives every lemma its full limit, with the same 5.4 GB heap cap, so that "out of memory" means the same on both machines and the Mac stays usable. It uses `tamarin/plans/hovelmanns-final.txt`: the 78 runs of the plan without the search aids, which were tried in the cloud (Section 9).

```bash
cd ~/Projects/binding-matters && caffeinate -dimsu python3 tamarin/prove.py tamarin/models/hovelmanns.spthy tamarin/plans/hovelmanns-final.txt tamarin/results/hovelmanns-mac --design hovelmanns --heap 5400m --skip-done --order-from tamarin/results/hovelmanns-cloud/runs.csv
```

- **Order.** First the 51 runs that reached a verdict in the cloud, quickest first (about half an hour in the cloud). Then the 27 without one, each up to its full limit, in this order:
  1. the published protocol's P5 cells: override (Bob), reuse, override + reuse;
  2. its P1 and P3 cells;
  3. the variants: split keys, reversed order, binding off.
- **Time.** If every long run used its full limit, the second part would take about 160 h. So the run is meant to be stopped and resumed.
- **Stop and resume.** Stop it at any time with Ctrl-C. The same command resumes: `--skip-done` skips every run already in `tamarin/results/hovelmanns-mac/runs.csv` for this model file.
- **When to run it.** Plugged in, with other apps closed, and never while an E1 session is running.
- **Preview.** Adding `--dry-run` to the command lists the runs in order with their limits and starts nothing.
- **Afterwards.** When it stops, `python3 tamarin/verdicts.py` adds the Mac rows to `tamarin/results/verdicts.csv`, next to the cloud rows.
<!-- AI-END A-028 -->
