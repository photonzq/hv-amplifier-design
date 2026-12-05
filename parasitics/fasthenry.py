"""Writing a Geometry as FastHenry input, running FastHenry2, and reading its impedance matrices.

What FastHenry solves
---------------------
FastHenry (M. Kamon, M. J. Tsuk and J. K. White, IEEE Trans. Microwave Theory Tech. 42(9), 1750
(1994)) computes the frequency-dependent impedance matrix Z(f) = R(f) + j 2 pi f L(f) between ports
of a network of conductors, magneto-quasi-statically: there are no capacitive currents, and the
conductors are cut lengthwise into filaments, each carrying a uniform current, so that the skin and
proximity effects come out of the solution.  The documents cited below are the FastHenry User's
Guide (version 3.0, 1996), installed with FastFieldSolvers' bundle as FastHenry_User_Guide.pdf,
cited by section, and the bundle's help on FastHenry2's automation interface.

How a Geometry becomes FastHenry's input (write_input)
------------------------------------------------------
1. Units are millimetres (.units mm, guide Section 1.3.3), so conductivities are written in S/mm,
   as geometry.py keeps them.
2. Nodes are named "N" followed by the geometry's node name with every character that is not a
   letter, a digit or "_" replaced by "_" (FastHenry's names begin with N for nodes, E for
   segments and G for planes, guide Sections 1.3.1, 1.3.2 and 1.3.9).  FastHenry reads names
   without regard to case (its output writes them in lower case), so the names must stay distinct
   when compared that way; the writer makes sure of it.  A comment line above each node and
   segment gives the geometry's own name: FastHenry accepts comments only as whole lines beginning
   with "*", and a comment after a statement on the same line stops it from reading the file.
3. Segments (guide Section 1.3.2): width w, height h, conductivity, and the filaments across the
   width and the height (nwinc, nhinc) with the ratio of adjacent filaments (rw, rh).  The width
   direction (wx, wy, wz) is written when the geometry gives one; otherwise FastHenry's rule
   applies, which geometry.Geometry.width_axis repeats.  Segments of the kinds 'term' and 'body',
   the current paths of the passive parts, are left out of a layout by default, so that the parts'
   pads end the traces and the parts are extracted on their own (part_geometry).
4. Filaments: the guide's rule of thumb (Section 2.4.2) is that the outermost filament should be
   about as wide as the skin depth delta = 1/sqrt(pi f mu0 sigma), with an odd number of
   filaments (Section 2.4.2: an even number cuts the middle, where the current changes least,
   into more pieces).  ``filaments`` chooses the count and the ratio for one dimension;
   ``policy`` applies it to every segment for a frequency and a refinement level.
5. Planes (guide Section 1.3.9): FastHenry lays a grid of nodes between three corners of the plane
   and joins neighbouring nodes by segments as wide as the node spacing, centred on the nodes.  The
   segments along an edge therefore overhang the corners by half a spacing.  ``plane_grid`` insets
   the corners by half a spacing, so that the segments fill the plate's real extent.  Holes are
   written as FastHenry's "hole rect" with the coordinates of the first and last nodes inside the
   hole, and "hole circle" with the hole's own centre and radius; FastHenry removes those nodes and
   every segment that touches them.  The conductor's opening is therefore the hole widened to the
   grid, within half a spacing on each side.  The thickness carries nhinc filaments with ratio rh.
6. Contacts: a segment cannot end on a plane's node (guide Section 1.3.2).  Each contact becomes a
   named plane node and an .equiv to the geometry's node, which is how the guide joins a segment to
   a plane.  FastHenry takes the grid node nearest to a named point, and a contact on a plate's
   centre line or halfway between two rows lies exactly between nodes, where that choice would be
   arbitrary.  The writer therefore picks the nearest node itself (the first of equal ones), writes
   the named point at that node's exact coordinates, and notes the shift in a comment.
7. Ports (guide Section 1.3.5): ".external n1 n2 name" places a voltage source between two nodes.
   A port across the two ends of an open path closes the loop through the ideal source, which has no
   geometry, so its impedance is the partial impedance of the path.  A port whose nodes have no
   conducting path between them carries no current and gives a matrix of NaN.
8. Frequencies (guide Section 1.3.6): .freq fmin fmax ndec, or a single frequency.

Running FastHenry2 (run)
------------------------
The Windows build installed with FastFieldSolvers' bundle takes no command-line arguments; it is
driven through its automation object "FastHenry2.Document" (help: FastHenry2 Automation
Overview), here from Python with pywin32.  Run() takes a command line as from a shell, with the
input file and FastHenry's options; "-S <suffix>" (guide Section 2.2.2) makes it write its
impedance matrices to Zc<suffix>.mat beside the input file.  IsRunning is polled until the run
ends, then Quit() closes the program.  The automation object is registered by the installer, so
no path to FastHenry2 is written here.

The methods without arguments (IsRunning, Quit, GetFrequencies ...) are reached through pywin32's
late binding, which calls them when the attribute is read; ``run`` therefore reads ``fh.Quit``
rather than calling it.

Reading the results (read_zc)
-----------------------------
Zc<suffix>.mat begins with one line per port, "Row k:  n1  to  n2, port name: name", and then
holds, for each frequency, a line "Impedance matrix for frequency = f n x n" followed by n rows of
n complex numbers (ohm), the real and imaginary parts written as "re +imj".  R = Re Z and
L = Im Z / (2 pi f).  The rows and columns follow the order of the .external lines.
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .geometry import Geometry, Plane, Segment

MU0 = 4e-7 * math.pi            # H/m
_NAME = re.compile(r"[^A-Za-z0-9_]")


# ------------------------------------------------------------------------------------------------
# skin depth and filaments
# ------------------------------------------------------------------------------------------------
def skin_depth(sigma: float, f: float) -> float:
    """Skin depth (mm) of a conductor of conductivity ``sigma`` (S/mm) at frequency f (Hz):
    delta = 1 / sqrt(pi f mu0 sigma), with sigma in S/m inside the root."""
    return 1e3 / math.sqrt(math.pi * f * MU0 * sigma * 1e3)


def filament_sum(n: int, r: float) -> float:
    """Total width, in units of the outermost filament, of n filaments (n odd) whose widths grow by
    the ratio r from each edge to the middle: 1, r, ..., r^(m-1), r^m, r^(m-1), ..., 1 with
    n = 2m + 1, which sums to 2 (r^m - 1)/(r - 1) + r^m.  For n = 5 and r = 2 this is
    1 + 2 + 4 + 2 + 1 = 10, the guide's example (Section 2.4.2)."""
    if n % 2 == 0:
        raise ValueError("an odd number of filaments is expected")
    m = n // 2
    if abs(r - 1.0) < 1e-12:
        return float(n)
    return 2.0 * (r ** m - 1.0) / (r - 1.0) + r ** m


def filaments(dim: float, delta: float, n_max: int, max_fil: float | None = 0.5) -> tuple[int, float]:
    """The odd number of filaments n <= n_max across a dimension ``dim`` and their ratio r, so that
    the outermost filament is no wider than ``delta`` (guide Section 2.4.2) and the middle one, the
    widest, no wider than ``max_fil`` (mm).

    Why the middle filament is limited: FastHenry's multipole algorithm sorts the filaments into
    cubes and expands the far interactions about the cubes' centres, which assumes filaments small
    against the cubes.  A plane on a fine grid makes the cubes small.  In check 2 a 2 mm trace cut
    into 7 filaments with the ratio 6 had a middle filament 1.43 mm wide, and over a plane at
    0.25 mm spacing its L' came out 2.2 % high and one of its resistances 21 % high; 15 filaments
    with the ratio 2 (middle 0.67 mm) gave L' within 0.1 % of the closed form.  With the ratio 2 the
    middle filament is about a third of the width whatever n is, so a smaller middle needs a ratio
    below 2.

    The rule: one filament if dim <= 2 delta (the current is nearly uniform across two skin depths);
    otherwise the fewest odd n with a ratio r in [1.2, 2] (preferring the largest) that meets both
    limits; if none within n_max does, n_max filaments with the largest r whose middle filament
    meets max_fil, which gives the finest edge that limit allows."""
    if dim <= 2.0 * delta or n_max < 3:
        return 1, 2.0
    n_max = n_max if n_max % 2 else n_max - 1
    rs = [2.0 - 0.05 * k for k in range(17)]                 # 2.0 down to 1.2
    cap = max_fil if max_fil is not None else math.inf

    def middle(n, r):
        return dim * r ** (n // 2) / filament_sum(n, r)

    for n in range(3, n_max + 1, 2):
        for r in rs:
            if dim / filament_sum(n, r) <= delta and middle(n, r) <= cap:
                return n, r
    for r in rs:
        if middle(n_max, r) <= cap:
            return n_max, r
    return n_max, rs[-1]


@dataclass(frozen=True)
class Filaments:
    nw: int = 1
    rw: float = 2.0
    nh: int = 1
    rh: float = 2.0


LEVELS = {1: (7, 4.0), 2: (13, 2.0), 3: (25, 1.0)}   # level -> (n_max, outermost filament / skin depth)


def policy(f: float, level: int, keep_uniform=("via",), max_fil: float | None = 0.5) -> callable:
    """A filament rule for every segment at frequency f.  Level 0 gives one filament (uniform
    current, as at DC); levels 1, 2 and 3 allow at most 7, 13 and 25 filaments across each
    dimension, with the outermost no wider than 4, 2 and 1 skin depths and none wider than
    ``max_fil`` (``filaments``).  Segments of the kinds in ``keep_uniform`` keep one filament: a
    via is a square whose partial inductance equals that of the plated barrel when its current is
    uniform (geometry.py), and filaments would move the current to the square's own surface, which
    the barrel does not have."""
    if level:
        n_max, fac = LEVELS[level]

    def rule(s: Segment) -> Filaments:
        if level == 0 or s.kind in keep_uniform:
            return Filaments()
        d = skin_depth(s.sigma, f) * fac
        nw, rw = filaments(s.w, d, n_max, max_fil)
        nh, rh = filaments(s.h, d, n_max, max_fil)
        return Filaments(nw, rw, nh, rh)

    return rule


# ------------------------------------------------------------------------------------------------
# planes
# ------------------------------------------------------------------------------------------------
def plane_grid(pl: Plane) -> dict:
    """FastHenry's node grid for a plane (module docstring, step 5).

    Along u the plate's extent u1 - u0 is cut into k = max(2, round((u1 - u0)/pitch)) strips of
    width du = (u1 - u0)/k, and a node sits at the middle of each strip, so the nodes run from
    u0 + du/2 to u1 - du/2 and seg1 = k - 1 segments join them; likewise along v.  A node is removed
    if it lies strictly inside a rectangular hole or a round one.  Returns the node coordinates
    ``us`` and ``vs``, the spacings, seg1 and seg2, and the boolean mask ``removed`` (index [i, j]
    for us[i], vs[j])."""
    out = {}
    for key, (a0, a1) in (("u", pl.u), ("v", pl.v)):
        k = max(2, int(round((a1 - a0) / pl.pitch)))
        d = (a1 - a0) / k
        out[key + "s"] = a0 + d / 2 + d * np.arange(k)
        out["d" + key] = d
    us, vs = out["us"], out["vs"]
    U, V = np.meshgrid(us, vs, indexing="ij")
    removed = np.zeros(U.shape, dtype=bool)
    for h in pl.holes:
        if h[0] == "rect":
            (a0, a1), (b0, b1) = h[1], h[2]
            removed |= (U > a0) & (U < a1) & (V > b0) & (V < b1)
        elif h[0] == "circle":
            (uc, vc), r = h[1], h[2]
            removed |= (U - uc) ** 2 + (V - vc) ** 2 < r * r
        else:
            raise ValueError(f"plane {pl.name}: unknown hole type {h[0]!r}")
    out.update(seg1=len(us) - 1, seg2=len(vs) - 1, removed=removed)
    return out


def plane_segments(pl: Plane) -> list:
    """The grid segments of a plane as pairs of (u, v) points, without those touching a removed
    node, for the drawings (views.py)."""
    gr = plane_grid(pl)
    us, vs, rem = gr["us"], gr["vs"], gr["removed"]
    out = []
    for i in range(len(us)):
        for j in range(len(vs)):
            if rem[i, j]:
                continue
            if i + 1 < len(us) and not rem[i + 1, j]:
                out.append(((us[i], vs[j]), (us[i + 1], vs[j])))
            if j + 1 < len(vs) and not rem[i, j + 1]:
                out.append(((us[i], vs[j]), (us[i], vs[j + 1])))
    return out


# ------------------------------------------------------------------------------------------------
# writing
# ------------------------------------------------------------------------------------------------
def _fmt(x: float) -> str:
    return f"{x:.9g}"


class _Names:
    """FastHenry names for the geometry's names, distinct without regard to case."""

    def __init__(self, prefix: str):
        self.prefix = prefix
        self.map: dict[str, str] = {}
        self.seen: set[str] = set()

    def __call__(self, name: str) -> str:
        if name in self.map:
            return self.map[name]
        base = self.prefix + _NAME.sub("_", name)
        s, k = base, 2
        while s.lower() in self.seen:
            s, k = f"{base}_{k}", k + 1
        self.seen.add(s.lower())
        self.map[name] = s
        return s


def write_input(g: Geometry, path, freqs, ports=None, exclude_kinds=("term", "body"), rule=None,
                planes=None, title: str = "") -> dict:
    """Write ``g`` as a FastHenry input file at ``path`` (module docstring).

    freqs   (fmin, fmax, ndec) or one frequency (Hz)
    ports   [(node1, node2, name), ...]; default: the geometry's own ports
    exclude_kinds   segment kinds left out
    rule    callable Segment -> Filaments; default: each segment's own nw, nh with ratio 2
    planes  names of the planes to include; default: all
    Returns a record of what was written: the counts, the port names in order, the name maps."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    nn, sn, gn = _Names("N"), _Names("E"), _Names("G")
    ports = list(g.ports if ports is None else ports)
    if not ports:
        raise ValueError("no ports: FastHenry needs at least one .external")
    segs = [s for s in g.segments if s.kind not in exclude_kinds]
    pls = [p for p in g.planes if planes is None or p.name in planes]
    used = set()
    for s in segs:
        used.update((s.n1, s.n2))
    for p in pls:
        used.update(p.contacts)
    for a, b, _ in ports:
        for n in (a, b):
            if n not in used and n not in g.nodes:
                raise KeyError(f"port node {n} is not in the geometry")
            used.add(n)
    for eq in g.equivs:
        used.update(n for n in eq if n in g.nodes)
    if isinstance(freqs, (int, float)):
        fmin = fmax = float(freqs)
        ndec = 1
    else:
        fmin, fmax, ndec = freqs
    lines = [f"* {title or g.name}", "* written by parasitics/fasthenry.py; lengths in mm, conductivities in S/mm",
             ".units mm", ""]
    lines.append("* nodes: a comment line gives the geometry's name where it differs")
    for name in g.nodes:
        if name not in used:
            continue
        p = g.nodes[name].p
        if nn(name) != "N" + name:
            lines.append(f"* {name}")
        lines.append(f"{nn(name)} x={_fmt(p[0])} y={_fmt(p[1])} z={_fmt(p[2])}")
    lines.append("")
    lines.append("* segments: a comment line gives each segment's name, kind and net")
    n_fil = 0
    rule = rule or (lambda s: Filaments(s.nw, 2.0, s.nh, 2.0))
    for s in segs:
        fl = rule(s)
        n_fil += fl.nw * fl.nh
        txt = (f"{sn(s.name)} {nn(s.n1)} {nn(s.n2)} w={_fmt(s.w)} h={_fmt(s.h)} sigma={_fmt(s.sigma)} "
               f"nwinc={fl.nw} nhinc={fl.nh} rw={_fmt(fl.rw)} rh={_fmt(fl.rh)}")
        if s.wdir is not None:
            txt += f" wx={_fmt(s.wdir[0])} wy={_fmt(s.wdir[1])} wz={_fmt(s.wdir[2])}"
        lines.append(f"* {s.name}: {s.kind}, net {s.net}")
        lines.append(txt)
    lines.append("")
    plane_info = []
    for p in pls:
        gr = plane_grid(p)
        us, vs, rem = gr["us"], gr["vs"], gr["removed"]
        c1, c2, c3 = p.point(us[0], vs[0]), p.point(us[-1], vs[0]), p.point(us[-1], vs[-1])
        lines.append(f"* plane {p.name} ({p.kind}, net {p.net}): normal {p.normal} at {p.at:g} mm, "
                     f"{len(us)} x {len(vs)} nodes, spacing {gr['du']:.4g} x {gr['dv']:.4g} mm")
        lines.append(f"{gn(p.name)} x1={_fmt(c1[0])} y1={_fmt(c1[1])} z1={_fmt(c1[2])} "
                     f"x2={_fmt(c2[0])} y2={_fmt(c2[1])} z2={_fmt(c2[2])} "
                     f"x3={_fmt(c3[0])} y3={_fmt(c3[1])} z3={_fmt(c3[2])}")
        lines.append(f"+ thick={_fmt(p.thick)} seg1={gr['seg1']} seg2={gr['seg2']} sigma={_fmt(p.sigma)} "
                     f"nhinc={p.nhinc} rh={_fmt(p.rh)}")
        equivs, notes = [], []
        for node, (cu, cv) in p.contacts.items():
            i = int(np.argmin(np.abs(us - cu)))
            j = int(np.argmin(np.abs(vs - cv)))
            if rem[i, j]:
                raise ValueError(f"plane {p.name}: contact {node} falls on a node removed by a hole")
            q = p.point(us[i], vs[j])
            pn = nn(f"{p.name}:{node}")
            lines.append(f"+ {pn} ({_fmt(q[0])},{_fmt(q[1])},{_fmt(q[2])})")
            equivs.append(f".equiv {nn(node)} {pn}")
            shift = math.hypot(us[i] - cu, vs[j] - cv)
            if shift > 1e-9:
                notes.append(f"* contact {node} joins the grid node {shift:.4g} mm from its point")
        for h in p.holes:
            if h[0] == "rect":
                (a0, a1), (b0, b1) = h[1], h[2]
                iu = np.nonzero((us > a0) & (us < a1))[0]
                jv = np.nonzero((vs > b0) & (vs < b1))[0]
                if len(iu) == 0 or len(jv) == 0:
                    notes.append(f"* the hole {h[1]} x {h[2]} contains no node at this spacing")
                    continue
                q1, q2 = p.point(us[iu[0]], vs[jv[0]]), p.point(us[iu[-1]], vs[jv[-1]])
                lines.append(f"+ hole rect ({_fmt(q1[0])},{_fmt(q1[1])},{_fmt(q1[2])},"
                             f"{_fmt(q2[0])},{_fmt(q2[1])},{_fmt(q2[2])})")
            else:
                (cu, cv), r = h[1], h[2]
                q = p.point(cu, cv)
                lines.append(f"+ hole circle ({_fmt(q[0])},{_fmt(q[1])},{_fmt(q[2])},{_fmt(r)})")
        lines.extend(equivs)
        lines.extend(notes)             # after the statement: a comment between "+" lines could end it
        lines.append("")
        n_nodes = int((~rem).sum())
        plane_info.append(dict(name=p.name, nodes=n_nodes, spacing=(gr["du"], gr["dv"]), nhinc=p.nhinc))
        n_fil += p.nhinc * (2 * n_nodes)          # about two segments per node
    for eq in g.equivs:
        names = [nn(n) for n in eq if n in used]
        if len(names) > 1:
            lines.append(".equiv " + " ".join(names))
    lines.append("")
    lines.append("* ports")
    pnames = []
    for a, b, name in ports:
        pname = _NAME.sub("_", name)
        pnames.append(pname)
        lines.append(f".external {nn(a)} {nn(b)} {pname}")
    lines.append(f".freq fmin={_fmt(fmin)} fmax={_fmt(fmax)} ndec={_fmt(ndec)}")
    lines.append(".end")
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    return dict(file=str(path.name), segments=len(segs), planes=plane_info, filaments_estimate=n_fil,
                ports=pnames, nodes=nn.map, freq=(fmin, fmax, ndec))


# ------------------------------------------------------------------------------------------------
# running and reading
# ------------------------------------------------------------------------------------------------
def _lower_priority(name: str = "FastHenry2.exe") -> None:
    """Run FastHenry2 below normal priority if psutil is available, since the workstation may be in
    use; nothing happens otherwise."""
    try:
        import psutil
    except ImportError:
        return
    for proc in psutil.process_iter(["name"]):
        try:
            if (proc.info["name"] or "").lower() == name.lower():
                proc.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass


def run(inp, options=(), timeout: float = 3600.0, poll: float = 0.2) -> dict:
    """Run FastHenry2 on the input file ``inp`` through its automation object (module docstring)
    and return the path of the impedance file and the run time."""
    import win32com.client
    inp = Path(inp).resolve()
    suffix = "_" + _NAME.sub("_", inp.stem)
    zc = inp.parent / f"Zc{suffix}.mat"
    if zc.exists():
        zc.unlink()
    fh = win32com.client.Dispatch("FastHenry2.Document")
    t0 = time.perf_counter()
    try:
        cmd = f'"{inp}" -S {suffix} ' + " ".join(options)
        if not fh.Run(cmd.strip()):
            raise RuntimeError("FastHenry2 did not start a run")
        _lower_priority()
        while fh.IsRunning:
            if time.perf_counter() - t0 > timeout:
                fh.Stop()
                raise TimeoutError(f"{inp.name}: no result within {timeout:g} s")
            time.sleep(poll)
    finally:
        try:
            fh.Quit                     # late binding calls the method on reading (module docstring)
        except Exception:
            pass
    dt = time.perf_counter() - t0
    if not zc.exists():
        raise FileNotFoundError(f"{inp.name}: FastHenry2 wrote no {zc.name}")
    return dict(zc=zc, seconds=dt)


_ROW = re.compile(r"Row\s+(\d+):\s+(\S+)\s+to\s+(\S+),\s+port name:\s+(\S+)")
_BLOCK = re.compile(r"Impedance matrix for frequency\s*=\s*([0-9.eE+-]+)\s+(\d+)\s*x\s*(\d+)")
_COMPLEX = re.compile(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*([-+]\s*(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*j")


def read_zc(path) -> dict:
    """The impedance matrices of a Zc file (module docstring): frequencies (Hz), Z (complex,
    shape (frequencies, n, n)), R = Re Z (ohm) and L = Im Z / (2 pi f) (H)."""
    text = Path(path).read_text(encoding="ascii", errors="replace")
    blocks = list(_BLOCK.finditer(text))
    if not blocks:
        raise ValueError(f"{path}: no impedance matrix found")
    freqs, mats = [], []
    for k, m in enumerate(blocks):
        f, n = float(m.group(1)), int(m.group(2))
        end = blocks[k + 1].start() if k + 1 < len(blocks) else len(text)
        vals = [complex(float(a), float(b.replace(" ", ""))) for a, b in _COMPLEX.findall(text[m.end():end])]
        if len(vals) < n * n:
            raise ValueError(f"{path}: matrix at {f:g} Hz has {len(vals)} entries, expected {n * n}")
        freqs.append(f)
        mats.append(np.array(vals[:n * n]).reshape(n, n))
    Z = np.array(mats)
    fr = np.array(freqs)
    ports = [m.group(4) for m in _ROW.finditer(text[:blocks[0].start()])]
    return dict(f=fr, Z=Z, R=Z.real, L=Z.imag / (2 * np.pi * fr[:, None, None]), ports=ports)


def solve(g: Geometry, folder, stem: str, freqs, ports=None, options=(), **kw) -> dict:
    """write_input, run and read_zc in one call; returns the written record, the run time and the
    matrices."""
    folder = Path(folder)
    rec = write_input(g, folder / f"{stem}.inp", freqs, ports=ports, **kw)
    r = run(folder / f"{stem}.inp", options=options)
    res = read_zc(r["zc"])
    rec.update(seconds=r["seconds"], zc=str(Path(r["zc"]).name))
    return dict(record=rec, **res)


# ------------------------------------------------------------------------------------------------
# a part on its own
# ------------------------------------------------------------------------------------------------
def part_geometry(g: Geometry, ref: str) -> Geometry:
    """The segments of the part ``ref`` alone (its pads' paths, terminations and body, kinds 'term'
    and 'body'), with a port between its two pad centres, so that the mounted part's own partial
    inductance can be extracted apart from the layout (packages.chip).  The pads' centres are the
    nodes '<ref>.1' and '<ref>.2'; the port closes the path through FastHenry's ideal source."""
    out = Geometry(f"{ref} alone")
    segs = [s for s in g.segments if s.part == ref and s.kind in ("term", "body")]
    if not segs:
        raise KeyError(f"no current path of part {ref}")
    for s in segs:
        for n in (s.n1, s.n2):
            out.node(n, g.nodes[n].p)
        out.segments.append(s)
    out.port(f"{ref}.1", f"{ref}.2", ref)
    return out
