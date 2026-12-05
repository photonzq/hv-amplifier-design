"""FastHenry check of the four-layer closed form on whole loops of the reference layout that close
through the planes, as the closed form assumes (scripts/inductance_breakdown.py, pieces4/matrix4).

branch_fasthenry.py puts one port across a branch, so the planes carry only the currents that the
branch induces in them.  Here each loop is closed by conductors and through the planes, with a port
across a gap of one prepreg sheet, as in four_layer_checks.py:

  driver   the NPN driver's input loop: from the VAS tap (bp_src) along the base circuit to the
           driver's die base, a 0.6 mm link in the die from base to emitter (standing for the
           junction), the emitter's bond wire, post and lead down to the board, a 1.6 mm trace on L1
           from the emitter pin to a ground via into L2.  The port spans the gap from bp_src to L2
           beneath it.  This is the base circuit of Eq. (63) with the emitter grounded at its pin.
  output   each half's output loop: from the decoupling capacitor's ground via (on L2) through the
           capacitor, the collector's trace, lead, tab and die, a link in the die from collector to
           emitter, the emitter's path through R_O and the plane transition to row O and the star,
           and a 1.0 mm stub on L4 from the star, where the port spans the gap to L3.  The return
           runs in L2 and L3 and crosses between them through a ground via beside every signal via
           (0.2 mm from its pad, as the closed form assumes).

The planes are patches reaching 6 mm beyond the loop, with a clearance hole at every signal via and
lead that crosses them; FastHenry runs at 100 MHz with filaments for the skin effect, the planes
meshed at the prepreg's thickness.  The closed form is summed over exactly the same pieces (links,
stub and ground via included), so the two numbers describe the same loop.  Results are merged into
sim/parasitics/branch_checks/loop_checks.json.

Usage: python loop_fasthenry.py [JLC04161H-7628] [driver] [output-NPN] [output-PNP] [--pitch=P]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import inductance_breakdown as IB                       # noqa: E402
from parasitics import fasthenry as FH                  # noqa: E402
from parasitics import layout_two_layer as L            # noqa: E402
from parasitics.geometry import SIGMA_CU, Geometry, Plane, square_for_tube   # noqa: E402
from parasitics.packages import STACKUPS                # noqa: E402

RUNS = ROOT / "sim" / "parasitics" / "branch_checks"
F_HZ = 100e6
MARGIN = 6.0


def reverse(ch):
    return [(s, not fwd) for s, fwd in reversed(ch)]


def tube(length):
    return square_for_tube(0.45, 0.025, SIGMA_CU, length=length)


def add_seg(g, name, n1, n2, p2, w, h, kind, sigma=None):
    """A new segment of the loop, from the existing node n1 to a new node n2 at p2."""
    g.node(n2, p2)
    kw = dict(kind=kind, part="loop")
    if sigma is not None:
        kw["sigma"] = sigma
    return g.seg(name, n1, n2, w, h, "loop", **kw)


def link(g, name, na, nb):
    """A short link inside a die between two of its terminals (0.1 mm square, copper)."""
    return g.seg(name, na, nb, 0.1, 0.1, "loop", kind="bond", part="loop")


def driver_loop(g, bd, half="NPN"):
    a, b, _ = IB.branch_defs(half)["driver base"]                    # bp_src -> Qxx.die_B
    ch1 = IB.chain(g, a, b)
    de, _, _ = IB.branch_defs(half)["driver emitter"]               # Qxx.die_E -> output die base
    ref = b.split(".")[0]
    s_link = link(g, f"{ref}_loop_BE", b, de)
    ch_e = IB.chain(g, de, IB.branch_defs(half)["driver emitter"][1])
    upto = []
    pin = None
    for s, fwd in ch_e:
        upto.append((s, fwd))
        n_end = s.n2 if fwd else s.n1
        if abs(g.nodes[n_end].p[2] - bd.z_top) < 1e-6:
            pin = n_end
            break
    assert pin is not None, "the emitter lead never reaches the top copper"
    x, y, z = g.nodes[pin].p
    s_tr = add_seg(g, f"{ref}_loop_tr", pin, f"{ref}_loop_v_top", (x, y + 1.6, z), 0.8, bd.t_cu, "trace")
    sq, sig = tube(bd.z_top - bd.z_l2)
    s_v = add_seg(g, f"{ref}_loop_v", f"{ref}_loop_v_top", f"{ref}_loop_v_bot", (x, y + 1.6, bd.z_l2), sq, sq, "via",
                  sigma=sig)
    ch = ch1 + [(s_link, True)] + upto + [(s_tr, True), (s_v, True)]
    port_node = a
    return ch, port_node, "L2"


def output_loop(g, bd, half):
    ce, cv, _ = IB.branch_defs(half)["collector"]                   # die_C -> decoupling via on L2
    ee, star, _ = IB.branch_defs(half)["output emitter"]            # die_E -> outi_star
    ref = ce.split(".")[0]
    x, y, z = g.nodes[star].p
    stub_end = f"loop_stub_{half}"
    s_stub = add_seg(g, f"loop_stub_{half}_s", star, stub_end, (x, y + 1.0, z), 1.0, bd.t_cu, "trace")
    s_link = link(g, f"{ref}_loop_CE", ee, ce)
    ch = (reverse([(s_stub, True)]) + reverse(IB.chain(g, ee, star)) + [(s_link, True)] + IB.chain(g, ce, cv))
    return ch, stub_end, "L3"


def loop_geometry(g, bd, ch, port_node, port_plane, pitch):
    gb = Geometry("loop")
    for s, _ in ch:
        for n in (s.n1, s.n2):
            gb.node(n, g.nodes[n].p)
        gb.seg(s.name, s.n1, s.n2, s.w, s.h, s.net, sigma=s.sigma, wdir=s.wdir, nw=s.nw, nh=s.nh, kind=s.kind,
               part=s.part)
    xs = [g.nodes[n].p[0] for s, _ in ch for n in (s.n1, s.n2)]
    ys = [g.nodes[n].p[1] for s, _ in ch for n in (s.n1, s.n2)]
    x0, x1 = max(0.5, min(xs) - MARGIN), min(99.5, max(xs) + MARGIN)
    y0, y1 = max(-4.5, min(ys) - MARGIN), min(59.5, max(ys) + MARGIN)
    holes, contacts2, contacts3, n_st = [], {}, {}, 0
    for s, _ in ch:
        p1, p2 = g.nodes[s.n1].p, g.nodes[s.n2].p
        if s.kind != "via" or min(p1[2], p2[2]) > bd.z_l2 - 1e-9:
            continue
        r, rpad = IB.HOLE[IB.hole_kind(s)]
        xc, yc = p1[0], p1[1]
        holes.append(("circle", (xc, yc), rpad + 0.2))
        dy = rpad + 0.6
        ys_ = yc + dy if yc + dy < y1 - 0.5 else yc - dy
        n_st += 1
        a2, a3 = f"ST{n_st}_L2", f"ST{n_st}_L3"
        gb.node(a2, (xc, ys_, bd.z_l2))
        gb.node(a3, (xc, ys_, bd.z_l3))
        sq, sig = tube(bd.z_l2 - bd.z_l3)
        gb.seg(f"ST{n_st}_v", a2, a3, sq, sq, "gnd", sigma=sig, kind="via", part="stitch")
        contacts2[a2] = (xc, ys_)
        contacts3[a3] = (xc, ys_)
    for n, nd in gb.nodes.items():
        if abs(nd.p[2] - bd.z_l2) < 1e-9 and n not in contacts2:
            contacts2[n] = (nd.p[0], nd.p[1])
        if abs(nd.p[2] - bd.z_l3) < 1e-9 and n not in contacts3:
            contacts3[n] = (nd.p[0], nd.p[1])
    px, py, _ = g.nodes[port_node].p
    for h in holes:
        assert (px - h[1][0]) ** 2 + (py - h[1][1]) ** 2 > (h[2] + 0.1) ** 2, "port inside a clearance hole"
    pz = bd.z_l2 if port_plane == "L2" else bd.z_l3
    gb.node("port_plane", (px, py, pz))
    (contacts2 if port_plane == "L2" else contacts3)["port_plane"] = (px, py)
    for name, z, cts in (("L2", bd.z_l2, contacts2), ("L3", bd.z_l3, contacts3)):
        gb.plane(Plane(name, "z", z, (x0, x1), (y0, y1), bd.t_in, pitch, net="gnd", nhinc=3, rh=2.0, holes=holes,
                       contacts=cts, in_capacitance_model=False))
    return gb, n_st


def closed_form(g, bd, ch):
    ps = IB.pieces4(g, ch, bd)
    m = IB.matrix4(ps, bd)
    groups = {}
    for p, v in zip(ps, m.sum(axis=1)):
        groups[p["cat"]] = groups.get(p["cat"], 0.0) + float(v)
    return float(m.sum()), groups


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    keys = [a for a in args if a in STACKUPS] or ["JLC04161H-7628"]
    which = [a for a in args if a in ("driver", "output-NPN", "output-PNP")] or ["driver", "output-NPN", "output-PNP"]
    opts = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
    path = RUNS / "loop_checks.json"
    RUNS.mkdir(parents=True, exist_ok=True)
    for key in keys:
        bd = STACKUPS[key]
        pitch = float(opts.get("pitch", max(0.2, bd.h_pp)))
        for w in which:
            g = L.build(heat_sink_face=False, tab_planes=False, board=bd)
            if w == "driver":
                ch, port, plane = driver_loop(g, bd)
            else:
                ch, port, plane = output_loop(g, bd, w.split("-")[1])
            lc, groups = closed_form(g, bd, ch)
            gb, n_st = loop_geometry(g, bd, ch, port, plane, pitch)
            t = time.time()
            res = FH.solve(gb, RUNS, f"loop_{key}_{w}", F_HZ, ports=[(port, "port_plane", "p")], exclude_kinds=(),
                           rule=FH.policy(F_HZ, 2))
            lf = float(res["L"][0, 0, 0]) * 1e9
            print(f"{key} loop {w}: FastHenry {lf:.2f} nH, closed form {lc:.2f} nH ({100 * (lc / lf - 1):+.1f} %), "
                  f"{n_st} ground vias beside signal vias, pitch {pitch} mm, {time.time() - t:.0f} s; closed form by "
                  "group: " + ", ".join(f"{k} {v:.2f}" for k, v in groups.items()), flush=True)
            old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            old.setdefault(key, {})[w] = dict(fasthenry_nH=lf, closed_form_nH=lc, closed_form_groups=groups,
                                              pitch=pitch, seconds=round(time.time() - t, 1))
            path.write_text(json.dumps(old, indent=1), encoding="utf-8", newline="\n")
    print("written", path)


if __name__ == "__main__":
    main(sys.argv[1:])
