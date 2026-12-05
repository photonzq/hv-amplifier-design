"""Writing the surface panels of a layout as FasterCap input, running FasterCap, and reading its
capacitance matrix.

What FasterCap solves
---------------------
FasterCap (FastFieldSolvers, LGPL 2.1 or later) is a boundary-element solver of electrostatics.
Every conductor surface and every interface between two dielectrics is a sheet of charge in free
space, cut into flat panels with a constant charge density each.  On a conductor panel the potential
equals the conductor's; across a dielectric panel the normal displacement is continuous.  The result
is the Maxwell capacitance matrix: column k holds the charges on all conductors when conductor k is
at 1 V and all others at 0 V.  It depends only on the geometry and the permittivities, not on how
the conductors are later connected (layout_parasitics_plan.md, Section 12).  The documents cited
below are FasterCap's help, installed with the bundle (FasterCapHelp.chm), by chapter.

How the panels become FasterCap's input (write_panels)
------------------------------------------------------
* The panels come from panels.py, the same list that the drawings draw (views.py).
* A conductor panel faces one medium, whose permittivity FasterCap takes from the C statement that
  references the panel's file (help, Input File, 3-D chapter 3: "C <file> <outperm> <xoffset>
  <yoffset> <zoffset> [+]").  The conductor panels are therefore written in one file per
  permittivity they face, and the C statements are chained with "+", so that panels of the same
  conductor name in different files form one conductor (same chapter).
* A dielectric panel separates two permittivities.  FasterCap tells the sides apart by a reference
  point on the <outperm> side (3-D chapter 4: "D <file> <outperm> <inperm> <xoffset> <yoffset>
  <zoffset> <xref> <yref> <zref> [-]"), and each panel may carry its own reference point after its
  corners (3-D chapters 4 and 6).  The dielectric panels are written in one file per pair of
  permittivities, with outperm the medium on the side of the panel's outward normal (panels.Panel:
  eps_out) and inperm the medium inside the solid it bounds (eps_in), and each panel's own
  reference point a quarter of its shortest side out along its normal.  Since FasterCap evaluates
  every panel alone against its reference point (3-D chapter 4), only the side matters, not the
  distance.
* Quadrilateral panels are "Q <name> x1 y1 z1 ... x4 y4 z4" with the corners in order around the
  panel (3-D chapter 6 for triangles; the quadrilateral statement is the same with four corners).
* Lengths are written in metres, the unit FasterCap's results assume: its example cube of side
  1 in its input units comes out at tens of picofarads (help, Output chapter 3), which is the
  capacitance of a cube of 1 m.
* Every file begins with a comment line, since FasterCap ignores the first line of every file
  (3-D chapter 2) and reads a list file whose first line contains "2D" as a two-dimensional model.
* Conductor names keep letters, digits and "_" only, and must not look like FasterCap's own prefix
  of a conductor group in its output ("g1_..."), which the reader removes.

Running FasterCap (run)
-----------------------
FasterCap runs without its window with the option -b (help, Run chapter 2), here at below-normal
priority and with OMP_NUM_THREADS threads, since the workstation is in use.  Its other options are
passed through: -a<e> stops automatic refinement when the weighted Frobenius norm of the change of
the matrix between two refinements falls below e; -m<r> fixes the mesh refinement instead; -g uses
the Galerkin scheme instead of collocation.  The automatic stop measures a change, not an error, and
can stop early when dielectrics are present, so the checks use series of fixed refinements.  The
program's path comes from the environment variable FASTERCAP_EXE, else from the PATH, else from the
installer's default folder under the environment's ProgramFiles(x86) folder; no path is written
here.

Reading the results (read_matrix)
---------------------------------
The last block "Capacitance matrix is:" / "Dimension n x n" of FasterCap's output (help, Output
chapter 3) holds the matrix in farads, each row headed by the conductor's name with the prefix of
its group ("g1_").  The prefix is removed.  A collocation scheme gives a matrix that is not exactly
symmetric; ``symmetric`` reports the asymmetry and returns the symmetric part.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import panels as P
from .geometry import Geometry

M_PER_MM = 1e-3
_SAFE = re.compile(r"[^A-Za-z0-9_]")


def find_exe() -> Path:
    """FasterCap's executable (module docstring, "Running FasterCap")."""
    env = os.environ.get("FASTERCAP_EXE")
    if env and Path(env).exists():
        return Path(env)
    w = shutil.which("FasterCap")
    if w:
        return Path(w)
    pf = os.environ.get("ProgramFiles(x86)") or os.environ.get("ProgramFiles")
    if pf:
        cand = Path(pf) / "FastFieldSolvers" / "FasterCap" / "FasterCap.exe"
        if cand.exists():
            return cand
    raise FileNotFoundError("FasterCap not found: set FASTERCAP_EXE to the path of FasterCap.exe")


def conductor_names(nets) -> dict:
    """FasterCap names for nets: letters, digits and "_", distinct without regard to case, never
    beginning like FasterCap's group prefix "g<digits>_"."""
    out, seen = {}, set()
    for net in sorted(nets):
        s = _SAFE.sub("_", net)
        if re.match(r"^g\d+_", s, flags=re.IGNORECASE) or not s:
            s = "n_" + s
        base, k = s, 2
        while s.lower() in seen:
            s, k = f"{base}_{k}", k + 1
        seen.add(s.lower())
        out[net] = s
    return out


def _normal_vector(p) -> np.ndarray:
    if isinstance(p.normal, tuple) and len(p.normal) == 2 and isinstance(p.normal[0], str):
        n = np.zeros(3)
        n["xyz".index(p.normal[0])] = p.normal[1]
        return n
    n = np.asarray(p.normal, float)
    return n / np.linalg.norm(n)


def _fmt(a) -> str:
    return " ".join(f"{x:.9e}" for x in np.ravel(a))


def _key(eps: float) -> float:
    return round(float(eps), 9)


def write_panels(cond: list, diel: list, out_dir, stem: str, header=()) -> dict:
    """Write ``stem``.lst and its panel files (module docstring); ``cond`` and ``diel`` are
    panels.Panel lists (corners in mm).  Returns the file names and the conductor names."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    names = conductor_names({p.net for p in cond})
    by_eps = defaultdict(list)
    for p in cond:
        by_eps[_key(p.eps_out)].append(p)
    by_pair = defaultdict(list)
    for p in diel:
        by_pair[(_key(p.eps_out), _key(p.eps_in))].append(p)
    first = "* three-dimensional model written by parasitics/fastcap.py, lengths in metres"
    lines = [first] + [f"* {h}" for h in header]
    files = []
    eps_list = sorted(by_eps)
    for j, eps in enumerate(eps_list):
        fn = f"{stem}_c{j + 1}.txt"
        with open(out / fn, "w", encoding="ascii", newline="\n") as f:
            f.write(f"* conductor panels facing relative permittivity {eps:g}\n")
            for p in by_eps[eps]:
                f.write(f"Q {names[p.net]} {_fmt(p.corners * M_PER_MM)}\n")
        lines.append(f"C {fn} {eps:.9g} 0 0 0" + (" +" if j < len(eps_list) - 1 else ""))
        files.append(fn)
    for j, (eo, ei) in enumerate(sorted(by_pair)):
        fn = f"{stem}_d{j + 1}.txt"
        ps = by_pair[(eo, ei)]
        refs = []
        with open(out / fn, "w", encoding="ascii", newline="\n") as f:
            f.write(f"* interfaces between relative permittivity {eo:g} (outer side, where each panel's reference "
                    f"point lies) and {ei:g}\n")
            for p in ps:
                c = p.corners
                side = min(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1]))
                ref = c.mean(axis=0) + 0.25 * side * _normal_vector(p)
                refs.append(ref)
                f.write(f"Q d {_fmt(c * M_PER_MM)} {_fmt(ref * M_PER_MM)}\n")
        lines.append(f"D {fn} {eo:.9g} {ei:.9g} 0 0 0 {_fmt(refs[0] * M_PER_MM)}")
        files.append(fn)
    if "2d" in first.lower():
        raise AssertionError("the list file's first line must not contain '2D'")
    (out / f"{stem}.lst").write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    return dict(list=f"{stem}.lst", files=files, names=names, conductor_panels=len(cond), dielectric_panels=len(diel))


def write_input(g: Geometry, out_dir, stem: str) -> dict:
    """The capacitance model of a Geometry (panels.py) written as FasterCap input.  Places where
    two nets touch are refused, since FasterCap would short them."""
    cond, shorts = P.conductor_panels(g)
    if shorts:
        raise ValueError("nets touch: " + "; ".join(shorts[:5]))
    diel = P.dielectric_panels(g)
    rec = write_panels(cond, diel, out_dir, stem, header=[f"geometry: {g.name}"])
    rec["areas_mm2"] = areas(cond, diel)
    return rec


def areas(cond: list, diel: list) -> dict:
    """Total panel area (mm^2) per conductor and outer permittivity, and per pair of permittivities,
    for checking what was written."""
    acc = defaultdict(float)

    def area(c):
        return 0.5 * np.linalg.norm(np.cross(c[2] - c[0], c[3] - c[1]))

    for p in cond:
        acc[f"C {p.net} / {p.eps_out:g}"] += area(p.corners)
    for p in diel:
        acc[f"D {p.eps_out:g} | {p.eps_in:g}"] += area(p.corners)
    return dict(sorted(acc.items()))


def run(lst, options=("-a0.01",), threads: int = 2, timeout: float | None = None, log=None) -> dict:
    """Run FasterCap in batch mode on the list file ``lst`` (module docstring) and return its output
    text, the log's path and the run time.  The output goes into the log while FasterCap runs."""
    lst = Path(lst).resolve()
    exe = find_exe()
    env = dict(os.environ, OMP_NUM_THREADS=str(threads))
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    tag = "_".join(o.lstrip("-").replace(".", "p") for o in options) or "default"
    log = Path(log) if log else lst.with_name(f"{lst.stem}_{tag}.log")
    t0 = time.perf_counter()
    with open(log, "w", encoding="utf-8", newline="\n") as f:
        proc = subprocess.Popen([str(exe), "-b", lst.name, *options], cwd=str(lst.parent), env=env, stdout=f,
                                stderr=subprocess.STDOUT, creationflags=flags)
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
    dt = time.perf_counter() - t0
    text = log.read_text(encoding="utf-8", errors="replace")
    if code != 0:
        raise RuntimeError(f"FasterCap exited with code {code}; see {log}")
    return dict(text=text, log=log, seconds=dt, options=list(options))


_MATRIX = re.compile(r"Capacitance matrix is:\s*\n\s*Dimension\s+(\d+)\s*x\s*(\d+)\s*\n")


def read_matrix(text: str) -> tuple[list, np.ndarray]:
    """The last capacitance matrix (F) in FasterCap's output, with the group prefixes removed."""
    found = list(_MATRIX.finditer(text))
    if not found:
        raise ValueError("FasterCap's output holds no 'Capacitance matrix is:' block")
    m = found[-1]
    n = int(m.group(1))
    rows = [r for r in text[m.end():].splitlines() if r.strip()][:n]
    names, vals = [], []
    for r in rows:
        parts = r.split()
        names.append(re.sub(r"^g\d+_", "", parts[0]))
        vals.append([float(x) for x in parts[1:n + 1]])
    C = np.array(vals)
    if C.shape != (n, n):
        raise ValueError(f"could not read a {n} x {n} matrix")
    return names, C


def symmetric(C: np.ndarray) -> tuple[np.ndarray, float]:
    """The symmetric part of C and the largest asymmetry relative to the largest diagonal entry."""
    scale = float(np.max(np.abs(np.diag(C))))
    return 0.5 * (C + C.T), float(np.max(np.abs(C - C.T)) / scale)


def panel_count(text: str) -> int | None:
    """The number of panels after refinement in the last step of FasterCap's output."""
    found = re.findall(r"Number of panels after refinement:\s*(\d+)", text)
    return int(found[-1]) if found else None


def two_terminal(C: np.ndarray, i: int, j: int) -> float:
    """The capacitance between conductors i and j of a Maxwell matrix with every other conductor
    floating and uncharged: the reciprocal of the potential difference when +1 C sits on i and
    -1 C on j.  With P = C^-1 (the potential coefficients), V_i - V_j = P_ii - 2 P_ij + P_jj for
    q = e_i - e_j, so C_ij,2 = 1 / (P_ii + P_jj - 2 P_ij).  For two conductors alone this is
    (C11 C22 - C12^2) / (C11 + C22 + 2 C12)."""
    Pm = np.linalg.inv(C)
    return 1.0 / (Pm[i, i] + Pm[j, j] - 2.0 * Pm[i, j])
