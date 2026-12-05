"""Position noise of a piezo stack driven by design A (Section 5.16, "Position noise with a piezo stack").

The stack is Thorlabs' co-fired PC4QM (data sheet DOC-104739 Rev D, 22 June 2026, p. 1): 0 to 150 V, free
stroke 9.1 um +-15 % at 150 V, capacitance 650 nF +-15 % and dissipation factor < 2.0 % (both at 1 kHz,
1 V rms), resonance 115 kHz +-10 % with 300 mOhm at resonance (no load), anti-resonance 170 kHz, blocking
force 1000 N at 150 V.  Its Butterworth-Van Dyke circuit follows from those values:
    C_m / C_0 = (f_a / f_r)^2 - 1,   C_0 + C_m = C_T,   L_m = 1 / ((2 pi f_r)^2 C_m),
    |Z(f_r)| = R_m / sqrt(1 + (2 pi f_r C_0 R_m)^2).
The displacement is proportional to the motional branch's charge, so with the stroke per volt d it is
x = d V_Cm, the voltage across C_m (equal to the terminal voltage at DC).  For the picometre excursions of
noise, d is the reversible coefficient of the Rayleigh law (the note's Eq. (82)), which the data sheet does
not give; the reversals of its 0-150 V curve (p. 2) leave 150 V at about 33 nm/V and 0 V at about 60 nm/V.
The results use the full-stroke average D_AVG = 60.7 nm/V, an upper estimate, and the report also scales
them to that bracket, D_REV.

Design A (the noise budget's bench, scripts/noise_budget.py) drives the stack through R_S = 47 ohm, with the
input at +1.25 V DC so that the output sits at +50 V.  ngspice gives the white noise at C_m and at the
terminals, with every generator separately (the stack's R_m is its thermomechanical noise), and the transfer
from the input to both nodes.  The 1/f noise of the transistors (noise_budget.analytical, slopes 1 and 1.83)
and the resistors' excess noise (noise_budget.resistor_excess, metal-film MELF, output held at 50 V) are
input-referred and carried by that transfer.

Results go to ../sim/results/positioning_noise.json; 'figure' draws fig32_positioning_noise.

Usage: python positioning_noise.py [run] [figure]
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
import noise_budget as NB

OUT = H.RESULTS / "positioning_noise.json"
# PC4QM, data sheet DOC-104739 Rev D, p. 1
C_T, F_R, F_A, Z_FR = 650e-9, 115e3, 170e3, 0.300
STROKE, V_MAX, BLOCK_F = 9.1e-6, 150.0, 1000.0
D_AVG = STROKE / V_MAX                       # full-stroke average, 60.7 nm/V
D_REV = (33e-9, 60e-9)                       # reversal slopes of the curve on p. 2: at 150 V and at 0 V
V_BIAS = 50.0
BANDS = ((1, 100), (1, 1e3), (1, 1e4), (1, 1e6))


def bvd():
    ratio = (F_A / F_R) ** 2 - 1
    c0 = C_T / (1 + ratio)
    cm = C_T - c0
    w = 2 * math.pi * F_R
    lm = 1 / (w ** 2 * cm)
    # |Z(f_r)| = R_m / sqrt(1 + (w C0 R_m)^2), solved for R_m by fixed point
    rm = Z_FR
    for _ in range(50):
        rm = Z_FR * math.sqrt(1 + (w * c0 * rm) ** 2)
    return dict(C0=c0, Cm=cm, Lm=lm, Rm=rm, Qm=w * lm / rm, ratio=ratio,
                k_eff2=1 - (F_R / F_A) ** 2)


def load_text(p):
    return (f"CP0 out 0 {p['C0']:.6g}\nRM out bm1 {p['Rm']:.6g}\nLM bm1 bm2 {p['Lm']:.6g}\n"
            f"CM bm2 0 {p['Cm']:.6g}\n")


def bench(ng, p):
    body = H.bench("vfa", "mje15034", f"VIN in 0 DC {V_BIAS / 40:g} AC 1\n", NB.RS_OUT, 300e-12, NB.DESIGN_A)
    body, n = re.subn(r"^CL out 0 [^\n]*\n", load_text(p), body, flags=re.M)
    assert n == 1
    return body + H.op_nodeset(ng, "vfa", "mje15034", NB.DESIGN_A, NB.RS_OUT, vin0=V_BIAS / 40)


def run(ng):
    p = bvd()
    folder = H.RUNS / "positioning_noise"
    # operating point check and transfer
    deck = H.deck("piezo ac", "mje15034", bench(ng, p),
                  "op\nprint v(out) v(bm2)\nac dec 40 1 10meg\nwrdata ac.txt v(bm2) v(out) v(in)")
    H.run(ng, H.write(folder, deck, "ac.cir"))
    log = (folder / "ac.log").read_text(encoding="utf-8", errors="replace")
    d = H.cols(folder / "ac.txt")
    f = d[:, 0]
    vin = d[:, 5] + 1j * d[:, 6]
    h_cm = (d[:, 1] + 1j * d[:, 2]) / vin
    h_out = (d[:, 3] + 1j * d[:, 4]) / vin
    # white noise, total and per generator, at C_m and at the terminals
    spec = {}
    for node in ("bm2", "out"):
        ctl = f"noise v({node}) VIN dec 40 1 10meg 1\nsetplot noise1\nwrdata noise_{node}.txt all"
        H.run(ng, H.write(folder, H.deck(f"piezo noise {node}", "mje15034", bench(ng, p), ctl), f"noise_{node}.cir"))
        path = folder / f"noise_{node}.txt"
        with open(path, encoding="utf-8") as fh:
            head = fh.readline().split()
        data = np.loadtxt(path, skiprows=1, ndmin=2)
        cols = {}
        for k, name in enumerate(head):
            if name == "frequency" and "frequency" in cols:
                continue
            cols.setdefault(name, data[:, k])
        spec[node] = dict(f=cols["frequency"], total=cols["onoise_spectrum"],
                          rm=cols.get("onoise_rm", np.zeros_like(cols["frequency"])),
                          rs_keys=[k for k in cols if k.startswith("onoise_r") and "rs" in k])
    # 1/f and resistor excess noise, input-referred, from the noise budget's models
    op = NB.operating_point(ng, "ideal")
    an = NB.analytical(op, "ideal")
    NB.V_OUT_DC = V_BIAS
    ex = NB.resistor_excess(op, an)["tech"]["metal-film MELF (MMB 0207)"]
    s_white_in = sum(an["groups"].values())
    res = dict(bvd=p, d_avg=D_AVG, d_rev=D_REV, v_bias=V_BIAS, s_white_in=s_white_in,
               flicker={f"{k:g}": v for k, v in an["flicker"].items()},
               excess_C=ex["C_front_V2"] + ex["C_feedback_V2"], op_line=[l for l in log.splitlines()
                                                                         if "v(out)" in l or "v(bm2)" in l][:4],
               f=f.tolist(), h_cm=np.abs(h_cm).tolist(), h_out=np.abs(h_out).tolist(),
               noise={k: dict(f=v["f"].tolist(), total=v["total"].tolist(), rm=v["rm"].tolist(),
                              rs_keys=v["rs_keys"]) for k, v in spec.items()})
    OUT.write_text(json.dumps(res), encoding="utf-8", newline="\n")
    return res


def spectra(res, gamma):
    """Displacement noise density (m/rtHz) per unit d: white from SPICE plus 1/f and excess carried by |H_cm|."""
    fn = np.array(res["noise"]["bm2"]["f"])
    white = np.array(res["noise"]["bm2"]["total"])
    h = np.interp(fn, res["f"], res["h_cm"])
    s_fl = res["flicker"][gamma]
    s_v = white ** 2 + (s_fl + res["excess_C"]) / fn * h ** 2
    return fn, np.sqrt(s_v), white, h


def band_rms(f, dens, f1, f2):
    m = (f >= f1) & (f <= f2)
    return float(math.sqrt(np.trapezoid(dens[m] ** 2, f[m])))


def report(res):
    p = res["bvd"]
    print(f"PC4QM BVD: C0 {p['C0']*1e9:.1f} nF, Cm {p['Cm']*1e9:.1f} nF (Cm/C0 = {p['ratio']:.3f}, k_eff^2 = {p['k_eff2']:.3f}), "
          f"Lm {p['Lm']*1e6:.3f} uH, Rm {p['Rm']*1e3:.1f} mOhm, Q_m {p['Qm']:.1f}")
    print("operating point:", res["op_line"])
    f = np.array(res["f"])
    for fx in (1, 100, 1e3, 5.2e3, 1e4, 1e5, 1.15e5):
        print(f"  |V_Cm/V_in| at {fx:g} Hz: {np.interp(fx, f, res['h_cm']):.2f}; |V_out/V_in| {np.interp(fx, f, res['h_out']):.2f}")
    fc = 1 / (2 * math.pi * NB.RS_OUT * C_T)
    print(f"R_S C_T corner {fc:.0f} Hz; white input-referred {math.sqrt(res['s_white_in'])*1e9:.3f} nV/rtHz; "
          f"1/f coefficients {res['flicker']}; excess C (MELF, {res['v_bias']:g} V) {res['excess_C']:.3g} V^2")
    fn = np.array(res["noise"]["bm2"]["f"])
    tot = np.array(res["noise"]["bm2"]["total"])
    rm = np.array(res["noise"]["bm2"]["rm"])
    tot_out = np.array(res["noise"]["out"]["total"])
    for fx in (10, 1e3, 1e4, 1e5):
        print(f"  white SPICE at {fx:g} Hz: C_m {np.interp(fx, fn, tot)*1e9:.1f} nV/rtHz (R_m part {np.interp(fx, fn, rm)*1e12:.3f} pV/rtHz), "
              f"terminals {np.interp(fx, fn, tot_out)*1e9:.1f} nV/rtHz")
    print("  R_S generator keys found:", res["noise"]["bm2"]["rs_keys"])
    for g in ("1", "1.83"):
        fq, dens, white, h = spectra(res, g)
        line = ", ".join(f"{a:g}-{b:g} Hz: {band_rms(fq, dens, a, b)*1e6:.2f} uV" for a, b in BANDS)
        print(f"gamma {g}: voltage at C_m, rms {line}")
        for d in (D_AVG, D_REV[0], D_REV[1]):
            line = ", ".join(f"{a:g}-{b:g} Hz: {band_rms(fq, dens, a, b)*d*1e12:.2f} pm" for a, b in BANDS)
            print(f"   d = {d*1e9:.1f} nm/V: displacement rms {line}")
        for fx in (1, 10, 100, 1e3, 1e4):
            print(f"     density at {fx:g} Hz: {np.interp(fx, fq, dens)*1e9:.1f} nV/rtHz -> {np.interp(fx, fq, dens)*D_AVG*1e15:.1f} fm/rtHz")
    line = ", ".join(f"{a:g}-{b:g} Hz: {band_rms(fn, tot, a, b)*1e6:.2f} uV" for a, b in BANDS)
    print(f"white only at C_m: {line}")
    line = ", ".join(f"{a:g}-{b:g} Hz: {band_rms(fn, rm, a, b)*D_AVG*1e15:.3f} fm" for a, b in BANDS)
    print(f"thermomechanical (R_m) alone, d = 60.7 nm/V: {line}")
    k = BLOCK_F / STROKE
    print(f"stiffness from blocking force / free stroke: {k/1e6:.0f} N/um; sqrt(kT/k) = {math.sqrt(1.380649e-23*300/k)*1e15:.2f} fm")


def figure(res):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter
    import make_figures as MF

    MF.style()
    C = MF.COLORS
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.5, 2.75), constrained_layout=True)
    fn = np.array(res["noise"]["bm2"]["f"])
    white = np.array(res["noise"]["bm2"]["total"])
    rm = np.array(res["noise"]["bm2"]["rm"])
    for g, col, ls in (("1.83", C["warm_accent"], "-"), ("1", C["primary"], "-")):
        fq, dens, _, _ = spectra(res, g)
        a.loglog(fq, dens * D_AVG * 1e15, color=col, lw=1.5, ls=ls, label=f"with 1/f, slope {float(g):g}")
        cum = np.sqrt(np.concatenate([[0], np.cumsum(np.diff(fq) * 0.5 * (dens[1:] ** 2 + dens[:-1] ** 2))])) * D_AVG
        b.semilogx(fq, cum * 1e12, color=col, lw=1.5, label=f"with 1/f, slope {float(g):g}")
    a.loglog(fn, white * D_AVG * 1e15, color=C["neutral"], lw=1.5, ls=MF.DASH, label="white, ngspice")
    a.loglog(fn, rm * D_AVG * 1e15, color=C["teal_accent"], lw=1.0, ls=":", label="stack's own $R_m$")
    cumw = np.sqrt(np.concatenate([[0], np.cumsum(np.diff(fn) * 0.5 * (white[1:] ** 2 + white[:-1] ** 2))])) * D_AVG
    b.semilogx(fn, cumw * 1e12, color=C["neutral"], lw=1.5, ls=MF.DASH, label="white, ngspice")
    fc = 1 / (2 * math.pi * NB.RS_OUT * C_T)
    for ax in (a, b):
        ax.axvline(fc, color=C["annotation"], lw=0.8, ls=":")
        ax.set_xlim(1, 1e6)
        ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1e3, 1e4, 1e5, 1e6]))
        ax.xaxis.set_major_formatter(FixedFormatter(["1", "10", "100", "1k", "10k", "100k", "1M"]))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Frequency (Hz)")
    a.text(fc * 1.15, 3e-4, "$1/(2\\pi R_S C_T)$", color=C["annotation"], ha="left", va="bottom")
    a.set_ylim(1e-4, 1e4)
    a.set_ylabel("Displacement noise (fm/√Hz)")
    a.legend(loc="upper right", frameon=False, handlelength=1.8)
    b.set_ylim(0, None)
    b.set_ylabel("Displacement noise from 1 Hz, rms (pm)")
    b.set_xlabel("Upper frequency (Hz)")
    b.legend(loc="upper left", frameon=False, handlelength=1.8)
    a.text(0.03, 0.03, "(a)", transform=a.transAxes, ha="left", va="bottom")
    b.text(0.97, 0.03, "(b)", transform=b.transAxes, ha="right", va="bottom")
    MF.export(fig, "fig32_positioning_noise")
    print("fig32 done")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    modes = sys.argv[1:] or ["run"]
    if "run" in modes:
        models.prepare()
        run(H.NgSpice())
    res = json.loads(OUT.read_text(encoding="utf-8"))
    report(res)
    if "figure" in modes:
        figure(res)
