"""How much the node's capacitance falls when the ground beneath its traces is removed locally: the
capacitance per metre of one top-layer trace, from a two-dimensional field solution of its cross
section, with the pour or plane beneath it cut out over a width W centred on the trace.

The solver is a finite-volume discretisation of div(eps grad V) = 0 on a graded rectilinear grid,
fine at every copper edge and dielectric interface.  The trace is held at 1 V and every other
conductor (the pour or planes, and a grounded rectangular enclosure around the board) at 0 V; the
capacitance per metre follows from the field energy, C' = eps0 * sum_edges c_e (V_i - V_j)^2, where
c_e is each edge's coupling (relative permittivity times the dual face over the edge length).

Boards (copper 35 um thick on the outer layers, 15.2 um on the inner layers):
  two-layer  1.53 mm of FR-4, eps_r = 4.2 (the note's closed form), the pour on the bottom face;
  7628       JLCPCB's four-layer stack-up (parasitics/packages.py STACKUPS): 0.2104 mm of 7628
             prepreg (eps_r 4.4), L2, 1.065 mm of core (eps_r 4.6), L3, 0.2104 mm of prepreg;
             only L2 is cut out beneath the trace, as in the note's closed form, and L3 stays.
The enclosure is a grounded box 50 mm to either side of the trace and 20 mm above and below the
board; a second box (25 mm / 10 mm) and a third (100 mm / 40 mm) show how much the result depends on
the surroundings once the near ground is gone.

Checks (printed as value, reference, error, tolerance): the solid-pour two-layer microstrip against
Hammerstad and Jensen (parasitics.formulas.microstrip), and the solution's change when the finest
grid spacing is halved.

Results go to ../sim/results/pour_cutout_2d.json.

Usage: python pour_cutout_2d.py
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from parasitics import formulas as F  # noqa: E402

OUT = ROOT / "sim" / "results" / "pour_cutout_2d.json"
EPS0 = 8.8541878128e-12
T_CU, T_IN = 0.035, 0.0152


def graded(keys, fine, coarse, ratio=1.25):
    """Sorted coordinates through every key point, spaced 'fine' at each key point and growing by
    'ratio' towards 'coarse' between them."""
    keys = sorted(set(round(k, 6) for k in keys))
    out = [keys[0]]
    for a, b in zip(keys[:-1], keys[1:]):
        span = b - a
        # spacings growing from both ends towards the middle
        left, right, s, used = [], [], fine, 0.0
        while used + 2 * s < span:
            left.append(s)
            right.append(s)
            used += 2 * s
            s = min(s * ratio, coarse)
        rest = span - used
        steps = left + ([rest] if rest > 1e-9 else []) + right[::-1]
        x = a
        for d in steps:
            x += d
            out.append(x)
        out[-1] = b
    return np.array(out)


def solve(layers, conductors, box, fine=0.01, coarse=1.0):
    """layers: list of (y0, y1, eps_r) dielectric slabs (air elsewhere); conductors: list of
    (x0, x1, y0, y1, volts); box: (xmin, xmax, ymin, ymax) grounded.  Returns C' in pF/m."""
    xmin, xmax, ymin, ymax = box
    xk = [xmin, xmax] + [c[0] for c in conductors] + [c[1] for c in conductors]
    yk = [ymin, ymax] + [c[2] for c in conductors] + [c[3] for c in conductors] + [y for l in layers for y in l[:2]]
    xk = [x for x in xk if xmin <= x <= xmax]
    yk = [y for y in yk if ymin <= y <= ymax]
    xs = graded(xk, fine, coarse)
    ys = graded(yk, fine, coarse)
    nx, ny = len(xs), len(ys)
    dx, dy = np.diff(xs), np.diff(ys)
    xc, yc = 0.5 * (xs[:-1] + xs[1:]), 0.5 * (ys[:-1] + ys[1:])
    eps = np.ones((nx - 1, ny - 1))
    for y0, y1, er in layers:
        eps[:, (yc > y0) & (yc < y1)] = er
    # conductor nodes
    fixed = np.full((nx, ny), np.nan)
    fixed[0, :] = fixed[-1, :] = 0.0
    fixed[:, 0] = fixed[:, -1] = 0.0
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    for x0, x1, y0, y1, v in conductors:
        m = (X >= x0 - 1e-9) & (X <= x1 + 1e-9) & (Y >= y0 - 1e-9) & (Y <= y1 + 1e-9)
        fixed[m] = v
    # couplings: cx[i, j] between (i, j) and (i+1, j); cy[i, j] between (i, j) and (i, j+1)
    epad = np.zeros((nx + 1, ny + 1))
    epad[1:-1, 1:-1] = eps
    dxp = np.concatenate([[0.0], dx, [0.0]])
    dyp = np.concatenate([[0.0], dy, [0.0]])
    cx = np.zeros((nx - 1, ny))
    for j in range(ny):
        below = epad[1:-1, j] * dyp[j] / 2       # cells (i, j-1)
        above = epad[1:-1, j + 1] * dyp[j + 1] / 2   # cells (i, j)
        cx[:, j] = (below + above) / dx
    cy = np.zeros((nx, ny - 1))
    for i in range(nx):
        left = epad[i, 1:-1] * dxp[i] / 2
        right = epad[i + 1, 1:-1] * dxp[i + 1] / 2
        cy[i, :] = (left + right) / dy
    idx = -np.ones((nx, ny), dtype=np.int64)
    free = np.isnan(fixed)
    idx[free] = np.arange(free.sum())
    n = int(free.sum())
    rows, cols, vals = [], [], []
    b = np.zeros(n)
    diag = np.zeros(n)

    def couple(i1, j1, i2, j2, c):
        a, bb = idx[i1, j1], idx[i2, j2]
        if a >= 0:
            diag[a] += c
            if bb >= 0:
                rows.append(a); cols.append(bb); vals.append(-c)
            else:
                b[a] += c * fixed[i2, j2]
        if bb >= 0:
            diag[bb] += c
            if a >= 0:
                rows.append(bb); cols.append(a); vals.append(-c)
            else:
                b[bb] += c * fixed[i1, j1]

    I, J = np.nonzero(cx > 0)
    for i, j in zip(I, J):
        couple(i, j, i + 1, j, cx[i, j])
    I, J = np.nonzero(cy > 0)
    for i, j in zip(I, J):
        couple(i, j, i, j + 1, cy[i, j])
    A = sp.csr_matrix((vals + diag.tolist(), (rows + list(range(n)), cols + list(range(n)))), shape=(n, n))
    v = spl.spsolve(A, b)
    V = fixed.copy()
    V[free] = v
    energy = np.sum(cx * (V[1:, :] - V[:-1, :]) ** 2) + np.sum(cy * (V[:, 1:] - V[:, :-1]) ** 2)
    return EPS0 * energy * 1e12, (nx, ny)


def two_layer(w, cut, box_side=50.0, box_vert=20.0, fine=0.01):
    h = 1.53
    cond = [(-w / 2, w / 2, h, h + T_CU, 1.0)]
    if cut is not None:                       # cut = None: no pour at all
        if cut <= 0:
            cond.append((-box_side, box_side, -T_CU, 0.0, 0.0))
        else:
            cond += [(-box_side, -cut / 2, -T_CU, 0.0, 0.0), (cut / 2, box_side, -T_CU, 0.0, 0.0)]
    layers = [(0.0, h, 4.2)]
    return solve(layers, cond, (-box_side, box_side, -T_CU - box_vert, h + T_CU + box_vert), fine=fine)


def four_layer_7628(w, cut, box_side=50.0, box_vert=20.0, fine=0.01):
    hpp, hcore = 0.2104, 1.065
    y_l3_top = hpp + T_IN                      # bottom prepreg from 0 to hpp, L3 above it
    y_core_top = y_l3_top + hcore
    y_l2_top = y_core_top + T_IN
    y_top = y_l2_top + hpp
    cond = [(-w / 2, w / 2, y_top, y_top + T_CU, 1.0),
            (-box_side, box_side, hpp, y_l3_top, 0.0)]              # L3, solid
    if cut <= 0:
        cond.append((-box_side, box_side, y_core_top, y_l2_top, 0.0))
    else:
        cond += [(-box_side, -cut / 2, y_core_top, y_l2_top, 0.0), (cut / 2, box_side, y_core_top, y_l2_top, 0.0)]
    layers = [(0.0, hpp, 4.4), (y_l3_top, y_core_top, 4.6), (y_l2_top, y_top, 4.4)]
    return solve(layers, cond, (-box_side, box_side, -box_vert, y_top + T_CU + box_vert), fine=fine)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = dict(checks={}, two_layer={}, four_layer_7628={})
    t0 = time.time()
    print("checks (value, reference, error, tolerance):")
    for w in (0.4, 0.8):
        c, n = two_layer(w, 0.0, box_side=100.0, box_vert=40.0)
        ref = F.microstrip(w, T_CU, 1.53, 4.2)["C"] * 1e3   # pF/mm -> pF/m
        err = c / ref - 1
        res["checks"][f"microstrip w={w}"] = dict(value=c, reference=ref, error=err, tolerance=0.03)
        print(f"   two-layer microstrip, w = {w} mm, solid pour: {c:.2f} pF/m, Hammerstad-Jensen {ref:.2f} pF/m, "
              f"error {err*100:+.1f} %, tolerance 3 %  ({'pass' if abs(err) <= 0.03 else 'FAIL'}; grid {n[0]}x{n[1]})")
    for label, fn, cut in (("two-layer, no pour", two_layer, None), ("7628, L2 cut 5 mm", four_layer_7628, 5.0)):
        c1, _ = fn(0.4, cut)
        c2, _ = fn(0.4, cut, fine=0.005)
        err = c1 / c2 - 1
        res["checks"][f"grid {label}"] = dict(value=c1, reference=c2, error=err, tolerance=0.01)
        print(f"   {label}, w = 0.4 mm: {c1:.2f} pF/m with 10 um, {c2:.2f} pF/m with 5 um finest spacing, "
              f"change {err*100:+.2f} %, tolerance 1 %  ({'pass' if abs(err) <= 0.01 else 'FAIL'})")
    cuts2 = (0.0, 3.0, 5.0, 10.0, 20.0, 40.0, None)
    print("\ntwo-layer board, 1.53 mm FR-4, pour on the bottom face, cut out over W beneath the trace (pF/m):")
    print(f"   {'w (mm)':>6s} " + " ".join(f"{('W=' + format(c, 'g')) if c is not None else 'no pour':>8s}" for c in cuts2))
    for w in (0.4, 0.8):
        row = {}
        for cut in cuts2:
            row["none" if cut is None else f"{cut:g}"] = two_layer(w, cut)[0]
        res["two_layer"][f"w={w}"] = row
        print(f"   {w:6.1f} " + " ".join(f"{row['none' if c is None else format(c, 'g')]:8.1f}" for c in cuts2))
    print("   enclosure sensitivity, w = 0.4 mm, W = 10 mm and no pour: box 25/10 mm, 50/20 mm, 100/40 mm")
    sens = {}
    for cut in (10.0, None):
        vals = [two_layer(0.4, cut, box_side=bs, box_vert=bv)[0] for bs, bv in ((25.0, 10.0), (50.0, 20.0), (100.0, 40.0))]
        sens["none" if cut is None else f"{cut:g}"] = vals
        print(f"      {'W=' + format(cut, 'g') if cut is not None else 'no pour':8s} " + " ".join(f"{v:7.1f}" for v in vals))
    res["two_layer"]["enclosure_sensitivity_w0.4"] = sens
    cuts4 = (0.0, 1.0, 2.0, 3.0, 5.0, 10.0, 20.0)
    print("\n7628 four-layer board, L2 cut out over W beneath the trace, L3 solid (pF/m):")
    print(f"   {'w (mm)':>6s} " + " ".join(f"{'W=' + format(c, 'g'):>8s}" for c in cuts4) + "   closed form (far plane)")
    for w in (0.4, 0.8):
        row = {f"{cut:g}": four_layer_7628(w, cut)[0] for cut in cuts4}
        cf = F.microstrip(w, T_CU, 0.2104 + T_IN + 1.065, 4.6)["C"] * 1e3   # pF/mm -> pF/m
        row["closed_form_far_plane"] = cf
        res["four_layer_7628"][f"w={w}"] = row
        print(f"   {w:6.1f} " + " ".join(f"{row[format(c, 'g')]:8.1f}" for c in cuts4) + f"   {cf:8.1f}")
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"\nwritten {OUT} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
