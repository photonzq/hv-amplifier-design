"""Exact small-signal noise of design A's tail source and voltage-amplifier transistor.

Tail: base held by an ideal reference through r_bb, emitter through R_T to the rail, collector into
the pair's tail node (treated as a short).  Output: the collector current.  Sources: R_T and r_bb
thermal voltages, base shot current (b' to e'), collector shot current (c to e').

VAS: base fed from the node of R_C (R_C to the rail, the input pair's signal current injected
there), emitter through R_EV to the rail, collector into the cascode (a short).  Output: collector
current.  Sources as above, plus the signal current at the R_C node for the referral."""
import sympy as sp

rbb, R, gm, rpi, Rc = sp.symbols("r_bb R g_m r_pi R_C", positive=True)


def stage(src, with_rc=False):
    b, e, a = sp.symbols("b e a")
    v_rb = 1 if src == "vrb" else 0
    v_r = 1 if src == "vr" else 0
    jb = 1 if src == "ib" else 0
    jc = 1 if src == "ic" else 0
    js = 1 if src == "sig" else 0
    u = b - e
    eqs = [(a + v_rb - b) / rbb - u / rpi - jb,
           u / rpi + jb + gm * u + jc - (e - v_r) / R]
    unk = [b, e]
    if with_rc:
        # node a: R_C to the rail (AC ground), the signal current injected, the base path drawn
        eqs.append(js - a / Rc - (a + v_rb - b) / rbb)
        unk.append(a)
    else:
        eqs = [q.subs(a, 0) for q in eqs]
    sol = sp.solve(eqs, unk, dict=True)[0]
    return sp.simplify((gm * u + jc).subs(sol).subs(a, 0) if not with_rc else (gm * u + jc).subs(sol))


print("tail, output current per unit source:")
for s in ("vr", "vrb", "ib", "ic"):
    print("  ", s, sp.simplify(stage(s)))
print("VAS, output current per unit source, and the equivalent current at the R_C node:")
sig = stage("sig", True)
print("   signal current gain:", sp.simplify(sig))
for s in ("vr", "vrb", "ib", "ic"):
    print("  ", s, sp.simplify(stage(s, True) / sig))
