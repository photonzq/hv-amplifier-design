"""Four complete amplifiers in parallel for 1 nF at full swing (+-100 V, 2 MHz, 1.26 A peak).

Each module is a full copy of a design (its own feedback network RF/RG and its own 47-ohm
series resistor RS), all driven from the same 50-ohm-terminated input and joined at the load
node 'out'.  Checks: operating point (idle current, offsets, circulating current), loop gain of
module 1 with the others active (Middlebrook double injection), closed-loop response at the
load, +-100 V steps, full-power sines with per-module currents and transistor dissipation,
output noise, and the same with mismatched modules (compensation capacitors +-10 %, input
offsets +-3 mV).

Usage: python parallel_sim.py <case> [check ...]
  cases: A1x4 (design A1 modules), A1x4_mis (with mismatch), A2x4 (design A2 modules)
  checks: op loop ac step sine noise ss (default: all)"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

DEV = "mje15034"
RS = 47.0
A1 = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1, hvn="FZT458", hvp="FZT558",
          drvn="KSC3503", drvp="KSA1381", vcn="KSC3503", vcp="KSA1381", rb1="2740")
A2 = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1, hvn="FZT458", hvp="FZT558", n_drv=2, rd=100, rb1="2752")
CASES = {
    "A1x4": [A1, A1, A1, A1],
    "A1x4_mis": [dict(A1, cc="2.7p", vos=3e-3), dict(A1, cc="3.3p", vos=-3e-3), A1, A1],
    "A2x4": [A2, A2, A2, A2],
}


def bench_par(overs, src, cl, inject=None, k_inj=1):
    """N modules in parallel; inject = 'v' or 'i' breaks module k_inj's loop between its
    output-stage node and its RF."""
    defs, body = "", H.supplies() + src + "RTERM in 0 50\n"
    params = []
    for k, over in enumerate(overs, 1):
        amp, p = H.amp_text("vfa", DEV, over)
        defs += amp.replace(".subckt HVA ", f".subckt HVA{k} ", 1)
        params.append(p)
        node = "in"
        if p.get("vos"):
            body += f"VOS{k} in inp{k} DC {p['vos']}\n"
            node = f"inp{k}"
        body += f"X{k} {node} inn{k} outi{k} vp vn vpl vnl HVA{k}\n"
        if inject and k == k_inj:
            body += f"VINJ fbn outi{k} DC 0" + (" AC 1\n" if inject == "v" else "\nIINJ 0 fbn DC 0 AC 1\n")
            body += f"VM2 fbn fbn2 DC 0\nRF{k} fbn2 inn{k} {p['rf']}\n"
        else:
            body += f"RF{k} outi{k} inn{k} {p['rf']}\n"
        body += f"RG{k} inn{k} 0 {p['rg']}\nRS{k} outi{k} out {RS:g}\n"
    body += f"CL out 0 {cl:g}\n" if cl > 0 else "CL out 0 1f\n"
    return defs + body, params


_NS = {}


def nodeset(ng, case, overs, vin0=0.0):
    key = (case, vin0)
    if key in _NS:
        return _NS[key]
    body, _ = bench_par(overs, f"VIN in 0 DC {vin0:g}\n", 0)
    folder = H.RUNS / "parallel" / case / f"nodeset_vin{vin0:g}"
    H.run(ng, H.write(folder, H.deck("parallel op", DEV, body, "op\nprint all"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    vals = {}
    for m in re.finditer(r"std(?:out|err) (\S+) = ([-+0-9.eE]+)", log):
        name = m.group(1)
        if "#" in name or name.startswith("i("):
            continue
        vals[name[2:-1] if name.startswith("v(") else name] = float(m.group(2))
    _NS[key] = ".nodeset " + " ".join(f"v({n})={v:.6g}" for n, v in vals.items()) + "\n"
    return _NS[key]


def run_op(ng, case, overs):
    folder = H.RUNS / "parallel" / case / "op"
    body, params = bench_par(overs, "VIN in 0 DC 0\n", 1e-9)
    n = len(overs)
    prints = " ".join(f"v(outi{k})" for k in range(1, n + 1))
    iq = " ".join(f"(v(x{k}.o1)-v(outi{k}))/{params[k-1]['ro']}" for k in range(1, n + 1))
    ctl = f"op\nprint v(out) {prints}\nprint {iq}\nprint i(vvp) i(vvn) i(vvpl) i(vvnl)"
    errs = H.run(ng, H.write(folder, H.deck("parallel op", DEV, body + nodeset(ng, case, overs), ctl), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    vout = val("v(out)")
    res = dict(v_out=vout, errors=errs)
    res["v_outi"] = [val(f"v(outi{k})") for k in range(1, n + 1)]
    res["i_circ_mA"] = [(res["v_outi"][k] - vout) / RS * 1e3 for k in range(n)]
    res["i_q_out_mA"] = [val(f"(v(x{k}.o1)-v(outi{k}))/{params[k-1]['ro']}") * 1e3 for k in range(1, n + 1)]
    ivs = [val(f"i(v{r})") for r in H.RAILS]
    res["p_total_W"] = sum(abs(v * i) for v, i in zip(H.RAILS.values(), ivs))
    print(f"op {case}: Vout {vout*1e3:.1f} mV; DC current out of each module {['%.2f' % x for x in res['i_circ_mA']]} mA; "
          f"output idle {['%.1f' % x for x in res['i_q_out_mA']]} mA; P {res['p_total_W']:.1f} W", errs or "", flush=True)
    return res


def run_loop(ng, case, overs, cls=(0, 1e-9, 10e-9)):
    res = {}
    for cl in cls:
        folder = H.RUNS / "parallel" / case / "loop" / f"cl{cl*1e12:g}p"
        sweep = "ac dec 50 10k 1g\n"
        ns = nodeset(ng, case, overs)
        bv, _ = bench_par(overs, "VIN in 0 DC 0\n", cl, inject="v")
        bi, _ = bench_par(overs, "VIN in 0 DC 0\n", cl, inject="i")
        errs = H.run(ng, H.write(folder, H.deck("loop v", DEV, bv + ns, sweep + "wrdata tv.txt v(outi1) v(fbn)"), "tv.cir"))
        errs += H.run(ng, H.write(folder, H.deck("loop i", DEV, bi + ns, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
        dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
        f = dv[:, 0]
        tv = -(dv[:, 1] + 1j * dv[:, 2]) / (dv[:, 3] + 1j * dv[:, 4])
        ti = -(-(di[:, 1] + 1j * di[:, 2])) / (di[:, 3] + 1j * di[:, 4])
        t = (tv * ti - 1) / (tv + ti + 2)
        mag, ph = np.abs(t), np.degrees(np.unwrap(np.angle(t)))
        ic = np.nonzero(mag < 1)[0]
        fx = float(f[ic[0]]) if ic.size else float("nan")
        pm = float(180 + ph[ic[0]]) if ic.size else float("nan")
        i180 = np.nonzero(ph <= -180)[0]
        gm = float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf")
        res[f"{cl*1e12:g}pF"] = dict(f_cross_Hz=fx, pm_deg=pm, gm_dB=gm, errors=errs)
        print(f"loop {case} (module 1, others active) CL={cl*1e12:g} pF: crossover {fx/1e6:.2f} MHz, PM {pm:.1f} deg, "
              f"GM {gm:.1f} dB", errs or "", flush=True)
    return res


def run_ac(ng, case, overs, cls=(0, 300e-12, 1e-9, 3e-9)):
    res = {}
    for cl in cls:
        folder = H.RUNS / "parallel" / case / "ac" / f"cl{cl*1e12:g}p"
        body, _ = bench_par(overs, "VIN in 0 DC 0 AC 1\n", cl)
        errs = H.run(ng, H.write(folder, H.deck("parallel ac", DEV, body + nodeset(ng, case, overs),
                                                "ac dec 50 1k 200meg\nwrdata ac.txt v(out)"), "ac.cir"))
        d = H.cols(folder / "ac.txt")
        f, g = d[:, 0], np.abs(d[:, 1] + 1j * d[:, 2])
        i3 = np.nonzero(g < g[0] / math.sqrt(2))[0]
        f3 = float(f[i3[0]]) if i3.size else float("nan")
        g2 = float(np.interp(2e6, f, g))
        res[f"{cl*1e12:g}pF"] = dict(gain=float(g[0]), f3_Hz=f3, peak_dB=float(20 * math.log10(g.max() / g[0])),
                                      at2MHz_dB=float(20 * math.log10(g2 / g[0])), errors=errs)
        print(f"ac {case} CL={cl*1e12:g} pF: gain {g[0]:.3f}, f3 {f3/1e6:.2f} MHz, peak {20*math.log10(g.max()/g[0]):.2f} dB, "
              f"at 2 MHz {20*math.log10(g2/g[0]):+.2f} dB", errs or "", flush=True)
    return res


def run_step(ng, case, overs, cls=(1e-9, 3e-9), amp=2.5):
    res = {}
    n = len(overs)
    for cl in cls:
        folder = H.RUNS / "parallel" / case / "step" / f"cl{cl*1e12:g}p"
        src = f"VIN in 0 DC 0 PULSE(-{amp:g} {amp:g} 200n 1n 1n 1.8u 4u)\n"
        body, _ = bench_par(overs, src, cl)
        vecs = "v(out) " + " ".join(f"v(outi{k})" for k in range(1, n + 1))
        errs = H.run(ng, H.write(folder, H.deck("parallel step", DEV, body + nodeset(ng, case, overs, -amp),
                                                f"tran 0.2n 4.2u 0 0.2n\nwrdata step.txt {vecs}"), "step.cir"))
        d = H.cols(folder / "step.txt")
        t, vo = d[:, 0], d[:, 1]
        out = {}
        for edge, t0, t1 in (("rise", 0.2e-6, 2.0e-6), ("fall", 2.0e-6, 4.0e-6)):
            m = (t >= t0) & (t <= t1)
            tt, vv = t[m], vo[m]
            v0 = float(np.median(vo[(t > t0 - 0.15e-6) & (t < t0 - 0.01e-6)]))
            v1 = float(np.median(vv[-int(len(vv) * 0.1):]))
            dv = v1 - v0
            lo, hi = v0 + 0.1 * dv, v0 + 0.9 * dv
            k10 = np.nonzero(vv >= lo if dv > 0 else vv <= lo)[0]
            k90 = np.nonzero(vv >= hi if dv > 0 else vv <= hi)[0]
            over = float(((vv.max() - v1) if dv > 0 else (v1 - vv.min())) / abs(dv) * 100)
            outside = np.nonzero(np.abs(vv - v1) > 0.01 * abs(dv))[0]
            ipk = [float(np.max(np.abs((d[m, 1 + k] - vv) / RS))) for k in range(1, n + 1)]
            out[edge] = dict(t_10_90_ns=float(tt[k90[0]] - tt[k10[0]]) * 1e9, slew_V_per_us=float(np.max(np.abs(np.gradient(vv, tt)))) / 1e6,
                             overshoot_pct=over, settle_ns=float(tt[outside[-1]] - t0) * 1e9 if outside.size else 0.0,
                             i_peak_per_module_A=ipk)
        out["errors"] = errs
        res[f"{cl*1e12:g}pF"] = out
        r, fl = out["rise"], out["fall"]
        print(f"step {case} CL={cl*1e12:g} pF: 10-90 {r['t_10_90_ns']:.0f}/{fl['t_10_90_ns']:.0f} ns, slew "
              f"{r['slew_V_per_us']:.0f}/{fl['slew_V_per_us']:.0f} V/us, overshoot {r['overshoot_pct']:.1f}/{fl['overshoot_pct']:.1f} %, "
              f"1% settle {r['settle_ns']:.0f}/{fl['settle_ns']:.0f} ns, module peak currents {['%.2f' % x for x in r['i_peak_per_module_A']]} A",
              errs or "", flush=True)
    return res


def run_sine(ng, case, overs, cl=1e-9, f0=2e6, amp=2.5):
    n = len(overs)
    params = [H.amp_text("vfa", DEV, o)[1] for o in overs]
    folder = H.RUNS / "parallel" / case / "sine" / f"cl{cl*1e12:g}p_{f0/1e6:g}MHz"
    body, _ = bench_par(overs, f"VIN in 0 DC 0 SIN(0 {amp:g} {f0:g})\n", cl)
    vecs = ["v(out)"] + [f"v(outi{k})" for k in range(1, n + 1)] + \
           [f"v(x{k}.o1)" for k in range(1, n + 1)] + [f"v(x{k}.o2)" for k in range(1, n + 1)] + \
           ["i(vvp)", "i(vvn)", "i(vvpl)", "i(vvnl)"]
    t_end, tran = H.sine_tran(f0)
    errs = H.run(ng, H.write(folder, H.deck("parallel sine", DEV, body + nodeset(ng, case, overs) + H.INTERP,
                                            tran + "wrdata sine.txt " + " ".join(vecs)), "sine.cir"))
    d = H.cols(folder / "sine.txt")
    t = d[:, 0]
    N = 4096
    tu = np.linspace(t_end - 4 / f0, t_end, N, endpoint=False)
    col = {v: np.interp(tu, t, d[:, 1 + k]) for k, v in enumerate(vecs)}
    vo = col["v(out)"]
    spec = np.fft.rfft(vo) * 2 / N
    a1 = abs(spec[4])
    thd = math.sqrt(sum(abs(spec[4 * k]) ** 2 for k in range(2, 11))) / a1
    mods = []
    for k in range(1, n + 1):
        ik = (col[f"v(outi{k})"] - vo) / RS
        sk = np.fft.rfft(ik) * 2 / N
        ro = float(params[k - 1]["ro"])
        voi, o1, o2 = col[f"v(outi{k})"], col[f"v(x{k}.o1)"], col[f"v(x{k}.o2)"]
        ie1, ie2 = (o1 - voi) / ro, (voi - o2) / ro
        p1 = (H.RAILS["vp"] - o1) * ie1
        p2 = (o2 - H.RAILS["vn"]) * ie2
        k1 = int(np.argmax(p1))
        mods.append(dict(i_amp_A=float(abs(sk[4])), i_phase_deg=float(np.degrees(np.angle(sk[4]))),
                         i_peak_A=float(np.max(np.abs(ik))), p_npn_W=float(np.mean(p1)), p_pnp_W=float(np.mean(p2)),
                         peak_npn_W=float(p1[k1]), peak_npn_vce_V=float(H.RAILS["vp"] - o1[k1]), peak_npn_ic_A=float(ie1[k1])))
    ps = float(np.mean(-(H.RAILS["vp"] * col["i(vvp)"] + H.RAILS["vn"] * col["i(vvn)"]
                         + H.RAILS["vpl"] * col["i(vvpl)"] + H.RAILS["vnl"] * col["i(vvnl)"])))
    res = dict(amp_out_V=float(a1), thd_pct=thd * 100, modules=mods, p_supply_W=ps, errors=errs)
    print(f"sine {case} CL={cl*1e12:g} pF {f0/1e6:g} MHz: amplitude {a1:.1f} V, THD {thd*100:.3f} %, supply {ps:.1f} W", errs or "", flush=True)
    for k, m in enumerate(mods, 1):
        print(f"   module {k}: current {m['i_amp_A']:.3f} A amplitude at {m['i_phase_deg']:.1f} deg, peak {m['i_peak_A']:.3f} A; "
              f"output NPN/PNP {m['p_npn_W']:.1f}/{m['p_pnp_W']:.1f} W; worst NPN instant {m['peak_npn_W']:.1f} W at "
              f"{m['peak_npn_vce_V']:.0f} V, {m['peak_npn_ic_A']:.3f} A", flush=True)
    return res


def run_noise(ng, case, overs):
    folder = H.RUNS / "parallel" / case / "noise"
    body, _ = bench_par(overs, "VIN in 0 DC 0 AC 1\n", 1e-9)
    errs = H.run(ng, H.write(folder, H.deck("parallel noise", DEV, body + nodeset(ng, case, overs),
                                            "noise v(out) VIN dec 20 10 100meg\nsetplot noise1\nwrdata noise.txt onoise_spectrum"), "noise.cir"))
    d = H.cols(folder / "noise.txt")
    f, en = d[:, 0], d[:, 1]
    m = f <= 10e6
    vr = float(math.sqrt(np.trapezoid(en[m] ** 2, f[m])))
    print(f"noise {case} (1 nF load): {vr*1e3:.3f} mV rms to 10 MHz, {np.interp(1e6, f, en)*1e9:.0f} nV/rtHz at 1 MHz", errs or "", flush=True)
    return dict(vrms_to_10MHz=vr, errors=errs)


def main():
    case = sys.argv[1]
    checks = sys.argv[2:] or ["op", "loop", "ac", "step", "sine", "noise"]
    overs = CASES[case]
    models.prepare()
    ng = NgSpice()
    out = {}
    if "op" in checks:
        out["op"] = run_op(ng, case, overs)
    if "loop" in checks:
        out["loop"] = run_loop(ng, case, overs)
    if "ac" in checks:
        out["ac"] = run_ac(ng, case, overs)
    if "step" in checks:
        out["step"] = run_step(ng, case, overs)
    if "sine" in checks:
        out["sine2M"] = run_sine(ng, case, overs, 1e-9, 2e6)
        out["sine1M"] = run_sine(ng, case, overs, 1e-9, 1e6)
    if "noise" in checks:
        out["noise"] = run_noise(ng, case, overs)
    H.RESULTS.mkdir(parents=True, exist_ok=True)
    with open(H.RESULTS / f"parallel_{case}_{'_'.join(checks)}.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
