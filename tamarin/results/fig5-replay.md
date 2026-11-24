<!-- AI-BEGIN A-024 -->
# Fig. 5 replay on the ETSI 014 oracle (VA2, Step 24, sprint S2)

Model: `tamarin/models/hovelmanns_fig5_replay.spthy`, which uses the shared oracle `tamarin/models/oracle.splib` in the honest setting unless a flag says otherwise. Run: `bash tamarin/run_fig5.sh`. Tamarin 1.12.0, Maude 3.5.1. Paper: Hövelmanns, Planken, Schaffner and Verschoor, *QKD Oracles for Authenticated Key Exchange*, ePrint 2025/1671, version of 15 Sep 2025, Section 3.3, Fig. 4, Fig. 5 and Fig. 9.

All results are symbolic: Dolev–Yao, under A1–A5 and the modelling choices at the end of this note.

## Verdict

**VA2 passes.**

1. **Without the MACs, Tamarin finds the Dependent-Key attack of Fig. 5 itself.** It has two Alice and two Bob sessions, the key IDs are swapped on the way to Alice, and it needs three session-key reveals. Tamarin finds it in two ways:
   - The all-traces lemma `dependent_key_alice` finds it without any hint about the attack. The only search aid is the two-party restriction, which can only remove attacks, never add one.
   - The exists-trace lemma `fig5_attack_trace` replays the exact shape of Fig. 5.
2. **Three reveals are the minimum in this model**, with a KEM whose key depends on the public key (as in ML-KEM). `no_key_replication` is verified: no non-matching sessions share a key, so one reveal is never enough. The XOR algebra rules out two reveals (section 5).
3. **With a KEM whose key does not depend on the public key, the first attack Tamarin finds is a stronger variant.** It needs one reveal and no key-ID swap: the attacker encapsulates Bob's ephemeral key again to Alice's public key (key replication). This is not Fig. 5. It needs a KEM in which an attacker who knows a key can encapsulate it to another public key. The IND-CPA and IND-CCA notions the paper uses (Definition 2.3) do not rule such a KEM out; ML-KEM does.
4. **With the two MACs (Fig. 4 and Fig. 9), the attack disappears for the right reason.**
   - Alice never accepts a key ID from a different exchange: `swapped_kid_accepted` finds no trace.
   - The protocol still runs: `executable` is verified.
   - Both dependent-key lemmas are verified, with both KEM models, and also with a leaking oracle.

## 1. Results (cloud run)

Cloud run of 24 Nov 2026 (2 vCPUs, 5.8 GB memory limit): all 21 verdicts as expected (`tamarin/results/fig5_summary_cloud.txt`).

| Variant | Lemma | Verdict | Time | Peak memory |
|---|---|---|---|---|
| No MACs | `executable` | verified (11 steps) | 5 s | 84 MB |
| No MACs | `swapped_kid_accepted` | verified (12 steps) | 6 s | 111 MB |
| No MACs | `fig5_attack_trace` | verified (37 steps) | 47 s | 381 MB |
| No MACs | `no_key_replication` | verified (6 steps) | 4 s | 87 MB |
| No MACs, two-party aid | `dependent_key_alice` | falsified - found trace (30 steps) | 279 s | 4,846 MB |
| No MACs, non-binding KEM | `executable` | verified (11 steps) | 5 s | 83 MB |
| No MACs, non-binding KEM | `no_key_replication` | falsified - found trace (13 steps) | 5 s | 87 MB |
| No MACs, non-binding KEM | `dependent_key_bob` | falsified - found trace (15 steps) | 15 s | 230 MB |
| No MACs, non-binding KEM | `dependent_key_alice` | falsified - found trace (15 steps) | 343 s | 5,629 MB |
| MACs | `executable` | verified (13 steps) | 7 s | 103 MB |
| MACs | `swapped_kid_accepted` | falsified - no trace found (38 steps) | 8 s | 109 MB |
| MACs | `dependent_key_alice` | verified (109 steps) | 11 s | 160 MB |
| MACs | `dependent_key_bob` | verified (206 steps) | 19 s | 231 MB |
| MACs | `no_key_replication` | verified (6 steps) | 6 s | 91 MB |
| MACs, non-binding KEM | `executable` | verified (13 steps) | 6 s | 102 MB |
| MACs, non-binding KEM | `swapped_kid_accepted` | falsified - no trace found (38 steps) | 7 s | 109 MB |
| MACs, non-binding KEM | `dependent_key_alice` | verified (123 steps) | 12 s | 155 MB |
| MACs, non-binding KEM | `dependent_key_bob` | verified (232 steps) | 21 s | 237 MB |
| MACs, non-binding KEM | `no_key_replication` | verified (12 steps) | 5 s | 90 MB |
| MACs, LEAK oracle | `dependent_key_alice` | verified (237 steps) | 23 s | 265 MB |
| MACs, LEAK oracle | `dependent_key_bob` | verified (461 steps) | 49 s | 437 MB |

The trace files are in `tamarin/results/fig5-cloud/`: `<run>__<lemma>.json` and `.dot` for every trace found, with the text output in `.txt`. The traces are also drawn as SVG in `tamarin/results/fig5-traces/`, and their steps are written out in `tamarin/results/fig5-traces/steps.txt` (made by `tamarin/trace_steps.py`).

## 2. Walkthrough: Fig. 5 as Tamarin finds it

Trace: `nomac_2p__dependent_key_alice`, found unaided with the two-party aid. The same shape comes from `nomac__fig5_attack_trace`.

Sessions: Alice's test session S\*A and her other session S'A; Bob's sessions SB and S'B. Bob is the master SAE and Alice the slave.

| Step | What happens | Rule → action fact in the model |
|---|---|---|
| 1 | Alice and Bob each have a static KEM key pair, and each knows the other's public key | `Register` → `Register(P)` |
| 2 | Alice starts two sessions. Each sends c_b (a key encapsulated to Bob's static key) and a fresh ephemeral public key pk_e | `A_1` → `A_Start` |
| 3 | Mallory delivers both messages unchanged: S\*A's goes to SB, S'A's goes to S'B | `B_1` → `B_Start`, `GetKeyReq` |
| 4 | Each Bob session asks the key server for a key. SB gets (kID, q) and S'B gets (kID', q') | `KME_GetKey` → `MasterGot(Bob, Alice, kID, q)` |
| 5 | Each Bob session encapsulates k_a to Alice's static key and k_e to pk_e, and computes k_pqc = KDF(k_b, k_a, k_e). It outputs k_B = k_pqc ⊕ q (for S'B: k'_B = k'_pqc ⊕ q') and sends (c_a, c_e, kID) | `B_2` → `B_Accept` |
| 6 | Mallory reveals both Bob keys | `Reveal_Key` → `RevealKey(SB)`, `RevealKey(S'B)` |
| 7 | Mallory delivers each Bob message to the right Alice session but swaps the key IDs: S\*A gets (c_a, c_e, kID'), and S'A gets (c'_a, c'_e, kID) | `A_2` → `GetKeyWithIDReq` |
| 8 | Each Alice session fetches the QKD key for the ID it received: S\*A gets q', and S'A gets q. The key server's checks pass: both keys were issued by Bob for Alice, and each ID is fetched once | `KME_GetKeyWithIDs` → `SlaveGot(Bob, Alice, kID', q')` |
| 9 | S\*A outputs k\*_A = k_pqc ⊕ q', and S'A outputs k'_A = k'_pqc ⊕ q | `A_3` → `A_Accept` |
| 10 | Mallory reveals S'A | `RevealKey(S'A)` |
| 11 | Mallory computes k'_A ⊕ k_B ⊕ k'_B = (k'_pqc ⊕ q) ⊕ (k_pqc ⊕ q) ⊕ (k'_pqc ⊕ q') = k_pqc ⊕ q' = k\*_A | the attacker's own XOR steps, then `K(k*_A)` |

Every reveal is allowed. S\*A has no matching session: SB has the same ciphertexts but kID instead of kID', and S'B has other ciphertexts. So the attacker learns the test key without revealing the test session or a session matching it. Tamarin's graph draws some reveals twice; the three revealed sessions are S'A, SB and S'B. In the trace, the honest oracle is never misused. Only the network and the three reveals are used.

## 3. Walkthrough: the one-reveal variant (KEM whose key does not depend on the public key)

Trace: `nomac_nobind__dependent_key_alice`. The mirror image for Bob is `nomac_nobind__dependent_key_bob`.

| Step | What happens | Rule → action fact |
|---|---|---|
| 1 | Alice's session S_A sends (c_b, pk_e) | `A_1` |
| 2 | Mallory replaces pk_e with her own public key pk(x) and sends (c_b, pk(x)) to Bob's session S_B | `B_1` (input `<c_b, pk(x)>`) |
| 3 | Bob gets (kID, q). He encapsulates k_a to Alice's static key and k_e to pk(x), which is Mallory's key. He outputs k_B = KDF(k_b, k_a, k_e) ⊕ q and sends (c_a, c_e, kID) | `KME_GetKey`, `B_2` → `B_Accept` |
| 4 | Mallory decapsulates c_e with x and learns k_e. Because the KEM key does not depend on the public key, she can encapsulate the same k_e to Alice's real pk_e | the attacker's own steps |
| 5 | Mallory reveals k_B. This is allowed: Bob's transcript contains pk(x) and Alice's contains pk_e, so the two sessions do not match | `RevealKey(S_B)` |
| 6 | Alice gets (c_a, c*_e, kID), fetches q and decapsulates. She gets the same k_b, k_a and k_e, so k_A = k_B | `A_2`, `KME_GetKeyWithIDs`, `A_3` → `A_Accept` |

The attack needs one reveal and no key-ID swap, and the XOR plays no part. It is a key-replication attack: two non-matching sessions hold the same key (`no_key_replication` falsified). Two things block it:
- **A KEM whose key depends on the public key** (default model): Alice then gets K(m, pk_e), which differs from Bob's K(m, pk(x)). `no_key_replication` is verified.
- **The MACs:** τ2 covers the transcript, and the transcript contains pk_e.

KEM binding properties of this kind are studied by Cremers, Dax and Medinger (*Keeping Up with the KEMs*, ePrint 2023/1933). For ML-KEM, binding of the shared key to the public key holds against leaked keys but not against maliciously generated keys (Krämer, Weishäupl and Struck, ePrint 2024/1233). Both still need to go into Zotero.

## 4. Why the MACs remove both attacks

With the MACs, Bob sends τ1 = MAC^(qkd) under the QKD key's MAC part, over (t, Alice, Bob), and τ2 = MAC^(pqc) under k_pqc's MAC part, over (t, τ1, Alice, Bob). Here t = (c_b, pk_e, c_a, c_e, kID). Alice recomputes both tags over her own t.

- **Fig. 5.** After the swap, Alice's t contains kID' where Bob's contained kID, so τ1 does not verify. Mallory cannot make a new τ1, because she does not know q. Even if she could (when q leaks), she still could not make τ2, because she does not know k_pqc. In the model, `swapped_kid_accepted` finds no trace, with either KEM model.
- **One-reveal variant.** Alice's t contains pk_e and Bob's contains pk(x), so τ2 does not verify, and Mallory does not know k_pqc's MAC part.

In both cases the attack fails because Alice rejects the modified run. `executable` (verified) shows that honest runs still complete. Both dependent-key lemmas are verified with MACs, with either KEM model, and with the LEAK oracle.

## 5. Why three reveals are the minimum (default KEM, honest oracle, session-key reveals only)

The test key is KDF(X\*) ⊕ q\*. The attacker cannot compute KDF(X) for any session between honest parties, because X contains k_a or k_b, which are encapsulated to a static key she does not hold. She cannot learn any QKD key either, because the oracle is honest. So KDF(X\*) and q\* can only reach her inside revealed session keys, each of the form KDF(X_i) ⊕ q_i. She must therefore pick a set S of revealed keys whose XOR leaves exactly {KDF(X\*), q\*}.

- **|S| = 1:** the revealed session holds the same key, which is key replication. `no_key_replication` excludes it between Alice and Bob. Two Alice sessions, or two Bob sessions, cannot share a key, because each uses a fresh k_b or its own key ID.
- **|S| = 2:** what is left is two KDF terms, two q terms, or nothing. It is never one of each.
- **|S| = 3:** the only possibility is the Fig. 5 shape: one session shares k_pqc with the test session (Bob's partner in the PQC exchange), one shares q\* (the Bob session that issued kID'), and the third closes both pairs (Alice's other session).

This is an argument, not a Tamarin proof. The all-traces lemma that checks it directly ran out of memory: 5.8 GB, in both KEM models.

## 6. Preview for S5 (not the H2 decision)

The MAC version under the other oracle settings, cloud run of 23 Nov, with session-key reveals only:

| Setting | `dependent_key_alice` | `dependent_key_bob` |
|---|---|---|
| LEAK | verified | verified |
| OVERRIDE | verified (3,552 steps, 437 s, 4.7 GB) | no verdict: out of memory at 5.8 GB |
| REUSE | no verdict: out of memory at 5.8 GB | no verdict: out of memory at 5.8 GB |
| OVERRIDE + REUSE | no verdict: out of memory at 5.8 GB | no verdict: out of memory at 5.8 GB |

H2 asks about P5 in the full model, with corruption and state reveals as well. These runs are only a preview of the heavier settings, which need helper lemmas or more memory in S5.

## 7. Step 24 questions

1. **Walk through the attack and map each step to the model.** See sections 2 and 3.
2. **If Tamarin does not find the attack, what blocks it?** Tamarin does find it. Without the search aid, the unguided all-traces search ran out of memory (5.8 GB) before reaching a verdict. This is a matter of search size, not modelling: the same model contains the attack (`fig5_attack_trace`), and the two-party aid only removes behaviours. Matching sessions, key-ID control (the attacker chooses which key ID Alice receives), reveals and XOR terms all behave as needed.
3. **Is a different trace the same attack, a variant, or one that needs a power the paper's model lacks?** With a KEM whose key depends on the public key, the attack is Fig. 5 itself, with three reveals. With a KEM whose key does not, it is a variant with one reveal. That variant needs no oracle power, only a KEM that lets an attacker encapsulate a known key again. IND-CPA and IND-CCA (the paper's Definition 2.3) do not rule such a KEM out. It is an attack on the protocol without MACs, which the paper itself presents as insecure, so it raises no disclosure question.
4. **With the MACs, does the attack disappear for the right reason?** Yes, see section 4.

## Modelling choices

Each simplification is listed with whether it could hide or create an attack, as the methodology (Section 3) requires.

| # | Choice | Paper (Hövelmanns et al., version of 15 Sep 2025) | Could it hide an attack? | Could it create one? |
|---|---|---|---|---|
| 1 | KEM ciphertext `aenc(r, pk)`, decapsulated by pattern matching. The shared key is `kemkey(r, pk)`, so it depends on the recipient's public key | Generic KEMs: `Encaps_stat`, `Encaps_eph` (Fig. 4, Fig. 9) | Yes. It misses attacks that need a KEM whose key does not depend on the public key. That case is run separately with `-D=KEM_NOBIND`. The symbolic binding also holds for malicious key pairs, which is more than ML-KEM gives (ML-KEM is LEAK-BIND-K-PK but not MAL-BIND-K-PK; Krämer, Weishäupl and Struck, ePrint 2024/1233) | No |
| 2 | A ciphertext that does not decapsulate under the session's key stops the session | ML-KEM uses implicit rejection: decapsulation returns a pseudorandom key instead of failing | Unlikely. A rejected session would compute a key that nobody else knows | No |
| 3 | KDF and both MACs are free functions. The split `k_m ∥ k_s` is two free functions of the key | `MAC^(qkd)` is information-theoretic, `MAC^(pqc)` is canonical (Section 5, p. 27–28) | No. Symbolic MACs are unforgeable, as both of the paper's MACs are assumed to be | No |
| 4 | Attacker powers: the network and session-key reveals only. No long-term-key corruption or state reveal | The paper also has corruption and state reveals (Section 4.2) | Yes: attacks that need those powers, including the variants the paper mentions in Section 3.3. These are added in S5 for H1 and H2 | No |
| 5 | Honest QKD oracle | Section 4.1, Fig. 6 | Yes: attacks that need leak, override or reuse. Those settings are run in S5 | No |
| 6 | Matching follows Section 4.3: intended partners, different roles, same transcript (tags included with MACs) | Section 4.3, p. 23 | Not modelled: the rule that an adversary who creates more than one matching session wins (p. 23). Attacks of that kind are missed | No |
| 7 | Bob's two messages are combined into one | Allowed by the Fig. 4 caption and done in Fig. 9 | No | No |
| 8 | Unbounded sessions, any number of parties | Same | No | No |
<!-- AI-END A-024 -->
