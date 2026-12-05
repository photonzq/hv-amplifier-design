"""FastHenry checks of the four-layer closed form (scripts/inductance_breakdown.py, branch4) on two
small structures whose currents return through the planes, as the closed form assumes:

  A  a plane transition: a 6 mm trace on L1, a via down through clearance holes in L2 and L3 to L4,
     a 6 mm trace on L4, and a short via from its far end up to L3; the return flows in L3, through a
     ground (stitching) via at distance s from the signal via, and in L2 back to the port, which spans
     the gap from the L1 trace's far end to L2 beneath it.  For s = 1.0 mm (the closed form's
     assumption) and s = 2.0 mm.
  B  a lead loop standing on L2: a 3 mm trace on L1, a lead up 4 mm, a 2.29 mm bar, a lead down,
     a 3 mm trace and a via into L2; the port spans the gap from the first trace's end to L2.  It
     tests the images of the vertical pieces, which add to them.

The closed form is branch4 from the port's node on L1 to the structure's last node, with the return
in the planes through the images (and, in A, the transition term (mu0/pi) d ln(s/r)).  FastHenry runs
at 100 MHz with skin-effect filaments; the closed form uses uniform current, so it should lie a few
per cent above.  Each value is printed with the reference and the difference.

Two options serve the convergence and clearance-hole checks: --pitch=P sets the planes' node
spacing (default: the prepreg's thickness, clipped to 0.15-0.25 mm), and --holes=0 leaves the
clearance holes out of both planes, so that the planes are continuous as the closed form assumes
(the via's vertical filaments have no mutual inductance with the planes' horizontal ones, so they
may pass through the mesh).  --only=A1,A2,B picks the structures (A1, A2: A with s = 1.0 and
2.0 mm).  Results are merged into four_layer_checks.json under the stack-up's name, one entry per
structure, spacing and hole setting.

Usage: python four_layer_checks.py [JLC04161H-7628 ...] [--pitch=P] [--holes=0] [--only=A1,A2,B]
       (default: JLC04161H-7628, all three structures, with holes)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import inductance_breakdown as IB                       # noqa: E402
from parasitics import fasthenry as FH                  # noqa: E402
from parasitics.geometry import SIGMA_CU, Geometry, Plane, square_for_tube   # noqa: E402
from parasitics.packages import STACKUPS                # noqa: E402

RUNS = ROOT / "sim" / "parasitics" / "four_layer_checks"
F_HZ = 100e6


def tube(length):
    return square_for_tube(0.45, 0.025, SIGMA_CU, length=length)


def structure_a(bd, s_stitch, pitch, with_holes=True):
    g = Geometry("plane transition")
    W = 0.8
    g.node("A", (-6.0, 0.0, bd.z_top))
    g.node("V1", (0.0, 0.0, bd.z_top))
    g.node("V4", (0.0, 0.0, bd.z_bot))
    g.node("B4", (6.0, 0.0, bd.z_bot))
    g.node("B3", (6.0, 0.0, bd.z_l3))
    g.seg("t1", "A", "V1", W, bd.t_cu, "sig", kind="trace")
    sq, sig = tube(bd.z_top - bd.z_bot)
    g.seg("via", "V1", "V4", sq, sq, "sig", sigma=sig, kind="via")
    g.seg("t4", "V4", "B4", W, bd.t_cu, "sig", kind="trace")
    sq2, sig2 = tube(bd.z_l3 - bd.z_bot)
    g.seg("vend", "B4", "B3", sq2, sq2, "sig", sigma=sig2, kind="via")
    # stitching via L2-L3 at (0, -s)
    g.node("S2", (0.0, -s_stitch, bd.z_l2))
    g.node("S3", (0.0, -s_stitch, bd.z_l3))
    sq3, sig3 = tube(bd.z_l2 - bd.z_l3)
    g.seg("stitch", "S2", "S3", sq3, sq3, "gnd", sigma=sig3, kind="via", part="stitch")
    g.node("A2", (-6.0, 0.0, bd.z_l2))
    holes = [("circle", (0.0, 0.0), 0.6)] if with_holes else []
    g.plane(Plane("L2", "z", bd.z_l2, (-10.0, 10.0), (-5.0, 5.0), bd.t_in, pitch, nhinc=3, holes=holes,
                  contacts={"S2": (0.0, -s_stitch), "A2": (-6.0, 0.0)}, in_capacitance_model=False))
    g.plane(Plane("L3", "z", bd.z_l3, (-10.0, 10.0), (-5.0, 5.0), bd.t_in, pitch, nhinc=3, holes=holes,
                  contacts={"S3": (0.0, -s_stitch), "B3": (6.0, 0.0)}, in_capacitance_model=False))
    return g, ("A", "A2"), ("A", "B3")


def structure_b(bd, pitch):
    g = Geometry("lead loop on L2")
    W = 0.8
    lw, lt = 0.75, 0.525
    pts = {"A": (-4.0, 0.0, bd.z_top), "P1": (-1.0, 0.0, bd.z_top), "T1": (-1.0, 0.0, 4.0), "T2": (1.29, 0.0, 4.0),
           "P2": (1.29, 0.0, bd.z_top), "B1": (4.29, 0.0, bd.z_top), "B2": (4.29, 0.0, bd.z_l2), "A2": (-4.0, 0.0, bd.z_l2)}
    for k, v in pts.items():
        g.node(k, v)
    g.seg("t1", "A", "P1", W, bd.t_cu, "sig", kind="trace")
    g.seg("lead1", "P1", "T1", lw, lt, "sig", kind="lead")
    g.seg("bar", "T1", "T2", lw, lt, "sig", kind="lead")
    g.seg("lead2", "T2", "P2", lw, lt, "sig", kind="lead")
    g.seg("t2", "P2", "B1", W, bd.t_cu, "sig", kind="trace")
    sq, sig = tube(bd.z_top - bd.z_l2)
    g.seg("v", "B1", "B2", sq, sq, "sig", sigma=sig, kind="via")
    g.plane(Plane("L2", "z", bd.z_l2, (-9.0, 9.0), (-5.0, 5.0), bd.t_in, pitch, nhinc=3,
                  contacts={"B2": (4.29, 0.0), "A2": (-4.0, 0.0)}, in_capacitance_model=False))
    return g, ("A", "A2"), ("A", "B2")


def structure_c(bd, pitch):
    """C: a 12 mm trace 0.8 mm wide on L1 over L2, ending in a via into L2; the port spans the gap
    from the trace's start to L2 beneath it.  It isolates the trace over its plane."""
    g = Geometry("microstrip stub on L2")
    W = 0.8
    pts = {"A": (-6.0, 0.0, bd.z_top), "B1": (6.0, 0.0, bd.z_top), "B2": (6.0, 0.0, bd.z_l2), "A2": (-6.0, 0.0, bd.z_l2)}
    for k, v in pts.items():
        g.node(k, v)
    g.seg("t1", "A", "B1", W, bd.t_cu, "sig", kind="trace")
    sq, sig = tube(bd.z_top - bd.z_l2)
    g.seg("v", "B1", "B2", sq, sq, "sig", sigma=sig, kind="via")
    g.plane(Plane("L2", "z", bd.z_l2, (-10.0, 10.0), (-4.0, 4.0), bd.t_in, pitch, nhinc=3,
                  contacts={"B2": (6.0, 0.0), "A2": (-6.0, 0.0)}, in_capacitance_model=False))
    return g, ("A", "A2"), ("A", "B2")


def closed(g, bd, a, b, s_stitch=None):
    if s_stitch is None:
        return IB.branch4(g, bd, a, b)["total"]
    keep = IB.HOLE["via"]
    IB.HOLE["via"] = (keep[0], s_stitch - 0.6)          # the transition's s = r_pad + 0.6
    try:
        return IB.branch4(g, bd, a, b)["total"]
    finally:
        IB.HOLE["via"] = keep


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    keys = [a for a in args if not a.startswith("--")] or ["JLC04161H-7628"]
    opts = dict((a[2:].split("=", 1) + ["1"])[:2] for a in args if a.startswith("--"))
    only = opts.get("only", "A1,A2,B").split(",")
    with_holes = opts.get("holes", "1") != "0"
    path = RUNS / "four_layer_checks.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for key in keys:
        bd = STACKUPS[key]
        pitch = float(opts["pitch"]) if "pitch" in opts else max(0.15, min(0.25, bd.h_pp))
        tag = f"pitch {pitch:g} mm" + ("" if with_holes else ", no clearance holes")
        rec = out.setdefault(key, {})
        for name, s_st in (("A1", 1.0), ("A2", 2.0)):
            if name not in only:
                continue
            g, port, br = structure_a(bd, s_st, pitch, with_holes)
            stem = f"A_{key}_s{s_st}_p{pitch:g}" + ("" if with_holes else "_noholes")
            res = FH.solve(g, RUNS, stem, F_HZ, ports=[(port[0], port[1], "p")], exclude_kinds=(),
                           rule=FH.policy(F_HZ, 2))
            lf = float(res["L"][0, 0, 0]) * 1e9
            lc = closed(g, bd, br[0], br[1], s_st)
            rec[f"A s={s_st} mm, {tag}"] = dict(fasthenry_nH=lf, closed_form_nH=lc,
                                               seconds=round(res["record"]["seconds"], 1))
            print(f"{key} A (transition, s = {s_st} mm, {tag}): FastHenry {lf:.3f} nH, closed form {lc:.3f} nH "
                  f"({100 * (lc / lf - 1):+.1f} %), {res['record']['seconds']:.0f} s", flush=True)
        if "B" in only:
            g, port, br = structure_b(bd, pitch)
            res = FH.solve(g, RUNS, f"B_{key}_p{pitch:g}", F_HZ, ports=[(port[0], port[1], "p")], exclude_kinds=(),
                           rule=FH.policy(F_HZ, 2))
            lf = float(res["L"][0, 0, 0]) * 1e9
            lc = closed(g, bd, br[0], br[1])
            rec[f"B, pitch {pitch:g} mm"] = dict(fasthenry_nH=lf, closed_form_nH=lc,
                                                 seconds=round(res["record"]["seconds"], 1))
            print(f"{key} B (lead loop on L2, pitch {pitch:g} mm): FastHenry {lf:.3f} nH, closed form {lc:.3f} nH "
                  f"({100 * (lc / lf - 1):+.1f} %)", flush=True)
        if "C" in only:
            g, port, br = structure_c(bd, pitch)
            res = FH.solve(g, RUNS, f"C_{key}_p{pitch:g}", F_HZ, ports=[(port[0], port[1], "p")], exclude_kinds=(),
                           rule=FH.policy(F_HZ, 2))
            lf = float(res["L"][0, 0, 0]) * 1e9
            lc = closed(g, bd, br[0], br[1])
            hj = IB.F.microstrip(0.8, bd.t_cu, bd.h_pp, bd.eps_pp)["L"] * 12.0
            rec[f"C, pitch {pitch:g} mm"] = dict(fasthenry_nH=lf, closed_form_nH=lc, hammerstad_jensen_trace_nH=hj,
                                                 seconds=round(res["record"]["seconds"], 1))
            print(f"{key} C (12 mm microstrip stub on L2, pitch {pitch:g} mm): FastHenry {lf:.3f} nH, closed form "
                  f"{lc:.3f} nH ({100 * (lc / lf - 1):+.1f} %); Hammerstad and Jensen for the 12 mm of trace alone "
                  f"{hj:.3f} nH", flush=True)
        RUNS.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
