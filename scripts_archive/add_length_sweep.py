"""One-off edit: add the SPICE sweep of 16 lengths of RG-58 at 2 MHz and full power (cable_length_sweep.py,
make_length_sweep_figure.py) to Section 5.18's analysis of the unterminated cable, as a check of the overload
contour of Figure 37b.  The new table and figure carry the placeholders Table P1 and Figure P1 and are inserted
after Figure 37; a paragraph of results follows the paragraph on overload, and Figure 37's caption and the
script table of Section 8 name the sweep.  The table's rows are built from sim/results/cable_length_sweep.json
and the same prediction as the figure (Eqs. (96), (97) and (99) with the simulated Z_o).

Usage: python add_length_sweep.py <note.md> <results folder>
"""
import json
import sys
from pathlib import Path

import numpy as np

RS, CL, F0, V0 = 47.0, 300e-12, 2e6, 100.0
Z0, CP = 50.0, 101.0  # RG-58, as in cable_options.CABLES

PROSE = ("A sweep of 16 lengths of RG-58 at 2 MHz and full power checks the band of Figure 37b along that frequency "
         "(Table P1, Figure P1). Where the linear current stays below 0.7 A, the simulation follows Eqs. (96), (97) and "
         "(99): at 1 m, 2 m, 42 m and 46.6 m the peak current agrees within 0.02 A and the amplitude at the load within "
         "1.6 %, with 0.36–0.64 % distortion. From 3 m to 39 m the limiter holds the current at 0.70–1.30 A, the "
         "amplitude at the load falls to 24–98 V and the distortion rises to 2.8–98 %, so the simulated band of overload "
         "begins between 2 m and 3 m and ends between 39 m and 42 m. Eq. (99) puts it at 4.3–39.3 m with "
         "$I_{\\mathrm{lim}}$ = 0.9 A and at 2.6–41.0 m with 0.7 A. Distortion thus begins where the linear current "
         "reaches about 0.7 A, the onset of the current limiter, and the contours of Figure 37b, drawn at 0.9 A, mark "
         "lengths that certainly overload; drawn at 0.7 A, they would mark where distortion begins. At 46.6 m, where "
         "the cable's input looks open, the amplifier supplies only 15 mA and its NPN output transistor dissipates "
         "8 W, yet the load receives 97 V, because the cable then works as a resonant transformer.")

CAPTION_OLD = ("the simulations of Table 36 check single points of it (1 m, 5 m and 21.8 m of RG-58 at 2 MHz).")
CAPTION_NEW = ("the simulations of Table 36 check single points of it, and the sweep of Figure P1 checks it along "
               "2 MHz for RG-58.")
OVERLOAD_END = "which, sustained, is the short-circuit case of Section 5.13."
FIG37_END = "against the limiter's 0.9–1.2 A.*\n"
ROW_ANCHOR = "| `scripts/cable_stability.py`, `scripts/make_cable_stability_figure.py` |"
ROW_NEW = ("| `scripts/cable_length_sweep.py`, `scripts/make_length_sweep_figure.py` | Section 5.18: the full-power 2 MHz "
           "sine into 300 pF behind 16 lengths of RG-58, against the linear prediction of Eqs. (96), (97) and (99) "
           "(Table P1, Figure P1); results in `sim/results/cable_length_sweep.json` |\n")


def predict(results, lengths):
    cur = json.loads((results / "cable_stability_curves.json").read_text(encoding="utf-8"))
    fz = np.array(cur["zout"]["f"])
    zoc = np.array(cur["zout"]["re"]) + 1j * np.array(cur["zout"]["im"])
    zs = RS + complex(np.interp(F0, fz, zoc.real) + 1j * np.interp(F0, fz, zoc.imag))
    v = 1 / (Z0 * CP * 1e-12)
    w = 2 * np.pi * F0
    thl = np.arctan(w * CL * Z0)
    big = w * np.asarray(lengths) / v + thl
    i_lin = V0 / np.abs(zs - 1j * Z0 / np.tan(big))
    v_lin = V0 * np.abs(-1j * Z0 * np.cos(thl) / (zs * np.sin(big) - 1j * Z0 * np.cos(big)))
    return i_lin, v_lin


def table(results):
    sw = json.loads((results / "cable_length_sweep.json").read_text(encoding="utf-8"))
    rows = sorted(sw.values(), key=lambda r: r["length_m"])
    ls = [r["length_m"] for r in rows]
    i_lin, v_lin = predict(results, ls)
    out = ["*Table P1. Design A at full power, 2 MHz, into 300 pF at the end of RG-58 behind $R_S$ = 47 Ω, against "
           "the cable's length (`scripts/cable_length_sweep.py`; the sine of Table 36, with the cable as a ladder of "
           "0.1 m sections). The linear current and amplitude follow from Eqs. (96), (97) and (99) with the simulated "
           "$Z_o$; the simulation gives the peak current in $R_S$, the amplitude and THD across the load, and the NPN "
           "output transistor's dissipation. 21.8 m looks like a short at the cable's input, and 46.6 m like an open.*",
           "",
           "| Length of RG-58 | Linear current | Simulated peak current | Linear amplitude at the load | "
           "Simulated amplitude at the load, THD | NPN output transistor |",
           "|---|---|---|---|---|---|"]
    for r, il, vl in zip(rows, i_lin, v_lin):
        thd = r["thd_pct"]
        thd_s = f"{thd:.2f} %" if thd < 1 else (f"{thd:.1f} %" if thd < 10 else f"{thd:.0f} %")
        out.append(f"| {r['length_m']:g} m | {il:.2f} A | {r['i_rs_peak_A']:.2f} A | {vl:.1f} V | "
                   f"{r['load_amp_V']:.1f} V, {thd_s} | {r['p_npn_W']:.1f} W |")
    return "\n".join(out) + "\n"


FIGURE = ("![Figure P1](figures/fig31_length_sweep.png)\n\n"
          "*Figure P1. The overload contour of Figure 37b checked along 2 MHz (`scripts/make_length_sweep_figure.py`, "
          "from `scripts/cable_length_sweep.py`): design A at full power into 300 pF at the end of RG-58 behind "
          "$R_S$ = 47 Ω, against the cable's length. Shaded: the lengths at which the linear current exceeds 0.9 A, "
          "the band inside the RG-58 contour of Figure 37b at 2 MHz. (a) The current in $R_S$: linear, from Eqs. (96) "
          "and (99) with the simulated $Z_o$ (line), and the simulated peak (markers). (b) The amplitude across the "
          "load: linear, 100 V times $|V_L/V_{\\mathrm{th}}|$ of Eq. (97) (line), and simulated (markers). (c) The "
          "simulated THD across the load.*\n")


def main(note, results):
    assert "TO_FILL" not in PROSE, "fill PROSE from the results first"
    p = Path(note)
    res = Path(results)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    for anchor in (CAPTION_OLD, OVERLOAD_END, FIG37_END):
        assert s.count(anchor) == 1, anchor[:50]
    s = s.replace(CAPTION_OLD, CAPTION_NEW)
    k = s.index(OVERLOAD_END) + len(OVERLOAD_END)
    assert s[k] == "\n", "the overload paragraph should end at this sentence"
    s = s[:k] + "\n\n" + PROSE + s[k:]
    k = s.index(FIG37_END) + len(FIG37_END)
    s = s[:k] + "\n" + table(res) + "\n" + FIGURE + s[k:]
    k = s.index(ROW_ANCHOR)
    end = s.index("\n", k) + 1
    s = s[:end] + ROW_NEW + s[end:]
    p.write_text(s, encoding="utf-8", newline="\n")
    print("sweep added: paragraph, Table P1, Figure P1, caption of Figure 37 and script row")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
