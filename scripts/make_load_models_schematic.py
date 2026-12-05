"""The circuit behind Section 5.18's general-load analysis, in the note's schematic style (schematic_style.py):

fig30_load_models
  top: the amplifier as its Thevenin voltage V_th behind its closed-loop output impedance Z_o at outi, the
       series resistor R_S, and the cable (characteristic impedance Z_0, velocity v, length l), ending at the
       load's terminals;
  bottom: the three loads of general_load_sim.py and make_general_load_figure.py, each connected between
       those terminals: (a) 300 pF; (b) 93 ohm in series with 300 pF (series termination at the load);
       (c) the illustrative piezo, the Butterworth-Van Dyke circuit with the values of general_load_sim.py.

Usage: python make_load_models_schematic.py
"""
import schemdraw.elements as elm

import general_load_sim as G
import make_figures as MF
import schematic_style as SS

STEM = MF.FIG / "fig30_load_models"


def main():
    SS.configure()
    S = SS.Sheet()
    # the chain: V_th, Z_o, R_S, cable, load terminals
    y0, y1 = 0.0, 2.6
    S.vsource((0.0, y0), (0.0, y1 - 0.6), text=r"$V_{\mathrm{th}}$", side="left")
    S.wire((0.0, y1 - 0.6), (0.0, y1))
    S._two(elm.ResistorIEC(), (0.0, y1), (2.6, y1), r"$Z_o$", "top", None, False)
    S.dot((2.6, y1))
    S.text((2.6, y1 - 0.3), "outi", ha="center", va="top")
    S.res((2.6, y1), (5.2, y1), text=r"$R_S$", side="top")
    S.dot((5.2, y1))
    S.text((5.2, y1 - 0.3), "out", ha="center", va="top")
    S.wire((5.2, y1), (5.8, y1))
    cx = S.add(elm.Coax(length=5.0, radius=0.32).at((5.8, y1)).right())
    S.text((8.3, y1 + 0.55), r"cable: $Z_0$, $v$, length $\ell$", ha="center", va="bottom")
    S.wire(cx.end, (12.0, y1))
    S.terminal((12.0, y1))
    S.terminal((12.0, y0))
    S.text((12.3, 0.5 * (y0 + y1)), r"$Z_L$", ha="left", va="center")
    S.wire((0.0, y0), (12.0, y0))
    for anchor in ("shieldstart", "shieldend"):
        p = cx.absanchors[anchor]
        S.wire((p[0], p[1]), (p[0], y0))
        S.dot((p[0], y0))
    S.dot((0.0, y0))
    S.ground((0.0, y0))
    # the three loads
    top, bot = -1.6, -7.0
    xs = {"a": 1.0, "b": 5.2, "c": 9.4}
    # (a) 300 pF
    xa = xs["a"]
    S.terminal((xa, top))
    S.text((xa, top + 0.35), "(a)", ha="center", va="bottom")
    S.wire((xa, top), (xa, top - 1.2))
    S.cap((xa, top - 1.2), (xa, top - 3.2), text=r"$C_L$ = 300 pF", side="right")
    S.wire((xa, top - 3.2), (xa, bot))
    S.ground((xa, bot))
    # (b) series termination at the load
    xb = xs["b"]
    S.terminal((xb, top))
    S.text((xb, top + 0.35), "(b)", ha="center", va="bottom")
    S.res((xb, top), (xb, top - 2.2), text=r"$R_T$ = 93 Ω", side="right")
    S.cap((xb, top - 2.6), (xb, top - 4.6), text=r"$C_L$ = 300 pF", side="right")
    S.wire((xb, top - 2.2), (xb, top - 2.6))
    S.wire((xb, top - 4.6), (xb, bot))
    S.ground((xb, bot))
    # (c) the piezo: C0 in parallel with R_m, L_m, C_m
    xc, xm = xs["c"], xs["c"] + 3.4
    S.terminal((xc, top))
    S.text((xc, top + 0.35), "(c)", ha="center", va="bottom")
    S.wire((xc, top), (xc, top - 0.6), (xm, top - 0.6))
    S.dot((xc, top - 0.6))
    S.wire((xc, top - 0.6), (xc, top - 1.9))
    S.cap((xc, top - 1.9), (xc, top - 3.9), text=r"$C_0$ = 300 pF", side="left")
    yb = top - 5.0
    S.wire((xc, top - 3.9), (xc, yb))
    rm, lm, cm = G.R_M, G.L_M * 1e6, G.C_M * 1e12
    S.res((xm, top - 0.6), (xm, top - 2.0), text=rf"$R_m$ = {rm:.1f} Ω", side="right")
    S.ind((xm, top - 2.0), (xm, top - 3.5), text=rf"$L_m$ = {lm:.0f} µH", side="right")
    S.cap((xm, top - 3.5), (xm, yb), text=rf"$C_m$ = {cm:.0f} pF", side="right")
    S.wire((xm, yb), (xc, yb))
    S.dot((xc, yb))
    S.wire((xc, yb), (xc, bot))
    S.ground((xc, bot))
    w, h = S.save(STEM)
    print(f"written {STEM}.png: drawing {w:.2f} in wide, canvas {h:.2f} in high")


if __name__ == "__main__":
    main()
