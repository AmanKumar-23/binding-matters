<!-- AI-BEGIN A-025 -->
# The four published designs in code (Step 29, sprint S3)

Code: `bench/protocols/` (`framework.py` shared, one module per design, `registry.py` for names). Tests: `tests/test_designs.py`. Run everything on the Mac with `bash scripts/s3_check.sh` (all tests, then a 200-run smoke run of the E1 matrix and its summary). In the harness, `--protocols e1` runs the baseline and the eight design cells.

Nothing here is a result about the published protocols' security. The tests check that each implementation does what this document says.

## 1. What runs

| Name | Design | Binding | Follows the paper? | Master SAE | Messages / flights | QKD key | Bytes i→r / r→i |
|---|---|---|---|---|---|---|---|
| `muckle_sharp_off` | Muckle# [@battarbee2025quantumsafe], Fig. 1 + Sec. 4 | off | yes (see 5.1, item 1) | initiator | 8 / 6 | 256 bits | 3667 / 3533 |
| `muckle_sharp_on` | Muckle#+B | on | no, my extension | initiator | 8 / 6 | 256 | 3667 / 3533 |
| `muckle_pp_off` | Muckle++-style [@garms2024experimental], Fig. 2 | off | no, adapted | initiator | 2 / 2 | 256 | 1322 / 1188 |
| `muckle_pp_on` | Muckle++-style | on | no, adapted | initiator | 2 / 2 | 256 | 1322 / 1188 |
| `hovelmanns_on` | Hövelmanns et al. [@hovelmanns2025qkd], Fig. 4 / Fig. 9 | on | yes | responder | 2 / 2 | 512 | 2308 / 2286 |
| `hovelmanns_off` | Hövelmanns et al. | off | no | responder | 2 / 2 | 512 | 2308 / 2286 |
| `ch_on` | Clermont & Henrich [@clermont2026best], Fig. 3 + Sec. 4 | on | yes | initiator | 4 / 4 | 256 | 2284 / 2376 |
| `ch_off` | Clermont & Henrich | off | no | initiator | 4 / 4 | 256 | 2284 / 2376 |

Muckle# sends m2 with m3 and m4 with m5, so its 8 messages take 6 flights. Binding on and off send the same bytes in every design.

## 2. Rules shared by all designs (`framework.py`)

- ML-KEM-768 (liboqs 0.16.0) for every post-quantum KEM and X25519 (`cryptography`) as the classical KEM. Where a paper has one ephemeral KEM (Hövelmanns et al., Clermont & Henrich), it is X25519MLKEM768: the ML-KEM share first, then X25519, secrets in the same order.
- Long-term keys are pinned per design and SAE ID (`Directory`), made before the clock starts, and never shared between designs. Muckle++'s PSK is 32 random bytes per run.
- Every tuple that goes into a MAC, KDF or hash is encoded with `common.pack` (2-byte length per field). The papers write ‖; this is how it is implemented everywhere.
- The party that calls Get key is the master, as in each paper. If its Get key fails, the handshake continues in PQ-only mode (Section 4 below). If the slave's Get key with key IDs fails or returns another key ID or key size, the handshake aborts.
- Timers: KEM, DH, KDF (with transcript hashes), MAC and AEAD time per party, key-server time from the client, and the rest as "other", so `kme_ns + t_*_ns = latency_ns` in every row. The timers add about 175 ns per timed call: 3 µs per handshake (Hövelmanns et al., Clermont & Henrich), 6 µs (Muckle++) and 14 µs (Muckle#), the same for binding on and off.

## 3. Binding switch: exact fields and encoding (methodology, review item 16)

"On" adds the key ID and the SAE IDs; "off" leaves them out. On and off make the same number of MAC and KDF calls (tested).

| Design | Off | On | Inputs that carry the key ID (one handshake, both sides) |
|---|---|---|---|
| Muckle# | as published: the key ID rides in flight 1 next to m1, outside m1, so it is in no H, F or MAC input | k2 = F(k_q, pack(l4, k1, kID, master, slave)) | on: 2 KDF |
| Muckle++-style | "index only": the key ID only selects the key; it rides next to (m0, τ0) | k2 = HKDF(ikm = k_qkd, info = k1 ‖ pack(kID, master, slave)) | on: 2 KDF |
| Hövelmanns et al. | t = pack(m1, c_a, c_e); τ1 over t; τ2 over pack(t, τ1) | as published: t = pack(m1, c_a, c_e, kID); τ1 over pack(t, i_I, i_R); τ2 over pack(t, τ1, i_I, i_R) | on: 4 MAC |
| Clermont & Henrich | τ2 over pack(ct*, s, B); τ3 without qkdKeyId; c_QKD = "" | as published: τ2 over pack(qkdKeyId, ct*, s, B); τ3 over pack(k1, qkdKeyId, pk_e, τ1, k2, τ2); c_QKD = pack(A, B, qkdKeyId) | on: 2 KDF + 4 MAC |

Off-variants carry the key ID nowhere (tested). For Clermont & Henrich the methodology row says "KDF input", but the key ID is also in τ2 and τ3; leaving it there would keep the binding, so "off" removes it from all three. The methodology row now says so.

## 4. PQ-only mode per design (methodology, review item 1)

| Design | What PQ-only mode is | Source |
|---|---|---|
| Muckle# | k_q = "" (empty string); no key-ID field | the paper's own rule for an absent input (Sec. 3, p. 12: missing pk_c, sk_c and ss_c become empty strings) |
| Muckle++-style | k2 = PRF("", k1); no key-ID field | Fig. 2 caption: without QKD, "a standard PRF replaces the QPRF" |
| Hövelmanns et al. | τ1 and the XOR term go (no k_qkd,m without a QKD key): m2 = (c_a, c_e, τ2), τ2 over pack(t, i_I, i_R) (on) or t (off), k_sess = k_pqc,s | the paper defines no fallback; this is its triple-KEM part (Sec. 3.2) on its own. Their MAC keys: k_qkd,m from the QKD key, k_pqc,m from the KEMs |
| Clermont & Henrich | m3 = (ct*, τ2) without qkdKeyId; the combiner runs on the KEM pair alone | my extension: Fig. 3 fails when GetKeyById returns nothing and says nothing about a failed GetKey; Backendal et al.'s n-KDF takes "up to n" input pairs (Sec. 2.4) |

## 5. Fidelity: where the code differs from each paper (Step 29, question 1)

"Risk" says whether the difference could hide an attack (H) or create one (C) relative to the paper.

### 5.1 Muckle# (Fig. 1, p. 13; Sec. 4, p. 23)
1. **Key ID and H1 (major).** Section 4 says the key ID "needs to be included in the initial message" but not whether it enters H1 = H(m1‖m2). Here it does not, so `muckle_sharp_off` is unbound. If the authors' prototype hashed the whole first message, the published Muckle# is bound and the "off = as published" label is wrong. Risk: C (an attack that the authors' code would not have). Settle it before any claim about Muckle#: ask the authors, or find their code (none is published).
2. Fig. 1 uses l7 for IHTS, l8 for RHTS and l6 for dHS, while Table 2 names l6 "i hs traffic", l7 "r hs traffic" and l8 "hs derived". The figure is followed (lines 73–78); the labels stay distinct, which is all Table 2 asks. Risk: none.
3. Fig. 1 computes RATS from dAHS, not MS (unlike IATS). Followed as printed (lines 133, 182). Risk: none for the benchmark; the security analysis should check it against the authors.
4. Fig. 1 has the responder encapsulate to pk_R before m6; the initiator decapsulates with sk_I, so pk_I is used (line 168). Risk: none (typo).
5. GetKey moves before m1 (Fig. 1 has it after k1) because the key ID must be in the first message (Sec. 4).
6. Primitives are not fixed by the paper: F = HMAC-SHA256 over pack(label, context), H = SHA-256, MAC = HMAC-SHA256, AEAD = AES-256-GCM with the traffic secret as key, a per-key message counter as nonce and "Message i" as associated data (the paper gives "Message 3"). The transcript hashes take the encrypted messages m3–m8 as sent.
7. Certificates are pack("cert", ID, pk), checked against the pinned key, with no CA signature. The paper's benchmark verified post-quantum certificates, so its handshakes cost more. Risk: none for binding.
8. Each handshake is a first stage: SecState = "" (p. 12); the next SecState is derived but not kept.

### 5.2 Muckle++-style (Fig. 2, p. 4; Table 1, p. 5)
1. QPRF = PRF = HKDF-SHA256. The paper's QPRF also XORs QKD key material into the output, and its IMAC is Poly1305-AES keyed with QKD key material (Supporting Information, Notes S1 and S4, not available to me). One QKD key per handshake here; the paper's design uses more. Risk: H for any claim about information-theoretic security; none for binding.
2. IMAC = HMAC-SHA256 under mkey (PSK branch); the signature branch is not built.
3. The shared key array qkm[ind] becomes ETSI 014 delivery with the initiator as master; in the paper ind is implicit and never sent.
4. Header = pack("X25519+ML-KEM-768", SAE ID); label strings are mine; Kyber k = 3 becomes ML-KEM-768.
5. First session only: SecState = 32 zero bytes, ctr = 0 (p. 3).
6. No key confirmation, as in Fig. 2: a wrong QKD key gives silently different keys, not an abort.

### 5.3 Hövelmanns et al. (Fig. 4, p. 16; Fig. 9, p. 27)
1. KEM_eph = X25519MLKEM768 so that X25519 is in the design; Encaps_stat = ML-KEM-768.
2. KDF(k_b, k_a, k_e) = HKDF-SHA256 over pack(k_b, k_a, k_e), 64 bytes, my label.
3. MAC(qkd) and MAC(pqc) = Poly1305 with one-time 32-byte keys: Wegman–Carter, so MAC(qkd) is statistically secure as Section 5 requires, and both are canonical. ℓ_qkd = 512 bits (32-byte MAC key + 32-byte key part).
4. Alice fetches the QKD key before checking τ1, as in Fig. 9 (lines 21–25): she needs it to check τ1.

### 5.4 Clermont & Henrich (Fig. 3, p. 13; Sec. 4, pp. 14–15; Sec. 5.1, p. 20)
1. F = SHA3-512 over pack(pack(σ_KEM, c_KEM), pack(σ_QKD, c_QKD), lbl, L). The shape follows Backendal et al.'s random-oracle KDF, which I have not read; its exact encoding is not reproduced. Section 2.4 says SHA-3-256, Sections 4 and 5.1 say 512 bits and SHA3-512; SHA3-512 is used.
2. Tag = HMAC-SHA256 (Sec. 5.1). Static KEM = ML-KEM-768; ephemeral KEM = X25519MLKEM768 (the paper benchmarks KEMs alone).
3. QKD key size is not fixed in the paper; 256 bits.
4. The authors' Go code exists (GitLab, linked in Sec. 5) but could not be read from Claude's workspace, so there is no test vector (Section 8, item 2).

## 6. Tests and what they show (Step 29, question 3)

`tests/test_designs.py`, 93 cases (92 pass, 1 skipped: the test-vector placeholder). Whole suite in the cloud: 158 passed, 1 skipped. Per design cell:
- honest run: same key, QKD mode, one key per handshake, the expected messages and flights;
- empty pool: PQ-only mode, same key; the slave's key server cannot deliver: abort with `kme_error`;
- every field of every flight changed (middle and last byte): abort, 10 to 18 cases per design;
- five handshakes: five different key IDs and keys, nothing left pending, a used key ID cannot be fetched again;
- key-ID swap between two concurrent sessions (below); a used key ID put back into a new session: refused (key server 400, or τ2 for `ch_on`), no key delivered twice; key-server override (the slave gets other key bytes): abort, or different keys in Muckle++;
- binding on and off: the same calls of every kind, bytes, messages and key-server calls; the key ID in exactly the inputs of Section 3;
- timers add up to the latency (also for the baseline and `bound_kc`); the harness writes schema 4 rows.

Key-ID swap between two concurrent sessions of one SAE pair, outcome per session:

| | Muckle# | Muckle++-style | Hövelmanns et al. | Clermont & Henrich |
|---|---|---|---|---|
| honest key server, binding off | abort | keys differ | abort | abort (τ3) |
| honest key server, binding on | abort | keys differ | abort | abort (τ2) |
| key server reuses keys, binding off | **same key, different key IDs** | **same key, different key IDs** | **same key, different key IDs** | **same key, different key IDs** |
| key server reuses keys, binding on | abort | keys differ | abort | abort |

"Reuses keys" means one key handed out under every new key ID (Hövelmanns et al.'s REUSE power, issue form). Observation, from tests and not a result yet: with an honest key server, the key confirmation of three designs catches the swap whether or not the key ID is bound; binding decides the outcome only when the key server can repeat a key. This is what S5 has to test in Tamarin under the four oracle settings.

**Mutation check.** Eight planted bugs, each run against the test file (scratch script, not in the repo): Muckle#+B without the key ID, Hövelmanns et al. without the key ID in t, Clermont & Henrich without it in c_QKD, Muckle++ without the τ1 check, a key server that keeps delivered keys, Muckle# hashing the key ID on one side, Clermont & Henrich with τ3 inputs that differ between the parties, and a wrong XOR. Every one made a test fail. The first run left the c_QKD bug alive (τ2 already catches a swap), which is why the key-ID-input test exists.

**Not covered:** a downgrade that strips the key ID (P6, cut from the sprint); several SAE pairs on one key server; property-based tests (Hypothesis could generate field edits and interleavings of more than two sessions; not in the requirements).

## 7. Misuse and fair comparison (Step 29, questions 2 and 4)

- Nonces: AES-GCM nonce = message counter under each key, and every handshake has fresh keys (`framework.py` 279–292; `muckle_sharp.py` 109, 112, 123, 156, 169, 180). Poly1305 keys are one-time: k_qkd,m from a one-time QKD key, k_pqc,m from fresh KEM keys (`hovelmanns.py` 82–83, 106–107). Under the REUSE fault the QKD MAC key repeats, which is that power's point.
- Randomness: `os.urandom`, liboqs and `cryptography` only (`muckle_sharp.py` 93, 145; `framework.py` 90).
- Encoding: every MAC, KDF and hash input uses `pack`; the AEAD associated data are fixed strings.
- MAC checks: `hmac.compare_digest` (`framework.py` 258) or `Poly1305.verify_tag`, constant time (269–276).
- Key-server answers: the slave checks the returned key ID and size (`framework.py` 305–315); the emulator deletes each key after delivery.
- QKD keys in memory: kept in the party object until it is freed; Python cannot wipe them. Minor.
- Empty PRF keys: Muckle#'s k3 = F(SecState = "", …) and PQ-only k2 = F("", …), and Muckle++'s PQ-only k2, rest on the second argument (the dual-PRF use in the paper).
- Fair comparison: ML-KEM-768 and X25519 in every design; on and off differ only in the binding fields (tested). Across designs the MAC, KDF and AEAD follow each paper or Section 5's choices, and Hövelmanns et al. take 512 QKD bits per handshake. H4 compares on with off inside a design, so these differences do not enter it.

## 8. Open items

1. **Muckle# key ID and H1** (5.1, item 1), before any claim about the published Muckle#.
2. **Clermont & Henrich test vector.** Clone the authors' code on the Mac (`lit/code/` is ignored by git); then their combiner and tag encodings can be compared with this code, and a fixed-seed vector made if Go is installed.
3. `analysis/analyze.py` still expects the generic variants; S4 adds the designs.
4. Muckle++ has no key confirmation, so a wrong key ends in different keys, not an abort. In E1 and E2 nobody attacks, so it does not affect them.
<!-- AI-END A-025 -->
