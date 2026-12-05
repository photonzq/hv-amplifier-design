"""Long full-power runs for the drivers' link RD || CDD (Sections 3.1 and 5.2).

The 2 MHz sine checks of hvamp_sim.check_sine last 10 periods (5 us).  The output pair's
collector-base charge crosses the link from d1 to d2 on both edges: 15.0 nC per period
from the onsemi cards, 29.9 mA on average at 2 MHz with the full +-100 V swing.  A
capacitor carries no average current, so with RD = 68 ohm (18.9 mA) the voltage across
CDD, which is the output pair's bias, drifts upwards in those runs.  These runs last
1000 periods (500 us), long enough for that drift to settle, and store every 10 ns
(ngspice's interp option; the internal step stays at 0.25 ns) the load voltage, outi,
both emitter-resistor nodes, both ends of the link and the drivers' collector currents.

Usage:
  python cdd_long_runs.py tune <case>          RB1 for 50 mA of output idle current (rd33), or
                                               the clamp's divider and RB1 (clamp5)
  python cdd_long_runs.py run <case> <cl_pF> [n_periods]   one run (1000 periods unless given),
                                                           then its per-period summary
  python cdd_long_runs.py all <case> [...]     the runs at 0 pF and 300 pF of each case
  python cdd_long_runs.py summary              prints the stored summaries
  python cdd_long_runs.py compare              one line per case and load (idle point, settling,
                                               last period's currents, dissipations, THD)
Cases:
  rd68    design A as in the note (RD 68 ohm, CDD 1 uF)
  rd33    RD 33 ohm, RB1 re-tuned
  clamp5  RD 68 ohm with a VBE-multiplier clamp across the link (2N3904, RCB 1 kOhm), its
          upper resistor RCA set for 5 mA of clamp current at idle, RB1 re-tuned
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

DESIGN, DEV, RS = "vfa", "mje15034", 47.0
A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.72k", ilim=1)
F0, AMP, N_PER, T_SAVE = 2e6, 2.5, 1000, 10e-9
RESULTS = H.SIM / "results" / "cdd_long_runs.json"
CASES = {"rd68": dict(A), "rd33": dict(A, rd=33), "clamp5": dict(A, clamp_rb="1k"),
         # design A with the MOSFET pair of Section 6.2 as drawn in Figure 54 (no clamp)
         "mos": dict(A, rd=430, rgate=22, ro=0.82, rb1="12663"),
         # the clamp version without CDD: what the capacitor adds once the clamp is there
         "clamp5_nocdd": dict(A, clamp_rb="1k", cdd="")}
DEVS = {"mos": "fqp3p50_fdp5n50nz"}      # output pair per case; the bipolar pair otherwise
CLAMP_TARGET = 5e-3          # clamp current at idle for 'clamp5'
DRV = ("@q.x1.xq13.q1[ic]", "@q.x1.xq14.q1[ic]")


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}


def save(res):
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


def over_for(case):
    o = dict(CASES[case])
    if case not in ("rd68", "mos"):
        t = load().get(f"tune_{case.replace('_nocdd', '')}")
        if t is None:
            raise SystemExit(f"run 'tune {case}' first")
        o.update(t["set"])
    return o


def op_point(ng, over, tag):
    """Output idle current, the voltage across the link, the drivers' and the clamp's currents."""
    body = H.bench(DESIGN, DEV, "VIN in 0 DC 0\n", RS, 0, over)
    folder = H.RUNS / "cdd_long" / f"op_{tag}"
    names = ["(v(x1.o1)-v(outi))/1", "v(x1.d1)", "v(x1.d2)", *DRV] + (["@q.x1.qc[ic]"] if over.get("clamp_ra") else [])
    H.run(ng, H.write(folder, H.deck("op", DEV, body, "op\nprint " + " ".join(names) + "\n"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    vlink = val("v(x1.d1)") - val("v(x1.d2)")
    out = dict(iq_A=val("(v(x1.o1)-v(outi))/1") / 1.0, v_link_V=vlink,
               i_rd_A=vlink / float(over.get("rd", 68)),
               i_drv13_A=val(DRV[0]), i_drv14_A=abs(val(DRV[1])))
    if over.get("clamp_ra"):
        out["i_clamp_A"] = val("@q.x1.qc[ic]")
    return out


def tune_rb1(ng, over, tag, lo=2600.0, hi=3000.0):
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if op_point(ng, dict(over, rb1=f"{mid:.1f}"), tag)["iq_A"] < 0.050:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi))


def tune(ng, case):
    res = load()
    if case == "rd33":
        rb1 = tune_rb1(ng, CASES["rd33"], "tune")
        st = dict(rb1=str(rb1))
    elif case == "clamp5":
        # the voltage across the link at 50 mA of output idle current is fixed by the output
        # junctions, so the clamp's idle current depends on RCA alone; RB1 is re-tuned at
        # each step because the clamp adds to the drivers' standing current
        lo, hi = 700.0, 1000.0
        for _ in range(12):
            mid = 0.5 * (lo + hi)
            o = dict(CASES["clamp5"], clamp_ra=f"{mid:.1f}")
            o["rb1"] = str(tune_rb1(ng, o, "tune"))
            if op_point(ng, o, "tune")["i_clamp_A"] > CLAMP_TARGET:
                lo = mid           # a larger RCA raises the threshold and lowers the current
            else:
                hi = mid
        ra = round(0.5 * (lo + hi))
        o = dict(CASES["clamp5"], clamp_ra=str(ra))
        st = dict(clamp_ra=str(ra), rb1=str(tune_rb1(ng, o, "tune")))
    else:
        raise SystemExit(f"nothing to tune for {case}")
    op = op_point(ng, dict(CASES[case], **st), case)
    res[f"tune_{case}"] = dict(set=st, op=op)
    save(res)
    print(f"{case}: {st}; " + ", ".join(f"{k} {v*1e3:.3f} m" if k != 'v_link_V' else f"{k} {v:.4f}" for k, v in op.items()))


def thd(t, v, k0):
    """Harmonics of v over periods k0..k0+3 from the stored 10 ns samples (no interpolation:
    the samples fall on the grid, 200 per four periods)."""
    sel = (t >= k0 / F0 - 1e-12) & (t < (k0 + 4) / F0 - 1e-12)
    x = v[sel]
    n = len(x)
    spec = np.abs(np.fft.rfft(x)) * 2 / n
    a1 = spec[4]
    h = [spec[4 * m] / a1 for m in range(2, 11)]
    return dict(n=int(n), a1_V=float(a1), h2_dBc=20 * math.log10(h[0]), h3_dBc=20 * math.log10(h[1]),
                thd_pct=100 * math.sqrt(sum(x * x for x in h)))


def run_case(ng, case, cl_pf, n_per=N_PER):
    over = over_for(case)
    cl = cl_pf * 1e-12
    key = f"{case}_cl{cl_pf:g}p" + ("" if n_per == N_PER else f"_n{n_per}")
    folder = H.RUNS / "cdd_long" / key
    dev = DEVS.get(case, DEV)
    body = (H.bench(DESIGN, dev, f"VIN in 0 DC 0 SIN(0 {AMP:g} {F0:g})\n", RS, cl, over)
            + H.op_nodeset(ng, DESIGN, dev, over, RS) + ".options interp\n")
    vecs = "v(out) v(outi) v(x1.o1) v(x1.o2) v(x1.d1) v(x1.d2) " + " ".join(DRV)
    ctl = f"save {vecs}\ntran {T_SAVE:g} {n_per / F0:g} 0 0.25n\nwrdata long.txt {vecs}"
    errs = H.run(ng, H.write(folder, H.deck(f"long {case}", dev, body, ctl), "long.cir"))
    d = np.loadtxt(folder / "long.txt", skiprows=1, ndmin=2)
    t, vo, voi, vo1, vo2, vd1, vd2, ic13, ic14 = (d[:, k] for k in range(9))
    ro = float(over.get("ro", 1.0))
    ie1, ie2 = (vo1 - voi) / ro, (voi - vo2) / ro
    vlink = vd1 - vd2
    per = []
    for k in range(n_per):
        sel = np.flatnonzero((t >= k / F0 - 1e-12) & (t < (k + 1) / F0 - 1e-12))
        # the current that flows through both output transistors at once (class-AB idle
        # current, or cross-conduction): the smaller of the two emitter currents
        thru = np.minimum(ie1[sel], ie2[sel])
        per.append(dict(k=k, v_link_mean=float(np.mean(vlink[sel])),
                        v_link_pp=float(np.ptp(vlink[sel])),
                        thru_mean=float(np.mean(thru)), thru_max=float(np.max(thru)),
                        p15=float(np.mean((120.0 - vo1[sel]) * ie1[sel])),
                        p16=float(np.mean((vo2[sel] + 120.0) * ie2[sel])),
                        p13=float(np.mean((120.0 - vd1[sel]) * np.abs(ic13[sel]))),
                        p14=float(np.mean((vd2[sel] + 120.0) * np.abs(ic14[sel])))))
    dist = {str(k0): thd(t, vo, k0) for k0 in (6, 46, 96, 196, 496, 996) if k0 + 4 <= n_per}
    res = load()
    res[key] = dict(over=over, rs=RS, cl_F=cl, n_periods=n_per, errors=errs, periods=per, distortion=dist)
    save(res)
    report(key, res[key])


def report(key, r):
    print(f"\n{key}  {r['errors'] or ''}")
    drv = "p13" in r["periods"][0]
    print("  period  link mean [V]  link p-p [mV]  P15 [W]  P16 [W]  through-current mean/max [mA]"
          + ("  P13 [W]  P14 [W]" if drv else ""))
    for p in r["periods"]:
        if p["k"] in (0, 1, 2, 5, 9, 19, 49, 99, 149, 199, 299, 399, 499, 599, 699, 799, 899, 999):
            print(f"  {p['k']:6d}  {p['v_link_mean']:12.4f}  {p['v_link_pp']*1e3:12.1f}  {p['p15']:7.2f}  {p['p16']:7.2f}"
                  f"  {p['thru_mean']*1e3:10.1f} {p['thru_max']*1e3:8.1f}"
                  + (f"  {p['p13']:7.2f}  {p['p14']:7.2f}" if drv else ""))
    for k0, x in r["distortion"].items():
        print(f"  periods {k0}-{int(k0)+3}: amplitude {x['a1_V']:.2f} V, H2 {x['h2_dBc']:.1f} dBc, "
              f"H3 {x['h3_dBc']:.1f} dBc, THD {x['thd_pct']:.3f} %  ({x['n']} samples)")


def compare(cases=("rd68", "rd33", "clamp5")):
    """One line per case and load: the idle point, where the voltage across the link
    settles and how fast, and the last period's currents, dissipations and distortion."""
    res = load()
    print("case    load  link idle  link end  rise   settle  through mean/max  P15/P16      P13/P14      THD    ripple"
          "  drivers' idle current")
    for case in cases:
        op = (res.get(f"tune_{case}") or {}).get("op") or res.get(f"op_{case}") or {}
        for cl in (0, 300):
            r = res.get(f"{case}_cl{cl}p")
            if not r:
                continue
            per = r["periods"]
            end = per[-1]["v_link_mean"]
            k_set = next(p["k"] for p in per if all(abs(q["v_link_mean"] - end) < 1e-3 for q in per[p["k"]:]))
            last = per[-1]
            drv = f"{last['p13']:5.2f}/{last['p14']:5.2f} W" if "p13" in last else "     —     "
            idrv = f"{op['i_drv13_A']*1e3:5.1f} mA" if "i_drv13_A" in op else f"{op.get('i_rd_A', float('nan'))*1e3:5.1f} mA (RD)"
            print(f"{case:7s} {cl:4d}  {op.get('v_link_V', float('nan')):8.4f}  {end:8.4f}  {(end - op.get('v_link_V', float('nan')))*1e3:4.0f} mV"
                  f"  {k_set * 0.5:5.1f} us  {last['thru_mean']*1e3:6.1f}/{last['thru_max']*1e3:5.1f} mA"
                  f"  {last['p15']:5.2f}/{last['p16']:5.2f} W  {drv}  {r['distortion']['996']['thd_pct']:.3f} %"
                  f"  {last['v_link_pp']*1e3:4.1f} mV  {idrv}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args and args[0] == "compare":
        compare()
        return
    if args and args[0] == "summary":
        res = load()
        for key, r in res.items():
            if isinstance(r, dict) and "periods" in r:
                report(key, r)
        return
    models.prepare()
    ng = NgSpice()
    if args[0] == "tune":
        tune(ng, args[1])
    elif args[0] == "run":
        run_case(ng, args[1], float(args[2]), *(int(a) for a in args[3:4]))
    elif args[0] == "all":
        for case in args[1:]:
            for cl_pf in (0, 300):
                run_case(ng, case, cl_pf)


if __name__ == "__main__":
    main()
