"""onsemi's power-MOSFET models against their data sheets (Section 6.2 of the note, Table 53).

For each model (FQP3P50, FDP5N50NZ for the FDD5N50NZ, FQP5N50C) the script runs, at 25 degC:
  - the transfer curve at the data sheet's drain voltage, and the gate-source voltage at the
    currents read off the data sheet's Figure 2 (25 degC curve; read with
    scripts_archive/datasheet_helper/grid_probe.py from the page rendered at 300-500 dpi);
  - the threshold voltage (gate tied to drain, 250 uA) against the data sheet's limits;
  - the forward transconductance at the data sheet's test point;
  - C_iss, C_oss and C_rss at V_GS = 0 V and 1 MHz for drain voltages of 1 V to 200 V, against the
    table's typical values at 25 V and points read off the data sheet's Figure 5 at 1 V and 10 V
    (probed with grid_probe.py at 0.96-1.02 V and 9.74-9.80 V; near 10 V the FQP3P50's and the
    FQP5N50C's C_oss and C_rss fall steeply, so those readings carry +-10 % or so);
  - the small-signal parameters at the operating points of the output stage: 50 mA and 0.4 A at
    100 V: V_GS, g_m, and the gate-source and gate-drain capacitances at 1 MHz.
Each line prints the model's value, the data sheet's and their ratio or difference.

Data sheets (refs/datasheets/output_device_survey/fet/):
  FQP3P50   onsemi, Rev. 4, May 2026: table p. 2, Figs. 2 and 5 p. 3
  FDD5N50NZ Fairchild Rev. C1, November 2013 (onsemi download): table p. 2, Figs. 2 and 5 p. 3
            (printed page numbers; the PDF's first page is onsemi's cover sheet)
  FQP5N50C  Fairchild Rev. A, April 2003: table p. 2, Figs. 2 and 5 p. 3
Runs a few small decks (seconds).  Usage: python fet_model_check.py
"""
import json
import math
import re

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

FOLDER = H.RUNS / "fet_model_check"

# sign: +1 for N-channel, -1 for P-channel (drain and gate voltages are negative)
PARTS = {
    "FQP3P50": dict(
        sign=-1, sheet="FQP3P50 (onsemi data sheet Rev. 4, 2026)",
        vth=(3.0, 5.0), gfs=(2.35, 50.0, 1.35), caps25=(510, 70, 9.5),
        fig2_vds=50.0, fig2=[(0.150, 4.61), (0.204, 4.70), (0.304, 4.81), (0.491, 4.98), (1.028, 5.29), (2.04, 5.71)],
        fig5={1.0: (970, 862, 503), 10.0: (592, 261, 129)}),
    "FDP5N50NZ": dict(
        sign=1, sheet="FDD5N50NZ (Fairchild data sheet Rev. C1, 2013)",
        vth=(3.0, 5.0), gfs=(3.54, 20.0, 2.0), caps25=(330, 50, 4),
        fig2_vds=20.0, fig2=[(0.150, 4.90), (0.201, 4.96), (0.301, 5.05), (0.498, 5.16), (1.027, 5.36), (2.007, 5.63)],
        fig5={1.0: (419, 381, 111), 10.0: (356, 117, 17)}),
    "FQP5N50C": dict(
        sign=1, sheet="FQP5N50C (Fairchild data sheet Rev. A, 2003)",
        vth=(2.0, 4.0), gfs=(5.2, 40.0, 2.5), caps25=(480, 80, 15),
        fig2_vds=40.0, fig2=[(0.151, 4.07), (0.200, 4.13), (0.302, 4.21), (0.499, 4.34), (1.023, 4.53), (2.004, 4.79),
                             (3.99, 5.15)],
        fig5={1.0: (834, 772, 394), 10.0: (575, 288, 132)}),
}
VDS_CAPS = (1.0, 10.0, 25.0, 50.0, 100.0, 200.0)
OP_POINTS = ((0.05, 100.0), (0.4, 100.0))


def deck(name, part, body, control):
    lib = str(models.LIB.resolve()).replace("\\", "/")
    return (f"* {name}\n.include \"{lib}/onsemi_mos.lib\"\n.temp 25\n.options reltol=1e-5\n{body}"
            f".control\nset wr_singlescale\nset wr_vecnames\n{control}\n.endc\n.end\n")


def run(ng, sub, name, text):
    folder = FOLDER / sub
    errs = H.run(ng, H.write(folder, text, name + ".cir"))
    return folder, errs


def transfer(ng, part, vds, vmax=9.0):
    s = PARTS[part]["sign"]
    body = f"VD d 0 DC {s * vds:g}\nVG g 0 DC 0\nX1 d g 0 {part}\n"
    folder, errs = run(ng, part, f"transfer_{vds:g}V", deck("transfer", part, body,
                       f"dc VG 0 {s * vmax:g} {s * 0.002:g}\nwrdata transfer_{vds:g}V.txt i(VD)"))
    d = H.cols(folder / f"transfer_{vds:g}V.txt")
    vgs = np.abs(d[:, 0])
    i_d = np.abs(d[:, 1])
    return vgs, i_d, errs


def vgs_at(vgs, i_d, i_target):
    k = np.nonzero(i_d > 1e-9)[0]
    return float(np.interp(math.log(i_target), np.log(i_d[k]), vgs[k]))


def threshold(ng, part):
    s = PARTS[part]["sign"]
    # gate tied to drain, 250 uA forced into the drain (out of it for the P-channel)
    body = f"ID 0 d DC {s * 250e-6:g}\nVL d g DC 0\nX1 d g 0 {part}\n"
    folder, errs = run(ng, part, "vth", deck("vth", part, body, "op\nprint v(d)"))
    m = re.search(r"v\(d\)\s*=\s*([-+0-9.eE]+)", (folder / "vth.log").read_text(encoding="utf-8"))
    return abs(float(m.group(1))), errs


def caps(ng, part, vds, vgs=0.0):
    """Capacitances at 1 MHz from the gate current, one terminal driven at a time with the others
    AC-grounded: C_gg (gate driven; C_iss when the device is off), C_gd (drain driven; C_rss) and
    C_gs (source driven), and C_oss from the drain current with the drain driven.  The gate current
    is used throughout: in a charge-based model the drain current's response to the gate is a
    transcapacitance, which in saturation differs from C_gd.  g_m from the gate-driven run."""
    s = PARTS[part]["sign"]
    out = {}
    w = 2 * math.pi * 1e6
    for case, acg, acd, acs in (("g", 1, 0, 0), ("d", 0, 1, 0), ("s", 0, 0, 1)):
        body = (f"VD d 0 DC {s * vds:g} AC {acd}\nVG g 0 DC {s * vgs:g} AC {acg}\nVS s 0 DC 0 AC {acs}\n"
                f"X1 d g s {part}\n")
        tag = f"caps_{vds:g}V_{vgs:.3f}_{case}"
        folder, errs = run(ng, part, tag, deck("caps", part, body,
                           f"ac lin 1 1meg 1meg\nwrdata {tag}.txt i(VG) i(VD)"))
        d = H.cols(folder / f"{tag}.txt")
        ig = d[0, 1] + 1j * d[0, 2]      # i(VG): current from node g through VG to ground
        idd = d[0, 3] + 1j * d[0, 4]
        if case == "g":
            out["c_gg"] = float((-ig).imag / w)
            out["gm"] = float(-idd.real)
        elif case == "d":
            out["c_gd"] = float(ig.imag / w)
            out["c_oss"] = float((-idd).imag / w)
        else:
            out["c_gs"] = float(ig.imag / w)
    return out


def main():
    models.prepare()
    ng = NgSpice()
    res = {}
    for part, ds in PARTS.items():
        r = {}
        print(f"\n{part} against {ds['sheet']}")
        vth, e1 = threshold(ng, part)
        r["vth_V"] = vth
        print(f"   threshold at 250 uA (gate on drain): model {vth:.2f} V; data sheet {ds['vth'][0]:.1f} to "
              f"{ds['vth'][1]:.1f} V", e1 or "")
        vgs, i_d, e2 = transfer(ng, part, ds["fig2_vds"])
        r["fig2"] = []
        print(f"   transfer curve at |V_DS| = {ds['fig2_vds']:g} V (data sheet Fig. 2, 25 degC):", e2 or "")
        for i_t, v_ds in ds["fig2"]:
            v_m = vgs_at(vgs, i_d, i_t)
            r["fig2"].append(dict(i_A=i_t, vgs_model=v_m, vgs_sheet=v_ds))
            print(f"      |I_D| {i_t:5.3f} A: |V_GS| model {v_m:.2f} V, data sheet {v_ds:.2f} V, difference "
                  f"{v_m - v_ds:+.2f} V")
        g_ref, vds_g, i_g = ds["gfs"]
        vgs_g, i_dg, _ = transfer(ng, part, vds_g)
        v0 = vgs_at(vgs_g, i_dg, i_g)
        gfs = float(np.interp(v0, vgs_g, np.gradient(i_dg, vgs_g)))
        r["gfs_S"] = gfs
        print(f"   g_fs at |V_DS| = {vds_g:g} V, |I_D| = {i_g:g} A: model {gfs:.2f} S, data sheet {g_ref:g} S "
              f"(ratio {gfs / g_ref:.2f})")
        r["caps"] = {}
        print("   capacitances at V_GS = 0, 1 MHz (pF): C_iss / C_oss / C_rss")
        for vds in VDS_CAPS:
            c = caps(ng, part, vds)
            ciss, coss, crss = c["c_gg"] * 1e12, c["c_oss"] * 1e12, c["c_gd"] * 1e12
            r["caps"][f"{vds:g}V"] = dict(ciss=ciss, coss=coss, crss=crss)
            ref = ""
            if vds == 25.0:
                a, b, cc = ds["caps25"]
                ref = f"   table: {a} / {b} / {cc} (ratios {ciss / a:.2f} / {coss / b:.2f} / {crss / cc:.2f})"
            elif vds in ds["fig5"]:
                a, b, cc = ds["fig5"][vds]
                ref = f"   Fig. 5: {a} / {b} / {cc} (ratios {ciss / a:.2f} / {coss / b:.2f} / {crss / cc:.2f})"
            print(f"      {vds:5g} V: {ciss:6.1f} / {coss:6.1f} / {crss:6.2f}{ref}")
        r["op"] = {}
        print("   at the output stage's operating points (1 MHz):")
        for i_op, vds in OP_POINTS:
            vgs_o, i_o, _ = transfer(ng, part, vds)
            v_op = vgs_at(vgs_o, i_o, i_op)
            c = caps(ng, part, vds, v_op)
            r["op"][f"{i_op:g}A_{vds:g}V"] = dict(vgs=v_op, gm=c["gm"], cgg_pF=c["c_gg"] * 1e12,
                                                 cgs_pF=c["c_gs"] * 1e12, cgd_pF=c["c_gd"] * 1e12)
            print(f"      {i_op * 1e3:4.0f} mA, {vds:g} V: |V_GS| {v_op:.2f} V, g_m {c['gm']:.3f} S, "
                  f"C_gg {c['c_gg'] * 1e12:.0f} pF = C_gs {c['c_gs'] * 1e12:.0f} pF + C_gd {c['c_gd'] * 1e12:.2f} pF")
        res[part] = r
    with open(H.RESULTS / "fet_model_check.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
