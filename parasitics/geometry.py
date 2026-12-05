"""Geometry of a layout as FastHenry sees it, plus the solids that only the drawings and the
capacitance solver need.

What the model is made of
-------------------------
* Node: a named point.  Every segment runs between two nodes, and the solvers' ports are pairs of
  nodes.
* Segment: a straight conductor of rectangular cross-section w x h between two nodes, with a
  conductivity and a number of filaments across its width and height (FastHenry's E statement).
  The width direction is given by ``wdir``; without it FastHenry puts the width in the x-y plane,
  perpendicular to the length, or along x for a segment parallel to z, and so does this module.
  Traces, leads, bond wires, vias, the current paths of passive parts and of package tabs are all
  segments.
* Plane: a flat conductor normal to one axis (a copper pour, a package's tab or die paddle, the
  heat sink's face), with holes and named contact points, written as FastHenry's uniformly
  discretised plane (G statement).  A pour is also part of the capacitance model; a tab, paddle or
  heat-sink face is not, because solids already describe those conductors there.
* Solid: an axis-aligned box that carries no modelled current: a package's moulding, the board's
  dielectric, a die, the heat sink.  Solids appear in the drawings and in the capacitance model.

Round wires and hollow vias become square segments with the same geometric mean distance (GMD),
which sets the partial inductance of a long straight conductor, and with a conductivity scaled so
that the cross-section's DC resistance is unchanged.  For a solid round wire of diameter d the GMD
is d/2 exp(-1/4) = 0.3894 d, and for a square of side s it is 0.4470 s, so s = 0.8712 d.  For a
thin tube the GMD is the radius of the wall's middle, (d - t)/2 for an outer diameter d and a wall
t, so s = 0.5 (d - t) / 0.4470.  The GMD values are the standard ones of inductance calculation (a
circle's area: r exp(-1/4); a square's: 0.44705 s).  The GMD rule holds for conductors much longer
than wide; checks.check1 confirms it to 0.002 % for a 0.5 mm wire 10 mm long.  A via is short (the
board's 1.565 mm against a 0.65 mm barrel), and there the rule puts the square's partial inductance
1.2 % below the tube's (check 1c).  With its length given, square_for_tube therefore chooses the side
whose partial self-inductance equals the tube's exactly (formulas.py): 0.683 mm instead of 0.699 mm
for the board's vias.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

# Conductivities in FastHenry's units for lengths in mm: 1/(mm Ohm) = S/mm.
SIGMA_CU = 5.8e4          # annealed copper, 58 MS/m
SIGMA_AL = 3.77e4         # aluminium bond wire, 37.7 MS/m
SIGMA_AU = 4.1e4          # gold bond wire, 41 MS/m
SIGMA_LEADFRAME = 3.77e4  # copper alloy lead frame of about 65 % IACS (an assumption; C19400 class)

GMD_SQUARE = 0.44705      # GMD of a square of unit side
GMD_DISC = 0.5 * math.exp(-0.25)   # GMD of a disc of unit diameter


def square_for_wire(d: float, sigma: float) -> tuple[float, float]:
    """Side and conductivity of the square segment that stands for a solid round wire of diameter d."""
    s = GMD_DISC * d / GMD_SQUARE
    return s, sigma * (math.pi * d * d / 4) / (s * s)


def square_for_tube(d: float, t: float, sigma: float, length: float | None = None) -> tuple[float, float]:
    """Side and conductivity of the square segment that stands for a thin tube (a plated via barrel)
    of outer diameter d and wall thickness t: by the GMD rule, or, with ``length``, the side whose
    partial self-inductance at that length equals the tube's (module docstring)."""
    s = 0.5 * (d - t) / GMD_SQUARE
    if length is not None:
        from .formulas import l_tube, square_matching
        s = square_matching(length, l_tube(length, (d - t) / 2), s)
    area = math.pi * (d - t) * t
    return s, sigma * area / (s * s)


Vec = tuple[float, float, float]


@dataclass
class Node:
    name: str
    p: Vec


@dataclass
class Segment:
    name: str
    n1: str
    n2: str
    w: float
    h: float
    net: str
    sigma: float = SIGMA_CU
    wdir: Vec | None = None
    nw: int = 1
    nh: int = 1
    kind: str = "trace"       # trace, lead, bond, via, body, plate, pin
    part: str = ""            # the part (reference designator) the segment belongs to, if any


PLANE_AXES = {"x": ("y", "z"), "y": ("x", "z"), "z": ("x", "y")}   # in-plane axes (u, v) per normal


@dataclass
class Plane:
    """A flat conductor normal to the axis ``normal``, its mid-surface at that coordinate ``at``.

    u and v are its extents along the two in-plane axes in the order x, y, z (PLANE_AXES): for a
    plane normal to z they are its x and y extents, for one normal to y its x and z extents, for
    one normal to x its y and z extents.  Holes are ("rect", (u0, u1), (v0, v1)) or
    ("circle", (uc, vc), r).  ``contacts`` maps the name of a node of the geometry to the (u, v)
    point of the plane that it joins (fasthenry.py writes a plane node there and equates the two).
    ``nhinc`` and ``rh`` set the filaments through the thickness, as for a segment.  A plane with
    ``in_capacitance_model`` False is left out of panels.py, because solids already describe that
    conductor for the capacitance model (a tab, a paddle, the heat sink's face)."""
    name: str
    normal: str
    at: float
    u: tuple[float, float]
    v: tuple[float, float]
    thick: float
    pitch: float              # target node spacing of FastHenry's uniform discretisation
    net: str = "gnd"
    sigma: float = SIGMA_CU
    nhinc: int = 1
    rh: float = 2.0
    holes: list = field(default_factory=list)
    contacts: dict = field(default_factory=dict)
    kind: str = "pour"        # pour, tab, paddle, heat sink
    part: str = ""
    in_capacitance_model: bool = True

    @property
    def axes(self) -> tuple[str, str]:
        return PLANE_AXES[self.normal]

    def box(self) -> tuple:
        """((x0, x1), (y0, y1), (z0, z1)) of the plate, thickness included."""
        iv = {self.normal: (self.at - self.thick / 2, self.at + self.thick / 2),
              self.axes[0]: tuple(self.u), self.axes[1]: tuple(self.v)}
        return iv["x"], iv["y"], iv["z"]

    def point(self, u: float, v: float, offset: float = 0.0) -> Vec:
        """The point (u, v) of the mid-surface, moved by ``offset`` along the normal."""
        q = {self.normal: self.at + offset, self.axes[0]: u, self.axes[1]: v}
        return (q["x"], q["y"], q["z"])

    def hole_rects(self) -> list:
        """The holes as rectangles ((u0, u1), (v0, v1)); a round hole becomes the square of equal
        area (side d sqrt(pi)/2), as every solid's hole does (packages.hole_side)."""
        out = []
        for h in self.holes:
            if h[0] == "rect":
                out.append((tuple(h[1]), tuple(h[2])))
            elif h[0] == "circle":
                (uc, vc), r = h[1], h[2]
                s = r * math.sqrt(math.pi)
                out.append(((uc - s / 2, uc + s / 2), (vc - s / 2, vc + s / 2)))
            else:
                raise ValueError(f"plane {self.name}: unknown hole type {h[0]!r}")
        return out


@dataclass
class Solid:
    name: str
    x: tuple[float, float]
    y: tuple[float, float]
    z: tuple[float, float]
    kind: str                 # "dielectric" or "conductor"
    what: str                 # material name for a dielectric, net for a conductor
    label: str = ""
    part: str = ""


def _sub(a: Vec, b: Vec) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _norm(a: Vec) -> float:
    return math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)


class Geometry:
    """An ordered collection of nodes, segments, planes, solids, equivalences and ports."""

    def __init__(self, name: str = ""):
        self.name = name
        self.nodes: dict[str, Node] = {}
        self.segments: list[Segment] = []
        self.planes: list[Plane] = []
        self.solids: list[Solid] = []
        self.equivs: list[tuple[str, ...]] = []
        self.ports: list[tuple[str, str, str]] = []
        self.notes: list[str] = []

    # ---------------------------------------------------------------------------------------------
    def node(self, name: str, p: Vec, tol: float = 1e-9) -> str:
        p = (float(p[0]), float(p[1]), float(p[2]))
        if name in self.nodes:
            q = self.nodes[name].p
            if _norm(_sub(p, q)) > tol:
                raise ValueError(f"node {name} redefined at {p}, was {q}")
            return name
        self.nodes[name] = Node(name, p)
        return name

    def seg(self, name: str, n1: str, n2: str, w: float, h: float, net: str, **kw) -> Segment:
        if any(s.name == name for s in self.segments):
            raise ValueError(f"segment {name} defined twice")
        for n in (n1, n2):
            if n not in self.nodes:
                raise KeyError(f"segment {name}: node {n} not defined")
        if _norm(_sub(self.nodes[n1].p, self.nodes[n2].p)) < 1e-6:
            raise ValueError(f"segment {name} has zero length")
        s = Segment(name, n1, n2, float(w), float(h), net, **kw)
        self.segments.append(s)
        return s

    def path(self, prefix: str, points: list[Vec], w: float, h: float, net: str, first: str | None = None,
             last: str | None = None, **kw) -> list[str]:
        """A polyline of segments through ``points``; ``first`` and ``last`` name existing or new end
        nodes.  Returns the node names in order."""
        names = []
        for i, p in enumerate(points):
            if i == 0 and first:
                nm = self.node(first, p)
            elif i == len(points) - 1 and last:
                nm = self.node(last, p)
            else:
                nm = self.node(f"{prefix}_{i}", p)
            names.append(nm)
        for i in range(len(names) - 1):
            self.seg(f"{prefix}_s{i}", names[i], names[i + 1], w, h, net, **kw)
        return names

    def equiv(self, *names: str) -> None:
        self.equivs.append(tuple(names))

    def port(self, n1: str, n2: str, name: str) -> None:
        if any(p[2] == name for p in self.ports):
            raise ValueError(f"port {name} defined twice")
        self.ports.append((n1, n2, name))

    def solid(self, name, x, y, z, kind, what, label="", part="") -> Solid:
        s = Solid(name, tuple(x), tuple(y), tuple(z), kind, what, label, part)
        self.solids.append(s)
        return s

    def plane(self, pl: Plane) -> Plane:
        if pl.normal not in PLANE_AXES:
            raise ValueError(f"plane {pl.name}: normal {pl.normal!r} is not an axis")
        if any(p.name == pl.name for p in self.planes):
            raise ValueError(f"plane {pl.name} defined twice")
        self.planes.append(pl)
        return pl

    # ---------------------------------------------------------------------------------------------
    def ends(self, s: Segment) -> tuple[Vec, Vec]:
        return self.nodes[s.n1].p, self.nodes[s.n2].p

    def axis_of(self, s: Segment) -> str | None:
        """'x', 'y' or 'z' if the segment is parallel to that axis, else None."""
        d = _sub(*reversed(self.ends(s)))
        nz = [i for i in range(3) if abs(d[i]) > 1e-9]
        return "xyz"[nz[0]] if len(nz) == 1 else None

    def width_axis(self, s: Segment) -> str:
        """The axis along which an axis-aligned segment's width lies (FastHenry's default rule)."""
        a = self.axis_of(s)
        if s.wdir is not None:
            nz = [i for i in range(3) if abs(s.wdir[i]) > 1e-9]
            if len(nz) != 1:
                raise ValueError(f"segment {s.name}: width direction {s.wdir} is not along an axis")
            return "xyz"[nz[0]]
        return {"x": "y", "y": "x", "z": "x"}[a]

    def box_of(self, s: Segment):
        """The axis-aligned box ((x0, x1), (y0, y1), (z0, z1)) of an axis-aligned segment, or None."""
        a = self.axis_of(s)
        if a is None:
            return None
        p1, p2 = self.ends(s)
        wa = self.width_axis(s)
        ha = ({"x", "y", "z"} - {a, wa}).pop()
        iv = {}
        i = "xyz".index(a)
        iv[a] = (min(p1[i], p2[i]), max(p1[i], p2[i]))
        j = "xyz".index(wa)
        iv[wa] = (p1[j] - s.w / 2, p1[j] + s.w / 2)
        k = "xyz".index(ha)
        iv[ha] = (p1[k] - s.h / 2, p1[k] + s.h / 2)
        return iv["x"], iv["y"], iv["z"]

    def nets(self) -> list[str]:
        out = []
        for s in self.segments:
            if s.net not in out:
                out.append(s.net)
        for p in self.planes:
            if p.net not in out:
                out.append(p.net)
        return out

    def summary(self) -> str:
        kinds = {}
        for s in self.segments:
            kinds[s.kind] = kinds.get(s.kind, 0) + 1
        return (f"{self.name}: {len(self.nodes)} nodes, {len(self.segments)} segments "
                f"({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}), {len(self.planes)} planes, "
                f"{len(self.solids)} solids, {len(self.ports)} ports")
