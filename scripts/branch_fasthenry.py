"""FastHenry check of the closed-form branch inductances (scripts/inductance_breakdown.py) on the
two-layer board and on a four-layer stack.

Each run holds one branch of the reference layout (its own segments only, the tabs as strips, no
heat sink) and the planes beneath it as patches reaching a margin beyond the branch:
* two layers: the bottom pour from y = 9 mm, at the layout's 1.5 mm node spacing (check 2 found this
  spacing within 0.1 % of Hammerstad and Jensen at the board's 1.53 mm);
* four layers: the L2 and L3 ground planes, at a node spacing close to the prepreg's thickness, with a
  clearance hole around every via and lead of the branch that crosses them, and beside every such
  via a ground (stitching) via from L2 to L3 whose pad lies 0.2 mm from the signal via's pad, as the
  closed form assumes.
One port spans the branch from its first to its last node, so FastHenry gives the branch's partial
inductance with the currents that it induces in the planes (and, through the stitching vias, the
current that moves between L2 and L3).  The frequency is 100 MHz, with filaments for the skin effect
(fasthenry.policy, level 2).

With --void=M (four layers), L2 is cut out beneath the node's (bp, bn) traces on L1 and L3 above
those on L4, each cut-out reaching M mm beyond the trace's edges, and the closed form is the
variant with the node's planes removed (inductance_breakdown.matrix4, void).

Usage: python branch_fasthenry.py <two|JLC04161H-7628|...> [branch ...] [--pitch=P] [--margin=M] [--void=M]
       (branches as in inductance_breakdown.py, for example "NPN driver emitter")
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import inductance_breakdown as IB                       # noqa: E402
from parasitics import fasthenry as FH                  # noqa: E402
from parasitics import layout_two_layer as L            # noqa: E402
from parasitics.geometry import Geometry, Plane         # noqa: E402
from parasitics.packages import STACKUPS                # noqa: E402

RUNS = ROOT / "sim" / "parasitics" / "branch_checks"
F_HZ = 100e6
VOID_NETS = ("bp", "bn")


def branch_geometry(g, bd, start, end, pitch, margin, void_margin=0.0):
    ch = IB.chain(g, start, end)
    gb = Geometry(f"branch {start} -> {end}")
    for s, _ in ch:
        for n in (s.n1, s.n2):
            gb.node(n, g.nodes[n].p)
        gb.seg(s.name, s.n1, s.n2, s.w, s.h, s.net, sigma=s.sigma, wdir=s.wdir, nw=s.nw, nh=s.nh, kind=s.kind,
               part=s.part)
    xs = [g.nodes[n].p[0] for s, _ in ch for n in (s.n1, s.n2)]
    ys = [g.nodes[n].p[1] for s, _ in ch for n in (s.n1, s.n2)]
    x0, x1 = max(0.5, min(xs) - margin), min(99.5, max(xs) + margin)
    y0, y1 = max(-4.5, min(ys) - margin), min(59.5, max(ys) + margin)
    four = hasattr(bd, "z_l2")
    if not four:
        if y1 > L.POUR_Y0:
            contacts = {n: (nd.p[0], nd.p[1]) for n, nd in gb.nodes.items() if abs(nd.p[2] - bd.z_bot) < 1e-9
                        and nd.p[1] >= L.POUR_Y0}
            gb.plane(Plane("pour", "z", bd.z_bot, (x0, x1), (max(L.POUR_Y0, y0), y1), bd.t_cu, pitch, net="gnd",
                           contacts=contacts, in_capacitance_model=False))
        return gb, ch, 0
    holes, contacts2, contacts3, n_st = [], {}, {}, 0
    for s, _ in ch:
        p1, p2 = g.nodes[s.n1].p, g.nodes[s.n2].p
        if s.kind != "via":
            continue
        if min(p1[2], p2[2]) > bd.z_l2 - 1e-9:
            continue                                   # ends on L2 (a ground via)
        r, rpad = IB.HOLE[IB.hole_kind(s)]
        xc, yc = p1[0], p1[1]
        holes.append(("circle", (xc, yc), rpad + 0.2))
        # the stitching via, s = r_pad + 0.6 mm away along +y (or -y if that leaves the patch)
        dy = rpad + 0.6
        ys_ = yc + dy if yc + dy < y1 - 0.5 else yc - dy
        n_st += 1
        a2, a3 = f"ST{n_st}_L2", f"ST{n_st}_L3"
        gb.node(a2, (xc, ys_, bd.z_l2))
        gb.node(a3, (xc, ys_, bd.z_l3))
        sq, sig = FH_tube(bd)
        gb.seg(f"ST{n_st}_v", a2, a3, sq, sq, "gnd", sigma=sig, kind="via", part="stitch")
        contacts2[a2] = (xc, ys_)
        contacts3[a3] = (xc, ys_)
    for n, nd in gb.nodes.items():
        if abs(nd.p[2] - bd.z_l2) < 1e-9 and n not in contacts2:
            contacts2[n] = (nd.p[0], nd.p[1])          # a ground via of the branch that ends on L2
    # the variant with the planes cut out under the node: L2 beneath the node's copper on L1 and L3
    # above its copper on L4, each cut-out reaching void_margin beyond the trace's edges
    cut2, cut3 = [], []
    if void_margin:
        for s in g.segments:
            if s.net not in VOID_NETS or s.kind != "trace":
                continue
            p1, p2 = g.nodes[s.n1].p, g.nodes[s.n2].p
            e = 0.5 * s.w + void_margin
            u0, u1 = max(x0, min(p1[0], p2[0]) - e), min(x1, max(p1[0], p2[0]) + e)
            v0, v1 = max(y0, min(p1[1], p2[1]) - e), min(y1, max(p1[1], p2[1]) + e)
            if u1 - u0 < pitch or v1 - v0 < pitch:
                continue
            if abs(p1[2] - bd.z_top) < 1e-9:
                cut2.append(("rect", (u0, u1), (v0, v1)))
            elif abs(p1[2] - bd.z_bot) < 1e-9:
                cut3.append(("rect", (u0, u1), (v0, v1)))
    for name, z, cts, cut in (("L2", bd.z_l2, contacts2, cut2), ("L3", bd.z_l3, contacts3, cut3)):
        gb.plane(Plane(name, "z", z, (x0, x1), (y0, y1), bd.t_in, pitch, net="gnd", nhinc=3, rh=2.0,
                       holes=holes + cut, contacts=cts, in_capacitance_model=False))
    return gb, ch, n_st


def FH_tube(bd):
    from parasitics.geometry import SIGMA_CU, square_for_tube
    return square_for_tube(0.4 + 0.05, 0.025, SIGMA_CU, length=bd.z_l2 - bd.z_l3)


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    board = args[0]
    rest = [a for a in args[1:] if not a.startswith("--")]
    opts = {a.split("=")[0]: float(a.split("=")[1]) for a in args[1:] if a.startswith("--") and "=" in a}
    bd = L.BOARD if board == "two" else STACKUPS[board]
    four = hasattr(bd, "z_l2")
    pitch = opts.get("--pitch", 1.5 if not four else max(0.2, bd.h_pp))
    margin = opts.get("--margin", 6.0)
    void_margin = opts.get("--void", 0.0)
    g = L.build(heat_sink_face=False, tab_planes=False, board=bd)
    names = rest or ["NPN driver base", "NPN driver emitter", "NPN output emitter", "NPN collector"]
    key = board + (f", node cut-out {void_margin:g} mm" if void_margin else "")
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / "branch_checks.json"
    for name in names:
        half, br = name.split(" ", 1)
        a, b, _ = IB.branch_defs(half)[br]
        gb, ch, n_st = branch_geometry(g, bd, a, b, pitch, margin, void_margin)
        closed = (IB.branch(g, a, b)["total"] if not four else
                  IB.branch4(g, bd, a, b, void=(VOID_NETS if void_margin else ()))["total"])
        stem = f"{board}_{name.replace(' ', '_')}" + (f"_void{void_margin:g}" if void_margin else "")
        t = time.time()
        res = FH.solve(gb, RUNS, stem, F_HZ, ports=[(a, b, "branch")], exclude_kinds=(),
                       rule=FH.policy(F_HZ, 2))
        l_nh = float(res["L"][0, 0, 0]) * 1e9
        rec = dict(fasthenry_nH=l_nh, closed_form_nH=closed, stitching_vias=n_st, pitch=pitch, margin=margin,
                   seconds=round(time.time() - t, 1))
        print(f"{key}: {name:22s} FastHenry {l_nh:7.2f} nH   closed form {closed:7.2f} nH   "
              f"({100 * (closed / l_nh - 1):+.1f} %)   {n_st} stitching vias, pitch {pitch} mm, {time.time() - t:.0f} s",
              flush=True)
        # saved after every branch, so that an interrupted run keeps what it has
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        old.setdefault(key, {})[name] = rec
        path.write_text(json.dumps(old, indent=1), encoding="utf-8", newline="\n")
    print("written", path)


if __name__ == "__main__":
    main(sys.argv[1:])
