"""Small-signal impedance of the high-impedance node (bp and bn together), measured directly, and
the front end's transconductance from it, for design A (default) or design B.

The feedback is kept for DC (RF in series with a 1 MH inductor, the inverting input held at AC
ground by 1 F), so the operating point is the normal one while the loop is open for AC.  An AC
current of 0.5 A is injected into bp and into bn (they move together through CB); the node
impedance is Z = v(bp)/1 A.  Its admittance Y = 1/Z = G + j 2 pi f C gives the node's parallel
resistance 1/G and capacitance C at each frequency, with and without load.  The front end's
transconductance follows as G_m(f) = H_fe(f)/Z(f), with H_fe from pole_budget.py's saved runs;
for design B, whose inverting input is the emitters of Q3 and Q4, it is the current delivered to
the node per volt at that input.

For design B the script also prints the collector-base capacitances of the transistors on the
node at the operating point and the estimate 2 (C_mu8 + C_mu10) + C_mu13 + C_mu14: each mirror
output transistor's collector-base capacitance feeds its displacement current into the mirror's
diode node, and the mirror copies it back onto the node, so it counts twice.

Results go to ../sim/results/node_impedance.json (design A) or node_impedance_B.json.
Runs one AC sweep per load (seconds each), and for design B one operating point.

Usage: python node_impedance.py [A|B]
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
B = dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46)
DESIGNS = {"A": ("vfa", A, "RF outi inn 3900", (0, 300e-12, 1e-9, 10e-9), "node_impedance.json"),
           "B": ("cfa", B, "RF outi inn 1500", (0, 300e-12, 10e-9), "node_impedance_B.json")}
RS = 47.0
DEV_B = {"Q3": "q.x1.q3", "Q4": "q.x1.q4", "Q7": "q.x1.xq7.q1", "Q8": "q.x1.xq8.q1", "Q9": "q.x1.xq9.q1",
         "Q10": "q.x1.xq10.q1", "Q13": "q.x1.xq13.q1", "Q14": "q.x1.xq14.q1"}


def node_caps_b(ng):
    body = H.bench("cfa", "mje15034", "VIN in 0 DC 0\n", RS, 300e-12, B)
    prints = " ".join(f"@{d}[{p}]" for d in DEV_B.values() for p in ("gm", "cpi", "cmu"))
    folder = H.RUNS / "node_impedance_B" / "op"
    H.run(ng, H.write(folder, H.deck("op small-signal B", "mje15034", body, f"op\nprint {prints}"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    ss = {}
    for name, d in DEV_B.items():
        vals = {}
        for p in ("gm", "cpi", "cmu"):
            m = re.search(re.escape(f"@{d}[{p}]") + r"\s*=\s*([-+0-9.eE]+)", log)
            vals[p] = float(m.group(1)) if m else float("nan")
        ss[name] = vals
        print(f"   {name:4s} g_m {vals['gm']*1e3:8.2f} mS  C_pi {vals['cpi']*1e12:8.2f} pF  C_mu {vals['cmu']*1e12:6.2f} pF")
    est = 2 * (ss["Q8"]["cmu"] + ss["Q10"]["cmu"]) + ss["Q13"]["cmu"] + ss["Q14"]["cmu"]
    once = ss["Q8"]["cmu"] + ss["Q10"]["cmu"] + ss["Q13"]["cmu"] + ss["Q14"]["cmu"]
    print(f"design B node estimate: each C_mu once {once*1e12:.2f} pF; mirror outputs twice {est*1e12:.2f} pF")
    return ss, est


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "A"
    design, over, rf_line, loads, outname = DESIGNS[tag]
    models.prepare()
    ng = NgSpice()
    out = {}
    if tag == "B":
        ss, est = node_caps_b(ng)
        out["small_signal"] = ss
        out["c_node_estimate"] = est
    ns = H.op_nodeset(ng, design, "mje15034", over, RS)
    for cl in loads:
        body = H.bench(design, "mje15034", "VIN in 0 DC 0\n", RS, cl, over)
        assert rf_line in body
        r = rf_line.split()[-1]
        body = body.replace(rf_line, f"RF outi nfb {r}\nLFB nfb inn 1e6\nCAC inn 0 1")
        k = body.index(".ends")
        body = body[:k] + "IZ1 0 bp DC 0 AC 0.5\nIZ2 0 bn DC 0 AC 0.5\n" + body[k:]
        folder = H.RUNS / ("node_impedance" if tag == "A" else "node_impedance_B") / f"cl{cl*1e12:g}p"
        H.run(ng, H.write(folder, H.deck("node impedance", "mje15034", body + ns,
                                         "ac dec 50 100 1g\nwrdata z.txt v(x1.bp) v(x1.bn)"), "z.cir"))
        d = H.cols(folder / "z.txt")
        f = d[:, 0]
        z = d[:, 1] + 1j * d[:, 2]
        y = 1 / z
        c = y.imag / (2 * np.pi * f)
        g = y.real
        # front end's transconductance from the loop-gain run of pole_budget.py (same grid)
        tv = H.cols(H.RUNS / "pole_budget" / f"{tag}_cl{cl*1e12:g}p" / "tv.txt")
        vinn = tv[:, 5] + 1j * tv[:, 6]
        vbp = tv[:, 7] + 1j * tv[:, 8]
        hfe = vbp / (-vinn)
        gm = hfe / z
        pick = [1e3, 1e5, 1e6, 3e6, 7e6, 2e7]
        rows = []
        for fx in pick:
            j = int(np.argmin(np.abs(np.log(f / fx))))
            rows.append(dict(f=float(f[j]), C_pF=float(c[j] * 1e12), R_par_ohm=float(1 / g[j]) if g[j] != 0 else float("inf"),
                             Gm_mS=float(abs(gm[j]) * 1e3), Gm_phase_deg=float(np.degrees(np.angle(gm[j])))))
        out[f"{cl*1e12:g}pF"] = dict(rows=rows, f=f.tolist(), C=c.tolist(), G=g.tolist(),
                                    gm_mag=np.abs(gm).tolist(), gm_ph=np.degrees(np.angle(gm)).tolist())
        print(f"design {tag}, load {cl*1e12:g} pF: node R at 1 kHz {1/g[np.argmin(abs(f-1e3))]/1e6:.3f} MOhm", flush=True)
        for r_ in rows:
            print(f"   {r_['f']/1e6:9.4f} MHz: C {r_['C_pF']:6.2f} pF, parallel R {r_['R_par_ohm']/1e3:12.1f} kOhm, "
                  f"G_m {r_['Gm_mS']:6.2f} mS at {r_['Gm_phase_deg']:6.1f} deg", flush=True)
    with open(H.RESULTS / outname, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh)


if __name__ == "__main__":
    main()
