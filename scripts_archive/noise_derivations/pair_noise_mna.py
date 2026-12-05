"""Exact small-signal referral of the input transistors' noise in design A's two input pairs.

Both pairs share the inputs: inp (source resistance Rs) and inn (Rinv = RF || RG).  Each pair: bases
through r_bb to internal bases b1', b2'; r_pi from b' to e'; collector current g_m v(b'e') from the
collector (a virtual ground, the cascode's emitter) into e'; R_E from e' to the tail node t; the tail
is an ideal current source (open for AC).  Output: each pair's Q1 (or Q3) collector current times
its VAS gain, summed.  Noise sources: base shot current between b' and e', collector shot current
from the collector into e', r_bb thermal voltage in series with the base.  The script solves the
nodal equations symbolically, prints the referral of each source (equivalent voltage at inp), and
evaluates them at design A's operating point."""
import sympy as sp

Rs, Rinv, rbb, RE, gm, rpi = sp.symbols("R_s R_inv r_bb R_E g_m r_pi", positive=True)


def pair_response(src):
    """Output current i_c1 of ONE pair, and the input node currents it draws, for a unit source.
    src: 'sig' (unit voltage at inp, inputs otherwise grounded through nothing), 'ib1', 'ib2'
    (unit base shot current), 'ic1', 'ic2' (unit collector shot current), 'vb1', 'vb2' (unit r_bb
    voltage).  The pair's base terminals are driven by given voltages vinp, vinn (symbols)."""
    vinp, vinn = sp.symbols("v_inp v_inn")
    b1, e1, b2, e2, t = sp.symbols("b1 e1 b2 e2 t")
    unk = [b1, e1, b2, e2, t]
    j = {k: 0 for k in ("ib1", "ib2", "ic1", "ic2")}
    vs = {"vb1": 0, "vb2": 0}
    if src in j:
        j[src] = 1
    if src in vs:
        vs[src] = 1
    u1, u2 = b1 - e1, b2 - e2
    eqs = [
        # KCL at b1': from the base terminal through r_bb, out through r_pi and the base shot source
        (vinp + vs["vb1"] - b1) / rbb - u1 / rpi - j["ib1"],
        # KCL at e1': in from r_pi, the base shot source, the collector current and collector shot; out through R_E
        u1 / rpi + j["ib1"] + gm * u1 + j["ic1"] - (e1 - t) / RE,
        (vinn + vs["vb2"] - b2) / rbb - u2 / rpi - j["ib2"],
        u2 / rpi + j["ib2"] + gm * u2 + j["ic2"] - (e2 - t) / RE,
        # tail node: the two emitter currents cancel (ideal current source)
        (e1 - t) / RE + (e2 - t) / RE,
    ]
    sol = sp.solve(eqs, unk, dict=True)[0]
    ic1 = sp.simplify((gm * u1 + j["ic1"]).subs(sol))
    # currents drawn from the input nodes by this pair's bases
    i_inp = sp.simplify(((vinp + vs["vb1"] - b1) / rbb).subs(sol))
    i_inn = sp.simplify(((vinn + vs["vb2"] - b2) / rbb).subs(sol))
    return ic1, i_inp, i_inn, vinp, vinn


def referral(src):
    """Equivalent input voltage (at inp) of a unit source in the N pair, both pairs identical and
    sharing inp (through Rs to ground) and inn (through Rinv to ground)."""
    vinp, vinn = sp.symbols("v_inp v_inn")
    # the noisy pair (N) and the quiet pair (P, same parameters)
    icN, iinpN, iinnN, _, _ = pair_response(src)
    icP, iinpP, iinnP, _, _ = pair_response("none")
    # input node voltages from KCL: the source resistances supply what the bases draw
    sol = sp.solve([vinp + Rs * (iinpN + iinpP), vinn + Rinv * (iinnN + iinnP)], [vinp, vinn], dict=True)[0]
    out_noise = sp.simplify((icN + icP).subs(sol))
    # signal: a unit voltage in series with Rs at inp
    icNs, iinpNs, iinnNs, _, _ = pair_response("none")
    sols = sp.solve([vinp - 1 + Rs * (2 * iinpNs), vinn + Rinv * (2 * iinnNs)], [vinp, vinn], dict=True)[0]
    out_sig = sp.simplify((2 * icNs).subs(sols))
    return sp.simplify(out_noise / out_sig)


if __name__ == "__main__":
    vals = {Rs: 0.0, Rinv: 3900 * 100 / 4000, rbb: 20.0, RE: 100.0}
    VT = 1.380649e-23 * 300.15 / 1.602176634e-19
    ops = {"N": (9.45e-3, 309.0), "P": (9.43e-3, 206.1)}
    for src in ("ib1", "ib2", "ic1", "ic2", "vb1", "vb2"):
        r = referral(src)
        print(src, "referral (V per A or V per V):", sp.simplify(r))
        for k, (ic, beta) in ops.items():
            g = ic / VT
            print(f"   {k}: {float(r.subs(vals).subs({gm: g, rpi: beta / g})):.4g}")
