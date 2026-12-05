"""Three-dimensional drawings of a layout, showing what the field solvers are given.

Three kinds of drawing
----------------------
* ``geometry``: the surface panels of panels.py, that is, the capacitance model's own surfaces:
  conductors nearly opaque and coloured by net, dielectric interfaces translucent and coloured by
  material.  Added to them are what only the inductance model contains (bond wires and other
  slanted segments, drawn as their rectangular boxes) and the resistive films, so that the drawing
  also shows every current path.  A drawing of a boundary-element model must show surfaces; a
  volume drawing would hide whether a face is in the model or not.
* ``mesh``: the same panels with their edges drawn, to check FasterCap's input panel by panel (and,
  after a run, the refined panels that FasterCap writes with its -o option).
* ``segments``: what FastHenry is given.  Every segment is drawn as its box of width w and height h
  along its length, coloured by net; the parts' own current paths, which the layout's extraction
  leaves out (kinds 'term' and 'body'), are drawn faint; every plane (the pour, the tabs and
  paddles, the heat sink's face) is drawn as the segments of FastHenry's uniform grid, inset by half
  a spacing and without the segments that its holes remove, as fasthenry.plane_grid writes them;
  the ports are drawn as markers.

How the drawing is made
-----------------------
Matplotlib's 3-D axes have no depth buffer: they sort polygons by their mean depth and paint the
far ones first.  That order goes wrong for faces that touch or share an edge, so three rules keep
the drawing honest:
1. Only real surfaces are drawn.  The panels already exclude the faces buried inside a conductor or
   shared by two boxes of one conductor (panels.py), so no internal face can be painted over an
   outer one.
2. All faces go into one polygon collection, which Matplotlib sorts face by face; separate
   collections would be sorted as wholes.
3. Each face is shaded by the angle between its outward normal and a light that sits behind the
   viewer and above the board (below it for a view from underneath):
       s = 0.72 + 0.28 n.l,   l = (v + sgn(elev) z) / |v + sgn(elev) z|,
   where v = (cos e cos a, cos e sin a, sin e) points from the scene to the camera at elevation e
   and azimuth a, as in Matplotlib's view_init.  s runs from 0.44 to 1, so faces turned towards the
   viewer come out brighter, no face goes black, and each net keeps a recognisable colour.  No edges
   are drawn in the geometry drawings, because the panels' cuts would show as false lines; the mesh
   drawings draw them on purpose.
Faces are clipped to the drawing's window, so that close-ups show only what lies inside it.

The interactive pages are written with plotly (plotly.py and plotly.js, MIT licence); the library
file plotly.min.js is written once into the pages' folder, so the pages work without a network
connection.
"""
from __future__ import annotations

import html
import math
from pathlib import Path

import numpy as np

from . import panels as P
from .fasthenry import plane_segments
from .geometry import Geometry

COLORS = {"primary": "#385C9E", "neutral": "#4D4D4D", "warm_accent": "#9E403D", "cool_accent": "#477A57",
          "purple_accent": "#6B5B95", "teal_accent": "#3F7F82", "brown_accent": "#7D5C46",
          "grey_accent": "#6F6F6F", "highlight": "#EED671", "annotation": "#767676", "text": "#272727"}

NET_COLORS = {
    "gnd": "#4D4D4D", "hs": "#A9A9A9", "vp": COLORS["warm_accent"], "vn": COLORS["primary"],
    "bp": COLORS["purple_accent"], "bn": COLORS["teal_accent"], "d1": COLORS["brown_accent"],
    "d2": "#A07A5E", "outi": COLORS["cool_accent"], "out": "#6E9B7A", "e15": "#C9A227", "e16": "#C9A227",
}
DIELECTRIC_STYLE = {      # material -> (colour, opacity)
    "FR4": (COLORS["cool_accent"], 0.10), "mould": (COLORS["brown_accent"], 0.16),
    "alumina": ("#E9E6DF", 0.55), "ceramic": ("#D8C9AE", 0.55), "insulator": (COLORS["highlight"], 0.45),
}
CONDUCTOR_ALPHA = 0.95
PLANE_ALPHA = 0.22
HEAT_SINK_ALPHA = 0.18
FILM_COLOR = COLORS["purple_accent"]

# Viewpoints (label, elevation, azimuth) in degrees, as in Matplotlib's view_init.  The parts stand
# against the heat sink at y = 0 and face +y, so the views look from the board's side (+y) to show
# the leads, the parts' insides and the traces in front of the tabs; one view looks from the heat
# sink's side.
VIEWS = (
    ("from the board side, above", 24.0, 122.0),
    ("from the heat-sink side, above", 24.0, -58.0),
    ("from above", 90.0, -90.0),
    ("from the board side, below", -24.0, 122.0),
    ("along y, from the board side", 0.0, 90.0),
    ("along x, from the right", 0.0, 0.0),
)


def net_color(net: str) -> str:
    return NET_COLORS.get(net, COLORS["grey_accent"])


def _rgb(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def light(elev: float, azim: float) -> np.ndarray:
    """The light direction l of rule 3 of the module docstring."""
    e, a = math.radians(elev), math.radians(azim)
    v = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    l = v + np.sign(elev) * np.array([0.0, 0.0, 1.0])
    return l / np.linalg.norm(l)


def shade(normal: np.ndarray, l: np.ndarray) -> float:
    n = normal / np.linalg.norm(normal)
    return 0.72 + 0.28 * float(n.dot(l))


# ------------------------------------------------------------------------------------------------
# faces
# ------------------------------------------------------------------------------------------------
def _clip_axis_face(corners: np.ndarray, window) -> np.ndarray | None:
    """Clip an axis-aligned rectangle to the window; None if nothing is left."""
    lo = corners.min(axis=0)
    hi = corners.max(axis=0)
    for i in range(3):
        if hi[i] < window[i][0] - 1e-9 or lo[i] > window[i][1] + 1e-9:
            return None
    out = corners.copy()
    for i in range(3):
        out[:, i] = np.clip(out[:, i], window[i][0], window[i][1])
    span = out.max(axis=0) - out.min(axis=0)
    if sum(s > 1e-9 for s in span) < 2:
        return None
    return out


def _inside(poly: np.ndarray, window) -> bool:
    return all(window[i][0] - 1e-9 <= poly[:, i].min() and poly[:, i].max() <= window[i][1] + 1e-9 for i in range(3))


def _normal(poly: np.ndarray) -> np.ndarray:
    n = np.cross(poly[1] - poly[0], poly[2] - poly[0])
    if np.linalg.norm(n) < 1e-15:
        n = np.cross(poly[2] - poly[0], poly[3] - poly[0])
    return n / (np.linalg.norm(n) + 1e-30)


def geometry_faces(g: Geometry, window, with_bonds: bool = True) -> list:
    """Faces of the geometry drawing: (polygon (4, 3), base colour, opacity, group label, normal).

    The group label names the net or material, for the interactive page's legend."""
    faces = []
    cp, _ = P.conductor_panels(g)
    hs_names = {s.name for s in g.solids if s.what == "hs"}
    plane_names = {p.name for p in g.planes}
    for p in cp:
        poly = _clip_axis_face(p.corners, window)
        if poly is None:
            continue
        alpha = PLANE_ALPHA if p.owner in plane_names else (HEAT_SINK_ALPHA if p.owner in hs_names else CONDUCTOR_ALPHA)
        n = np.zeros(3)
        n["xyz".index(p.normal[0])] = p.normal[1]
        faces.append((poly, net_color(p.net), alpha, f"net {p.net}", n))
    for p in P.dielectric_panels(g):
        mat = next((d.what for d in g.solids if d.name == p.owner), "")
        col, alpha = DIELECTRIC_STYLE.get(mat, (COLORS["highlight"], 0.2))
        poly = _clip_axis_face(p.corners, window)
        if poly is None:
            continue
        n = np.zeros(3)
        n["xyz".index(p.normal[0])] = p.normal[1]
        faces.append((poly, col, alpha, mat, n))
    if with_bonds:
        for s in g.segments:
            if g.axis_of(s) is not None and s.kind != "bond":
                continue
            p1, p2 = g.ends(s)
            for poly in P.oriented_box(p1, p2, s.w, s.h, s.wdir):
                if _inside(poly, window):
                    faces.append((poly, net_color(s.net), CONDUCTOR_ALPHA, f"net {s.net}", _normal(poly)))
    for so in g.solids:
        if so.kind == "film":
            corners = P._corners("z", so.z[1], so.x, so.y, +1)
            poly = _clip_axis_face(corners, window)
            if poly is not None:
                faces.append((poly, FILM_COLOR, 1.0, "resistive film", np.array([0.0, 0.0, 1.0])))
    return faces


def segment_faces(g: Geometry, window) -> tuple[list, list, list]:
    """FastHenry's view: faces of every segment's box, the plane's grid lines, and the ports.

    Returns (faces, lines, markers): faces as in geometry_faces; lines as ((3,), (3,), colour)
    pairs; markers as (point (3,), label)."""
    faces = []
    for s in g.segments:
        p1, p2 = g.ends(s)
        faint = s.kind in ("term", "body")
        col = net_color(s.net)
        alpha = 0.25 if faint else CONDUCTOR_ALPHA
        for poly in P.oriented_box(p1, p2, s.w, s.h, s.wdir):
            if _inside(poly, window):
                faces.append((poly, col, alpha, f"net {s.net}" + (" (part, not in the layout run)" if faint else ""),
                              _normal(poly)))
    lines = []
    for pl in g.planes:
        # the segments of FastHenry's grid, from the same function as the solver's input
        # (fasthenry.plane_grid), so that the holes and the half-spacing inset appear as solved
        col = net_color(pl.net)
        for a, b in plane_segments(pl):
            p1, p2 = np.array(pl.point(*a)), np.array(pl.point(*b))
            if all(window[i][0] <= min(p1[i], p2[i]) and max(p1[i], p2[i]) <= window[i][1] for i in range(3)):
                lines.append((p1, p2, col))
    markers = []
    for n1, n2, name in g.ports:
        for nd in (n1, n2):
            p = np.array(g.nodes[nd].p)
            if all(window[i][0] <= p[i] <= window[i][1] for i in range(3)):
                markers.append((p, name))
    return faces, lines, markers


def mesh_faces(g: Geometry, window) -> list:
    """The capacitance model's panels only (conductors and interfaces), for the mesh drawing."""
    return [f for f in geometry_faces(g, window, with_bonds=False) if f[3] != "resistive film"]


# ------------------------------------------------------------------------------------------------
# Matplotlib drawings
# ------------------------------------------------------------------------------------------------
def use_style() -> None:
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF", "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans", "sans-serif"], "font.size": 8.0, "axes.labelsize": 8.0,
        "xtick.labelsize": 7.0, "ytick.labelsize": 7.0, "legend.fontsize": 7.0, "text.usetex": False,
        "mathtext.fontset": "cm", "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.facecolor": "white"})


def draw(ax, faces: list, window, elev: float, azim: float, edges: bool = False, lines=None,
         markers=None) -> None:
    """Draw ``faces`` on a 3-D axes from (elev, azim), with the shading of rule 3."""
    from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection
    l = light(elev, azim)
    polys, cols = [], []
    for poly, col, alpha, _, n in faces:
        f = shade(n, l)
        cols.append((*np.clip(_rgb(col) * f, 0, 1), alpha))
        polys.append(poly)
    if polys:
        pc = Poly3DCollection(polys, facecolors=cols, edgecolors=(0.15, 0.15, 0.15, 0.6) if edges else "none",
                              linewidths=0.15 if edges else 0.0)
        ax.add_collection3d(pc)
    if lines:
        segs = [[a, b] for a, b, _ in lines]
        ax.add_collection3d(Line3DCollection(segs, colors=[(*_rgb(c), 0.35) for _, _, c in lines], linewidths=0.3))
    if markers:
        pts = np.array([m[0] for m in markers])
        ax.scatter(pts[:, 0], pts[:, 1], pts[:, 2], s=4, c=COLORS["warm_accent"], depthshade=False)
    ax.set_xlim(*window[0])
    ax.set_ylim(*window[1])
    ax.set_zlim(*window[2])
    ax.set_box_aspect([window[i][1] - window[i][0] for i in range(3)], zoom=0.85)
    ax.view_init(elev=elev, azim=azim)
    _tidy(ax, elev, azim)


def _tidy(ax, elev: float, azim: float) -> None:
    """Hide axes that a view cannot show: z from above or below, the axis pointing at the viewer in
    a side view, and the x and y tick labels in a view from below (they would land on the panel's
    label); keep about four ticks per axis at steps of 1, 2 or 5."""
    from matplotlib.ticker import MaxNLocator
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_major_locator(MaxNLocator(4, steps=[1, 2, 5, 10]))
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    ax.zaxis.set_rotate_label(False)
    ax.set_zlabel(r"$z$", rotation=0)
    a = math.radians(azim)
    if abs(abs(elev) - 90.0) < 1e-9:
        ax.set_zticks([])
        ax.set_zlabel("")
    elif abs(elev) < 1e-9:
        if abs(math.cos(a)) < 1e-9:
            ax.set_yticks([])
            ax.set_ylabel("")
        elif abs(math.sin(a)) < 1e-9:
            ax.set_xticks([])
            ax.set_xlabel("")
    if elev < 0:
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_ticklabels([])
            axis.set_label_text("")


def sheet(faces: list, window, stem, title: str = "", views=VIEWS, edges: bool = False, lines=None,
          markers=None, ncols: int = 3, panel=(3.6, 3.0)) -> None:
    """A sheet of views of the same faces, exported as stem.png (300 dpi) and stem.pdf."""
    import matplotlib.pyplot as plt
    use_style()
    nrows = -(-len(views) // ncols)
    fig = plt.figure(figsize=(panel[0] * ncols, panel[1] * nrows))
    for k, (label, elev, azim) in enumerate(views):
        ax = fig.add_subplot(nrows, ncols, k + 1, projection="3d")
        draw(ax, faces, window, elev, azim, edges=edges, lines=lines, markers=markers)
        ax.text2D(0.0, 1.0, f"({chr(97 + k)}) {label}", transform=ax.transAxes, va="top")
    fig.subplots_adjust(left=0.0, right=0.99, bottom=0.05, top=0.93 if title else 0.97, wspace=0.05, hspace=0.12)
    fig.text(0.01, 0.01, "Lengths in mm; z is measured up from the top surface of the board's dielectric.",
             ha="left", va="bottom")
    if title:
        fig.suptitle(title)
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=300)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# interactive pages
# ------------------------------------------------------------------------------------------------
PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  body {{ margin: 0; font-family: Arial, sans-serif; color: #272727; background: #FFFFFF; }}
  header {{ padding: 12px 16px 4px 16px; max-width: 980px; }}
  h1 {{ font-size: 18px; margin: 0 0 6px 0; }}
  p {{ font-size: 14px; line-height: 1.45; margin: 4px 0; }}
  .viewer {{ height: 80vh; min-height: 420px; }}
  .viewer > div {{ height: 100%; }}
</style>
</head>
<body>
<header>
<h1>{title}</h1>
{description}
<p>Drag to turn, scroll to zoom, right-drag to move.  Click an entry of the legend to hide or show that group.</p>
</header>
<div class="viewer">{body}</div>
</body>
</html>
"""


def page(faces: list, path, window, title: str, description: str = "", lines=None, markers=None) -> Path:
    """An interactive page of ``faces``: one plotly mesh per group (net or material), the plane grid
    as lines and the ports as markers.  Faces are passed unshaded; plotly lights them."""
    import plotly.graph_objects as go
    from plotly.offline import get_plotlyjs
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    groups: dict = {}
    for poly, col, alpha, label, _ in faces:
        groups.setdefault((label, col, round(alpha, 3)), []).append(poly)
    fig = go.Figure()
    for (label, col, alpha), polys in sorted(groups.items(), key=lambda kv: (kv[0][2] < 0.9, kv[0][0])):
        verts = np.concatenate(polys)
        base = 4 * np.arange(len(polys))
        i = np.concatenate([base, base])
        j = np.concatenate([base + 1, base + 2])
        k = np.concatenate([base + 2, base + 3])
        fig.add_trace(go.Mesh3d(x=verts[:, 0], y=verts[:, 1], z=verts[:, 2], i=i, j=j, k=k, color=col,
                                opacity=float(alpha), flatshading=True, name=label, legendgroup=label,
                                showlegend=True, hovertemplate=html.escape(label) + "<extra></extra>",
                                lighting=dict(ambient=0.55, diffuse=0.6, specular=0.05, roughness=0.9)))
    if lines:
        xs, ys, zs = [], [], []
        for a, b, _ in lines:
            xs += [a[0], b[0], None]
            ys += [a[1], b[1], None]
            zs += [a[2], b[2], None]
        fig.add_trace(go.Scatter3d(x=xs, y=ys, z=zs, mode="lines", line=dict(color="#7F7F7F", width=1),
                                   name="plane grid (FastHenry)", hoverinfo="skip"))
    if markers:
        pts = np.array([m[0] for m in markers])
        fig.add_trace(go.Scatter3d(x=pts[:, 0], y=pts[:, 1], z=pts[:, 2], mode="markers",
                                   marker=dict(size=2, color=COLORS["warm_accent"]),
                                   text=[m[1] for m in markers], name="port terminals",
                                   hovertemplate="%{text}<extra></extra>"))
    e, a = math.radians(24.0), math.radians(122.0)
    eye = 1.9 * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    axis = dict(showbackground=False, gridcolor="#E0E0E0", zerolinecolor="#C0C0C0", color="#272727")
    fig.update_layout(font=dict(family="Arial, sans-serif", size=12, color="#272727"), paper_bgcolor="#FFFFFF",
                      margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(groupclick="togglegroup", itemclick="toggle", bgcolor="rgba(255,255,255,0.8)"),
                      scene=dict(aspectmode="data", xaxis=dict(title="x (mm)", range=list(window[0]), **axis),
                                 yaxis=dict(title="y (mm)", range=list(window[1]), **axis),
                                 zaxis=dict(title="z (mm)", range=list(window[2]), **axis),
                                 camera=dict(eye=dict(x=float(eye[0]), y=float(eye[1]), z=float(eye[2])),
                                             up=dict(x=0, y=0, z=1))))
    lib = path.parent / "plotly.min.js"
    if not lib.exists():
        lib.write_text(get_plotlyjs(), encoding="utf-8")
    body = fig.to_html(full_html=False, include_plotlyjs="plotly.min.js", default_height="100%",
                       default_width="100%", config=dict(displaylogo=False, responsive=True))
    desc = f"<p>{html.escape(description)}</p>" if description else ""
    path.write_text(PAGE.format(title=html.escape(title), description=desc, body=body), encoding="utf-8", newline="\n")
    return path
