# AI-BEGIN A-036
"""Make the KC copies of three design models for S8 (re-verification of the binding rule): the design
with its key-ID binding on (as published for Hovelmanns et al. and Clermont and Henrich; Muckle++-style
without -D=BIND_OFF) plus key confirmation both ways, which the rule requires and these designs lack:
  - Bob's last message is followed by conf_B = MAC(kcf(k), 'B') (not for Clermont and Henrich, whose
    tau3 already confirms Bob's key to Alice); he no longer accepts there, but records B_Run;
  - Alice checks conf_B (or tau3), records A_Run, accepts and sends conf_A = MAC(kcf(k), 'A');
  - Bob accepts (new rule B_KC) when conf_A verifies.
P2 is checked as Lowe's injective agreement for both roles (P2r_agreement_alice and _bob, on B_Run and
A_Run), with each design's own exception. Muckle# already has key confirmation both ways (IF and RF):
Muckle#+B is the rule applied to it. The design models themselves stay unchanged.

Run:  python3 tamarin/make_kc.py      (writes tamarin/models/<design>_kc.spthy)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FUN = "functions: kcf/1, kcm/2   /* S8 (A-036): key confirmation */\n"
EQ = 'restriction Eq_KC:\n  "All x y #i. Eq_KC(x, y) @ #i ==> x = y"\n\n'
P2R = '''
/* S8 (A-036): P2 as Lowe's injective agreement for both roles (on B_Run and A_Run), with the design's
   own exceptions. */
lemma P2r_agreement_alice:
  "All sa A B kid tr k #i.
      A_Accept(sa, A, B, kid, tr, k) @ #i
   ==> ( (Ex sb #j. B_Run(sb, B, A, kid, k) @ #j & #j < #i)
       & not (Ex sa2 tr2 #i2. A_Accept(sa2, A, B, kid, tr2, k) @ #i2 & not (#i2 = #i)) )
     | {EXC_A}"

lemma P2r_agreement_bob:
  "All sb B A kid tr k #j.
      B_Accept(sb, B, A, kid, tr, k) @ #j
   ==> ( (Ex sa #i. A_Run(sa, A, B, kid, k) @ #i & #i < #j)
       & not (Ex sb2 tr2 #j2. B_Accept(sb2, B, A, kid, tr2, k) @ #j2 & not (#j2 = #j)) )
     | {EXC_B}"
'''
BKC = '''/* S8 (A-036): Bob accepts when Alice's key confirmation verifies. */
rule B_KC:
  [ B_KC(sid, B, A, kid, tr, k), In(cfa) ]
--[ Eq_KC(cfa, kcm(kcf(k), 'A')), B_Accept(sid, B, A, kid, tr, k) ]->
  [ !SessKey(sid, k) ]

'''
QKD = "((Ex q #l. OracleLeak(kid, q) @ #l) | (Ex y #o. OracleOverride(kid, y) @ #o))"

DESIGNS = {
    "muckle_pp": dict(
        theory=("theory MucklePP", "theory MucklePP_KC"),
        edits=[
            ("--[ B_Accept(sid, B, A, kid, <m0, tau0, kid, m1, tau1>, k), B_Send(sid, B, A, m1) ]->\n"
             "  [ !SessKey(sid, k), !DHSecret(sid, ~y), !KEMSecret(sid, qsk), Out(<m1, tau1>) ]",
             "--[ B_Run(sid, B, A, kid, k), B_Send(sid, B, A, m1) ]->\n"
             "  [ B_KC(sid, B, A, kid, <m0, tau0, kid, m1, tau1>, k), !DHSecret(sid, ~y), !KEMSecret(sid, qsk)\n"
             "  , Out(<m1, tau1>), Out(kcm(kcf(k), 'B')) ]"),
            ("  [ A_St2(sid, A, B, psk, kid, q, ~x, ~qa, m0, tau0), In(<m1, tau1>) ]\n"
             "--[ A_Accept(sid, A, B, kid, <m0, tau0, kid, m1, tau1>, k) ]->\n"
             "  [ !SessKey(sid, k) ]",
             "  [ A_St2(sid, A, B, psk, kid, q, ~x, ~qa, m0, tau0), In(<m1, tau1>), In(cfb) ]\n"
             "--[ Eq_KC(cfb, kcm(kcf(k), 'B')), A_Run(sid, A, B, kid, k)\n"
             "  , A_Accept(sid, A, B, kid, <m0, tau0, kid, m1, tau1>, k) ]->\n"
             "  [ !SessKey(sid, k), Out(kcm(kcf(k), 'A')) ]")],
        exc_a="(Ex #r. RevealPSK(A, B) @ #r & #r < #i)",
        exc_b="(Ex #r. RevealPSK(A, B) @ #r & #r < #j)"),
    "hovelmanns": dict(
        theory=("theory Hoevelmanns", None),
        edits=[
            ("--[ B_Accept(sid, B, A, kid, <cb, pke, ca, ce, kid, tau1, tau2>, k), SessKP(sid, kpqc) ]->\n"
             "  [ !SessKey(sid, k), !KEMSecret(sid, kpqc), Out(<ca, ce, kid, tau1, tau2>) ]",
             "--[ B_Run(sid, B, A, kid, k), SessKP(sid, kpqc) ]->\n"
             "  [ B_KC(sid, B, A, kid, <cb, pke, ca, ce, kid, tau1, tau2>, k), !KEMSecret(sid, kpqc)\n"
             "  , Out(<ca, ce, kid, tau1, tau2>), Out(kcm(kcf(k), 'B')) ]"),
            ("  [ A_St2(sid, A, B, kb, cb, pke, ca, ce, ka, ke, kid, tau1, tau2), GetKeyWithIDResp(sid, A, B, kid, q) ]\n"
             "--[ Eq(tau1, tq(q, kpqc, t, A, B)), Eq(tau2, tp(q, kpqc, t, A, B))\n"
             "  , A_Accept(sid, A, B, kid, <cb, pke, ca, ce, kid, tau1, tau2>, k), SessKP(sid, kpqc) ]->\n"
             "  [ !SessKey(sid, k), !KEMSecret(sid, kpqc) ]",
             "  [ A_St2(sid, A, B, kb, cb, pke, ca, ce, ka, ke, kid, tau1, tau2), GetKeyWithIDResp(sid, A, B, kid, q)\n"
             "  , In(cfb) ]\n"
             "--[ Eq(tau1, tq(q, kpqc, t, A, B)), Eq(tau2, tp(q, kpqc, t, A, B)), Eq_KC(cfb, kcm(kcf(k), 'B'))\n"
             "  , A_Run(sid, A, B, kid, k)\n"
             "  , A_Accept(sid, A, B, kid, <cb, pke, ca, ce, kid, tau1, tau2>, k), SessKP(sid, kpqc) ]->\n"
             "  [ !SessKey(sid, k), !KEMSecret(sid, kpqc), Out(kcm(kcf(k), 'A')) ]")],
        exc_a="( (Ex #r. RevealLtk(B) @ #r & #r < #i) & " + QKD + " )",
        exc_b="(Ex #r. RevealLtk(A) @ #r & #r < #j)"),
    "clermont_henrich": dict(
        theory=("theory ClermontHenrich", "theory ClermontHenrich_KC"),
        edits=[
            ("--[ B_Accept(sid, B, A, kid, <ct1, pke, tau1, ct2, cts, kid, tau2, tau3>, k) ]->\n"
             "  [ !SessKey(sid, k), Out(tau3) ]",
             "--[ B_Run(sid, B, A, kid, k) ]->\n"
             "  [ B_KC(sid, B, A, kid, <ct1, pke, tau1, ct2, cts, kid, tau2, tau3>, k), Out(tau3) ]"),
            ("--[ A_Accept(sid, A, B, kid, <ct1, pke, tau1, ct2, cts, kid, tau2, tau3>, k) ]->\n"
             "  [ !SessKey(sid, k) ]",
             "--[ A_Run(sid, A, B, kid, k), A_Accept(sid, A, B, kid, <ct1, pke, tau1, ct2, cts, kid, tau2, tau3>, k) ]->\n"
             "  [ !SessKey(sid, k), Out(kcm(kcf(k), 'A')) ]")],
        exc_a="( (Ex #r. RevealLtk(B) @ #r & #r < #i) & " + QKD + " )",
        exc_b="(Ex #r. RevealLtk(A) @ #r & #r < #j)"),
}

for d, spec in DESIGNS.items():
    t = open(os.path.join(HERE, "models", f"{d}.spthy")).read()
    old, new = spec["theory"]
    if new is None:                                   # theory name as in the file, whatever its spelling
        line = next(l for l in t.splitlines() if l.startswith("theory "))
        old, new = line, line + "_KC"
    assert t.count(old + "\n") == 1, (d, old)
    t = t.replace(old + "\n", new + "\n")
    i = t.index("\nfunctions:")
    j = t.index("\n", i + 1) + 1
    t = t[:j] + FUN + t[j:]
    for a, b in spec["edits"]:
        assert t.count(a) == 1, (d, a[:50])
        t = t.replace(a, b)
    k = t.index("\nrule ")
    t = t[:k + 1] + EQ + t[k + 1:]
    m = t.index("/* ---- Lemmas")
    t = t[:m] + BKC + t[m:]
    e = t.rindex("\nend\n")
    t = t[:e] + "\n" + P2R.replace("{EXC_A}", spec["exc_a"]).replace("{EXC_B}", spec["exc_b"]) + t[e:]
    t = t.replace("/* AI-BEGIN A-0", "/* Generated by tamarin/make_kc.py (A-036) from the design model; do not edit. */\n/* AI-BEGIN A-0", 1)
    open(os.path.join(HERE, "models", f"{d}_kc.spthy"), "w").write(t)
    print("wrote", f"models/{d}_kc.spthy")
# AI-END A-036
