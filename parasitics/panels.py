"""Surface panels of a layout: what the capacitance solver sees, and what the drawings draw.

Why panels
----------
FasterCap (like FastCap) is a boundary-element solver.  It does not mesh volumes; it takes the
surfaces of the conductors and the interfaces between dielectrics, divided into flat quadrilateral
panels, and solves for the charge on each panel.  Every conductor panel must also know the
permittivity of the medium it faces, and every dielectric panel the permittivities on its two
sides.  This module turns a Geometry (geometry.py) into exactly that list of panels.  The drawings
of views.py draw the same list, so that a picture of the model cannot differ from what the solver
is given.

How the surfaces are found
--------------------------
Every conductor is a union of axis-aligned boxes (the boxes of axis-aligned segments, the
conductor solids and the copper planes).  Bond wires and other slanted segments are left out of
the capacitance model: they lie inside the packages, and the capacitances at that scale belong to
the transistors' own models.  For each box and each of its six faces, the face starts as one
rectangle and is cut, as a union of rectangles (rect_minus), wherever another box of the same net

* occupies the space just outside the face (the face is then internal to the union), or
* has a face in the same plane, facing the same way, over the same area, and comes earlier in the
  list (so that a surface shared by two boxes is kept once).

A face that touches a box of another net is a short circuit between nets; it is reported, not
silently kept.  The remaining rectangles are then split along the edges of the dielectric solids
that cut them, so that each piece faces one medium, which is looked up at a point just outside the
piece.

Dielectric interfaces are the faces of the dielectric solids (the board, the mouldings, the
alumina and ceramic bodies), cut wherever a conductor covers the face (there the conductor's own
surface is the boundary) and wherever another dielectric solid of the same material continues
beyond it.  Each remaining piece knows the medium inside its solid and the medium outside it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .geometry import Geometry

EPS = 1e-7      # coordinates closer than this (mm) lie in the same plane

# Relative permittivities of the dielectric solids (a solid's ``what``), with their sources (the
# documents are in refs/datasheets/passives_and_materials/):
#   FR4      4.2:  Isola 370HR data sheet (Rev. C, updated 15 Apr 2021), p. 2: 4.24 at 100 MHz and
#                  4.17 at 1 GHz (IPC-TM-650 2.5.5.3 and 2.5.5.9); loss tangent 0.015-0.016.
#   alumina  9.7:  CoorsTek 02084 Rev. E, p. 1: AD-995-I2 (99.5 %), 9.7 at 1 MHz and 9.8 at 4-5 GHz.
#   mould    3.55: the middle of two epoxy moulding compounds at 1 MHz, Hitachi Chemical
#                  CEL-9220HF10 (technical data sheet, Table 3) 3.1 and Panasonic CV8710 (data sheet
#                  No. 200908-3, PDF p. 2) 4.0; no transistor maker states its compound.
#   ceramic  30:   an assumption for the body of a multilayer capacitor; it matters only for the
#                  field outside the part, since the part's own capacitance comes from its model.
#   insulator 4.5: an assumption for the pad under a tab until a pad is chosen (silicone pads are
#                  about 3-6).
EPS_R = {"air": 1.0, "FR4": 4.2, "mould": 3.55, "alumina": 9.7, "ceramic": 30.0, "insulator": 4.5}


@dataclass
class Box:
    """An axis-aligned box with what fills it: kind 'conductor' (``what`` = net) or 'dielectric'
    (``what`` = material)."""
    x: tuple
    y: tuple
    z: tuple
    kind: str
    what: str
    name: str = ""

    def iv(self, a: str) -> tuple:
        return {"x": self.x, "y": self.y, "z": self.z}[a]


@dataclass
class Panel:
    """A flat quadrilateral: corners (4, 3) in order around it, the outward normal (axis, sign) for
    axis-aligned panels or a vector for slanted ones, and what it belongs to.  For a conductor panel
    ``net`` is set and ``eps_out`` is the medium it faces; for a dielectric panel ``net`` is None and
    ``eps_in``/``eps_out`` are the media on the inner and outer side of the solid it bounds."""
    corners: np.ndarray
    normal: tuple
    net: str | None
    eps_out: float
    eps_in: float | None = None
    owner: str = ""


def rect_minus(cells: list, b: tuple) -> list:
    """Rectangles ``cells`` [((u0, u1), (v0, v1)), ...] minus the rectangle ``b`` = ((u0, u1), (v0, v1)).

    Each cell that overlaps b is replaced by up to four cells around the overlap: the strips to the
    left and right of it over the cell's full height, and the strips below and above it over the
    overlap's width.  Cells that only touch b along an edge are kept whole."""
    (bu0, bu1), (bv0, bv1) = b
    out = []
    for (u0, u1), (v0, v1) in cells:
        iu0, iu1 = max(u0, bu0), min(u1, bu1)
        iv0, iv1 = max(v0, bv0), min(v1, bv1)
        if iu1 <= iu0 + EPS or iv1 <= iv0 + EPS:
            out.append(((u0, u1), (v0, v1)))
            continue
        if u0 < iu0 - EPS:
            out.append(((u0, iu0), (v0, v1)))
        if iu1 < u1 - EPS:
            out.append(((iu1, u1), (v0, v1)))
        if v0 < iv0 - EPS:
            out.append(((iu0, iu1), (v0, iv0)))
        if iv1 < v1 - EPS:
            out.append(((iu0, iu1), (iv1, v1)))
    return out


def split_cells(cells: list, us: list, vs: list) -> list:
    """Cut rectangles along the lines u = us[i] and v = vs[j] that cross them."""
    out = []
    for (u0, u1), (v0, v1) in cells:
        uc = [u0] + sorted(u for u in us if u0 + EPS < u < u1 - EPS) + [u1]
        vc = [v0] + sorted(v for v in vs if v0 + EPS < v < v1 - EPS) + [v1]
        for a, b in zip(uc, uc[1:]):
            for c, d in zip(vc, vc[1:]):
                out.append(((a, b), (c, d)))
    return out


def _corners(n: str, c: float, u_iv: tuple, v_iv: tuple, sign: int) -> np.ndarray:
    """Corners of the rectangle (axis n) = c, ordered counter-clockwise seen from outside, i.e. so
    that (c1 - c0) x (c2 - c0) points along sign * n.  (u, v) are the other two axes in the order
    x, y, z, which is right-handed with n for n = x and z but not for n = y, so the order is checked
    rather than assumed.)"""
    u, v = [a for a in "xyz" if a != n]
    pts = []
    order = ((u_iv[0], v_iv[0]), (u_iv[1], v_iv[0]), (u_iv[1], v_iv[1]), (u_iv[0], v_iv[1]))
    for uu, vv in order:
        q = {n: c, u: uu, v: vv}
        pts.append([q["x"], q["y"], q["z"]])
    pts = np.array(pts, dtype=float)
    k = "xyz".index(n)
    if np.cross(pts[1] - pts[0], pts[2] - pts[0])[k] * sign < 0:
        pts = pts[::-1].copy()
    return pts


def boxes_of(g: Geometry, include_bodies: bool = False) -> tuple[list, list]:
    """Conductor and dielectric boxes of the capacitance model.

    Conductors: the boxes of the axis-aligned segments (except bond wires, and the parts' bodies,
    which are dielectric solids here), the conductor solids except dies, and the planes as thin
    boxes (their holes are cut later).  Dielectrics: the dielectric solids."""
    cond, diel = [], []
    for s in g.segments:
        if s.kind in ("bond", "term") or (s.kind == "body" and not include_bodies):
            continue
        bx = g.box_of(s)
        if bx is not None:
            cond.append(Box(*bx, "conductor", s.net, s.name))
    for so in g.solids:
        if so.kind == "film":
            continue                          # a resistor's film: drawn, but not in this model
        if so.kind == "conductor":
            if so.label == "die":
                continue
            cond.append(Box(so.x, so.y, so.z, "conductor", so.what, so.name))
        else:
            diel.append(Box(so.x, so.y, so.z, "dielectric", so.what, so.name))
    return cond, diel


def _medium_at(p: np.ndarray, diel: list) -> tuple[str, float]:
    """The dielectric solid that contains point p (the last one listed wins), or air."""
    name, er = "air", EPS_R["air"]
    for d in diel:
        if all(d.iv(a)[0] - EPS <= p[i] <= d.iv(a)[1] + EPS for i, a in enumerate("xyz")):
            name, er = d.what, EPS_R.get(d.what, 1.0)
    return name, er


MAX_ASPECT = 6.0   # longest panel side over shortest, at most (see limit_aspect)
MIN_SIDE = 0.2     # faces narrower than this (mm) are left whole (see limit_aspect)


def limit_aspect(cells: list, max_aspect: float = MAX_ASPECT, min_side: float = MIN_SIDE) -> list:
    """Split rectangles whose sides differ by more than ``max_aspect`` into near-square pieces.

    Cutting a large face around many small footprints (rect_minus) leaves long, thin strips that
    run across the whole face.  A boundary-element solver integrates over each panel, and very long,
    thin panels make that integration and the solver's own refinement less accurate, so each strip is
    cut along its length into ceil(ratio / max_aspect) equal pieces.  Faces narrower than
    ``min_side`` are left whole: they are the edges of the copper (35 um high), which the solver
    refines along their length by itself, and cutting them would multiply the panels for nothing."""
    out = []
    for (u0, u1), (v0, v1) in cells:
        du, dv = u1 - u0, v1 - v0
        if du <= 0 or dv <= 0:
            continue
        if min(du, dv) < min_side:
            out.append(((u0, u1), (v0, v1)))
            continue
        if du > max_aspect * dv:
            n = math.ceil(du / (max_aspect * dv))
            us = [u0 + (u1 - u0) * k / n for k in range(n + 1)]
            out.extend(((a, b), (v0, v1)) for a, b in zip(us, us[1:]))
        elif dv > max_aspect * du:
            n = math.ceil(dv / (max_aspect * du))
            vs = [v0 + (v1 - v0) * k / n for k in range(n + 1)]
            out.extend(((u0, u1), (a, b)) for a, b in zip(vs, vs[1:]))
        else:
            out.append(((u0, u1), (v0, v1)))
    return out


def _cut_lines(diel: list, n: str, c: float, u: str, v: str, cells: list) -> tuple[list, list]:
    """The u and v coordinates along which a face in the plane (axis n) = c must be cut: the edges of
    the dielectric solids that meet that plane (their extent along n reaches it) and overlap the
    face.  Cutting only there keeps the panels few, as a boundary-element solver wants its input."""
    if not cells:
        return [], []
    fu = (min(cu[0] for cu, _ in cells), max(cu[1] for cu, _ in cells))
    fv = (min(cv[0] for _, cv in cells), max(cv[1] for _, cv in cells))
    us, vs = [], []
    for d in diel:
        lo, hi = d.iv(n)
        if not (lo - EPS <= c <= hi + EPS):
            continue
        du, dv = d.iv(u), d.iv(v)
        if du[1] <= fu[0] + EPS or du[0] >= fu[1] - EPS or dv[1] <= fv[0] + EPS or dv[0] >= fv[1] - EPS:
            continue
        us.extend(du)
        vs.extend(dv)
    return us, vs


def capacitance_planes(g: Geometry) -> list:
    """The planes that belong to the capacitance model (geometry.Plane.in_capacitance_model).  The
    walls of a plane's holes would be surfaces of their own, which are not written, so a plane of
    the capacitance model with holes is refused rather than written with gaps."""
    out = [p for p in g.planes if p.in_capacitance_model]
    for p in out:
        if p.holes:
            raise NotImplementedError(f"plane {p.name}: holes in a plane of the capacitance model are not written")
    return out


def _plane_boxes(g: Geometry) -> list:
    return [Box(*p.box(), "conductor", p.net, p.name) for p in capacitance_planes(g)]


def conductor_panels(g: Geometry) -> tuple[list, list]:
    """Panels of every conductor surface, each with the permittivity it faces, and a list of the
    places where two nets touch (each a string)."""
    cond, diel = boxes_of(g)
    allc = cond + _plane_boxes(g)
    shorts = []
    panels = []
    for i, b in enumerate(allc):
        for n in "xyz":
            u, v = [a for a in "xyz" if a != n]
            for side, sign in ((0, -1), (1, +1)):
                c = b.iv(n)[side]
                cells = [(b.iv(u), b.iv(v))]
                for j, o in enumerate(allc):
                    if j == i or not cells:
                        continue
                    lo, hi = o.iv(n)
                    # does o overlap the face's rectangle in (u, v)?
                    ou, ov = o.iv(u), o.iv(v)
                    touches = any(max(cu[0], ou[0]) < min(cu[1], ou[1]) - EPS and
                                  max(cv[0], ov[0]) < min(cv[1], ov[1]) - EPS for cu, cv in cells)
                    if not touches:
                        continue
                    outside = (hi > c + EPS and lo <= c + EPS) if sign > 0 else (lo < c - EPS and hi >= c - EPS)
                    same_face = (abs((hi if sign > 0 else lo) - c) <= EPS) and j < i
                    if outside or same_face:
                        if o.what != b.what:
                            shorts.append(f"{b.name} ({b.what}) touches {o.name} ({o.what})")
                            continue
                        cells = rect_minus(cells, (ou, ov))
                if not cells:
                    continue
                # split along the dielectric solids' edges, then find each piece's medium
                us, vs = _cut_lines(diel, n, c, u, v, cells)
                for cu, cv in limit_aspect(split_cells(cells, us, vs)):
                    corners = _corners(n, c, cu, cv, sign)
                    centre = corners.mean(axis=0)
                    k = "xyz".index(n)
                    probe = centre.copy()
                    probe[k] += sign * 1e-4
                    _, er = _medium_at(probe, diel)
                    panels.append(Panel(corners, (n, sign), b.what, er, owner=b.name))
    return panels, sorted(set(shorts))


def dielectric_panels(g: Geometry) -> list:
    """Panels of the dielectric interfaces: the faces of the dielectric solids, cut where a
    conductor covers them or the same material continues beyond them."""
    cond, diel = boxes_of(g)
    allc = cond + _plane_boxes(g)
    panels = []
    for i, b in enumerate(diel):
        er_in = EPS_R.get(b.what, 1.0)
        for n in "xyz":
            u, v = [a for a in "xyz" if a != n]
            for side, sign in ((0, -1), (1, +1)):
                c = b.iv(n)[side]
                cells = [(b.iv(u), b.iv(v))]
                for o in allc:                        # conductors lying on, or passing through, the face
                    lo, hi = o.iv(n)
                    if lo - EPS <= c <= hi + EPS:
                        cells = rect_minus(cells, (o.iv(u), o.iv(v)))
                    if not cells:
                        break
                for j, o in enumerate(diel):          # the same material continuing beyond the face
                    if j == i or o.what != b.what or not cells:
                        continue
                    lo, hi = o.iv(n)
                    outside = (hi > c + EPS and lo <= c + EPS) if sign > 0 else (lo < c - EPS and hi >= c - EPS)
                    if outside:
                        cells = rect_minus(cells, (o.iv(u), o.iv(v)))
                us, vs = _cut_lines(diel, n, c, u, v, cells)
                for cu, cv in limit_aspect(split_cells(cells, us, vs)):
                    corners = _corners(n, c, cu, cv, sign)
                    probe = corners.mean(axis=0)
                    probe["xyz".index(n)] += sign * 1e-4
                    others = [d for d in diel if d is not b]
                    _, er_out = _medium_at(probe, others)
                    if abs(er_out - er_in) < 1e-12:
                        continue                      # no interface
                    panels.append(Panel(corners, (n, sign), None, er_out, eps_in=er_in, owner=b.name))
    return panels


def oriented_box(p1, p2, w: float, h: float, wdir=None) -> list:
    """The six faces (each a (4, 3) array) of the box of a segment from p1 to p2 with width w along
    ``wdir`` (or FastHenry's default: horizontal and perpendicular to the length, or x for a
    vertical segment) and height h along the remaining direction."""
    p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
    t = p2 - p1
    t = t / np.linalg.norm(t)
    if wdir is not None:
        wv = np.asarray(wdir, float)
        wv = wv - wv.dot(t) * t
    elif abs(t[2]) > 1 - 1e-9:
        wv = np.array([1.0, 0.0, 0.0])
    else:
        wv = np.cross(np.array([0.0, 0.0, 1.0]), t)
    wv = wv / np.linalg.norm(wv)
    hv = np.cross(t, wv)
    corners = []
    for a in (0, 1):
        base = p1 if a == 0 else p2
        for sw, sh in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corners.append(base + sw * w / 2 * wv + sh * h / 2 * hv)
    c = np.array(corners)
    idx = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return [c[list(f)] for f in idx]


def summary(panels: list) -> str:
    nets = {}
    for p in panels:
        key = p.net if p.net is not None else f"interface {p.eps_in:g}/{p.eps_out:g}"
        nets[key] = nets.get(key, 0) + 1
    return ", ".join(f"{k}: {v}" for k, v in sorted(nets.items()))
