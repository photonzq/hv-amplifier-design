# `parasitics`: the layout's inductance and capacitance with FastHenry and FasterCap

This package describes the amplifier's printed-circuit layout, its packages and its connections, draws them in three dimensions, and prepares and runs the two field solvers that give their parasitic inductance (FastHenry) and capacitance (FasterCap). The results become a SPICE network that the simulations of `scripts/hvamp_sim.py` can include. The package depends on NumPy, Matplotlib and plotly, and, to run the solvers, on pywin32 and the two solvers themselves.

## Workflow

1. **Describe the layout.** `layout_two_layer.build()` (with `board=Board4(...)` for the same layout on a four-layer board, with ground planes on L2 and L3) returns a `Geometry` (`geometry.py`) made of nodes, straight conductor segments, copper planes and solids, built from the packages and parts of `packages.py`.
2. **Draw it and check the drawings by eye.** `python scripts/parasitics_views.py` writes sheets of six views to `figures/layout_views/` and interactive pages to `figures/layout_pages/`. Every change to the geometry is drawn again and read before anything is extracted.
3. **Write the solvers' inputs.** `fasthenry.write_input(g, path, freqs, ports, rule=fasthenry.policy(f, level))` writes the segments and the planes for FastHenry; `fastcap.write_input(g, folder, stem)` writes the surface panels of `panels.py` for FasterCap.
4. **Run the solvers.** `fasthenry.run(inp)` drives FastHenry2 through its automation object; `fastcap.run(lst, options)` runs FasterCap in batch mode. `fasthenry.solve(...)` writes, runs and reads in one call.
5. **Read the results.** `fasthenry.read_zc(zc)` gives the frequencies and the matrices Z, R and L; `fastcap.read_matrix(text)` gives the conductor names and the Maxwell capacitance matrix.
6. **Check the tool chain** before it is used: `python scripts/parasitics_checks.py <n>` runs check n of `checks.py` (below).
7. **Write the SPICE network** as a commented include file, and check that its port impedances and capacitances reproduce the extraction.
8. **Run the circuit simulations** with the network included.

Steps 1–6 are in place; steps 7 and 8 come after the extraction of the layout, which has not been run yet.

## How the solvers are run, and what was learned doing it

**FastHenry2.** The Windows build takes no command-line arguments. Python drives it through its automation object `FastHenry2.Document` (`pywin32`): `Run('"<input>" -S _<stem>')` starts a run, `IsRunning` is polled, and the results are read from the file `Zc_<stem>.mat` that the option `-S` makes FastHenry2 write beside the input. The automation object is registered by the installer, so no path is needed. Three details matter:
- FastHenry reads a comment only as a whole line beginning with `*`. A comment after a statement on the same line stops it from reading the file, and it then writes no result at all. The writer puts every comment on a line of its own.
- pywin32's late binding calls a method without arguments when its attribute is read, so `fh.Quit` (without parentheses) closes the program.
- FastHenry writes node names in lower case, so the writer keeps them distinct regardless of case.

FastHenry's multipole products (its default) need two precautions, both found in the checks:
- **No filament may be large against the multipole cubes.** A plane on a fine grid makes the cubes small. A 2 mm trace cut into 7 filaments with the ratio 6 had a middle filament 1.43 mm wide; over a plane at 0.25 mm spacing its inductance per unit length came out 2.2 % high and one resistance 21 % high, the same with 1000 GMRES iterations and a tighter tolerance. The filament rule (`fasthenry.filaments`) therefore keeps every filament below 0.5 mm, using ratios between 1.2 and 2 and more filaments where needed (check 2).
- **Small mutual inductances need multipole order 3 or the direct solver.** With the default order 2 the two off-diagonal terms of a matrix differed by up to 5 % for couplings of 1–5 % of the self terms; the direct LU solver (`-sludecomp`, for problems without a large plane) gives a symmetric matrix, and order 3 (`-o 3`) brought the plane runs to 0.04 % (check 3). The asymmetry of each extracted matrix is a built-in measure of this error and is reported.

Two cautions about the quantities themselves, also from checks 3 and 7: a value per unit length taken from two lengths isolates the uniform line only when the lines are much longer than the separations involved (two traces 10 mm apart, or a lead and the image of its partner 7.6 mm apart); and the mutual inductance of traces several millimetres apart over a plane depends on how far the plane reaches beside them, because the return current under each trace falls off only as $1/y^2$ across the plane. The layout's extraction models the real pour, so it includes this; a closed form for an infinite plane does not.

**FasterCap.** It runs without its window with `-b`, at below-normal priority and with two threads. Its path comes from the environment variable `FASTERCAP_EXE`, else from the `PATH`, else from the installer's default folder under `ProgramFiles(x86)`. Two findings decide how it is used:
- The automatic mode (`-a<e>`) stops when the matrix changes by less than e between two refinements. That is a change, not an error, and the path its refinement takes depends on details as minor as the order of a panel's corners. On a 1 mm cube the same option stopped anywhere between −1.8 % and +0.1 % of the exact value, depending on the scheme and the corner order (check 5). Extractions therefore use series of fixed refinements (`-m<r>`) and report their convergence.
- The value of `-m` is relative to the model's size: on the 1 mm cube `-m0.5` already makes 54 000 panels, and `-m0.3` takes more than a minute. A tight GMRES tolerance (`-t0.0001`) moves the converged cube from +0.15 % to +0.11 % of the exact value.

**An open problem: FasterCap with a dielectric between a conductor and a dielectric interface.** FasterCap solves the isolated sphere, the sphere inside a dielectric shell and the cube to 0.1 % (check 5), and a trace over a plate in air once the copper is at least 0.1 mm thick. With 35 µm copper in air its results jump between refinements (0.266, 0.267, 0.318 pF for one trace), while 0.1 mm and 0.3 mm copper converge smoothly to values that Hammerstad and Jensen's thickness correction brings to one zero-thickness value. On the board, it fails. A trace on the FR-4 board over the plate stops with GMRES at its 1000-iteration limit (residual 0.1–0.5), a matrix whose off-diagonal terms differ by 20–40 % and sometimes a negative capacitance. The failure persists with:
- 0.5 mm thick copper;
- the Galerkin scheme;
- FasterCap's other preconditioners (`-ap`, `-ps`);
- dielectric panels pre-refined to 0.25 mm;
- reference points 1 µm or 2.5 mm off the panels (identical results);
- the trace sunk 10 µm into the board or lifted 10 µm above it;
- the interfaces written the other way round.

The same FR-4 slab between two plates converges, and so does the trace on the board without the plate. A top plate smaller than the slab, which leaves dielectric panels facing the bottom plate through the FR-4, fails again. The trigger is therefore a dielectric interface that faces a nearby conductor across the dielectric, which every microstrip has. The cause inside FasterCap is not known. The capacitance model of the layout waits on a decision about how to proceed (layout_parasitics_plan.md, Section 11).

**Planes.** FastHenry's uniform plane (its G statement) is defined by three corners, so it can stand in any orientation. Its segments are as wide as the node spacing and centred on the nodes, so they overhang the corners by half a spacing; `fasthenry.plane_grid` therefore insets the corners by half a spacing, so that the conductor fills exactly the plate's outline. Holes remove the nodes inside them and every segment touching those nodes, so an opening is the hole widened to the grid, within half a spacing on each side. The drawings take the plane's grid from the same function.

## What each solver is given

**FastHenry** (inductance and resistance, magneto-quasi-static). Every current path is a segment of rectangular cross-section: traces, leads, bond wires, vias and the current paths of the passive parts. Round wires become square segments with the same geometric mean distance, which sets the inductance of a long conductor, and with a conductivity scaled to keep their DC resistance (`geometry.py`). A via is too short for that rule, so its square is chosen to have exactly the plated barrel's partial self-inductance at the board's thickness (`formulas.py`, check 1). The passive parts' own paths (segment kinds `term` and `body`) are left out of the layout's extraction, so that the parts' pads end the traces; `fasthenry.part_geometry` extracts a part on its own.

Five kinds of flat conductor are planes (`geometry.Plane`), each normal to one axis:
- the bottom pour;
- the TO-220s' tabs, with the mounting hole and the two corners that the moulding covers cut out, contacted where the collector strap meets them and at the die;
- the TO-126s' paddles, U-shaped, since the mounting hole cuts through their top edge;
- $R_S$'s tab, which is insulated from the element and so carries only induced currents;
- the heat sink's face, 0.3 mm of aluminium alloy, ten skin depths at 10 MHz.

Their filaments through the thickness put the outermost one at about the skin depth at 100–300 MHz, so that the induced currents flow at the surfaces. The tabs, the paddles and the heat sink's face are planes only for FastHenry; the capacitance model keeps their solids.

**FasterCap** (capacitance, electrostatic, boundary elements). The model is a set of flat panels: the surfaces of the conductors, and the interfaces between dielectrics. Each conductor panel knows the permittivity it faces, and each interface panel the permittivities on its two sides (`panels.py`). Bond wires, dies and the resistive films are left out of this model, because the capacitances at that scale belong to the transistors' and parts' own models. The heat sink is one of the conductors, the net `hs`. The capacitance matrix does not depend on the conductors' potentials, so whether the heat sink is strapped to ground, floating or grounded directly is decided in the netlist, not in the solver's input.

## Why the drawings show panels and segments

A boundary-element model consists of surfaces. A drawing of solid volumes would not show whether a face is in the model, so the drawings draw exactly the panels that FasterCap is given (`views.geometry_faces`, and `views.mesh_faces` with the panels' edges). FastHenry's drawing shows its segments as their boxes, the plane as its grid, and the ports (`views.segment_faces`). One function produces the panels for both the solver and the drawing, so the two cannot disagree. The rendering rules (one polygon collection, shading by face normal, clipping to the window) are described in `views.py`.

## Coordinates and units

Lengths are in millimetres. The heat sink's face is the plane y = 0. The parts stand against it and face +y, and their leads go straight down through the board. z = 0 is the top surface of the board's dielectric, so the top copper occupies 0 < z < 0.035 mm and the bottom copper occupies −1.565 < z < −1.53 mm.

## Sources and assumptions

Every dimension and material value is cited in the module that uses it, and the documents are in `refs/datasheets/`.

| Item | Sources |
|---|---|
| TO-220 outline, including the mounting hole and the bare back's outline | onsemi case 221A, issue AL, document 98ASB42148B (MJE15034/MJE15035 data sheet, p. 5) |
| TO-126 outline, including the mounting hole | onsemi case 340AS, issue O, document 98AON13817G (KSC3503 data sheet, p. 5) |
| Chip resistors | Vishay D/CRCW e3 (document 20035, p. 11) |
| Land patterns | Vishay 28950 (p. 1) |
| FR-4 | Isola 370HR (p. 2) |
| Alumina | CoorsTek 02084 |
| Mould compound | Hitachi CEL-9220HF10 and Panasonic CV8710 |

The assumptions are listed where they are made, and the main ones are these:
- the insides of the TO-220 and TO-126: post lengths, die positions and bond wires;
- the 1210 capacitor's body;
- the termination thickness and the solder stand-off of the chip parts;
- the permittivities of the insulating pads and the capacitor ceramic.

Check 8 compares the TO-220 model with the lead inductances of Vishay's IRF830 data sheet (document 91063, p. 2). At 300 MHz the model gives 6.34 nH (emitter) and 6.57 nH (base) against 7.5 nH for an outer lead, and 5.65 nH (collector) against 4.5 nH for the middle lead and tab. Whether to calibrate the assumed inside to those figures is open (layout_parasitics_plan.md, Section 11).

## Checks

`checks.py` holds the checks of the plan's Section 6; `python scripts/parasitics_checks.py <n>` runs check n, and `python scripts/parasitics_checks.py report` writes all records into `sim/parasitics/checks/README.md`. Each check prints value, reference and source, error and tolerance; the solver files stay in `sim/parasitics/checks/check<n>/`.

| Check | What it tests | Reference |
|---|---|---|
| 1 | FastHenry's partial inductance; the square equivalents of wires and vias | Neumann's formula averaged over the cross-section |
| 2 | a trace over the board's plane; the plane's spacing | Hammerstad and Jensen; an image control |
| 3 | mutual inductance of two traces over the plane | Neumann's formula for the same finite lines; an image control |
| 4 | resistance against frequency | DC exactly; Wheeler's incremental-inductance rule |
| 5 | FasterCap: sphere, sphere in a dielectric shell, cube | exact values |
| 6 | FasterCap with FastHenry: $C'L' = 1/c^2$ in air | uniform medium |
| 7 | a lead pair in front of a vertical plane (the heat sink's face) | Neumann's formula for the same leads; an image control |
| 8 | the TO-220 model | Vishay's lead inductances (a calibration, reported) |

## Modules

| Module | Content |
|---|---|
| `geometry.py` | `Node`, `Segment`, `Plane`, `Solid`, `Geometry`; conductivities; square equivalents of wires and vias |
| `packages.py` | `Board` (two layers) and `Board4` with `STACKUPS` (JLCPCB's four-layer stack-ups of 1.6 mm, Section 5.17 of the note); TO-220 and TO-126 transistors, the TO-220 power resistor, TO-92 and SOT-23 (each from the maker's drawing, with a terminal of its own per pin on the die), chip parts with wrap-around terminations, the standard via (0.4 mm finished hole, 0.8 mm pad) and pads |
| `layout_two_layer.py` | the reference two-layer layout of design A's output stage, second version with the halves joined symmetrically (its docstring describes the board, the placement, why the halves are shifted copies, the joins, the rows on the bottom layer and the net names; option `tab_planes=False` gives the tabs as strips for closed-form estimates); the first version is in `../scripts_archive/parasitics_history/` |
| `panels.py` | surface panels of the conductors and dielectric interfaces, with their permittivities; rectangle arithmetic; aspect-ratio limiting |
| `fasthenry.py` | FastHenry's input from a `Geometry` (segments, planes in any orientation with holes and contacts, ports, frequencies), the filament rule, the automation runner, the reader of the impedance files, a part on its own |
| `fastcap.py` | FasterCap's input from the panels (one file per permittivity faced, dielectric panels with their own reference points, lengths in metres), the runner, the reader of the capacitance matrix, the two-terminal capacitance |
| `formulas.py` | closed forms: Neumann's formula and the exact partial inductances of rectangles, discs and tubes; Hammerstad and Jensen's microstrip |
| `checks.py` | the checks of the tool chain (layout_parasitics_plan.md, Section 6), run by `scripts/parasitics_checks.py` |
| `views.py` | the geometry, mesh and segment drawings, sheets of views, interactive pages |
