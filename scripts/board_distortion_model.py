"""Why the boards' capacitance raises design A's distortion at full power and 2 MHz: the two
third-harmonic terms of Section 5.10 (Eqs. (47)-(50)) recomputed with each board's copper on the
node, against the third harmonic of the saved waveforms of board_capacitance_sim.py.  No circuit
simulation is run.

For each case of sim/results/board_capacitance_sim.json:

* the node's capacitance C(v) is CC1 + CC2, the four collector-base junctions of Eq. (47) and the
  board's node copper (bp + bn, each with its driver's base pin), which is linear;
* the capacitance term: A1 and A3 of Eq. (48) at the node amplitude V, H3_C = |A3| / (3 A1 |1 + T|),
  where A3 comes from the junctions alone and A1 from everything, so the copper dilutes it;
* the VAS term: the node current the sine needs at the fundamental, I1 = omega V A1, and the drive
  per side that makes the VAS of Eq. (50) deliver it (R_C = 100 ohm, R_EV = 33 ohm, I_0 = 9.36 mA
  per side, idle 6.85-7.0 mA); its third harmonic k3 gives H3_VAS = |k3| / (3 |1 + T|);
* T is the case's simulated loop gain at 6 MHz with 300 pF (board_capacitance_curves.json);
* the two terms have opposite signs (Section 5.10), so the prediction is H3_VAS - H3_C, positive
  with the VAS's sign.

The node amplitude V is the simulated amplitude at outi, read from the saved waveform.  The saved
waveforms (sim/runs/sine/vfa_board_<case>_mje15034/cl300p_2MHz/sine.txt) give the simulated H2, H3
and H5 over the last ten periods, and the phase arg(X3) - 3 arg(X1) as in harmonic_phases.py
(near 0 deg: the VAS's sign; near 180 deg: the capacitance's).

A second table scales the converter and the VAS by s (R_C, R_EV divided by s, I_0 and the VAS
currents multiplied by s).  Eq. (50) then holds with every current multiplied by s, so the VAS's
third harmonic at a node current I1 is that of the unscaled VAS at I1 / s.  The table gives the two
terms against s at V = 99 V and with design A's own |1 + T(6 MHz)| (the crossover restored),
for the design and the two boards that pole_rearrangement_sim.py simulates.

Usage: python board_distortion_model.py
"""
import json
import math
import sys

import numpy as np

import distortion_mechanism as DM
import hvamp_sim as H

F0 = 2e6
W = 2 * math.pi * F0
RC, REV, I0 = 100.0, 33.0, 9.36e-3
TH = DM.THETA[::10]


def node_c(v, cc_pf, board_pf):
    """C(v) of Eq. (47) with CC1 = CC2 = cc_pf and the board's node copper (pF), in farads."""
    return 2 * cc_pf * 1e-12 + board_pf * 1e-12 + DM.node_c(v, "all") - 6e-12


def junction_c(v):
    return DM.node_c(v, "all") - 6e-12


def vas_k3(i1_target):
    """Drive amplitude per side and third harmonic k3 = i3/i1 of the VAS's node current."""
    lo, hi = 0.0, I0 * 0.999
    for _ in range(40):
        a = 0.5 * (lo + hi)
        y = DM.vas_node_current(a * np.cos(TH), RC, REV, I0)
        i1 = 2 * np.mean(y * np.cos(TH))
        lo, hi = (a, hi) if i1 < i1_target else (lo, a)
    y = DM.vas_node_current(a * np.cos(TH), RC, REV, I0)
    i1, i3 = 2 * np.mean(y * np.cos(TH)), 2 * np.mean(y * np.cos(3 * TH))
    return a, i1, i3 / i1


def harmonics(path, col):
    d = H.cols(path)
    t, v = d[:, 0], d[:, col]
    dt = float(np.median(np.diff(t)))
    n = 10 * int(round(1 / (F0 * dt)))
    tt, vv = t[-n:], v[-n:]
    x = [2 / n * np.sum(vv * np.exp(-1j * k * W * tt)) for k in range(1, 6)]
    ph3 = math.degrees(np.angle(x[2]) - 3 * np.angle(x[0]))
    ph3 = (ph3 + 180) % 360 - 180
    return x, ph3


def loop_at(curves, f0):
    f, mag, ph = (np.array(curves[k]) for k in ("f", "mag_t", "ph_t"))
    m = np.interp(math.log10(f0), np.log10(f), mag)
    p = math.radians(np.interp(math.log10(f0), np.log10(f), ph))
    return m * complex(math.cos(p), math.sin(p))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = json.loads((H.RESULTS / "board_capacitance_sim.json").read_text(encoding="utf-8"))
    cur = json.loads((H.RESULTS / "board_capacitance_curves.json").read_text(encoding="utf-8"))
    out = {}
    print(f"{'case':40s} {'Cnode':>6s} {'V':>6s} {'I1':>6s} {'drive':>6s} {'k3':>6s} {'|1+T|':>6s} "
          f"{'H3vas':>6s} {'H3C':>6s} {'pred':>6s} {'simH3':>6s} {'ph3':>5s} {'simH2':>6s} {'THD':>5s}")
    for key, r in res.items():
        cc = r["cc_pF"]
        board = r["cboard_pF"]["bp"] + r["cboard_pF"]["bn"] if r["cboard_pF"] else 0.0
        path = H.RUNS / "sine" / f"vfa_board_{key}_mje15034" / "cl300p_2MHz" / "sine.txt"
        x, ph3 = harmonics(path, 2)                  # v(outi), the node's copy
        xo, ph3o = harmonics(path, 1)                # v(out), at the load
        v_node = abs(x[0])
        v = v_node * np.sin(DM.THETA)
        c_all = node_c(v, cc, board)
        a1 = DM.fourier(c_all * np.cos(DM.THETA), 1)
        a3 = DM.fourier(junction_c(v) * np.cos(DM.THETA), 3)
        t3 = loop_at(cur[key]["300pF"], 3 * F0)
        h3c = abs(a3) / (3 * a1 * abs(1 + t3))
        i1 = W * v_node * a1
        drive, i1_got, k3 = vas_k3(i1)
        h3v = abs(k3) / (3 * abs(1 + t3))
        pred = h3v - h3c
        sim_h3 = abs(xo[2]) / abs(xo[0])
        sim_h2 = abs(xo[1]) / abs(xo[0])
        sim_h5 = abs(xo[4]) / abs(xo[0])
        thd = r["sine2M"]["300pF"]["thd_pct"]
        out[key] = dict(label=r["label"], C_node_pF=r["closed_form"]["C_node_pF"], A1_pF=a1 * 1e12,
                        A3_pF=a3 * 1e12, V_node=v_node, I1_mA=i1 * 1e3, drive_mA=drive * 1e3,
                        drive_over_I0=drive / I0, k3_pct=k3 * 100, T_6MHz=abs(t3),
                        T_6MHz_deg=math.degrees(math.atan2(t3.imag, t3.real)), one_plus_T=abs(1 + t3),
                        H3_vas_pct=h3v * 100, H3_cap_pct=h3c * 100, H3_pred_pct=pred * 100,
                        H3_sim_pct=sim_h3 * 100, H3_phase_deg=ph3o, H2_sim_pct=sim_h2 * 100,
                        H5_sim_pct=sim_h5 * 100, THD_pct=thd)
        print(f"{r['label'][:40]:40s} {r['closed_form']['C_node_pF']:6.2f} {v_node:6.1f} {i1*1e3:6.2f} "
              f"{drive/I0:6.3f} {k3*100:+6.2f} {abs(1+t3):6.3f} {h3v*100:6.2f} {h3c*100:6.2f} {pred*100:+6.2f} "
              f"{sim_h3*100:6.2f} {ph3o:5.0f} {sim_h2*100:6.2f} {thd:5.2f}")
    print("I1: node current at the fundamental (mA); drive: per-side drive amplitude / I_0; k3: the VAS "
          "current's third harmonic (%); H3vas, H3C: the two terms at the output (%); pred = H3vas - H3C; "
          "simH3, simH2: simulated at the load (%); ph3: arg(X3) - 3 arg(X1) at the load (deg)")
    # the converter and VAS scaled by s, crossover restored (design A's |1 + T(6 MHz)|)
    one_t = out["design"]["one_plus_T"]
    v_n = 99.0
    v = v_n * np.sin(DM.THETA)
    a3 = DM.fourier(junction_c(v) * np.cos(DM.THETA), 3)
    scal = {}
    print(f"\nconverter and VAS scaled by s, V = {v_n:.0f} V, |1 + T(6 MHz)| = {one_t:.3f}:")
    print(f"{'case':10s} {'A1 (pF)':>8s} {'I1 (mA)':>8s} {'H3C':>6s} | " + " ".join(f"s={s:4.2f}" for s in (1.0, 1.25, 1.5, 1.75, 2.0, 2.5)))
    for key in ("design", "2L", "7628_cut"):
        r = res[key]
        cc = r["cc_pF"]
        board = r["cboard_pF"]["bp"] + r["cboard_pF"]["bn"] if r["cboard_pF"] else 0.0
        a1 = DM.fourier(node_c(v, cc, board) * np.cos(DM.THETA), 1)
        i1 = W * v_n * a1
        h3c = abs(a3) / (3 * a1 * one_t)
        row = {}
        for s in (1.0, 1.25, 1.5, 1.75, 2.0, 2.5):
            _, _, k3 = vas_k3(i1 / s)
            h3v = abs(k3) / (3 * one_t)
            row[f"{s:g}"] = dict(k3_pct=k3 * 100, H3_vas_pct=h3v * 100, H3_net_pct=(h3v - h3c) * 100)
        scal[key] = dict(A1_pF=a1 * 1e12, I1_mA=i1 * 1e3, H3_cap_pct=h3c * 100, by_s=row)
        print(f"{key:10s} {a1*1e12:8.2f} {i1*1e3:8.2f} {h3c*100:6.2f} | "
              + " ".join(f"{row[f'{s:g}']['H3_vas_pct']:4.2f}/{row[f'{s:g}']['H3_net_pct']:+5.2f}" for s in (1.0, 1.25, 1.5, 1.75, 2.0, 2.5)))
    print("each entry: H3 of the VAS term / net H3 = VAS term - capacitance term (%, positive with the VAS's sign)")
    (H.RESULTS / "board_distortion_model.json").write_text(json.dumps(dict(cases=out, vas_scaling=scal), indent=1),
                                                           encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
