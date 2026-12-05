"""Bridge drive of a floating 1 nF load: two sides in antiphase, each made of N design-A1
modules in parallel (each module with its own feedback network and series resistor), on
+-65 V rails.  Each side swings +-50 V, so the load sees +-100 V at half the transistor voltage
of the single-ended amplifier.  Side B is driven through an ideal inverter (a real build needs a
fast unity-gain inverting buffer).  Each module keeps its gain of 40, so the input range for
+-100 V across the load is +-1.25 V.

Checks: bias search at +-65 V (50 mA output idle), operating point, loop gain of module A1 with
all others active, differential AC response, +-100 V differential steps, full-power 2 MHz and
1 MHz sines with per-module currents, output-transistor dissipation and worst instant compared
with the MJE15034's DC safe operating area.

Usage: python bridge_sim.py <case> [check ...]
  cases: B2 (two modules per side, RS 22 ohm), B4 (four per side, RS 47 ohm)
  checks: bias op loop ac step sine (default: all)"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

DEV = "mje15034"
RAILS_BRIDGE = dict(vp=65.0, vn=-65.0, vpl=12.0, vnl=-12.0)
A1 = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1, hvn="FZT458", hvp="FZT558",
          drvn="KSC3503", drvp="KSA1381", vcn="KSC3503", vcp="KSA1381")
CASES = {"B2": dict(n=2, rs=22.0), "B4": dict(n=4, rs=47.0)}
AMP = 1.25           # input amplitude for +-100 V across the load (gain 40 per side, 80 overall)


def soa_dc(v):
    """MJE15034 DC safe-operating current read off its Fig. 2: 1.0 A at 50 V falling as
    V^-2.24 to 0.04 A at 210 V (log-log line through the two read-off points)."""
    return 4.0 if v <= 12 else (min(4.0, 50.0 / v) if v <= 50 else 1.0 * (v / 50) ** (math.log(0.04) / math.log(210 / 50)))


def pick_rb1(ng, over, target=0.05):
    """Bisection on the spreader resistor for the output idle current, single module at +-65 V."""
    lo, hi = 2200.0, 3400.0
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        res = H.check_op(ng, "vfa", DEV, over=dict(over, rb1=f"{mid:.5g}"), tag=f"_b65_{mid:.5g}")
        if res["i_out_quiescent"] < target:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi))


def bench(over, n, rs, src, cl, inject=None):
    defs, body = "", H.supplies() + src + "RTERM in 0 50\nEINV inb 0 in 0 -1\n"
    amp, p = H.amp_text("vfa", DEV, over)
    defs += amp
    for side, inp, node in (("a", "in", "outa"), ("b", "inb", "outb")):
        for k in range(1, n + 1):
            m = f"{side}{k}"
            body += f"X{m} {inp} inn{m} outi{m} vp vn vpl vnl HVA\n"
            if inject and m == "a1":
                body += f"VINJ fbn outi{m} DC 0" + (" AC 1\n" if inject == "v" else "\nIINJ 0 fbn DC 0 AC 1\n")
                body += f"VM2 fbn fbn2 DC 0\nRF{m} fbn2 inn{m} {p['rf']}\n"
            else:
                body += f"RF{m} outi{m} inn{m} {p['rf']}\n"
            body += f"RG{m} inn{m} 0 {p['rg']}\nRS{m} outi{m} {node} {rs:g}\n"
    body += f"CL outa outb {cl:g}\n" if cl > 0 else "CL outa outb 1f\n"
    return defs + body, p


_NS = {}


def nodeset(ng, case, over, n, rs, vin0=0.0):
    key = (case, vin0)
    if key not in _NS:
        body, _ = bench(over, n, rs, f"VIN in 0 DC {vin0:g}\n", 0)
        folder = H.RUNS / "bridge" / case / f"nodeset_vin{vin0:g}"
        H.run(ng, H.write(folder, H.deck("bridge op", DEV, body, "op\nprint all"), "op.cir"))
        log = (folder / "op.log").read_text(encoding="utf-8")
        vals = {}
        for m in re.finditer(r"std(?:out|err) (\S+) = ([-+0-9.eE]+)", log):
            name = m.group(1)
            if "#" in name or name.startswith("i("):
                continue
            vals[name[2:-1] if name.startswith("v(") else name] = float(m.group(2))
        _NS[key] = ".nodeset " + " ".join(f"v({k})={v:.6g}" for k, v in vals.items()) + "\n"
    return _NS[key]


def mods(n):
    return [f"{s}{k}" for s in ("a", "b") for k in range(1, n + 1)]


def run_op(ng, case, over, n, rs):
    folder = H.RUNS / "bridge" / case / "op"
    body, p = bench(over, n, rs, "VIN in 0 DC 0\n", 1e-9)
    iq = " ".join(f"(v(x{m}.o1)-v(outi{m}))/{p['ro']}" for m in mods(n))
    ctl = f"op\nprint v(outa) v(outb)\nprint {iq}\nprint i(vvp) i(vvn) i(vvpl) i(vvnl)"
    errs = H.run(ng, H.write(folder, H.deck("bridge op", DEV, body + nodeset(ng, case, over, n, rs), ctl), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        mm = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(mm.group(1)) if mm else float("nan")
    va, vb = val("v(outa)"), val("v(outb)")
    iqs = [val(f"(v(x{m}.o1)-v(outi{m}))/{p['ro']}") * 1e3 for m in mods(n)]
    ptot = sum(abs(v * val(f"i(v{r})")) for r, v in RAILS_BRIDGE.items())
    print(f"op {case}: V(outa) {va*1e3:.1f} mV, V(outb) {vb*1e3:.1f} mV, differential {(va-vb)*1e3:.1f} mV; "
          f"output idle {['%.1f' % x for x in iqs]} mA; P {ptot:.1f} W", errs or "", flush=True)
    return dict(v_a=va, v_b=vb, i_q_mA=iqs, p_total_W=ptot, errors=errs)


def run_loop(ng, case, over, n, rs, cls=(0, 1e-9, 10e-9)):
    res = {}
    for cl in cls:
        folder = H.RUNS / "bridge" / case / "loop" / f"cl{cl*1e12:g}p"
        sweep = "ac dec 50 10k 1g\n"
        ns = nodeset(ng, case, over, n, rs)
        bv, _ = bench(over, n, rs, "VIN in 0 DC 0\n", cl, inject="v")
        bi, _ = bench(over, n, rs, "VIN in 0 DC 0\n", cl, inject="i")
        errs = H.run(ng, H.write(folder, H.deck("loop v", DEV, bv + ns, sweep + "wrdata tv.txt v(outia1) v(fbn)"), "tv.cir"))
        errs += H.run(ng, H.write(folder, H.deck("loop i", DEV, bi + ns, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
        dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
        f = dv[:, 0]
        tv = -(dv[:, 1] + 1j * dv[:, 2]) / (dv[:, 3] + 1j * dv[:, 4])
        ti = (di[:, 1] + 1j * di[:, 2]) / (di[:, 3] + 1j * di[:, 4])
        t = (tv * ti - 1) / (tv + ti + 2)
        mag, ph = np.abs(t), np.degrees(np.unwrap(np.angle(t)))
        ic = np.nonzero(mag < 1)[0]
        fx = float(f[ic[0]]) if ic.size else float("nan")
        pm = float(180 + ph[ic[0]]) if ic.size else float("nan")
        i180 = np.nonzero(ph <= -180)[0]
        gm = float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf")
        res[f"{cl*1e12:g}pF"] = dict(f_cross_Hz=fx, pm_deg=pm, gm_dB=gm, errors=errs)
        print(f"loop {case} (module a1, others active) CL={cl*1e12:g} pF: crossover {fx/1e6:.2f} MHz, PM {pm:.1f} deg, "
              f"GM {gm:.1f} dB", errs or "", flush=True)
    return res


def run_ac(ng, case, over, n, rs, cls=(0, 1e-9, 3e-9)):
    res = {}
    for cl in cls:
        folder = H.RUNS / "bridge" / case / "ac" / f"cl{cl*1e12:g}p"
        body, _ = bench(over, n, rs, "VIN in 0 DC 0 AC 1\n", cl)
        errs = H.run(ng, H.write(folder, H.deck("bridge ac", DEV, body + nodeset(ng, case, over, n, rs),
                                                "ac dec 50 1k 200meg\nwrdata ac.txt v(outa) v(outb)"), "ac.cir"))
        d = H.cols(folder / "ac.txt")
        f = d[:, 0]
        hd = (d[:, 1] + 1j * d[:, 2]) - (d[:, 3] + 1j * d[:, 4])
        hc = 0.5 * ((d[:, 1] + 1j * d[:, 2]) + (d[:, 3] + 1j * d[:, 4]))
        g = np.abs(hd)
        i3 = np.nonzero(g < g[0] / math.sqrt(2))[0]
        f3 = float(f[i3[0]]) if i3.size else float("nan")
        g2 = float(np.interp(2e6, f, g))
        res[f"{cl*1e12:g}pF"] = dict(gain=float(g[0]), f3_Hz=f3, peak_dB=float(20 * math.log10(g.max() / g[0])),
                                      at2MHz_dB=float(20 * math.log10(g2 / g[0])),
                                      cm_at_2MHz=float(np.interp(2e6, f, np.abs(hc))), errors=errs)
        print(f"ac {case} CL={cl*1e12:g} pF: differential gain {g[0]:.3f}, f3 {f3/1e6:.2f} MHz, peak "
              f"{20*math.log10(g.max()/g[0]):.2f} dB, at 2 MHz {20*math.log10(g2/g[0]):+.2f} dB; common-mode gain at 2 MHz "
              f"{np.interp(2e6, f, np.abs(hc)):.4f}", errs or "", flush=True)
    return res


def run_step(ng, case, over, n, rs, cl=1e-9):
    folder = H.RUNS / "bridge" / case / "step" / f"cl{cl*1e12:g}p"
    body, _ = bench(over, n, rs, f"VIN in 0 DC 0 PULSE(-{AMP:g} {AMP:g} 200n 1n 1n 1.8u 4u)\n", cl)
    vecs = "v(outa) v(outb) " + " ".join(f"v(outi{m})" for m in mods(n))
    errs = H.run(ng, H.write(folder, H.deck("bridge step", DEV, body + nodeset(ng, case, over, n, rs, -AMP),
                                            f"tran 0.2n 4.2u 0 0.2n\nwrdata step.txt {vecs}"), "step.cir"))
    d = H.cols(folder / "step.txt")
    t, vd = d[:, 0], d[:, 1] - d[:, 2]
    out = {}
    for edge, t0, t1 in (("rise", 0.2e-6, 2.0e-6), ("fall", 2.0e-6, 4.0e-6)):
        msk = (t >= t0) & (t <= t1)
        tt, vv = t[msk], vd[msk]
        v0 = float(np.median(vd[(t > t0 - 0.15e-6) & (t < t0 - 0.01e-6)]))
        v1 = float(np.median(vv[-int(len(vv) * 0.1):]))
        dv = v1 - v0
        k10 = np.nonzero(vv >= v0 + 0.1 * dv if dv > 0 else vv <= v0 + 0.1 * dv)[0]
        k90 = np.nonzero(vv >= v0 + 0.9 * dv if dv > 0 else vv <= v0 + 0.9 * dv)[0]
        over_pct = float(((vv.max() - v1) if dv > 0 else (v1 - vv.min())) / abs(dv) * 100)
        outside = np.nonzero(np.abs(vv - v1) > 0.01 * abs(dv))[0]
        out[edge] = dict(v0=v0, v1=v1, t_10_90_ns=float(tt[k90[0]] - tt[k10[0]]) * 1e9,
                         slew_V_per_us=float(np.max(np.abs(np.gradient(vv, tt)))) / 1e6, overshoot_pct=over_pct,
                         settle_ns=float(tt[outside[-1]] - t0) * 1e9 if outside.size else 0.0)
    r, fl = out["rise"], out["fall"]
    print(f"step {case} CL={cl*1e12:g} pF (differential): {r['v0']:.1f}->{r['v1']:.1f} V, 10-90 {r['t_10_90_ns']:.0f}/"
          f"{fl['t_10_90_ns']:.0f} ns, slew {r['slew_V_per_us']:.0f}/{fl['slew_V_per_us']:.0f} V/us, overshoot "
          f"{r['overshoot_pct']:.1f}/{fl['overshoot_pct']:.1f} %, 1% settle {r['settle_ns']:.0f}/{fl['settle_ns']:.0f} ns",
          errs or "", flush=True)
    out["errors"] = errs
    return out


def run_sine(ng, case, over, n, rs, cl=1e-9, f0=2e6):
    p = H.amp_text("vfa", DEV, over)[1]
    ro = float(p["ro"])
    folder = H.RUNS / "bridge" / case / "sine" / f"cl{cl*1e12:g}p_{f0/1e6:g}MHz"
    body, _ = bench(over, n, rs, f"VIN in 0 DC 0 SIN(0 {AMP:g} {f0:g})\n", cl)
    ms = mods(n)
    vecs = ["v(outa)", "v(outb)"] + [f"v(outi{m})" for m in ms] + [f"v(x{m}.o1)" for m in ms] + \
           [f"v(x{m}.o2)" for m in ms] + ["i(vvp)", "i(vvn)", "i(vvpl)", "i(vvnl)"]
    t_end, tran = H.sine_tran(f0)
    errs = H.run(ng, H.write(folder, H.deck("bridge sine", DEV, body + nodeset(ng, case, over, n, rs) + H.INTERP,
                                            tran + "wrdata sine.txt " + " ".join(vecs)), "sine.cir"))
    d = H.cols(folder / "sine.txt")
    t = d[:, 0]
    N = 4096
    tu = np.linspace(t_end - 4 / f0, t_end, N, endpoint=False)
    col = {v: np.interp(tu, t, d[:, 1 + k]) for k, v in enumerate(vecs)}
    vd = col["v(outa)"] - col["v(outb)"]
    vcm = 0.5 * (col["v(outa)"] + col["v(outb)"])
    sp = np.fft.rfft(vd) * 2 / N
    a1 = abs(sp[4])
    thd = math.sqrt(sum(abs(sp[4 * k]) ** 2 for k in range(2, 11))) / a1
    res_mods = []
    for m in ms:
        node = "v(outa)" if m.startswith("a") else "v(outb)"
        ik = (col[f"v(outi{m})"] - col[node]) / rs
        voi, o1, o2 = col[f"v(outi{m})"], col[f"v(x{m}.o1)"], col[f"v(x{m}.o2)"]
        ie1, ie2 = (o1 - voi) / ro, (voi - o2) / ro
        p1 = (RAILS_BRIDGE["vp"] - o1) * ie1
        p2 = (o2 - RAILS_BRIDGE["vn"]) * ie2
        k1 = int(np.argmax(p1))
        vce, ic = float(RAILS_BRIDGE["vp"] - o1[k1]), float(ie1[k1])
        # how far the whole trajectory gets beyond the DC safe-operating line
        vces = RAILS_BRIDGE["vp"] - o1
        ratio = float(np.max([ie1[j] / soa_dc(vces[j]) for j in range(0, N, 8) if ie1[j] > 0] or [0]))
        res_mods.append(dict(module=m, i_amp_A=float(abs((np.fft.rfft(ik) * 2 / N)[4])), i_peak_A=float(np.max(np.abs(ik))),
                             p_npn_W=float(np.mean(p1)), p_pnp_W=float(np.mean(p2)), peak_npn_W=float(p1[k1]),
                             peak_vce_V=vce, peak_ic_A=ic, max_ratio_to_dc_soa=ratio))
    ps = float(np.mean(-(RAILS_BRIDGE["vp"] * col["i(vvp)"] + RAILS_BRIDGE["vn"] * col["i(vvn)"]
                         + RAILS_BRIDGE["vpl"] * col["i(vvpl)"] + RAILS_BRIDGE["vnl"] * col["i(vvnl)"])))
    res = dict(amp_diff_V=float(a1), thd_pct=thd * 100, cm_peak_V=float(np.max(np.abs(vcm))), modules=res_mods,
               p_supply_W=ps, errors=errs)
    print(f"sine {case} CL={cl*1e12:g} pF {f0/1e6:g} MHz: differential amplitude {a1:.1f} V, THD {thd*100:.3f} %, "
          f"common-mode peak {np.max(np.abs(vcm)):.2f} V, supply {ps:.1f} W", errs or "", flush=True)
    for r in res_mods:
        print(f"   module {r['module']}: current {r['i_amp_A']:.3f} A amplitude, peak {r['i_peak_A']:.3f} A; output NPN/PNP "
              f"{r['p_npn_W']:.1f}/{r['p_pnp_W']:.1f} W; worst NPN instant {r['peak_npn_W']:.1f} W at {r['peak_vce_V']:.0f} V, "
              f"{r['peak_ic_A']:.3f} A; at most {r['max_ratio_to_dc_soa']:.2f} x the DC safe-operating current", flush=True)
    return res


def main():
    case = sys.argv[1]
    checks = sys.argv[2:] or ["bias", "op", "loop", "ac", "step", "sine"]
    cfg = CASES[case]
    n, rs = cfg["n"], cfg["rs"]
    H.RAILS.clear()
    H.RAILS.update(RAILS_BRIDGE)
    models.prepare()
    ng = NgSpice()
    over = dict(A1)
    rb1 = pick_rb1(ng, over)
    over["rb1"] = f"{rb1:g}"
    print(f"bias at +-65 V: rb1 = {rb1} ohm", flush=True)
    out = dict(case=case, n=n, rs=rs, rb1=rb1)
    if "op" in checks:
        out["op"] = run_op(ng, case, over, n, rs)
    if "loop" in checks:
        out["loop"] = run_loop(ng, case, over, n, rs)
    if "ac" in checks:
        out["ac"] = run_ac(ng, case, over, n, rs)
    if "step" in checks:
        out["step"] = run_step(ng, case, over, n, rs)
    if "sine" in checks:
        out["sine2M"] = run_sine(ng, case, over, n, rs, 1e-9, 2e6)
        out["sine1M"] = run_sine(ng, case, over, n, rs, 1e-9, 1e6)
    with open(H.RESULTS / f"bridge_{case}.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
