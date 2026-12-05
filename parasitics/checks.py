"""Checks of the tool chain (layout_parasitics_plan.md, Section 6), each run on its own.

Every check builds a small geometry with the package's own writers, runs the solver, and prints for
each quantity the computed value, the reference, the relative error and the tolerance, with the
source of the reference.  Nothing here is a test suite: a check that fails says so in its output
and in its record, and the record is kept either way.  The records go to
sim/parasitics/checks/<check>/ (solver inputs and outputs) and sim/parasitics/checks/<check>.json.

Several checks take quantities per unit length from two lengths, l1 and l2, of the same structure:
(Z(l2) - Z(l1)) / (l2 - l1).  The ends of both structures are the same (the same port, the same
connection to the return), so their contribution cancels in the difference, and what is left is
the uniform line in the middle, which the closed forms describe.

The references
--------------
* Exact partial inductances of straight conductors with uniform current (Neumann's formula
  averaged over a rectangle, a disc or a thin tube) and Hammerstad and Jensen's microstrip
  formulas: formulas.py, where each is derived or cited.
* The surface impedance of a good conductor, Z_s = (1 + j)/(sigma delta), makes the internal
  reactance equal to the resistance once the skin depth is small, so the external inductance of a
  line, the inductance of perfect conductors that the closed forms give, is L'_ext = (X' - R')/omega.
* Wheeler's incremental-inductance rule (H. A. Wheeler, "Formulas for the skin effect", Proc. IRE
  30, 412 (1942)): R = (R_s/mu0) dL/dn, where dL/dn is the change of the external inductance when
  every surface recedes by dn and R_s = 1/(sigma delta).  For an isolated straight conductor whose
  cross-section scales with a side a, L = (mu0 l/2pi)[ln(2l/(kappa a)) - 1] with kappa a the
  geometric mean distance of the high-frequency current, and a recession dn shortens a by 2 dn, so
  dL/dn = (mu0 l/2pi)(2/a) and R' = R_s/(pi a), whatever kappa is.  For a round wire of diameter a
  this is the familiar R_s/(pi a); for a square bar of side a it is 4/pi times the value for a
  current spread evenly over the perimeter, the crowding at the corners.
* Capacitance: an isolated sphere 4 pi eps0 a; a conducting sphere of radius a inside a concentric
  dielectric shell to radius b (Gauss's law in the two media), 4 pi eps0 / [(1/a - 1/b)/eps_r + 1/b];
  the cube of side a 0.6606781 x 4 pi eps0 a: J. Helsing and K. Perfekt, arXiv:1203.5997 (2012), give
  0.66067815 by boundary integral equations and C.-O. Hwang, M. Mascagni and T. Won, Math. Comput.
  Simul. 80, 1089 (2010), 0.66067813 by random walks, both as listed in arXiv:2505.13148 (Table 1).
* The note's own estimates, Eqs. (58), (59) and (68) of HV_piezo_amplifier.md, Section 5.14, and the
  image result of layout_parasitics_plan.md, Section 12, M' = (mu0/2pi) ln(1 + b^2/4d^2).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

from . import fastcap as FC
from . import fasthenry as FH
from . import panels as P
from .formulas import C0, MU0_2PI, l_disc, l_rect, l_tube, microstrip
from .geometry import SIGMA_CU, Geometry, Plane, square_for_tube, square_for_wire
from .packages import TO220, Board, to220_transistor

EPS0 = 8.8541878128e-12          # F/m
H_BOARD = 1.53                   # mm, dielectric of the reference board (packages.Board)
T_CU = 0.035
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sim" / "parasitics" / "checks"


# ================================================================================================
# reporting
# ================================================================================================
def row(label: str, value: float, ref: float, unit: str, tol: float | None, source: str) -> dict:
    """Print one line (value, reference, error, tolerance, verdict) and return it as a record.
    ``tol`` is a relative tolerance; None marks a comparison that is reported, not judged."""
    err = (value - ref) / ref if ref else math.nan
    verdict = "reported" if tol is None else ("pass" if abs(err) <= tol else "FAIL")
    tol_txt = "-" if tol is None else f"{100 * tol:.2g} %"
    print(f"  {label}: {value:.5g} {unit}; reference {ref:.5g} {unit} ({source}); error {100 * err:+.3f} %; "
          f"tolerance {tol_txt}; {verdict}")
    return dict(label=label, value=value, reference=ref, unit=unit, error=err, tolerance=tol, verdict=verdict,
                source=source)


def save(name: str, rec: dict) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.json"
    p.write_text(json.dumps(rec, indent=1, default=float), encoding="utf-8", newline="\n")
    return p


# ================================================================================================
# closed forms
# ================================================================================================












def eq59(l: float, a: float) -> float:
    """The note's Eq. (59), L = (mu0 l/2pi)(ln(2l/a) - 1), nH."""
    return MU0_2PI * l * (math.log(2 * l / a) - 1)


def eq58(h: float, w: float) -> float:
    """The note's Eq. (58), L' = (mu0/2pi) arccosh(h/a) with a = w/4, nH/mm."""
    return MU0_2PI * math.acosh(h / (w / 4))


def eq68(h: float, s: float) -> float:
    """The note's Eq. (68), M' = (mu0/4pi) ln[1 + (2h/s)^2], nH/mm."""
    return 0.5 * MU0_2PI * math.log(1 + (2 * h / s) ** 2)


def image_pair(b: float, d: float) -> float:
    """layout_parasitics_plan.md, Section 12: M' = (mu0/2pi) ln(1 + b^2/4d^2), nH/mm."""
    return MU0_2PI * math.log(1 + b * b / (4 * d * d))











# ================================================================================================
# helpers
# ================================================================================================
def _per_length(v1, v2, l1, l2):
    return (v2 - v1) / (l2 - l1)


def _ftag(f: float) -> str:
    """A frequency for file names, in MHz, without '+' or '.' (e.g. 0p001MHz, 300MHz)."""
    return f"{f / 1e6:g}".replace(".", "p").replace("+", "") + "MHz"


def plane_extent(l: float, pitch: float, plane_w: float, margin: float = 3.0) -> tuple:
    """The plate under a trace of length l (from x = 0 to l, centred on y = 0): it reaches m beyond
    each end, with m a whole number of pitches plus a half, and is W wide, an odd number of pitches.
    With fasthenry.plane_grid's half-spacing inset this puts nodes at x = 0, x = l and y = 0, where
    the contacts and the trace's centre line are.  Returns ((x0, x1), (y0, y1))."""
    m = (int(round(margin / pitch)) + 0.5) * pitch
    W = _aligned(plane_w, pitch, odd=True)
    return (-m, l + m), (-W / 2, W / 2)


def _aligned(extent0: float, pitch: float, odd: bool) -> float:
    """An extent that is a whole number of pitches (odd if asked, so that the middle is a node)."""
    n = max(1, int(round(extent0 / pitch)))
    if odd and n % 2 == 0:
        n += 1
    return n * pitch


def _fh_run(g: Geometry, folder: Path, stem: str, f: float, rule, **kw) -> dict:
    res = FH.solve(g, folder, stem, f, rule=rule, **kw)
    return res


def trace_over_plane(l: float, w: float, pitch: float, plane_w: float, image: bool = False,
                     h: float = H_BOARD, t: float = T_CU, nhinc_plane: int = 3, margin: float = 3.0) -> Geometry:
    """A trace of width w and length l on the top copper over a plane of the bottom copper, h below
    (the reference board), returning through a via at its far end; the port lies between the trace's
    near end and the plane below it.  The plane's extents are whole numbers of pitches arranged so
    that both contacts and the trace's centre line fall on nodes.  With ``image`` the plane is
    replaced by the trace's mirror image in the plane's upper face, carrying the return current:
    the exact high-frequency equivalent of a perfect infinite plane, used to separate the trace's
    own discretisation from the plane's."""
    g = Geometry(f"trace {w} mm x {l} mm over a plane, pitch {pitch} mm")
    zt, zp = t / 2, -h - t / 2
    g.node("a", (0.0, 0.0, zt))
    g.node("b", (l, 0.0, zt))
    g.seg("trace", "a", "b", w, t, "sig", kind="trace")
    if image:
        zi = -2 * h - t / 2
        g.node("ai", (0.0, 0.0, zi))
        g.node("bi", (l, 0.0, zi))
        g.seg("image", "ai", "bi", w, t, "ret", kind="trace")
        s, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H_BOARD + T_CU)
        g.seg("end", "b", "bi", s, s, "sig", sigma=sig, kind="via")
        g.port("a", "ai", "line")
        return g
    xs, ys = plane_extent(l, pitch, plane_w, margin)
    g.node("ret", (0.0, 0.0, zp))
    g.node("via_b", (l, 0.0, zp))
    s, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H_BOARD + T_CU)
    g.seg("via", "b", "via_b", s, s, "sig", sigma=sig, kind="via")
    g.plane(Plane("gnd", "z", zp, xs, ys, t, pitch, net="gnd", nhinc=nhinc_plane, rh=2.0,
                  contacts={"ret": (0.0, 0.0), "via_b": (l, 0.0)}))
    g.port("a", "ret", "line")
    return g


# ================================================================================================
# check 1: straight conductors with no return nearby
# ================================================================================================
def check1() -> dict:
    """FastHenry's partial self-inductance of single straight conductors with uniform current (one
    filament, 1 kHz), against the exact means of Neumann's formula; then the note's Eq. (59)."""
    print("Check 1: straight conductors with no return nearby (FastHenry, one filament, 1 kHz)")
    folder = OUT / "check1"
    rows, extra = [], []
    rule = lambda s: FH.Filaments()
    f = 1e3

    def single(stem, l, w, h, sigma=SIGMA_CU):
        g = Geometry(stem)
        g.node("a", (0, 0, 0))
        g.node("b", (l, 0, 0))
        g.seg("c", "a", "b", w, h, "n", sigma=sigma)
        g.port("a", "b", "p")
        res = _fh_run(g, folder, stem, f, rule)
        return float(res["L"][0, 0, 0] * 1e9), float(res["R"][0, 0, 0])

    # (a) the TO-220's lead, 0.80 x 0.49 mm, 10 mm long
    L, R = single("bar_10mm", 10.0, 0.80, 0.49)
    rows.append(row("1a lead bar 0.80 x 0.49 mm, 10 mm, L", L, l_rect(10.0, 0.80, 0.49), "nH", 0.003,
                    "mean of Neumann's formula over the rectangle"))
    rows.append(row("1a lead bar 0.80 x 0.49 mm, 10 mm, R", R * 1e3, 10.0 / (SIGMA_CU * 0.80 * 0.49) * 1e3, "mOhm",
                    1e-4, "l/(sigma w t)"))
    # (b) round wire of radius 0.25 mm (Table 25's case) as the square of geometry.square_for_wire
    for l in (10.0, 20.0):
        s, sig = square_for_wire(0.5, SIGMA_CU)
        L, _ = single(f"wire_{l:g}mm", l, s, s, sig)
        rows.append(row(f"1b wire a = 0.25 mm as a {s:.4f} mm square, {l:g} mm, L", L, l_disc(l, 0.25), "nH", 0.005,
                        "mean of Neumann's formula over the disc"))
    # (c) the via barrel (0.65 mm, 25 um wall) over the board's 1.565 mm, as geometry.square_for_tube
    s, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H_BOARD + T_CU)
    lv = H_BOARD + T_CU
    L, _ = single("via", lv, s, s, sig)
    rows.append(row(f"1c via barrel 0.65 mm as a {s:.4f} mm square, {lv:g} mm, L", L, l_tube(lv, 0.325 - 0.0125),
                    "nH", 0.002, "mean of Neumann's formula over the tube"))
    s_gmd = 0.5 * (0.65 - 0.025) / 0.44705
    extra.append(row(f"1c the GMD rule alone (square {s_gmd:.4f} mm), {lv:g} mm", l_rect(lv, s_gmd, s_gmd),
                     l_tube(lv, 0.325 - 0.0125), "nH", None, "mean over the tube"))
    # (d) the note's Eq. (59) against the exact values (reported)
    for l in (10.0, 20.0):
        e59 = eq59(l, 0.25)
        extra.append(row(f"1d Eq. (59), a = 0.25 mm, {l:g} mm, against the solid wire (uniform current)", e59,
                         l_disc(l, 0.25), "nH", None, "mean over the disc"))
        extra.append(row(f"1d Eq. (59), a = 0.25 mm, {l:g} mm, against the thin tube (high-frequency limit)", e59,
                         l_tube(l, 0.25), "nH", None, "mean over the tube"))
    rec = dict(check=1, title="straight conductors with no return nearby", rows=rows, reported=extra)
    save("check1", rec)
    return rec


# ================================================================================================
# check 2: a trace over a plane
# ================================================================================================
def check2(widths=(0.5, 1.0, 2.0), pitches=(1.5, 1.0, 0.5, 0.25), f: float = 3e8, level: int = 3,
           plane_w: float = 21.0, lengths=(10.0, 20.0)) -> dict:
    """FastHenry's inductance per unit length of a trace over the board's plane, from two lengths,
    at 300 MHz with filaments (level ``level``), for a series of plane spacings and for the image
    control, against Hammerstad and Jensen (as L'_ext, module docstring) and the note's Eq. (58)."""
    print(f"Check 2: trace over a plane (FastHenry, {f:.3g} Hz, filament level {level}, plane {plane_w} mm wide)")
    folder = OUT / "check2"
    rule = FH.policy(f, level)
    w_ = 2 * math.pi * f
    l1, l2 = lengths
    rows, series = [], []
    for w in widths:
        ms = microstrip(w, T_CU, H_BOARD)
        res = {}
        for tag, kw in [("image", dict(image=True))] + [(f"p{p:g}", dict(pitch=p)) for p in pitches]:
            Z = []
            t0 = time.perf_counter()
            for l in (l1, l2):
                g = trace_over_plane(l, w, kw.get("pitch", 1.0), plane_w, image=kw.get("image", False))
                r = _fh_run(g, folder, f"w{w:g}_{tag}_l{l:g}", f, rule)
                Z.append(complex(r["Z"][0, 0, 0]))
            zp = _per_length(Z[0], Z[1], l1, l2)
            if tag == "image":
                zp = zp / 2                      # the pair's loop is twice the line over its image plane
            Lp = zp.imag / w_ * 1e9
            Lext = (zp.imag - zp.real) / w_ * 1e9
            res[tag] = dict(L=Lp, L_ext=Lext, R=zp.real, seconds=time.perf_counter() - t0)
            series.append(dict(width=w, case=tag, **res[tag]))
            print(f"    w = {w} mm, {tag}: L' = {Lp:.5f} nH/mm, L'_ext = {Lext:.5f} nH/mm, R' = {1e3 * zp.real:.4f} "
                  f"mOhm/mm ({res[tag]['seconds']:.1f} s)")
        rows.append(row(f"2 w = {w} mm, image control, L'_ext", res["image"]["L_ext"], ms["L"], "nH/mm", 0.01,
                        "Hammerstad-Jensen, t = 35 um"))
        best = res[f"p{min(pitches):g}"]
        rows.append(row(f"2 w = {w} mm, plane at {min(pitches):g} mm spacing, L'_ext", best["L_ext"], ms["L"], "nH/mm",
                        0.02, "Hammerstad-Jensen, t = 35 um"))
        rows.append(row(f"2 w = {w} mm, layout's pour spacing 1.5 mm, L'_ext", res["p1.5"]["L_ext"], ms["L"], "nH/mm",
                        None, "Hammerstad-Jensen, t = 35 um"))
        rows.append(row(f"2 w = {w} mm, Eq. (58) with h = 1.53 mm, against the plane at {min(pitches):g} mm", eq58(H_BOARD, w),
                        best["L"], "nH/mm", None, "FastHenry L' at 300 MHz"))
    rec = dict(check=2, title="trace over a plane", f=f, level=level, plane_width=plane_w, lengths=lengths,
               rows=rows, series=series)
    save("check2", rec)
    return rec


# ================================================================================================
# check 3: two parallel traces over a plane
# ================================================================================================
def image_loops_mutual(l1: float, l2: float, s: float, w: float, hh: float, n: int = 8) -> float:
    """The exact mutual inductance per unit length of check 3's image control, from the lengths l1
    and l2: two loops, each a trace and its image 2 hh below it, s apart, with the same ends.  The
    end segments (vertical) and the ports are the same at both lengths, and perpendicular filaments
    have no mutual inductance (Neumann: dl . dl' = 0), so the difference of the loops' mutual
    inductance is 2 [dM(s) - dM(sqrt(s^2 + 4 hh^2))], dM(d) = M(l2, d) - M(l1, d), each averaged over
    the two strips' widths (Gauss-Legendre in the lateral offsets u1, u2, uniform current across
    each strip).  The two traces over the plane have half of it (as for the self term in check 2)."""
    from numpy.polynomial.legendre import leggauss
    from .formulas import m_filaments
    xg, wg = leggauss(n)
    u = 0.5 * w * xg
    wt = 0.5 * wg
    acc = 0.0
    for u1, w1 in zip(u, wt):
        for u2, w2 in zip(u, wt):
            dy = s + u1 - u2
            d_im = math.hypot(dy, 2 * hh)
            dm = (m_filaments(l2, dy) - m_filaments(l1, dy)) - (m_filaments(l2, d_im) - m_filaments(l1, d_im))
            acc += w1 * w2 * dm
    return 2 * acc / (l2 - l1) / 2


def check3(spacings=(5.0, 10.0), w: float = 0.8, f: float = 3e8, level: int = 3, lengths=(10.0, 20.0),
           near_s: float = 2.0, near_lengths=(20.0, 40.0), near_pitches=(1.0, 0.5), side: float = 20.0) -> dict:
    """Mutual inductance of two parallel traces over the plane, from two lengths.

    (a) FastHenry's mutual inductance itself: the image control (each trace returning through its
        mirror image in the plane's upper face, the exact equivalent of a perfect infinite plane),
        solved by LU decomposition, against the exact Neumann value for the same finite geometry
        (image_loops_mutual).  The default multipole products give a matrix whose two off-diagonal
        terms differ by up to 5 % for so small a coupling; LU gives it exactly.
    (b) The plane's mutual inductance: traces 2 mm apart and 20 and 40 mm long over a plate reaching
        ``side`` beside them, against the image control at the same lengths.  At this spacing the
        coupling is set by the return current within a few millimetres of the traces, which the
        plate holds whole; at 5 and 10 mm it depends on the tail of the return current (falling as
        1/y^2 across the plane), and so on how far the plate reaches (10 mm beside them gave
        0.0094 nH/mm at s = 10 mm, 20 mm gave 0.0089, the infinite plane 0.0075).
    (c) Reported: the note's Eq. (68), the infinite-line limit of the image result, against the image
        control at s = 5 and 10 mm with 10 and 20 mm lines, which are as long as their spacing, and
        against the exact infinite-line value for strips of width w."""
    print(f"Check 3: two parallel traces over a plane (FastHenry, {f:.3g} Hz, level {level})")
    folder = OUT / "check3"
    rule = FH.policy(f, level)
    w_ = 2 * math.pi * f
    zt, zp = T_CU / 2, -H_BOARD - T_CU / 2
    zi = -2 * H_BOARD - T_CU / 2
    hh = H_BOARD + T_CU / 2              # from the traces' middle to the plane's upper face
    rows, series = [], []

    def build(s, l, p):
        g = Geometry(f"two traces {s} mm apart, {l} mm, " + ("image control" if p is None else f"pitch {p}"))
        sv, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H_BOARD + T_CU)
        contacts = {}
        for k, y in ((1, -s / 2), (2, s / 2)):
            g.node(f"a{k}", (0.0, y, zt))
            g.node(f"b{k}", (l, y, zt))
            g.seg(f"t{k}", f"a{k}", f"b{k}", w, T_CU, f"s{k}", kind="trace")
            if p is None:
                g.node(f"ai{k}", (0.0, y, zi))
                g.node(f"bi{k}", (l, y, zi))
                g.seg(f"i{k}", f"ai{k}", f"bi{k}", w, T_CU, f"r{k}", kind="trace")
                g.seg(f"end{k}", f"b{k}", f"bi{k}", sv, sv, f"s{k}", sigma=sig, kind="via")
                g.port(f"a{k}", f"ai{k}", f"line{k}")
            else:
                g.node(f"r{k}", (0.0, y, zp))
                g.node(f"v{k}", (l, y, zp))
                g.seg(f"via{k}", f"b{k}", f"v{k}", sv, sv, f"s{k}", sigma=sig, kind="via")
                contacts[f"r{k}"] = (0.0, y)
                contacts[f"v{k}"] = (l, y)
                g.port(f"a{k}", f"r{k}", f"line{k}")
        if p is not None:
            xs, ys = plane_extent(l, p, s + 2 * side)
            g.plane(Plane("gnd", "z", zp, xs, ys, T_CU, p, net="gnd", nhinc=3, rh=2.0, contacts=contacts))
        return g

    def mutual(s, lengths_, p, opts):
        """M' (nH/mm) from two lengths, the symmetric part of the matrix, and its largest asymmetry."""
        M, asym = [], 0.0
        for l in lengths_:
            tag = "image" if p is None else f"p{p:g}"
            r = _fh_run(build(s, l, p), folder, f"s{s:g}_{tag}_l{l:g}", f, rule, options=opts)
            Z = r["Z"][0]
            M.append(0.5 * (Z[0, 1] + Z[1, 0]))
            asym = max(asym, abs(Z[0, 1].imag - Z[1, 0].imag) / abs(Z[0, 1].imag))
        mp = _per_length(M[0], M[1], *lengths_).imag / w_ * 1e9
        return (mp / 2 if p is None else mp), asym

    # (a) the image control, solved exactly, against Neumann's formula
    for s in spacings:
        m, a = mutual(s, lengths, None, ("-sludecomp",))
        ref = image_loops_mutual(*lengths, s, w, hh)
        series.append(dict(part="a", spacing=s, case="image control, LU", M=m, asymmetry=a, exact=ref))
        print(f"    (a) s = {s} mm, image control (LU): M' = {m:.5f} nH/mm, asymmetry {100 * a:.2f} %")
        rows.append(row(f"3a s = {s} mm, image control (LU), M'", m, ref, "nH/mm", 0.02,
                        f"Neumann's formula, lines {lengths[0]:g} and {lengths[1]:g} mm"))
        inf = image_loops_mutual(1e5, 2e5, s, w, hh)
        for h, what in ((hh, "traces' middle"), (H_BOARD, "traces' lower face")):
            rows.append(row(f"3c s = {s} mm, Eq. (68) with h = {h:g} mm ({what}), against the {lengths[0]:g}-"
                            f"{lengths[1]:g} mm lines", eq68(h, s), m, "nH/mm", None, "image control (LU)"))
        rows.append(row(f"3c s = {s} mm, Eq. (68) with h = {hh:g} mm, against infinite strips", eq68(hh, s), inf, "nH/mm",
                        None, "Neumann's formula, infinite lines"))
    # (b) the plane against the image control, 2 mm apart, long lines
    m_img, a_img = mutual(near_s, near_lengths, None, ("-sludecomp",))
    series.append(dict(part="b", spacing=near_s, case="image control, LU", M=m_img, asymmetry=a_img))
    print(f"    (b) s = {near_s} mm, image control (LU): M' = {m_img:.5f} nH/mm")
    for p in near_pitches:
        m, a = mutual(near_s, near_lengths, p, ("-o", "3"))
        series.append(dict(part="b", spacing=near_s, case=f"plane at {p:g} mm, multipole order 3", M=m, asymmetry=a))
        print(f"    (b) s = {near_s} mm, plane at {p} mm: M' = {m:.5f} nH/mm, asymmetry {100 * a:.2f} %")
    rows.append(row(f"3b s = {near_s} mm, plane at {near_pitches[-1]:g} mm, M'", series[-1]["M"], m_img, "nH/mm", 0.02,
                    "image control (LU), same lengths"))
    rec = dict(check=3, title="two parallel traces over a plane", f=f, w=w, rows=rows, series=series)
    save("check3", rec)
    return rec


# ================================================================================================
# check 4: resistance against frequency
# ================================================================================================
def check4(a: float = 1.0, freqs=(1e8, 4e8, 1.6e9), levels=((9, 2.0), (13, 1.0), (17, 0.5)),
           lengths=(10.0, 20.0)) -> dict:
    """FastHenry's resistance per unit length of an isolated square copper bar, from two lengths:
    exactly 1/(sigma a^2) with one filament, and at high frequency against Wheeler's rule
    R' = R_s/(pi a) (module docstring), with the rise in proportion to sqrt(f).  ``levels`` are
    (n_max, factor): at most n_max filaments across each side, the outermost no wider than factor
    times the skin depth (fasthenry.filaments), refined from level to level."""
    print(f"Check 4: resistance of a {a} mm square bar against frequency (FastHenry)")
    folder = OUT / "check4"
    l1, l2 = lengths
    rows, series = [], []

    def rp(f, rule, tag):
        Z = []
        for l in (l1, l2):
            g = Geometry(tag)
            g.node("a", (0, 0, 0))
            g.node("b", (l, 0, 0))
            g.seg("c", "a", "b", a, a, "n")
            g.port("a", "b", "p")
            r = _fh_run(g, folder, f"{tag}_l{l:g}", f, rule)
            Z.append(complex(r["Z"][0, 0, 0]))
        return _per_length(Z[0], Z[1], l1, l2)

    z = rp(1e3, lambda s: FH.Filaments(), "dc")
    rows.append(row("4 DC resistance per length", z.real * 1e6, 1e6 / (SIGMA_CU * a * a), "uOhm/mm", 1e-4,
                    "1/(sigma a^2)"))
    last = {}
    for f in freqs:
        d = FH.skin_depth(SIGMA_CU, f)
        rs = 1.0 / (SIGMA_CU * d)
        ref = rs / (math.pi * a)
        for n, fac in levels:
            nw, rw = FH.filaments(a, d * fac, n)
            z = rp(f, lambda s, nw=nw, rw=rw: FH.Filaments(nw, rw, nw, rw), f"f{_ftag(f)}_n{nw}_r{rw:.2f}".replace(".", "p"))
            series.append(dict(f=f, n=nw, r=rw, R=z.real, R_wheeler=ref))
            print(f"    {f:.3g} Hz, {nw} x {nw} filaments (ratio {rw:.2f}, outermost {1e3 * a / FH.filament_sum(nw, rw):.2f} um,"
                  f" skin depth {1e3 * d:.2f} um): R' = {1e3 * z.real:.5f} mOhm/mm")
        last[f] = z.real
        rows.append(row(f"4 {f:.3g} Hz, R' at {nw} x {nw} filaments", z.real * 1e3, ref * 1e3, "mOhm/mm", 0.05,
                        "Wheeler, R_s/(pi a)"))
    fs = sorted(last)
    for fa, fb in zip(fs, fs[1:]):
        rows.append(row(f"4 R'({fb:.3g} Hz)/R'({fa:.3g} Hz)", last[fb] / last[fa], math.sqrt(fb / fa), "", 0.03,
                        "sqrt of the frequency ratio"))
    rec = dict(check=4, title="resistance against frequency", a=a, rows=rows, series=series)
    save("check4", rec)
    return rec


# ================================================================================================
# check 5: FasterCap, sphere, cube, coated sphere
# ================================================================================================
def cubed_sphere(radius: float, n: int, net: str | None, eps_out: float, eps_in: float | None = None) -> list:
    """A sphere as 6 n^2 flat quadrilaterals with their corners on it: each face of a cube cut by
    equal angles (tan spacing), projected out to the sphere.  For a conductor (``net`` set) the
    panels face ``eps_out``; for an interface (``net`` None) eps_out lies outside and eps_in inside."""
    t = np.tan(np.linspace(-math.pi / 4, math.pi / 4, n + 1))
    out = []
    for axis in range(3):
        for sign in (-1.0, 1.0):
            for i in range(n):
                for j in range(n):
                    pts = []
                    for a, b in ((t[i], t[j]), (t[i + 1], t[j]), (t[i + 1], t[j + 1]), (t[i], t[j + 1])):
                        q = np.empty(3)
                        q[axis] = sign
                        q[(axis + 1) % 3] = a
                        q[(axis + 2) % 3] = b
                        pts.append(radius * q / np.linalg.norm(q))
                    c = np.array(pts)
                    nrm = c.mean(axis=0)
                    out.append(P.Panel(c, tuple(nrm / np.linalg.norm(nrm)), net, eps_out, eps_in, owner="sphere"))
    return out


def _richardson(ns, vals, p=2):
    """Extrapolate v(n) = v_inf + c n^-p from the last two refinements."""
    n1, n2 = ns[-2], ns[-1]
    v1, v2 = vals[-2], vals[-1]
    r = (n2 / n1) ** p
    return (r * v2 - v1) / (r - 1)


def check5(ns=(4, 8, 16), cube_options=(("-a0.01",), ("-a0.003",), ("-a0.001",), ("-a0.0003",),
                                          ("-a0.01", "-g"), ("-a0.003", "-g"), ("-a0.001", "-g"), ("-a0.0003", "-g")),
           cube_fixed=(2.0, 1.0, 0.7, 0.5), sphere_options=("-a0.0003", "-g")) -> dict:
    """FasterCap: (a) a sphere of 10 mm radius, faceted at three resolutions and extrapolated, against
    4 pi eps0 a; (b) a 1 mm cube written through panels.py and fastcap.write_input, against the exact
    value; (c) the sphere inside a dielectric shell (eps_r 4.2 to 20 mm), against the exact value."""
    print("Check 5: FasterCap, isolated sphere, cube and coated sphere")
    folder = OUT / "check5"
    rows, series = [], []
    a, b, er = 10.0, 20.0, 4.2
    c_sphere = 4 * math.pi * EPS0 * a * 1e-3 * 1e12                     # pF
    c_coated = 4 * math.pi * EPS0 / ((1 / a - 1 / b) / er + 1 / b) * 1e-3 * 1e12
    for tag, ref, coated in (("sphere", c_sphere, False), ("coated", c_coated, True)):
        vals = []
        for n in ns:
            cond = cubed_sphere(a, n, "ball", er if coated else 1.0)
            diel = cubed_sphere(b, n, None, 1.0, er) if coated else []
            stem = f"{tag}_n{n}"
            FC.write_panels(cond, diel, folder, stem)
            r = FC.run(folder / f"{stem}.lst", options=sphere_options)
            _, C = FC.read_matrix(r["text"])
            v = float(C[0, 0]) * 1e12
            vals.append(v)
            series.append(dict(case=tag, n=n, panels_in=len(cond) + len(diel), panels=FC.panel_count(r["text"]),
                               C_pF=v, seconds=r["seconds"]))
            print(f"    {tag}, n = {n} ({6 * n * n} facets per sphere): C = {v:.6f} pF ({r['seconds']:.1f} s)")
        ext = _richardson(list(ns), vals)
        rows.append(row(f"5{'c' if coated else 'a'} {tag} at n = {ns[-1]}", vals[-1], ref, "pF", 0.005,
                        "exact" if coated else "4 pi eps0 a"))
        rows.append(row(f"5{'c' if coated else 'a'} {tag} extrapolated in n", ext, ref, "pF", 0.002,
                        "exact" if coated else "4 pi eps0 a"))
    g = Geometry("1 mm cube")
    g.solid("cube", (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), "conductor", "cube")
    FC.write_input(g, folder, "cube")
    ref = 0.6606781 * 4 * math.pi * EPS0 * 1e-3 * 1e15                 # fF
    for opts in cube_options:
        r = FC.run(folder / "cube.lst", options=opts)
        _, C = FC.read_matrix(r["text"])
        v = float(C[0, 0]) * 1e15
        series.append(dict(case="cube", options=list(opts), panels=FC.panel_count(r["text"]), C_fF=v))
        rows.append(row(f"5b cube, automatic stop, {' '.join(opts)}", v, ref, "fF", None, "0.6606781 x 4 pi eps0 a"))
    # fixed refinements with a tight GMRES tolerance: FasterCap's automatic stop measures the change
    # between two refinements, which depends on the path its refinement takes (it differs with the
    # order of a panel's corners), so the series of fixed refinements is the convergence test.  The
    # value of -m is relative to the model's size: on this 1 mm cube -m0.5 already makes 54 000
    # panels, and -m0.3 more than a minute's work.
    for m in cube_fixed:
        opts = (f"-m{m:g}", "-t0.0001")
        r = FC.run(folder / "cube.lst", options=opts)
        _, C = FC.read_matrix(r["text"])
        v = float(C[0, 0]) * 1e15
        series.append(dict(case="cube", options=list(opts), panels=FC.panel_count(r["text"]), C_fF=v,
                           seconds=r["seconds"]))
        print(f"    cube, {' '.join(opts)}: {v:.4f} fF, {FC.panel_count(r['text'])} panels ({r['seconds']:.1f} s)")
    rows.append(row(f"5b cube, fixed refinement -m{cube_fixed[-1]:g} -t0.0001", series[-1]["C_fF"], ref, "fF", 0.003,
                    "0.6606781 x 4 pi eps0 a"))
    rec = dict(check=5, title="FasterCap: sphere, cube, coated sphere", rows=rows, series=series)
    save("check5", rec)
    return rec


# ================================================================================================
# check 6: C' L' = 1/c^2 in air, and the substrate
# ================================================================================================
def _strip_cap_geometry(l: float, w: float, pitch: float, plane_w: float, substrate: bool,
                        t: float = T_CU) -> Geometry:
    """The trace and plate of trace_over_plane as conductor solids for FasterCap, with exactly the
    plate's extent that FastHenry's plane has at the given spacing (plane_extent)."""
    xs, ys = plane_extent(l, pitch, plane_w)
    g = Geometry(f"trace {w} x {l} mm over a plate" + (" on FR-4" if substrate else ""))
    g.solid("trace", (0.0, l), (-w / 2, w / 2), (0.0, t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H_BOARD - t, -H_BOARD), "conductor", "gnd")
    if substrate:
        g.solid("board", xs, ys, (-H_BOARD, 0.0), "dielectric", "FR4")
    return g


def check6(w: float = 1.0, plane_w: float = 21.0, lengths=(10.0, 20.0), t: float = 0.1,
           options=(("-m1", "-t0.0001"), ("-m0.7", "-t0.0001"), ("-m0.5", "-t0.0001"), ("-m0.35", "-t0.0001")),
           f: float = 3e8,
           pitch: float = 0.25, level: int = 3, substrate: bool = False) -> dict:
    """(a) FasterCap's capacitance per unit length of the check-2 trace over the same plate in air,
    from two lengths, times FastHenry's external inductance per unit length of the same structure
    (L'_ext = (X' - R')/omega, module docstring): C' L'_ext must equal 1/c^2, which holds exactly for
    a two-conductor line in a uniform medium, whatever its cross-section.  Both solvers get copper
    ``t`` = 0.1 mm thick: with 35 um copper FasterCap's results jump between refinements (README,
    "An open problem").
    (b) With ``substrate``, the same with the FR-4 board between them: C'(FR-4)/C'(air) is the
    effective permittivity, against Hammerstad and Jensen.  Off by default: FasterCap fails on this
    model (GMRES at its iteration limit, matrices 20-40 % asymmetric), as the README records."""
    print("Check 6: C' L' = 1/c^2 in air" + (", and the effective permittivity on FR-4" if substrate else ""))
    folder = OUT / "check6"
    l1, l2 = lengths
    rows, series = [], []
    cp = {}
    for sub in ((False, True) if substrate else (False,)):
        for opts in options:
            Cs, asym_max, fails = [], 0.0, 0
            for l in (l1, l2):
                g = _strip_cap_geometry(l, w, pitch, plane_w, sub, t)
                stem = f"{'fr4' if sub else 'air'}_t{int(round(t * 1e3))}_l{l:g}"
                FC.write_input(g, folder, stem)
                r = FC.run(folder / f"{stem}.lst", options=opts)
                names, C = FC.read_matrix(r["text"])
                Cs_, asym = FC.symmetric(C)
                asym_max = max(asym_max, asym)
                fails += r["text"].count("not converging")
                Cs.append(FC.two_terminal(Cs_, names.index("sig"), names.index("gnd")) * 1e12)
            c = _per_length(Cs[0], Cs[1], l1, l2)
            cp[(sub, opts)] = c
            series.append(dict(substrate=sub, options=list(opts), C_pF_per_mm=c, asymmetry=asym_max,
                               gmres_failures=fails))
            print(f"    {'FR-4' if sub else 'air'}, {' '.join(opts)}: C' = {c:.6f} pF/mm, asymmetry {asym_max:.1e}, "
                  f"GMRES failures {fails}")
    # FastHenry on the same structure (the plane at the given spacing, whole numbers of pitches)
    rule = FH.policy(f, level)
    Z = []
    for l in (l1, l2):
        g = trace_over_plane(l, w, pitch, plane_w, t=t)
        r = _fh_run(g, folder, f"fh_t{int(round(t * 1e3))}_l{l:g}", f, rule)
        Z.append(complex(r["Z"][0, 0, 0]))
    zp = _per_length(Z[0], Z[1], l1, l2)
    w_ = 2 * math.pi * f
    Lext = (zp.imag - zp.real) / w_ * 1e9
    print(f"    FastHenry: L' = {zp.imag / w_ * 1e9:.5f} nH/mm, L'_ext = {Lext:.5f} nH/mm")
    c_air = cp[(False, options[-1])]
    prod = c_air * 1e-12 * Lext * 1e-9 * 1e6            # (F/mm)(H/mm) -> s^2/m^2 with 1e6 mm^2/m^2
    rows.append(row(f"6a C'(air) L'_ext, copper {t * 1e3:g} um", prod * C0 ** 2, 1.0, "x 1/c^2", 0.02,
                    "uniform medium, TEM"))
    rows.append(row("6a C'(air) against Hammerstad-Jensen", c_air, microstrip(w, t, H_BOARD)["C_air"], "pF/mm", None,
                    f"Hammerstad-Jensen, t = {t * 1e3:g} um"))
    rows.append(row("6a L'_ext against Hammerstad-Jensen", Lext, microstrip(w, t, H_BOARD)["L"], "nH/mm", None,
                    f"Hammerstad-Jensen, t = {t * 1e3:g} um"))
    if substrate:
        ee = cp[(True, options[-1])] / c_air
        rows.append(row("6b C'(FR-4)/C'(air)", ee, microstrip(w, t, H_BOARD, er=4.2)["eps_eff"], "", 0.02,
                        "Hammerstad-Jensen eps_eff, eps_r 4.2"))
    rec = dict(check=6, title="C' L' = 1/c^2" + (" and eps_eff" if substrate else " (in air)"), w=w, t=t, rows=rows,
               series=series, L_ext=Lext)
    save("check6", rec)
    return rec


# ================================================================================================
# check 7: a two-wire line in front of a vertical plane
# ================================================================================================
def image_pair_drop(l1: float, l2: float, b: float, d: float, w: float = 0.80, t: float = 0.49, n: int = 4) -> float:
    """The exact drop per unit length of check 7's loop inductance caused by the leads' images, from
    the lengths l1 and l2.  The real leads carry +I and -I, their images (mirrored in the plane
    y = 0) -I and +I, so in the series loop of check 7 the mutual inductance between the real pair
    and the image pair is M_ri = -(M_11 + M_22) + (M_12 + M_21), with M_kj between lead k and image j
    (M_11 and M_22 at about 2d, M_12 and M_21 at about sqrt(b^2 + 4d^2)), and the drop is -M_ri.
    Each term is averaged over the two cross-sections (uniform current; Gauss-Legendre in the offsets
    across the width w, along x, and the thickness t, along y; a point d + v in front of the plane has
    its image d + v behind it, so the separation along y is 2d + v + v')."""
    from numpy.polynomial.legendre import leggauss
    from .formulas import m_filaments
    xg, wg = leggauss(n)
    us, vs, wt = 0.5 * w * xg, 0.5 * t * xg, 0.5 * wg

    def dm(dx0):
        acc = 0.0
        for u1, a1 in zip(us, wt):
            for v1, b1 in zip(vs, wt):
                for u2, a2 in zip(us, wt):
                    for v2, b2 in zip(vs, wt):
                        r = math.hypot(dx0 + u1 - u2, 2 * d + v1 + v2)
                        acc += a1 * b1 * a2 * b2 * (m_filaments(l2, r) - m_filaments(l1, r))
        return acc

    return (2 * dm(0.0) - 2 * dm(b)) / (l2 - l1)


def check7(b: float = 5.08, d: float = 2.815, f: float = 3e8, level: int = 2, lengths=(10.0, 20.0),
           long_lengths=(30.0, 60.0), pitches=(1.0, 0.7), side: float = 20.0, plane_t: float = 0.3, nhinc: int = 5,
           rh: float = 6.0) -> dict:
    """Two leads of the TO-220's cross-section (0.80 x 0.49 mm, broad face to the plane), b apart,
    standing along z with their centres d in front of a vertical aluminium plane (normal y, face at
    y = 0), joined at their upper ends by an ideal short (.equiv) and driven at their lower ends; the
    quantity is the drop of the loop's inductance per unit length that the plane causes.

    (a) FastHenry itself: the image control (the plane replaced by the leads' mirror images, joined
        in series with the real pair so that one port drives both), solved by LU decomposition,
        against the exact Neumann value for the same finite leads (image_pair_drop).
    (b) The vertical plane: leads 30 and 60 mm long in front of a plate reaching ``side`` beside them
        and 8 mm beyond their ends, at two spacings, against the image control at the same lengths.
    (c) Reported: the infinite-line image result of the plan's Section 12 against the exact value for
        infinite leads and against the 10-20 mm image control, whose leads are only two to four times
        the 7.6 mm from a lead to the image of the other."""
    print(f"Check 7: two-wire line in front of a vertical plane (FastHenry, {f:.3g} Hz, level {level})")
    folder = OUT / "check7"
    rule = FH.policy(f, level)
    w_ = 2 * math.pi * f
    rows, series = [], []

    def loop(l, case, p=None):
        g = Geometry(f"lead pair, {l} mm, {case}")
        for k, x in ((1, -b / 2), (2, b / 2)):
            g.node(f"a{k}", (x, d, 0.0))
            g.node(f"b{k}", (x, d, l))
            g.seg(f"lead{k}", f"a{k}", f"b{k}", 0.80, 0.49, f"l{k}", kind="lead")
        g.equiv("b1", "b2")
        g.port("a1", "a2", "loop")
        if case == "image":
            for k, x in ((1, -b / 2), (2, b / 2)):
                g.node(f"ia{k}", (x, -d, 0.0))
                g.node(f"ib{k}", (x, -d, l))
                g.seg(f"img{k}", f"ia{k}", f"ib{k}", 0.80, 0.49, f"i{k}", kind="lead")
            # the images carry the opposite currents: a second loop, driven by the same port
            # cannot be written, so the image loop is joined in series with the real one
            g.equiv("ib1", "ib2")
            g.ports.clear()
            g.equiv("a2", "ia2")
            g.port("a1", "ia1", "loop")
        elif case == "plane":
            m = 8.0
            g.plane(Plane("face", "y", -plane_t / 2, (-b / 2 - side, b / 2 + side), (-m, l + m), plane_t, p, net="hs",
                          sigma=3.0e4, nhinc=nhinc, rh=rh, kind="heat sink"))
        return g

    def per_len(case, lens, p=None, opts=()):
        Z = []
        for l in lens:
            r = _fh_run(loop(l, case, p), folder, f"{case}{'' if p is None else f'_p{p:g}'}_l{l:g}", f, rule, options=opts)
            Z.append(complex(r["Z"][0, 0, 0]))
        return _per_length(Z[0], Z[1], *lens).imag / w_ * 1e9

    lu = ("-sludecomp",)
    # (a) the image control against Neumann's formula, short leads
    L0 = per_len("free", lengths, opts=lu)
    drop_a = L0 - per_len("image", lengths, opts=lu) / 2     # the series loop is 2 (L'_pair - M'_image)
    exact_a = image_pair_drop(*lengths, b, d)
    series.append(dict(part="a", case="image control, LU", lengths=list(lengths), L_free=L0, drop=drop_a, exact=exact_a))
    print(f"    (a) leads {lengths}: free L' = {L0:.5f} nH/mm, image control drop {drop_a:.5f} nH/mm")
    rows.append(row(f"7a image control (LU), leads {lengths[0]:g} and {lengths[1]:g} mm, drop of L'", drop_a, exact_a,
                    "nH/mm", 0.02, "Neumann's formula, same leads"))
    rows.append(row("7c Section 12's image result (infinite leads), against the exact infinite value", image_pair(b, d),
                    image_pair_drop(1e5, 2e5, b, d), "nH/mm", None, "Neumann's formula, infinite leads"))
    rows.append(row(f"7c Section 12's image result, against the {lengths[0]:g}-{lengths[1]:g} mm image control",
                    image_pair(b, d), drop_a, "nH/mm", None, "image control (LU)"))
    # (b) the plane against the image control, long leads
    L0b = per_len("free", long_lengths, opts=lu)
    drop_b = L0b - per_len("image", long_lengths, opts=lu) / 2
    series.append(dict(part="b", case="image control, LU", lengths=list(long_lengths), L_free=L0b, drop=drop_b))
    print(f"    (b) leads {long_lengths}: free L' = {L0b:.5f} nH/mm, image control drop {drop_b:.5f} nH/mm")
    for p in pitches:
        Lp = per_len("plane", long_lengths, p, opts=("-o", "3"))
        series.append(dict(part="b", case=f"plane at {p:g} mm", lengths=list(long_lengths), L=Lp, drop=L0b - Lp))
        print(f"    (b) plane at {p} mm spacing: L' = {Lp:.5f} nH/mm, drop {L0b - Lp:.5f} nH/mm")
    rows.append(row(f"7b vertical plane at {pitches[-1]:g} mm, leads {long_lengths[0]:g} and {long_lengths[1]:g} mm, "
                    "drop of L'", series[-1]["drop"], drop_b, "nH/mm", 0.03, "image control (LU), same leads"))
    rec = dict(check=7, title="two-wire line in front of a vertical plane", b=b, d=d, rows=rows, series=series)
    save("check7", rec)
    return rec


# ================================================================================================
# check 8: the TO-220 model against Vishay's lead inductances
# ================================================================================================
def check8(freqs=(1e6, 1e8, 3e8), level: int = 2, variants=None) -> dict:
    """The TO-220 model standing alone, with its leads reaching 6 mm below the moulding: the partial
    inductance of each path from that point to the die (outer leads: base and emitter; middle lead:
    collector through the strap and the tab), against the 7.5 nH and 4.5 nH that Vishay's IRF830 data
    sheet (document 91063, Rev. D, p. 2) gives for a TO-220 from 6 mm out on the lead to the middle of
    the die contact.  The model's inside is assumed (packages.py), so this is the calibration the plan
    names, reported as a comparison; the variants show the sensitivity to the bond wires and to the
    tab's plane."""
    print("Check 8: the TO-220 model against Vishay's 7.5 nH (outer lead) and 4.5 nH (middle lead and tab)")
    folder = OUT / "check8"
    board = Board()
    variants = variants or {"model": dict(pkg=TO220(), tab_plane=True),
                            "tab as one strip": dict(pkg=TO220(), tab_plane=False),
                            "emitter wire 0.25 mm": dict(pkg=TO220(d_wire_e=0.25), tab_plane=True),
                            "tab 13 filaments thick": dict(pkg=TO220(tab_nhinc=13, tab_rh=2.2), tab_plane=True),
                            "tab at 0.25 mm spacing": dict(pkg=TO220(tab_pitch=0.25), tab_plane=True)}
    rows, series = [], []
    for name, v in variants.items():
        g = Geometry(f"TO-220 alone, {name}")
        to220_transistor(g, "Q", 0.0, 0.0, 6.0 + board.z_top, {"B": "b", "C": "c", "E": "e"}, board, pkg=v["pkg"],
                         tab_plane=v["tab_plane"])
        ports = [("Q.B", "Q.die_B", "base"), ("Q.E", "Q.die_E", "emitter"), ("Q.C", "Q.die_C", "collector")]
        for f in (freqs if name == "model" else freqs[-1:]):
            rule = FH.policy(f, level)
            stem = f"{name.replace(' ', '_').replace('.', 'p')}_{_ftag(f)}"
            r = _fh_run(g, folder, stem, f, rule, ports=ports, options=("-o", "3"))
            L = np.diag(r["L"][0]) * 1e9
            Lm = r["L"][0] * 1e9
            asym = float(np.max(np.abs(Lm - Lm.T)) / np.max(np.abs(np.diag(Lm))))
            series.append(dict(variant=name, f=f, base=L[0], emitter=L[1], collector=L[2],
                               M_base_emitter=0.5 * (Lm[0, 1] + Lm[1, 0]), asymmetry=asym,
                               seconds=r["record"]["seconds"]))
            print(f"    {name}, {f:.3g} Hz: base {L[0]:.3f} nH, emitter {L[1]:.3f} nH, collector {L[2]:.3f} nH, "
                  f"base-emitter mutual {0.5 * (Lm[0, 1] + Lm[1, 0]):.3f} nH ({r['record']['seconds']:.1f} s)")
            if name == "model" and f == freqs[-1]:
                rows.append(row(f"8 emitter path at {f:.3g} Hz", L[1], 7.5, "nH", None, "Vishay 91063, L_S"))
                rows.append(row(f"8 base path at {f:.3g} Hz", L[0], 7.5, "nH", None, "Vishay 91063, outer lead"))
                rows.append(row(f"8 collector path at {f:.3g} Hz", L[2], 4.5, "nH", None, "Vishay 91063, L_D"))
    rec = dict(check=8, title="TO-220 against Vishay", rows=rows, series=series)
    save("check8", rec)
    return rec


def write_readme() -> Path:
    """Collect the records sim/parasitics/checks/check<n>.json into sim/parasitics/checks/README.md:
    one table per check with every judged and reported comparison, and the series behind them."""
    lines = ["# Checks of the field-solver tool chain", "",
             "Written by `parasitics/checks.py` (`python scripts/parasitics_checks.py report`) from the records of the "
             "checks in this folder. Each row gives the computed value, the reference and its source, the relative "
             "error and the tolerance; a row without a tolerance is a comparison that is reported, not judged. The "
             "solver inputs and outputs of each check are in its folder.", ""]
    for n in sorted(CHECKS):
        f = OUT / f"check{n}.json"
        if not f.exists():
            lines += [f"## Check {n}", "", "Not run yet.", ""]
            continue
        rec = json.loads(f.read_text(encoding="utf-8"))
        lines += [f"## Check {n}: {rec.get('title', '')}", "",
                  "| Quantity | Value | Reference | Source | Error | Tolerance | Verdict |", "|---|---|---|---|---|---|---|"]
        for r in rec.get("rows", []) + rec.get("reported", []):
            tol = "-" if r["tolerance"] is None else f"{100 * r['tolerance']:.2g} %"
            lines.append(f"| {r['label']} | {r['value']:.5g} {r['unit']} | {r['reference']:.5g} {r['unit']} | "
                         f"{r['source']} | {100 * r['error']:+.3f} % | {tol} | {r['verdict']} |")
        if rec.get("series"):
            keys = list(rec["series"][0].keys())
            lines += ["", "Series:", "", "| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
            for row_ in rec["series"]:
                cells = []
                for k in keys:
                    v = row_.get(k, "")
                    cells.append(f"{v:.6g}" if isinstance(v, float) else str(v))
                lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    out = OUT / "README.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return out


CHECKS = {"1": check1, "2": check2, "3": check3, "4": check4, "5": check5, "6": check6, "7": check7, "8": check8}
