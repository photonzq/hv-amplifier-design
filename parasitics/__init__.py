"""Parasitic inductance and capacitance of the amplifier's layout, with FastHenry and FasterCap.

The package describes a printed-circuit layout, its packages and its connections as straight
conductor segments, planes and solids (geometry.py, packages.py, layout_two_layer.py), turns it
into the surface panels of a boundary-element model (panels.py), draws it in three dimensions as
the solvers see it (views.py), writes the input files of the field solvers FastHenry and
FasterCap, runs them and reads their results (fasthenry.py, fastcap.py), and checks the tool
chain against closed forms (checks.py).
README.md describes the workflow step by step.

Units are millimetres throughout.  The z axis points up from the top surface of the board's
dielectric, so the top copper lies at 0 < z < t_cu and the bottom copper at
-h_d - t_cu < z < -h_d, where h_d is the thickness of the dielectric.
"""
