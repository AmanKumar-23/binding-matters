<!-- AI-BEGIN A-023 -->
# Oracle sanity check (VA1, Step 23, sprint S1)

Model: `tamarin/models/oracle.spthy`, with the oracle in `tamarin/models/oracle.splib`. Run: `bash tamarin/run_oracle.sh`. Tamarin 1.12.0, Maude 3.5.1. First run in Claude's cloud workspace on 22 Nov 2026 (2 vCPUs, 7 GB RAM). All 71 verdicts were as expected, there were no well-formedness warnings, and the 13 runs took about 90 s in total with at most 164 MB of memory. On 23 Nov the reveal rules in `oracle.splib` were made switchable per model (`#define USES_KEM_SECRETS` and so on; S2 needed this). The cloud rerun after that change gave the same 71 verdicts and step counts (70 s, at most 153 MB); `oracle-cloud/` and `oracle_summary_cloud.txt` now hold that rerun. Raw output and traces are in `tamarin/results/oracle-cloud/` and the summary is `tamarin/results/oracle_summary_cloud.txt`. The Mac rerun writes `oracle-mac/` and `oracle_summary_mac.txt`.

Verdicts are symbolic (Dolev–Yao, under A1–A5). They say nothing about computational or information-theoretic security.

## 1. Lemmas in the four oracle settings

V = verified. F = falsified: an all-traces lemma has a counterexample trace, or an exists-trace lemma has no trace. Every F below is expected and is explained in the last column.

| Lemma | What it checks | Honest | LEAK | OVERRIDE | REUSE | Why each F is expected |
|---|---|---|---|---|---|---|
| `executable` | A master gets a key and a different, named slave fetches the same key, with no attacker power | V | V | V | V | |
| `probe_executable` | The probe exchange completes with equal keys, no reveal and no power | V | V | V | V | |
| `multi_tenant_executable` | Two different SAE pairs each get and deliver their own key | V | V | V | V | |
| `key_id_unique` | No two Get key answers carry the same key ID (ETSI 6.3) | V | V | V | V | |
| `delivery_named_slave_only` | Only the slave named in Get key, for the master that called it, receives the key | V | V | V | V | |
| `delivery_at_most_once` | A key ID is delivered to a slave at most once | V | V | V | **F** | REUSE delivers a key again (`Oracle_Reuse_Deliver`) |
| `delivery_at_most_once_unless_reuse` | Same, unless the reuse power was used | V | V | V | V | |
| `delivered_key_matches` | The slave gets exactly the key the master got for that key ID | V | V | **F** | V | OVERRIDE gives the slave another key (`Oracle_Override_Issue`) |
| `delivered_key_matches_unless_override` | Same, unless the override power was used | V | V | V | V | |
| `qkd_secrecy_master` | The attacker never learns a key delivered to a master | V | **F** | **F** | V | LEAK (`Oracle_Leak`) or an attacker-chosen key (`Oracle_Override_Issue`) |
| `qkd_secrecy_slave` | The attacker never learns a key delivered to a slave | V | **F** | **F** | V | As above |
| `qkd_secrecy_master_unless_leak_or_override` | Same, unless that key was leaked under any ID or chosen by the attacker | V | V | V | V | |
| `qkd_secrecy_slave_unless_leak_or_override` | As above, for the slave | V | V | V | V | |
| `override_pending_usable` | Override while pending can fire: the master keeps a KME key and the slave gets the attacker's key | – | – | V | – | |
| `reuse_issue_usable` | Reuse at issue can fire: one key is handed out under two key IDs | – | – | – | V | |
| `probe_hybrid_secrecy` | A matched probe key stays secret unless a session key was revealed, or the QKD key, the KEM secret and the DH secret were all compromised | V | V | V | V | |
| `probe_all_sources_compromised` (exists) | With all three sources compromised, the attacker learns a matched key without revealing it | **F** | V | V | **F** | Without LEAK or OVERRIDE, the QKD key cannot be compromised |

Read together, the table shows two things. Each power breaks only its own strict lemma. In every setting the "unless" versions hold, so no other rule gives the attacker that power by accident.

## 2. Mutations (VA1)

Each mutation breaks one rule on purpose (`-D=MUT_...`). The matching lemma must then fail, and it does.

| ID | Mutation (`-D` flag) | Rule broken | Lemma that must fail | Result | Counterexample uses | Other lemmas it breaks (full run) |
|---|---|---|---|---|---|---|
| M1 | `MUT_SWAPPED_PAIR` | Get key with key IDs looks up the pair the wrong way round | `executable` | falsified, no trace (5 steps) | — | `probe_executable`; `delivery_named_slave_only`; `delivered_key_matches` and its "unless" version |
| M2 | `MUT_NO_DELETE` | The key is not deleted after delivery (ETSI 5.4 post-condition) | `delivery_at_most_once` | falsified, trace (9 steps) | `KME_GetKeyWithIDs` twice for one key ID | Full run not done: the loop it creates does not terminate (killed at 7 GB), so only the target lemma is proved |
| M3 | `MUT_ANY_SLAVE` | Any SAE may fetch a key issued for another slave (ETSI 5.4: 401) | `delivery_named_slave_only` | falsified, trace (5 steps) | `KME_GetKeyWithIDs` for a third SAE | `delivered_key_matches` and its "unless" version |
| M4 | `MUT_WRONG_KEY` | The slave gets a different key from the master's | `delivered_key_matches` | falsified, trace (5 steps) | `KME_GetKeyWithIDs` | its "unless" version; `executable`, `probe_executable` (no trace) |
| M5 | `MUT_CHANNEL` | The SAE–KME channel is not confidential (A3 broken) | `qkd_secrecy_master` | falsified, trace (4 steps) | `KME_GetKey` sends the key on the network | all four secrecy lemmas; `probe_hybrid_secrecy`; `probe_all_sources_compromised` becomes verified in the honest setting |
| M6 | `MUT_NO_QKD_IN_KDF` | The probe leaves the QKD key out of its KDF | `probe_hybrid_secrecy` | falsified, trace (16 steps) | `Reveal_KEM` and `Reveal_DH`, with no QKD compromise | `probe_all_sources_compromised` becomes verified in the honest setting |
| M7 | `MUT_DEAD_REVEAL` (with LEAK) | The KEM reveal gives the attacker nothing useful | `probe_all_sources_compromised` | falsified, no trace (10 steps) | — | none beyond the two strict secrecy lemmas, which LEAK falsifies anyway |
| M8 | `MUT_DUP_KID` | The KME issues a key ID it already used | `key_id_unique` | falsified, trace (8 steps) | `KME_GetKey_DupKID` | Full run not done: like M2, the mutation creates a loop (no verdict within 120 s) |
| M9 | `MUT_NO_MASTER_CHECK` | The KME ignores the master ID the slave names | `delivery_named_slave_only` | falsified, trace (5 steps) | `KME_GetKeyWithIDs` with another master | `delivered_key_matches` and its "unless" version |

## 3. Changes not tried

These are listed so that nobody reads the table above as complete.
- Multicast (`additional_slave_SAE_IDs`): it is not modelled, because it was cut in the sprint.
- Several keys per request (`number` > 1) and key sizes: one key per request, and the size is abstracted away.
- KME refusals, time-outs and an empty pool (400, 401 and 503): a refused request simply gets no answer. Fallback (P6) is cut.
- A malicious tenant SAE that calls Get key itself: ETSI GS QKD 014 clause 4 assumes every SAE is secure, and so does A3.
- Combined powers (for example OVERRIDE with REUSE): the four settings are used one at a time. Hövelmanns et al.'s override can also deliver an erased key again; here that needs REUSE (see `oracle-mismatch.md`, row 5).
- KME state loss or restart, and several KMEs or trusted nodes: out of scope, because one key server is used (A3).
<!-- AI-END A-023 -->
