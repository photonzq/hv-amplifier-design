"""Diagnostic of the closed-form breakdown against FastHenry with no plane at all: one branch of the
two-layer layout in free space, closed form (every piece without image) against FastHenry at 100 MHz
and at 1 kHz (where the current is nearly uniform), and piece by piece where a branch disagrees.

Usage: python branch_freespace_check.py ["NPN driver base" ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import inductance_breakdown as IB                       # noqa: E402
from parasitics import fasthenry as FH                  # noqa: E402
from parasitics import layout_two_layer as L            # noqa: E402
from parasitics.geometry import Geometry                # noqa: E402

RUNS = ROOT / "sim" / "parasitics" / "branch_checks"


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    g = L.build(heat_sink_face=False, tab_planes=False)
    for name in args or ["NPN driver base", "NPN driver emitter"]:
        half, br = name.split(" ", 1)
        a, b, _ = IB.branch_defs(half)[br]
        ch = IB.chain(g, a, b)
        ps = IB.pieces(g, ch)
        for p in ps:
            p["over"] = False
        m = IB.matrix(ps)
        gb = Geometry("free branch")
        for s, _ in ch:
            for n in (s.n1, s.n2):
                gb.node(n, g.nodes[n].p)
            gb.seg(s.name, s.n1, s.n2, s.w, s.h, s.net, sigma=s.sigma, wdir=s.wdir, nw=s.nw, nh=s.nh, kind=s.kind,
                   part=s.part)
        out = {}
        for f in (1e3, 1e8):
            res = FH.solve(gb, RUNS, f"free_{name.replace(' ', '_')}_{int(f)}", f, ports=[(a, b, "branch")],
                           exclude_kinds=(), rule=FH.policy(f, 2))
            out[f] = float(res["L"][0, 0, 0]) * 1e9
        print(f"{name}: closed form in free space {m.sum():.2f} nH; FastHenry {out[1e3]:.2f} nH at 1 kHz, "
              f"{out[1e8]:.2f} nH at 100 MHz")
        # per segment: each piece's own self term against FastHenry for that segment alone
        worst = []
        for p, s_ch in zip(ps, [s for s, _ in ch]):
            pass
        rows = {}
        for (s, fwd) in ch:
            gs = Geometry("one")
            gs.node(s.n1, g.nodes[s.n1].p)
            gs.node(s.n2, g.nodes[s.n2].p)
            gs.seg(s.name, s.n1, s.n2, s.w, s.h, s.net, sigma=s.sigma, wdir=s.wdir, nw=s.nw, nh=s.nh, kind=s.kind,
                   part=s.part)
            res = FH.solve(gs, RUNS / "pieces", f"piece_{s.name}", 1e3, ports=[(s.n1, s.n2, "p")], exclude_kinds=(),
                           rule=FH.policy(1e3, 2))
            l_fh = float(res["L"][0, 0, 0]) * 1e9
            ln = float(np.linalg.norm(np.array(g.nodes[s.n2].p) - np.array(g.nodes[s.n1].p)))
            l_cf = IB.F.l_rect(round(ln, 6), round(s.w, 6), round(s.h, 6)) if ln > 1e-9 else 0.0
            rows[s.name] = (s.kind, ln, s.w, s.h, l_cf, l_fh)
        print(f"  {'segment':24s} {'kind':6s} {'l mm':>6s} {'w':>6s} {'h':>6s} {'closed':>8s} {'FastHenry':>9s}")
        for k, (kind, ln, w, h, lc, lf) in rows.items():
            flag = "  <--" if abs(lc - lf) > 0.05 * max(lf, 1e-3) and abs(lc - lf) > 0.02 else ""
            print(f"  {k:24s} {kind:6s} {ln:6.2f} {w:6.3f} {h:6.3f} {lc:8.3f} {lf:9.3f}{flag}")


if __name__ == "__main__":
    main(sys.argv[1:])
