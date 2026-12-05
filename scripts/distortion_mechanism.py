"""The two third-harmonic terms of Section 5.10, computed from first principles and compared with
the simulations of distortion_trace.py.  No circuit simulation; reads the saved loop gain.

1. The node's voltage-dependent capacitance.  C(v) is the sum of CC1 + CC2 (6 pF) and the four
   collector-base junctions on the node, C = CJC/(1 + V_CB/VJC)^MJC with the cards' parameters
   (Q11 KSA1381 and Q12 KSC3503 with bases 6 V inside the +-120 V rails; drivers Q13 KSC3503 and
   Q14 KSA1381 with collectors on the rails; bp, bn = v +- 1.33 V).  Driven by a sinusoidal
   current, the node voltage v = V sin(theta) needs the current i = omega V C(v) cos(theta); its
   third Fourier coefficient A3 is the harmonic current the capacitance demands.  With a linear
   front end the node voltage then carries v3/v1 = A3/(3 A1), and the loop divides it by
   |1 + T(3 omega)|.
2. The VAS.  Each half carries I = (V_drive - V_EB(I))/R_EV with V_EB = V_T ln(I/I_S) and
   V_drive = R_C (I_0 +- i_d); the node current is I9 - I10.  For a drive i_d = a cos(theta) whose
   node current has the full-power fundamental (17.6 mA), its third harmonic k3 = i3/i1 makes the
   node voltage carry v3/v1 = k3/3 (the node integrates), again divided by |1 + T(3 omega)|.
   The signs: the capacitance flattens the voltage peaks (+sin 3theta), a compressive VAS
   sharpens them (-sin 3theta), so the two subtract.

Usage: python distortion_mechanism.py
"""
import math

import numpy as np

import hvamp_sim as H

VT = 0.025852
CARDS = {"KSA1381": (11.7e-12, 0.541, 0.329), "KSC3503": (8.2e-12, 0.75, 0.31)}
THETA = np.linspace(0, 2 * np.pi, 20000, endpoint=False)


def cj(part, v):
    c0, vj, m = CARDS[part]
    return c0 / (1 + v / vj) ** m


def node_c(v, which="all", vcv=6.0):
    bp, bn = v + 1.33, v - 1.33
    casc = cj("KSA1381", (120 - vcv) - bp) + cj("KSC3503", bn + (120 - vcv))
    drv = cj("KSC3503", 120 - bp) + cj("KSA1381", bn + 120)
    return {"all": 6e-12 + casc + drv, "cascodes": casc, "drivers": drv}[which]


def fourier(y, k):
    """Amplitude of cos(k theta) in y(theta)."""
    return 2 * np.mean(y * np.cos(k * THETA))


def vas_node_current(i_d, rc, rev, i0):
    """Node current I9 - I10 of a complementary VAS for drive currents i_d (array)."""
    v_idle = rc * i0
    i_vas0 = 6.85e-3
    i_s = i_vas0 / math.exp((v_idle - i_vas0 * rev) / VT)

    def half(vdrive):
        out = np.zeros_like(vdrive)
        for k, vd in enumerate(vdrive):
            lo, hi = 0.0, max(vd / rev, 1e-12)
            if vd <= 0:
                continue
            for _ in range(80):        # bisection on I*R_EV + V_T ln(I/I_S) = V_drive
                mid = 0.5 * (lo + hi)
                f = mid * rev + VT * math.log(max(mid, 1e-30) / i_s) - vd
                lo, hi = (mid, hi) if f < 0 else (lo, mid)
            out[k] = 0.5 * (lo + hi)
        return out
    return half(rc * (i0 + i_d)) - half(rc * (i0 - i_d))


def loop_at(design, f0, cl="cl300p"):
    d = np.loadtxt(H.RUNS / "loop" / f"{design}_mje15034" / cl / "loop_gain.txt", skiprows=1)
    f, mag, ph = d[:, 0], d[:, 1], d[:, 2]
    m = np.interp(math.log10(f0), np.log10(f), mag)
    p = math.radians(np.interp(math.log10(f0), np.log10(f), ph))
    return m * complex(math.cos(p), math.sin(p))


def main():
    V = 97.0
    v = V * np.sin(THETA)
    t3 = loop_at("opc2", 6e6)
    print(f"loop gain at 6 MHz (C2, 300 pF): |T| = {abs(t3):.2f}, phase {math.degrees(math.atan2(t3.imag, t3.real)):.0f} deg, "
          f"|1 + T| = {abs(1 + t3):.2f}")
    print("1. voltage-dependent node capacitance, V = 97 V:")
    res = {}
    for which in ("all", "cascodes", "drivers"):
        c = node_c(v, which)
        y = c * np.cos(THETA)
        a1, a3 = fourier(y, 1), fourier(y, 3)
        a1_all = fourier(node_c(v, "all") * np.cos(THETA), 1)
        ratio = a3 / a1_all
        open_loop = abs(a3) / (3 * a1_all)
        closed = open_loop / abs(1 + t3)
        res[which] = closed
        print(f"   {which:9s}: C(0) {node_c(np.array([0.0]), which)[0]*1e12:5.2f} pF, C(97 V) {node_c(np.array([97.0]), which)[0]*1e12:5.2f} pF; "
              f"A3/A1 = {ratio*100:+.2f} %; node v3/v1 open loop {open_loop*100:.2f} % ({20*math.log10(open_loop):.1f} dBc), "
              f"with the loop {closed*100:.2f} % ({20*math.log10(closed):.1f} dBc)")
    print("2. the VAS, node current of 17.6 mA at the fundamental:")
    for rc, rev, i0, label in ((100, 33, 9.36e-3, "design A / C2, 100 and 33 ohm"),
                               (316, 113, 4.70e-3, "C2 with 316 and 113 ohm")):
        lo, hi = 0.0, i0 * 1.9
        for _ in range(40):                       # drive amplitude for a 17.6 mA fundamental
            a = 0.5 * (lo + hi)
            i1 = fourier(vas_node_current(a * np.cos(THETA[::20]), rc, rev, i0), 1) if False else None
            ys = vas_node_current(a * np.cos(THETA[::20]), rc, rev, i0)
            th = THETA[::20]
            i1 = 2 * np.mean(ys * np.cos(th))
            lo, hi = (a, hi) if i1 < 17.6e-3 else (lo, a)
        ys = vas_node_current(a * np.cos(THETA[::20]), rc, rev, i0)
        th = THETA[::20]
        i1, i3 = 2 * np.mean(ys * np.cos(th)), 2 * np.mean(ys * np.cos(3 * th))
        k3 = i3 / i1
        closed = abs(k3) / 3 / abs(1 + t3)
        print(f"   {label}: drive amplitude {a*1e3:.2f} mA, i3/i1 = {k3*100:+.2f} % (negative = compressive); node v3/v1 "
              f"open loop {abs(k3)/3*100:.2f} %, with the loop {closed*100:.2f} % ({20*math.log10(closed):.1f} dBc)")
        res[label] = closed
    c1_all = abs(fourier(node_c(v, "all", 8.0) * np.cos(THETA), 3)) / (3 * fourier(node_c(v, "all", 8.0) * np.cos(THETA), 1)) / abs(1 + t3)
    print(f"   C1's cascode bases sit 8 V inside the rails: capacitance term with the loop {c1_all*100:.2f} % ({20*math.log10(c1_all):.1f} dBc)")
    res["all_c1"] = c1_all
    both = abs(res["all"] - res["design A / C2, 100 and 33 ohm"])
    print(f"3. both together (opposite signs): {both*100:.2f} % ({20*math.log10(max(both, 1e-9)):.1f} dBc); "
          f"capacitance with the 113 ohm VAS: {abs(res['all'] - res['C2 with 316 and 113 ohm'])*100:.2f} %")
    vas = res["design A / C2, 100 and 33 ohm"]
    rows = [("C1, cascodes as junctions (no VAS)", res["all_c1"]),
            ("C1, cascode capacitance fixed (drivers only)", res["drivers"]),
            ("C2, cascode capacitance fixed (VAS minus drivers)", abs(vas - res["drivers"])),
            ("C2 as designed and design A (VAS minus all)", abs(vas - res["all"])),
            ("C2 with 316 and 113 ohm (VAS minus all, cascode bases 10 V inside the rails)",
             abs(res["C2 with 316 and 113 ohm"] - abs(fourier(node_c(v, "all", 10.0) * np.cos(THETA), 3))
                 / (3 * fourier(node_c(v, "all", 10.0) * np.cos(THETA), 1)) / abs(1 + t3)))]
    print("predicted third harmonic:")
    for label, x in rows:
        print(f"   {label:52s} {x*100:5.2f} %  {20*math.log10(x):6.1f} dBc")
    import json
    with open(H.RESULTS / "distortion_mechanism.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(t3_abs=abs(t3), one_plus_t=abs(1 + t3), terms=res, predicted=dict(rows)), fh)


if __name__ == "__main__":
    main()
