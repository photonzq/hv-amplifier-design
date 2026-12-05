"""Where the inductance of the reference layout's critical branches comes from, in closed form.

No field solver runs here.  The script builds the reference layout (parasitics/layout_two_layer.py,
with each tab and paddle as its single strip from the collector strap to the die), follows each
critical branch through the layout's segments from one node to another, and computes the branch's
partial-inductance matrix from the segments' own dimensions:

* self terms: the exact partial self-inductance of a rectangular bar with uniform current
  (formulas.l_rect, check 1 of the field-solver checks), which for the bond wires' and vias' square
  stand-ins equals that of the round wire and of the plated barrel;
* mutual terms: two straight filaments along the pieces' axes, Grover's closed form for parallel
  pieces (with the cross-section's geometric mean distance as the distance of collinear pieces),
  zero for perpendicular ones and a Gauss-Legendre double integral for oblique ones (the bond wires);
* the bottom pour, where a piece lies over it (y >= POUR_Y0, 0.5 < x < 99.5 mm), as an image in its
  top surface: a piece's image is the mirror image with the current reversed, which reverses the
  current along the pour and keeps it normal to it, so that a trace over the pour comes out within a
  few per cent of Hammerstad and Jensen's microstrip (printed as a check);
* nothing else: the heat sink's face and the tabs (eddy currents, about -10 to -15 % on the leads in
  front of the heat sink and -29 to -42 % per unit length on the TO-220's bond-wire pair by the
  hand estimates of layout_parasitics_plan.md, Section 12), the skin effect (which removes the
  internal inductance, about 0.05 nH/mm for a round conductor) and the pour's finite extent are left
  to FastHenry.

Each piece's contribution is its row of the matrix (its self term plus its mutual terms with every
other piece of the branch), so the contributions add up to the branch's inductance.  The pieces are
grouped as: inside the package (bond wire, post, strap, tab or paddle), lead from the body to the
board, through-hole or via, trace over the pour, trace without the pour, and each part's own path.

Branches, for the NPN half and the PNP half:
  driver base       from the VAS cascode's tap on the node (bp_src, bn_src) to the driver's die base,
                    with the running total from CC1/CC2's tap, from the limiter's branch, from the
                    stopper's node side and from the base pin;
  CB to base        from CB's pad to the driver's die base (CB joins the halves at high frequency);
  driver emitter    from the driver's die emitter to the output transistor's die base (L_E of
                    Eq. (64)), with the running total from the driver's emitter pin;
  output emitter    from the output transistor's die emitter through R_O and row O to the outi
                    star, with the running total from R_O's outi pad;
  collector         from the output transistor's die collector through the tab, the middle lead and
                    the decoupling capacitor to the ground via's bottom (where it enters the pour);
  driver collector  the same for the driver;
  sense             R_O's own path between the limiter's taps (Eq. (66)).
and once for both: star to R_S, from the outi star to R_S's outi lead.

Results go to sim/results/inductance_breakdown.json and the console.

Usage: python inductance_breakdown.py
"""
from __future__ import annotations

import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parasitics import formulas as F            # noqa: E402
from parasitics import layout_two_layer as L     # noqa: E402

OUT = ROOT / "sim" / "results"
K = 0.1                                          # mu0/(4 pi) in nH/mm
Z_MIRROR = -L.BOARD.h_d                          # the pour's top surface
POUR_X, POUR_Y0 = (0.5, 99.5), L.POUR_Y0
GAUSS = np.polynomial.legendre.leggauss(48)

HALVES = {
    "NPN": dict(drv="Q13", out="Q15", node="bp", rx_drv="RX13", ro="RO1", cb="CB.1", cc="CC1", ql="limiter QL1",
                cdec="V15d_bot", cdec_drv="V13d_bot"),
    "PNP": dict(drv="Q14", out="Q16", node="bn", rx_drv="RX14", ro="RO2", cb="CB.2", cc="CC2", ql="limiter QL2",
                cdec="V16d_bot", cdec_drv="V14d_bot"),
}


# ------------------------------------------------------------------------------------------ paths
def chain(g, start: str, end: str) -> list:
    """The segments from start to end with the fewest segments: [(segment, forward), ...]."""
    adj = {}
    for s in g.segments:
        adj.setdefault(s.n1, []).append((s, s.n2, True))
        adj.setdefault(s.n2, []).append((s, s.n1, False))
    prev = {start: None}
    q = deque([start])
    while q:
        n = q.popleft()
        if n == end:
            break
        for s, m, fwd in adj.get(n, []):
            if m not in prev:
                prev[m] = (n, s, fwd)
                q.append(m)
    if end not in prev:
        raise RuntimeError(f"no path from {start} to {end}")
    out, n = [], end
    while prev[n] is not None:
        p, s, fwd = prev[n]
        out.append((s, fwd))
        n = p
    return out[::-1]


def category(s) -> str:
    if s.kind == "bond":
        return "inside the package"
    if s.kind == "plate" or s.name.endswith(("_post", "_C_strap")):
        return "inside the package"
    if s.kind == "lead":
        return "lead, body to board"
    if s.kind == "via":
        return "through-hole or via"
    if s.kind == "trace":
        return "trace"
    if s.kind in ("term", "body"):
        return f"part {s.part}"
    return s.kind


def pieces(g, ch) -> list[dict]:
    """The chain as straight pieces in the current's direction, traces split at the pour's edge."""
    out = []
    for s, fwd in ch:
        p1, p2 = (np.array(g.nodes[s.n1].p), np.array(g.nodes[s.n2].p))
        if not fwd:
            p1, p2 = p2, p1
        parts = [(p1, p2)]
        if s.kind == "trace" and (p1[1] - POUR_Y0) * (p2[1] - POUR_Y0) < 0:
            t = (POUR_Y0 - p1[1]) / (p2[1] - p1[1])
            pm = p1 + t * (p2 - p1)
            parts = [(p1, pm), (pm, p2)]
        for k, (a, b) in enumerate(parts):
            mid = 0.5 * (a + b)
            over = (mid[1] >= POUR_Y0 - 1e-9 and POUR_X[0] <= mid[0] <= POUR_X[1] and min(a[1], b[1]) >= POUR_Y0 - 1e-9)
            cat = category(s)
            if cat == "trace":
                cat = "trace over the pour" if over else "trace without the pour"
            out.append(dict(name=s.name, a=a, b=b, w=s.w, h=s.h, cat=cat, over=over and s.kind in ("trace", "via"),
                            start=(s.n1 if fwd else s.n2) if k == 0 else None))
    return out


# ------------------------------------------------------------------------------------- inductance
def gmd(w: float, h: float) -> float:
    return 0.2235 * (w + h)


_L_CACHE = {}


def l_self(p: dict) -> float:
    ln = float(np.linalg.norm(p["b"] - p["a"]))
    key = (round(ln, 6), round(p["w"], 6), round(p["h"], 6))
    if key not in _L_CACHE:
        _L_CACHE[key] = F.l_rect(*key) if ln > 1e-9 else 0.0
    return _L_CACHE[key]


def _f(z: float, d: float) -> float:
    return z * math.asinh(z / d) - math.hypot(z, d)


def mutual(pa: dict, pb: dict) -> float:
    a1, a2, b1, b2 = pa["a"], pa["b"], pb["a"], pb["b"]
    la, lb = np.linalg.norm(a2 - a1), np.linalg.norm(b2 - b1)
    if la < 1e-9 or lb < 1e-9:
        return 0.0
    ua, ub = (a2 - a1) / la, (b2 - b1) / lb
    c = float(np.dot(ua, ub))
    g_eff = 0.5 * (gmd(pa["w"], pa["h"]) + gmd(pb["w"], pb["h"]))
    if abs(c) < 1e-9:
        return 0.0
    if abs(abs(c) - 1) < 1e-9:
        # parallel: coordinates along ua, perpendicular distance between the axes
        s1, e1 = 0.0, la
        t0, t1 = float(np.dot(b1 - a1, ua)), float(np.dot(b2 - a1, ua))
        s2, e2 = min(t0, t1), max(t0, t1)
        r = (b1 - a1) - np.dot(b1 - a1, ua) * ua
        d = max(float(np.linalg.norm(r)), g_eff)
        m = _f(e1 - s2, d) - _f(e1 - e2, d) - _f(s1 - s2, d) + _f(s1 - e2, d)
        return K * m * (1.0 if c > 0 else -1.0)
    x, w = GAUSS
    sa = 0.5 * (x + 1) * la
    sb = 0.5 * (x + 1) * lb
    pa_pts = a1[None, :] + sa[:, None] * ua[None, :]
    pb_pts = b1[None, :] + sb[:, None] * ub[None, :]
    r = np.linalg.norm(pa_pts[:, None, :] - pb_pts[None, :, :], axis=2)
    integ = np.sum(w[:, None] * w[None, :] / np.sqrt(r ** 2 + g_eff ** 2)) * 0.25 * la * lb
    return K * c * integ


def image(p: dict) -> dict:
    def mir(v):
        return np.array([v[0], v[1], 2 * Z_MIRROR - v[2]])
    q = dict(p)
    q["a"], q["b"] = mir(p["b"]), mir(p["a"])
    return q


def matrix(ps: list[dict]) -> np.ndarray:
    n = len(ps)
    m = np.zeros((n, n))
    for i in range(n):
        m[i, i] = l_self(ps[i]) + (mutual(ps[i], image(ps[i])) if ps[i]["over"] else 0.0)
        for j in range(i + 1, n):
            v = mutual(ps[i], ps[j])
            if ps[j]["over"]:
                v += 0.5 * mutual(ps[i], image(ps[j]))
            if ps[i]["over"]:
                v += 0.5 * mutual(image(ps[i]), ps[j])
            m[i, j] = m[j, i] = v
    return m


def branch(g, start: str, end: str, marks: dict | None = None) -> dict:
    ps = pieces(g, chain(g, start, end))
    m = matrix(ps)
    row = m.sum(axis=1)
    groups, length = {}, {}
    for p, v in zip(ps, row):
        groups[p["cat"]] = groups.get(p["cat"], 0.0) + float(v)
        length[p["cat"]] = length.get(p["cat"], 0.0) + float(np.linalg.norm(p["b"] - p["a"]))
    run = {}
    for label, node in (marks or {}).items():
        # the inductance of the pieces from the mark to the end of the branch
        k = next(i for i, p in enumerate(ps) if p["start"] == node)
        run[label] = float(m[k:, k:].sum())
    return dict(total=float(m.sum()), groups=groups, length_mm=length, running=run,
                pieces=[dict(name=p["name"], cat=p["cat"], l_mm=float(np.linalg.norm(p["b"] - p["a"])),
                             w=p["w"], h=p["h"], over=bool(p["over"]), contribution_nH=float(v))
                        for p, v in zip(ps, row)])


# ------------------------------------------------------------------------------- four-layer board
# On a Board4, every piece on or above L1 has its image in L2's surface and every piece on L4 in
# L3's; the planes screen the two sides from each other, so pieces on opposite sides have no mutual
# term.  A via or lead hole that crosses the core between L2 and L3 carries its current there in a
# loop closed by the nearest ground (stitching) via, through the planes' inner surfaces: two parallel
# conductors of radius r at distance s between two planes give (mu0/pi) d ln(s/r) for a core
# thickness d, which is the transition's inductance.  The stitching via is a standard 0.4/0.8 mm
# via whose pad lies 0.2 mm from the signal via's or lead's pad, so s = r_pad + 0.6 mm.
MU0_PI = 0.4                                      # nH/mm
HOLE = {"via": (0.2125, 0.4), "TO-92": (0.4125, 0.5), "TO-126": (0.6125, 0.9), "TO-220": (0.6625, 1.0),
        "SMA": (0.5125, 0.75)}                    # barrel's mean radius, pad radius (mm)


def hole_kind(s) -> str:
    if s.name.startswith("Vsma"):
        return "SMA"
    if "_hole" in s.name:
        return "TO-92" if s.part.startswith(("QB", "QC")) else (
            "TO-126" if s.part.startswith(("Q13", "Q14")) else "TO-220")
    return "via"


def pieces4(g, ch, bd) -> list[dict]:
    """The chain on a Board4: pieces in the current's direction with their side (top, core,
    bottom); vertical pieces are cut at the planes' surfaces."""
    zf2, zf3 = bd.z_l2_face, bd.z_l3_face
    out = []
    for s, fwd in ch:
        p1, p2 = (np.array(g.nodes[s.n1].p), np.array(g.nodes[s.n2].p))
        if not fwd:
            p1, p2 = p2, p1
        cuts = [p1]
        if abs(p1[2] - p2[2]) > 1e-9:
            for zc in sorted((zf2, zf3), reverse=p1[2] > p2[2]):
                t = (zc - p1[2]) / (p2[2] - p1[2])
                if 1e-9 < t < 1 - 1e-9:
                    cuts.append(p1 + t * (p2 - p1))
        cuts.append(p2)
        first = True
        for a, b in zip(cuts[:-1], cuts[1:]):
            if np.linalg.norm(b - a) < 0.02:          # inside a plane's copper
                continue
            zmid = 0.5 * (a[2] + b[2])
            side = "top" if zmid > zf2 else ("bottom" if zmid < zf3 else "core")
            cat = category(s)
            if side == "core":
                cat = "plane transition"
            elif cat == "trace":
                cat = "trace over L2" if side == "top" else "trace over L3"
            out.append(dict(name=s.name, a=a, b=b, w=s.w, h=s.h, cat=cat, side=side, net=s.net,
                            hole=hole_kind(s) if s.kind == "via" else None,
                            toward=-1 if side == "top" else (1 if side == "bottom" else 0),
                            start=(s.n1 if fwd else s.n2) if first else None))
            first = False
    return out


def _grover(s1, e1, s2, e2, d):
    """Mutual inductance (nH) of two parallel filaments on axes d apart, spans [s1, e1] and
    [s2, e2] along their common direction; for d = 0 the collinear limit (non-overlapping spans)."""
    if d > 1e-9:
        return K * (_f(e1 - s2, d) - _f(e1 - e2, d) - _f(s1 - s2, d) + _f(s1 - e2, d))

    def f0(z):
        z = abs(z)
        return z * (math.log(2 * z) - 1) if z > 1e-12 else 0.0
    return K * (f0(e1 - s2) - f0(e1 - e2) - f0(s1 - s2) + f0(s1 - e2))


def _subfilaments(p: dict, height: float) -> list:
    """Offsets of the sub-filaments that stand for a horizontal piece's cross-section: spread
    across its width finely enough for its height above the plane, and through its thickness if
    it is thick."""
    a, b = p["a"], p["b"]
    u = (b - a) / np.linalg.norm(b - a)
    perp = np.array([-u[1], u[0], 0.0])
    nw = int(min(24, max(4, math.ceil(2.0 * p["w"] / max(height, 1e-3)))))
    out = []
    if p["h"] < 0.1:
        # a thin trace: at high frequency its current flows on the face towards the plane
        dz = 0.5 * p["h"] * p.get("toward", 0)
        for k in range(nw):
            out.append(((k + 0.5) / nw - 0.5) * p["w"] * perp + np.array([0.0, 0.0, dz]))
        return out
    nt = int(min(6, max(2, math.ceil(2.0 * p["h"] / max(height, 1e-3)))))
    for k in range(nw):
        for j in range(nt):
            out.append(((k + 0.5) / nw - 0.5) * p["w"] * perp + np.array([0.0, 0.0, ((j + 0.5) / nt - 0.5) * p["h"]]))
    return out


def mutual_rect(pa: dict, pb: dict, height: float) -> float:
    """Mutual inductance of two parallel horizontal pieces with uniform current, averaged over
    sub-filaments across both cross-sections (Grover's formula for each pair).  Unlike two axis
    filaments, it holds where a strip's distance to the other (its image in a nearby plane) is small
    against its width."""
    a1, a2, b1, b2 = pa["a"], pa["b"], pb["a"], pb["b"]
    la = np.linalg.norm(a2 - a1)
    ua = (a2 - a1) / la
    c = float(np.dot(ua, (b2 - b1) / np.linalg.norm(b2 - b1)))
    sa, sb = _subfilaments(pa, height), _subfilaments(pb, height)
    total = 0.0
    for oa in sa:
        for ob in sb:
            q1, q2 = b1 + ob - (a1 + oa), b2 + ob - (a1 + oa)
            t0, t1 = float(np.dot(q1, ua)), float(np.dot(q2, ua))
            r = q1 - t0 * ua
            total += _grover(0.0, la, min(t0, t1), max(t0, t1), float(np.linalg.norm(r)))
    return total / (len(sa) * len(sb)) * (1.0 if c > 0 else -1.0)


def mutual4(pa: dict, pb: dict, height: float) -> float:
    """Mutual inductance for the four-layer board: sub-filaments for parallel horizontal pieces,
    the axis filaments of mutual() otherwise."""
    ua = pa["b"] - pa["a"]
    ub = pb["b"] - pb["a"]
    la, lb = np.linalg.norm(ua), np.linalg.norm(ub)
    if la < 1e-9 or lb < 1e-9:
        return 0.0
    c = float(np.dot(ua, ub) / (la * lb))
    horizontal = abs(ua[2]) / la < 1e-6 and abs(ub[2]) / lb < 1e-6
    if horizontal and abs(abs(c) - 1) < 1e-9:
        return mutual_rect(pa, pb, height)
    return mutual(pa, pb)


def image_at(p: dict, zm: float) -> dict:
    def mir(v):
        return np.array([v[0], v[1], 2 * zm - v[2]])
    q = dict(p)
    q["a"], q["b"] = mir(p["b"]), mir(p["a"])
    q["toward"] = -p.get("toward", 0)
    return q


def matrix4(ps: list[dict], bd, void=()) -> np.ndarray:
    """With ``void``, L2 is cut out beneath those nets' top-side copper, whose images then lie in
    L3's surface towards L1 instead of L2's, and L3 above their bottom-side copper, whose images
    then lie in L2's surface towards L4."""
    z_l3_top = -bd.h_pp - bd.t_in - bd.h_core
    z_l2_bot = -bd.h_pp - bd.t_in

    def zimg(p):
        if p["side"] == "bottom":
            return z_l2_bot if p["net"] in void else bd.z_l3_face
        return z_l3_top if p["net"] in void else bd.z_l2_face

    def height(p, zm):
        return max(0.5 * (p["a"][2] + p["b"][2]) - zm, 1e-3) if p["side"] == "top" else max(zm - 0.5 * (p["a"][2] + p["b"][2]), 1e-3)

    n = len(ps)
    m = np.zeros((n, n))
    for i, p in enumerate(ps):
        if p["side"] == "core":
            r, rpad = HOLE[p["hole"] or "via"]
            d = float(np.linalg.norm(p["b"] - p["a"]))
            m[i, i] = MU0_PI * d * math.log((rpad + 0.6) / r)
            continue
        zi = zimg(p)
        m[i, i] = l_self(p) + mutual4(p, image_at(p, zi), height(p, zi))
        for j in range(i + 1, n):
            q = ps[j]
            if q["side"] != p["side"]:
                continue
            zj = zimg(q)
            v = mutual4(p, q, min(height(p, zi), height(q, zj)))
            v += 0.5 * (mutual4(p, image_at(q, zj), height(q, zj)) + mutual4(image_at(p, zi), q, height(p, zi)))
            m[i, j] = m[j, i] = v
    return m


def branch4(g, bd, start: str, end: str, marks: dict | None = None, void=()) -> dict:
    ps = pieces4(g, chain(g, start, end), bd)
    m = matrix4(ps, bd, void)
    row = m.sum(axis=1)
    groups, length = {}, {}
    for p, v in zip(ps, row):
        groups[p["cat"]] = groups.get(p["cat"], 0.0) + float(v)
        length[p["cat"]] = length.get(p["cat"], 0.0) + float(np.linalg.norm(p["b"] - p["a"]))
    run = {}
    for label, node in (marks or {}).items():
        k = next(i for i, p in enumerate(ps) if p["start"] == node)
        run[label] = float(m[k:, k:].sum())
    return dict(total=float(m.sum()), groups=groups, length_mm=length, running=run)


# --------------------------------------------------------------------------- capacitance to ground
EPS0 = 8.854e-3                                   # pF/mm


def net_capacitance(g, bd, nets, void=()) -> dict:
    """Capacitance of each net's copper to the nearest plane (pF): traces as microstrips
    (Hammerstad and Jensen, formulas.microstrip), pads and via pads as parallel plates without
    fringing.  Two layers: over the pour at the board's thickness; copper without the pour
    beneath it is counted at the same height, an upper bound.  Four layers: over L2 (top) or L3
    (bottom) at the prepreg's thickness; a net in ``void`` has its planes removed beneath its top
    copper, and its top traces are then counted like the two-layer board's, an upper bound."""
    four = hasattr(bd, "z_l2")
    out = {}
    for net in nets:
        c_tr = c_pad = 0.0
        for s in g.segments:
            if s.net != net or s.kind != "trace":
                continue
            p1, p2 = np.array(g.nodes[s.n1].p), np.array(g.nodes[s.n2].p)
            ln = float(np.linalg.norm(p2 - p1))
            if four and net not in void:
                h, er = bd.h_pp, bd.eps_pp
            elif four:
                # the near plane cut out beneath the net (L2 under L1 copper, L3 over L4 copper):
                # the far plane, across the core, is the reference
                h, er = bd.h_pp + bd.t_in + bd.h_core, bd.eps_core
            else:
                h, er = 1.53, 4.2
            c_tr += F.microstrip(s.w, bd.t_cu, h, er)["C"] * ln
        for so in g.solids:
            if so.label == "pad" and so.what == net:
                a = (so.x[1] - so.x[0]) * (so.y[1] - so.y[0])
                if four:
                    h, er = ((bd.h_pp, bd.eps_pp) if net not in void else (bd.h_pp + bd.t_in + bd.h_core, bd.eps_core))
                else:
                    h, er = 1.53, 4.2
                c_pad += EPS0 * er * a / h
        for s in g.segments:
            if s.net == net and s.kind == "via":
                r, rpad = HOLE[hole_kind(s)]
                a = math.pi * (rpad ** 2 - (r + 0.0125) ** 2)
                if four and net not in void:
                    c_pad += 2 * EPS0 * bd.eps_pp * a / bd.h_pp
                elif four:
                    c_pad += 2 * EPS0 * bd.eps_core * a / (bd.h_pp + bd.t_in + bd.h_core)
                else:
                    c_pad += EPS0 * 4.2 * a / 1.53
        out[net] = dict(traces=c_tr, pads=c_pad, total=c_tr + c_pad)
    return out


def microstrip_check():
    """A long trace over the pour by the image method against Hammerstad and Jensen."""
    b = L.BOARD
    out = {}
    for w in (0.5, 0.8, 1.0, 1.5):
        ln = 100.0
        p = dict(a=np.array([0.0, 30.0, b.z_top]), b=np.array([ln, 30.0, b.z_top]), w=w, h=b.t_cu, over=True)
        l_img = l_self(p) + mutual(p, image(p))
        p2 = dict(p, a=np.array([0.0, 30.0, b.z_top]), b=np.array([2 * ln, 30.0, b.z_top]))
        l_img2 = l_self(p2) + mutual(p2, image(p2))
        out[w] = ((l_img2 - l_img) / ln, F.microstrip(w, b.t_cu, b.h_d)["L"])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    g = L.build(heat_sink_face=False, tab_planes=False)
    print("trace over the pour, image method against Hammerstad and Jensen (nH/mm):")
    for w, (a, b) in microstrip_check().items():
        print(f"  w = {w:.1f} mm: {a:.4f} against {b:.4f} ({100 * (a / b - 1):+.1f} %)")
    res = {}
    for half, h in HALVES.items():
        n = h["node"]
        defs = {
            "driver base": (f"{n}_src", f"{h['drv']}.die_B",
                            {f"from {h['cc']}'s tap": f"{n}_main_2", f"from the {h['ql']}'s branch": f"{n}_main_1",
                             "from the stopper's node side": f"{h['rx_drv']}.2", "from the base pin": f"{h['drv']}.B"}),
            "CB to base": (h["cb"], f"{h['drv']}.die_B", None),
            "driver emitter": (f"{h['drv']}.die_E", f"{h['out']}.die_B",
                               {"from the driver's emitter pin": f"{h['drv']}.E"}),
            "output emitter": (f"{h['out']}.die_E", "outi_star", {"from R_O's outi pad": f"{h['ro']}.1"}),
            "collector": (f"{h['out']}.die_C", h["cdec"], None),
            "driver collector": (f"{h['drv']}.die_C", h["cdec_drv"], None),
            "sense": (f"{h['ro']}.2", f"{h['ro']}.1", None),
        }
        res[half] = {}
        for name, (a, b, marks) in defs.items():
            r = branch(g, a, b, marks)
            res[half][name] = r
            gs = ", ".join(f"{k} {v:.2f}" for k, v in r["groups"].items())
            print(f"{half:3s} {name:16s} {r['total']:6.2f} nH   [{gs}]")
            if r["running"]:
                print("      running totals to the end: " + ", ".join(f"{k} {v:.2f}" for k, v in r["running"].items()))
    r = branch(g, "outi_star", "RS.2")
    res["common"] = {"star to R_S": r}
    print(f"    star to R_S      {r['total']:6.2f} nH   [" + ", ".join(f"{k} {v:.2f}" for k, v in r["groups"].items()) + "]")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inductance_breakdown.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("written", OUT / "inductance_breakdown.json")


def branch_defs(half: str) -> dict:
    h = HALVES[half]
    n = h["node"]
    return {
        "driver base": (f"{n}_src", f"{h['drv']}.die_B",
                        {f"from {h['cc']}'s tap": f"{n}_main_2", "from the stopper's node side": f"{h['rx_drv']}.2",
                         "from the base pin": f"{h['drv']}.B"}),
        "CB to base": (h["cb"], f"{h['drv']}.die_B", None),
        "driver emitter": (f"{h['drv']}.die_E", f"{h['out']}.die_B", None),
        "output emitter": (f"{h['out']}.die_E", "outi_star", None),
        "collector": (f"{h['out']}.die_C", h["cdec"], None),
        "driver collector": (f"{h['drv']}.die_C", h["cdec_drv"], None),
        "sense": (f"{h['ro']}.2", f"{h['ro']}.1", None),
    }


def main_four():
    """The same branches on JLCPCB's four-layer stacks, next to the two-layer board, with the node
    (bp, bn) over the planes and with the planes removed beneath it; and each net's capacitance."""
    from parasitics.packages import STACKUPS
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    nets = ("bp", "bn", "outi", "d1", "d2", "e15", "e16", "b13", "b15")
    g2 = L.build(heat_sink_face=False, tab_planes=False)
    res = {"two-layer": {"branches": {}, "capacitance": net_capacitance(g2, L.BOARD, nets)}}
    for half in HALVES:
        for name, (a, b, marks) in branch_defs(half).items():
            res["two-layer"]["branches"][f"{half} {name}"] = branch(g2, a, b, marks)["total"]
    res["two-layer"]["branches"]["star to R_S"] = branch(g2, "outi_star", "RS.2")["total"]
    print("check: image method with sub-filaments against Hammerstad and Jensen (nH/mm):")
    for key, bd in STACKUPS.items():
        for w in (0.4, 0.8, 1.0, 1.5):
            p = dict(a=np.array([0.0, 0.0, bd.z_top]), b=np.array([20.0, 0.0, bd.z_top]), w=w, h=bd.t_cu, toward=-1)
            p2 = dict(p, b=np.array([40.0, 0.0, bd.z_top]))
            hh = bd.z_top - bd.z_l2_face
            img = ((l_self(p2) + mutual4(p2, image_at(p2, bd.z_l2_face), hh))
                   - (l_self(p) + mutual4(p, image_at(p, bd.z_l2_face), hh))) / 20.0
            hj = F.microstrip(w, bd.t_cu, bd.h_pp)["L"]
            print(f"  {key}, w = {w:.1f} mm: {img:.4f} against {hj:.4f} ({100 * (img / hj - 1):+.1f} %)")
    for key, bd in STACKUPS.items():
        g = L.build(heat_sink_face=False, tab_planes=False, board=bd)
        rec = {"branches": {}, "branches_void": {}, "groups": {}, "h_pp": bd.h_pp, "eps_pp": bd.eps_pp,
               "capacitance": net_capacitance(g, bd, nets), "capacitance_void": net_capacitance(g, bd, nets, void=("bp", "bn"))}
        for half in HALVES:
            for name, (a, b, marks) in branch_defs(half).items():
                r = branch4(g, bd, a, b, marks)
                rec["branches"][f"{half} {name}"] = r["total"]
                rec["groups"][f"{half} {name}"] = r["groups"]
                rec["running"] = rec.get("running", {})
                if r["running"]:
                    rec["running"][f"{half} {name}"] = r["running"]
                rv = branch4(g, bd, a, b, None, void=("bp", "bn"))
                rec["branches_void"][f"{half} {name}"] = rv["total"]
        rec["branches"]["star to R_S"] = branch4(g, bd, "outi_star", "RS.2")["total"]
        res[key] = rec
    keys = ["two-layer"] + list(STACKUPS)
    print("\nbranch inductance (nH):")
    print(f"{'branch':26s}" + "".join(f"{k[-9:]:>11s}" for k in keys))
    for br in res["two-layer"]["branches"]:
        print(f"{br:26s}" + "".join(f"{res[k]['branches'][br]:11.2f}" for k in keys))
    print("\nwith the planes removed beneath bp and bn (nH):")
    for br in ("NPN driver base", "NPN CB to base", "PNP driver base", "PNP CB to base"):
        print(f"{br:26s}" + f"{res['two-layer']['branches'][br]:11.2f}" + "".join(f"{res[k]['branches_void'][br]:11.2f}" for k in STACKUPS))
    print("\ncapacitance to ground (pF), traces + pads:")
    for net in nets:
        print(f"{net:8s}" + "".join(f"{res[k]['capacitance'][net]['total']:9.2f}" for k in keys)
              + "   void: " + " ".join(f"{res[k]['capacitance_void'][net]['total']:.2f}" for k in STACKUPS))
    for k in STACKUPS:
        print(f"groups, {k}:")
        for br in ("NPN driver base", "NPN driver emitter", "NPN output emitter", "PNP output emitter", "NPN collector"):
            print(f"   {br:22s} " + ", ".join(f"{c} {v:.2f}" for c, v in res[k]["groups"][br].items()))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inductance_breakdown_4layer.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("written", OUT / "inductance_breakdown_4layer.json")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "four":
        main_four()
    else:
        main()
