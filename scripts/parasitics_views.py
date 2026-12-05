"""Drawings of the reference two-layer layout (parasitics/layout_two_layer.py) as the field
solvers see it: sheets of six views (figures/layout_views/) and interactive pages
(figures/layout_pages/).  Nothing is solved; the script builds the geometry and draws it.

Drawings (stems in figures/layout_views/):
  layout_geometry       the whole layout: the capacitance model's surfaces plus the bond wires
  layout_output_stage   close-up of the output stage
  layout_drivers        close-up of the drivers with R_S, the link d1-d2, the outi star and CB
  package_to220         Q15 alone (TO-220 with its inside: posts, bond wires, tab path, die)
  package_to126         Q13 alone (TO-126)
  segments_layout       FastHenry's view of the whole layout: segment boxes, plane grids, ports
  segments_drivers      the same, close-up of the drivers
  segments_to220        FastHenry's view of Q15: leads, posts, bond wires, the tab's plane with its
                        hole and cut corners, and the heat sink's face behind it
  segments_to126        the same for Q13: the U-shaped paddle's plane
  mesh_drivers          FasterCap's input panels around the drivers, with their edges
  pages                 the two interactive pages, layout_geometry.html and layout_segments.html

Usage: python parasitics_views.py [stem ...]      (default: every drawing and the pages)
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parasitics import layout_two_layer as L   # noqa: E402
from parasitics import views as V             # noqa: E402

OUT = ROOT / "figures" / "layout_views"
PAGES = ROOT / "figures" / "layout_pages"

WINDOWS = {
    "layout_geometry": ((-7.0, 101.0), (-6.0, 61.0), (-2.0, 21.0)),
    "layout_output_stage": ((4.0, 92.0), (-6.0, 26.0), (-2.0, 21.0)),
    "layout_drivers": ((25.0, 75.0), (-3.0, 27.0), (-2.0, 20.0)),
    "package_to220": ((13.2, 27.2), (-0.5, 7.5), (-2.0, 20.0)),
    "package_to126": ((30.0, 42.0), (-0.5, 6.0), (-2.0, 17.0)),
    "segments_layout": ((-7.0, 101.0), (-6.0, 61.0), (-2.0, 21.0)),
    "segments_drivers": ((25.0, 75.0), (-3.0, 27.0), (-2.0, 20.0)),
    "segments_to220": ((13.2, 27.2), (-0.5, 7.5), (-2.0, 20.0)),
    "segments_to126": ((30.0, 42.0), (-0.5, 6.0), (-2.0, 17.0)),
    "mesh_drivers": ((25.0, 75.0), (-3.0, 27.0), (-2.0, 20.0)),
}
TITLES = {
    "layout_geometry": "Reference two-layer layout: surfaces of the capacitance model, with the bond wires",
    "layout_output_stage": "Output stage (close-up)",
    "layout_drivers": "Drivers Q13 and Q14 with R_S, the drivers' link, the outi star and CB (close-up)",
    "package_to220": "Q15, MJE15034 in TO-220 (case 221A), with the modelled inside",
    "package_to126": "Q13, KSC3503 in TO-126 (case 340AS), with the modelled inside",
    "segments_layout": "FastHenry's view: segments, plane grids and ports",
    "segments_drivers": "FastHenry's view around the drivers",
    "segments_to220": "FastHenry's view of Q15: segments, the tab's plane and the heat sink's face",
    "segments_to126": "FastHenry's view of Q13: segments, the paddle's plane and the heat sink's face",
    "mesh_drivers": "FasterCap's input panels around the drivers",
}


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    g = L.build()
    print(g.summary())
    stems = args or list(WINDOWS) + ["pages"]
    for stem in stems:
        if stem == "pages":
            continue
        t = time.time()
        win = WINDOWS[stem]
        if stem.startswith("segments"):
            faces, lines, markers = V.segment_faces(g, win)
            V.sheet(faces, win, OUT / stem, TITLES[stem], lines=lines, markers=markers,
                    panel=(5.2, 3.6) if stem == "segments_layout" else (3.6, 3.0))
        elif stem.startswith("mesh"):
            V.sheet(V.mesh_faces(g, win), win, OUT / stem, TITLES[stem], edges=True)
        else:
            big = stem == "layout_geometry"
            V.sheet(V.geometry_faces(g, win), win, OUT / stem, TITLES[stem], panel=(5.2, 3.6) if big else (3.6, 3.0))
        print(f"{stem}: {time.time() - t:.1f} s")
    if "pages" in stems:
        win = WINDOWS["layout_geometry"]
        V.page(V.geometry_faces(g, win), PAGES / "layout_geometry.html", win,
               "Reference two-layer layout of the output stage",
               "Surfaces of the capacitance model (conductors by net, dielectric interfaces by material), "
               "with the bond wires of the inductance model.")
        faces, lines, markers = V.segment_faces(g, WINDOWS["segments_layout"])
        V.page(faces, PAGES / "layout_segments.html", WINDOWS["segments_layout"],
               "FastHenry's view of the reference layout",
               "Every segment as its rectangular box, the parts' own paths faint, the copper pour as its grid.",
               lines=lines, markers=markers)
        print("pages written")


if __name__ == "__main__":
    main(sys.argv[1:])
