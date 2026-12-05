# Plan: simulating design A with the inductances and capacitances of a two-layer layout

This plan accompanies the note and is not part of it. The geometry of the packages and of the reference layout is built and drawn (Section 8). The solver interface is written and its checks have been run (Section 6). The layout itself has not been extracted or simulated yet.

## 1. What the simulation must answer

Section 5.14 of the note estimated by hand where lead and trace inductance matters. The estimates rank the risks but cannot settle them, for three reasons: the loops interact (both drivers, both output transistors, CB and CDD between the halves, the collectors' decoupling), the frequencies involved lie near or above the drivers' $f_T$, and the inductances themselves are guesses until a layout exists. The simulation should therefore answer five questions for design A, in this order of importance.

1. Does the output stage oscillate locally, without load, with 300 pF and with 10 nF, once the leads and traces of a realistic two-layer layout are in the netlist? If it does, at what frequency, and in which loop?
2. How large must a resistor at each driver's base be, and one at each output transistor's base, to remove the oscillation with margin, and what do they cost in phase margin, slew rate and distortion?
3. How much does the main loop's phase margin change (Eq. (37) loop gain with the layout)?
4. Does the inductance in the limiter's sense loop change the 300 pF edge (Eq. (66))?
5. How much second harmonic does the layout itself add at 2 MHz into 300 pF (Eq. (67))?

The MOSFET variant (Section 6.2) uses the same layout with other packages and can follow once design A is done.

## 2. The reference layout

The extraction needs a concrete layout. The reference layout of the output stage and its connections, drawn with the rules of Section 5.14, is built in `parasitics/layout_two_layer.py` and drawn in `figures/layout_views/` and `figures/layout_pages/`.

**Board.** Two layers, 1.6 mm FR-4, 35 µm copper on both sides (70 µm is an option for the rails). The bottom layer is a continuous ground pour from 9.0 mm in front of the heat sink inwards. Below the row of pins it carries the two rails and five rows that let the other connections cross without cutting the pour: C0, C1 and C2 (the DC links of QB and QC), O (outi, with the outi star at its middle) and D (the links d1 and d2). The top layer carries the parts, the signal traces and the decoupling, with ground vias beside every ground pad. Every via is the standard 0.4 mm finished hole with a 0.8 mm pad (Eurocircuits' classification table of 07/05/2024: drill class B, pattern class 5; KiCad's default), and no two copper features of different nets come closer than 0.2 mm.

**Symmetry.** Every part on the heat sink shows the board the same pin order, so the PNP half is a shifted copy of the NPN half, not its mirror image. The layout (second version; the first is in `scripts_archive/parasitics_history/`) therefore makes the joins between the halves symmetric: the emitter resistors meet at the outi star midway between their outi pads, with $R_S$ and $R_F$ taken from there; $C_B$ joins bp and bn at the VAS taps, midway between the drivers' base pins; $R_D$ and $C_{DD}$ sit midway between the drivers' emitters; and the output transistors' stoppers stand perpendicular to the row of pins, so that d1 and d2 are equally long. QB and QC need only thermal contact (their high-frequency currents go through $C_B$ and $C_{DD}$), so they stand beside the output transistors, and $R_S$ takes the place between the drivers. The closed-form breakdown (note, Section 5.15, Table 27) gives equal branches in both halves within 0.2 nH, except the output emitters' paths to the star (32.3 and 41.5 nH), which differ through mutual inductance alone.

**Alternatives not taken.** Mounting the PNP half on the opposite face of a heat-sink bar through the middle of the board would make the halves point-symmetric, with every connection identical, at the price of different mechanics. A four-layer board with ground planes on layers 2 and 3 is quantified in Section 5.17 of the note (`Board4`, `inductance_breakdown.py four`, the FastHenry checks in `four_layer_checks.py`, `branch_fasthenry.py` and `loop_fasthenry.py`); the heat-bar arrangement remains to be quantified.

**Heat sink.** An aluminium extrusion along one edge of the board, a 96 × 45 mm face in the model. Q15, Q16 (TO-220) and Q13, Q14 (TO-126) are mounted on its vertical face over insulating pads, as Section 3.1 requires, with their bodies 4 mm above the board and their leads straight down through the board. QB and QC (TO-92) stand against it for thermal tracking, and $R_S$ (a TO-220 power resistor, whose tab is isolated from its element inside the package) is mounted on it directly. The heat sink is its own net, `hs`, in both field models; how it is connected (grounded through a strap, floating, grounded directly) is set in the netlist (Section 12).

**Placement along the heat sink** (centres): Q15 at 20.2 mm, QC 28.6, Q13 36.0, $R_S$ 45.5, Q14 64.0, QB 71.1, Q16 79.3. The TO-92s face the heat sink with their flat faces, which puts their pins in the order E, B, C along the row. On the board, next to the pins:

| Part | Package | Position |
|---|---|---|
| Collector decoupling, one per collector | 1210 MLCC, 250 V, 100 nF–1 µF | at each collector pin, ground end through a via into the pour |
| Bulk decoupling, one per rail | radial electrolytic | within 20 mm of the output transistors' collectors (where the rail strips end) |
| $R_{O1}$, $R_{O2}$ | 2512 thick film | at each output transistor's emitter pin; their outi pads join at the outi star midway between them, through equal runs on row O |
| QL1, QL2 and $R_{L1}$, $R_{L2}$ | SOT-23 and 0603 | beside $R_O$, tapping its pads (Kelvin taps) |
| QB, QC | TO-92 | on the heat sink beside Q16 and Q15, flat faces against it; their DC links run on rows C0–C2 |
| RD, CDD | 0805, 1206 | midway between the drivers' emitters, between the vias of d1 and d2 |
| Base stoppers RX13, RX14 (drivers), RX15, RX16 (output transistors) | 0603 | at each base pin; the pads are always fitted and the netlist makes each part a resistor or a 0 Ω link; the output transistors' stoppers stand perpendicular to the row of pins, with a via at their far end down to row D |
| Node bp, bn | traces | from where the VAS cascodes Q11 and Q12 connect to the drivers' stoppers, with CC1, CC2 (1206) beside them; CB between the two VAS taps, midway between the drivers' base pins |
| outi | trace | the outi star, joined to $R_S$'s outi lead by a 5 mm trace; $R_F$ (three 1.3 kΩ parts in series) starts at the star and runs up the middle of the board, passing between CB's pads |
| Output connector | vertical SMA | in front of $R_S$, its legs into the pour |
| Input connector, $R_{TERM}$, $R_G$ | at the front end, 40–60 mm away | with their own return to the input's ground point |

Only the output stage and the loops that couple to the input are modelled in full. The front end enters as its nodes (bp, bn, the inverting input) and as the input and feedback loops, which Eq. (67) needs.

## 3. Realistic models of the leads, packages and traces

Every conductor is modelled from its real geometry, not from an assumed inductance. The geometry comes from the following sources, each cited where it is used.

- **TO-220 and TO-126 packages.** The outside (body, tab, lead width, thickness, pitch and length, the mounting holes, and the outline of the TO-220's bare back) comes from the package drawings in onsemi's data sheets of the MJE15034 and the KSC3503. The inside (lead frame to the die, bond wires) is not published. It is modelled as the lead continued to the die position plus a bond wire, whose length is set so that the TO-220 model reproduces Vishay's 7.5 nH (outer lead) and 4.5 nH (tab and middle lead) between a point 6 mm out on the lead and the die (IRF830 data sheet, document 91063, p. 2). This calibration is documented as an assumption, and the TO-126 inside is scaled from it.
- **Bond wires.** Aluminium or gold wire of a stated diameter; the result's sensitivity to the diameter is reported.
- **Traces, pours and vias.** Copper of the stated thickness; vias as plated barrels of the board's drill size; the pour with its real cut-outs.
- **Passive parts.** The current path of each part's body (2512, 1206, 0805, 0603, the TO-220 power resistor, the MLCC's electrodes as one block), so that the extraction gives the mounted part's inductance. The MLCCs' internal inductance can come either from the manufacturer's model (download-only, like the transistor models) or from the geometry's block; this is still open (Section 11).
- **Materials.** Copper 58 MS/m; the lead frame's copper alloy and the bond wire's metal from typical published conductivities; FR-4 with $\varepsilon_r$ and loss tangent from a laminate data sheet at 100 MHz–1 GHz; the insulating pad's thickness and permittivity from its data sheet once a pad is chosen (0.15 mm and 4.5 until then).
- **Frequency dependence.** The conductors are subdivided into filaments, so that FastHenry includes the skin and proximity effects from 1 MHz to 1 GHz. The resistance then rises with frequency as it does in the real conductors, which damps the resonances of Section 5.14 more than the lossless estimates allow.

## 4. Extraction with FastHenry and FasterCap

**What each solver gives.** FastHenry computes the impedance matrix $\mathbf Z(f) = \mathbf R(f) + \mathrm{j}\omega\mathbf L(f)$ between ports defined on the conductor network, including every mutual inductance, the ground pour and the skin effect. FasterCap computes the capacitance matrix between nets, including the board's dielectric and the mouldings.

**The solvers on this machine.** FastFieldSolvers' Windows bundle 5.2.0 is installed, with FastHenry2, FastCap2 and FasterCap. No program called FasterHenry exists in it: FasterCap is the newer capacitance solver, and FastHenry2 is the inductance solver. FasterCap runs as a console program with its batch switch (`-b`) and writes its capacitance matrix to a file. FastHenry2's Windows build takes no command-line arguments; it is driven through its automation object `FastHenry2.Document` from Python (pywin32): `Run` with the input file and options, `IsRunning` until it finishes, then `GetInductance`, `GetResistance` and `GetFrequencies`. The programs' paths come from environment variables, so no path is written into the code. FasterCap is LGPL 2.1 or later; the solvers are called, not redistributed.

**Ports.** Each branch that the SPICE netlist needs becomes one FastHenry port, so that the extracted matrix maps one to one onto SPICE elements. The branches are about 30–40:

- the node to each driver's die base (bp to Q13, bn to Q14), through the stopper's pads RX13 and RX14;
- each driver's die emitter to its link node (d1, d2), and each link node to its output transistor's die base, through RX15 and RX16 and their vias;
- each output transistor's die emitter through $R_O$ to outi, with the limiter's two taps as separate small ports;
- each collector, from the die through the tab and pin to its decoupling capacitor, and each capacitor's ground end through its via into the pour;
- outi through $R_S$ to the output connector, and the connector's shell to the pour;
- outi through $R_F$ to the inverting input, $R_G$ to the input's ground point, the input connector to the non-inverting input and its shell to the pour;
- the pour itself, as ports from one reference point (the input's ground point) to each place where a current enters it;
- the heat sink's strap, from the heat sink to the pour (Section 12).

**Conductors that carry only induced currents.** The TO-220s' tabs, the TO-126s' paddles, $R_S$'s tab and the heat sink's face lie in front of or behind the loops, and the eddy currents in them oppose the loops' fields. The estimates of Section 12 put the effect at 10–15 % of the external base–emitter lead pairs' inductance (the heat sink) and at 29–42 % per unit length of the TO-220's bond-wire pair (its own tab). FastHenry therefore gets each of them as a uniformly discretised plane (its G statement) with its holes. The filaments are concentrated towards both faces (`nhinc`, `rh`), so that the induced currents flow at the surfaces as the skin depth demands (8 µm at 100 MHz in the lead frame's alloy). The collector post and the die join the tab at their contact points. The tab then carries the collector current from the post to the die as well, spreading as it really does, in place of the single 6 mm strip of the first version. This is now built: the geometry's planes stand normal to any axis (`geometry.Plane`), the packages give their tabs and paddles as planes with the outline of their solids, and the layout gives the heat sink's face as a plane (option `heat_sink_face`). The drawings `segments_to220` and `segments_to126` show them as FastHenry's grids.

**Nets for FasterCap.** bp, bn, d1, d2, the base pins b13–b16, the dies' bases, outi, the output connector, the collectors (rails), the inverting and non-inverting inputs, the pour and the heat sink.

**Convergence.** Each extraction is repeated with the filaments and panels refined, and a result is used only when it changes by less than a stated tolerance, extrapolated (Richardson) where the refinement allows it.

## 5. From the extraction to the SPICE netlist

- The port inductance matrix at a reference frequency in the range of interest (about 300 MHz) becomes coupled inductors: one inductor per port and a `K` element for every mutual coupling above a threshold (for example $|k| > 0.01$), with the matrix checked to be positive definite.
- The rise of each port's resistance with frequency becomes a short R–L ladder fitted to FastHenry's $R(f)$ from 1 MHz to 1 GHz.
- The capacitance matrix becomes branch capacitances between the nets.
- A generated include file holds the whole network, and `scripts/hvamp_sim.py` gets an option, off by default, that wraps each transistor so that its die terminals become internal nodes and connects them through the include file instead of directly. Every existing result stays reproducible with the option off.
- A check compares the SPICE network's port impedances, computed by ngspice, with FastHenry's at five frequencies from 1 MHz to 1 GHz, and its capacitances with FasterCap's, each printed as value, reference, error and tolerance.

**Documentation of the network.** The include file is written to be read, not only run.
- A header explains the node names, each named after its place (for example `Q13.B.pad` or `Q13.die_B`), the solver runs it comes from (input file, refinement, frequency) and the reference frequency of the coupled inductors.
- Every inductor carries a comment naming the physical branch it stands for (for example, Q13's base path from its pad through the lead, post and bond wire to the die). Every coupling coefficient names its two branches, every capacitance its two nets, and every R–L ladder the branch whose $R(f)$ it fits.
- The heat sink's node `hs` and its connection (strap, floating, direct) are explained where they appear.
- A schematic of the parasitic network over the output stage's circuit, drawn with `scripts/schematic_style.py`, shows the same elements with the same names: the lead and trace inductances, the heat sink's node with the pad capacitances and the strap, and the largest couplings. The note's new section explains it.

## 6. Checks of the tool chain before it is used

Each check runs on its own and prints the computed value, the reference, the error and the tolerance (no test suite): `python scripts/parasitics_checks.py <n>`, records in `sim/parasitics/checks/`. Where a closed form holds only for infinite lines, the check compares FastHenry with an exact value for the same finite geometry and reports the closed form separately (checks 3 and 7).

1. **FastHenry, straight conductors with no return nearby.** A lead bar and the square equivalent of a round wire against Neumann's formula averaged over the cross-section: 0.000 % and +0.002 %. The plated via's square, chosen for the via's length, matches the barrel exactly; the geometric-mean-distance rule alone would have been 1.2 % low. Eq. (59) is the high-frequency form: 0.4–0.9 % below a thin tube and 6–7.5 % below a solid wire with uniform current.
2. **FastHenry, a trace over the board's plane** (0.5, 1 and 2 mm traces): within ±0.06 % of Hammerstad and Jensen at 0.25 mm spacing, and within ±0.1 % at the layout's 1.5 mm pour spacing. Eq. (58) lies +3.2 %, +1.4 % and −2.8 % from FastHenry.
3. **FastHenry, two parallel traces over the plane.** The mutual inductance matches Neumann's formula for the same finite lines to +0.4 % and +0.05 % (5 and 10 mm apart, direct solver). The plane matches the exact image control to +1.0 % (2 mm apart, long lines). Eq. (68) is right for long runs (−0.9 % and −0.3 %), but it overstates runs as long as their spacing, by 5.5 % at 5 mm and 22 % at 10 mm.
4. **FastHenry, resistance against frequency.** Exact at DC; within −1.3 % to −3.7 % of Wheeler's $R_s/(\pi a)$ for a square bar at 0.1–1.6 GHz, rising as $\sqrt f$.
5. **FasterCap, sphere, coated sphere and cube.** Extrapolated sphere −0.003 %; sphere in a dielectric shell +0.075 %; cube +0.11 % with fixed refinements. FasterCap's automatic stopping rule is unreliable (the same cube stopped between −1.8 % and +0.1 %).
6. **FasterCap with FastHenry, $C'L' = 1/c^2$ in air**, with 0.1 mm copper; result in the README of `sim/parasitics/checks/`. The effective permittivity on FR-4 cannot be checked: FasterCap fails whenever a dielectric interface faces a nearby conductor through the dielectric (`parasitics/README.md`, "An open problem").
7. **FastHenry, a lead pair in front of the heat sink's face as a vertical plane.** The image control matches Neumann's formula for the same leads to −1.5 %. The vertical plane matches the image control to −0.07 % at 0.7 mm spacing (30 and 60 mm leads). The image result of Section 12 is right for long leads (+0.3 %) and 12 % high for 10–20 mm leads.
8. **The TO-220 model against Vishay's figures.** At 300 MHz the model gives 6.34 nH (emitter) and 6.57 nH (base) against 7.5 nH, and 5.65 nH (collector) against 4.5 nH. The calibration of Section 3 is open (Section 11, item 8).
9. The SPICE network against the extraction (Section 5): later.

## 7. The simulation runs

Each run is listed with what it answers and its approximate cost.

| Run | What it answers | Cost |
|---|---|---|
| A. Loop gain (Eq. (37)) without load, with 300 pF and with 10 nF | question 3 | minutes |
| B. Impedance of bp, bn, d1, d2, the dies' bases and outi from 1 MHz to 3 GHz, at idle and at quasi-static output voltages of −100, 0 and +100 V, without load and with 300 pF, with the heat sink strapped, floating and grounded directly | question 1: where the impedance's real part is negative at a zero of its reactance | tens of AC runs, minutes |
| C. A 1 ns current pulse into bp at idle, without load and with each load, and the decay of the ringing | question 1 in the time domain | a few transient runs with a 20–50 ps step |
| D. Runs A–C with RX13, RX14 = 0, 10, 22, 47 Ω and RX15, RX16 = 0, 2.2, 4.7 Ω | question 2 | about three times A–C |
| E. The ±100 V step into 300 pF with the layout, and the limiter's current | question 4 | a few minutes |
| F. Full power at 2 MHz into 300 pF with the layout, distortion by harmonic | question 5 | the heaviest; one run per layout variant |

**Model limits, bracketed.** The oscillation frequencies of Section 5.14 lie near and above the drivers' $f_T$, where the cards are weakest. Runs B and C are therefore repeated with the drivers' cards given excess phase (PTF = 20° and 40°) and 10 Ω more base resistance, each change documented in `sim/models/README.md` as the existing patches are. The answer to question 1 is then a range, not one number.

**Sensitivity.** All extracted inductances scaled by 0.5 and 2, so that the result shows how much margin the layout has.

## 8. Three-dimensional views and documentation

**Views.** Every geometry is rendered before it is used: a sheet of six views (top, bottom and four oblique views) with the board and package bodies semi-transparent and each net in its own colour, and an interactive page in the browser (plotly, with `plotly.min.js` stored beside the pages so that they work offline). There are views of the whole layout, of the output stage and of the drivers close up, of each package model with its inside, of FastHenry's segments and of FasterCap's panels. Every render is checked by eye for geometry, pins and label clashes before it is used. The views that the note uses go to `figures/`, and the interactive pages are linked from the note rather than embedded.

**Drawing code.** The drawing code is part of the package (`parasitics/views.py`), which imports nothing from other projects and has its own documentation (`parasitics/README.md`). For a boundary-element solver the drawings show the panels themselves, so that what is drawn is what is solved (the README explains why).

**Workflow document.** `parasitics/README.md` describes each step with its command: describe the layout, render and check it, write the solver inputs, run the solvers, read the results, write the SPICE include file, check it against the extraction, and run the simulations. Every script takes its paths as arguments, contains no machine path, and is indexed in `scripts/README.md`; one-off scripts go to `scripts_archive/` with an index row.

**Software layout.**

| Path | Content | State |
|---|---|---|
| `parasitics/geometry.py` | nodes, segments, planes normal to any axis, solids; conductivities; square equivalents of round wires and vias | in place |
| `parasitics/packages.py` | TO-220 (transistor and power resistor), TO-126, TO-92, SOT-23, the chip sizes, vias and pads, each from its drawing | in place |
| `parasitics/layout_two_layer.py` | the reference layout of Section 2, with the base stoppers as an option | in place |
| `parasitics/panels.py` | FasterCap's surface panels of the conductors and dielectric interfaces, with their permittivities | in place |
| `parasitics/views.py` | the static views and the interactive pages | in place |
| `parasitics/fasthenry.py`, `parasitics/fastcap.py` | input writers, solver calls and result readers | in place |
| `parasitics/formulas.py` | the closed forms of the checks and of the via's square | in place |
| `parasitics/checks.py`, `scripts/parasitics_checks.py` | the checks of Section 6 and their runner | in place; checks 1–8 run, 9 later |
| `parasitics/spice.py` | the include file, documented as Section 5 requires, and its check against the extraction | later |
| `parasitics/README.md` | the workflow and the code's documentation | in place; extended with each module |
| `scripts/parasitics_views.py`, `scripts/heat_sink_numbers.py` | the drawings; the estimates of Section 12 | in place |
| `sim/parasitics/<layout>/` | solver inputs and outputs, JSON results, the include file | later |

## 9. What the note would gain

A new Section 5.15 (or an extension of 5.14) with the reference layout's views, a table of the extracted inductances and capacitances against Table 25's estimates, the answers to the five questions, the stopper values and their cost, and Section 7's items 4, 12 and 13 updated. The workflow and the package would be described in the Appendix and in Section 8.

## 10. Order of work

1. Decisions on Section 11: taken, except the decoupling capacitors' model.
2. Geometry of the packages and of the reference layout, with views: built and drawn.
3. The solver interface (writers, runners, readers, the vertical planes) and the checks of Section 6: done.
4. Extraction, convergence and the SPICE include file with its documentation and check.
5. Simulation runs A–F.
6. The note's new section.

## 11. Decisions

1. **Solver route.** FastFieldSolvers' Windows bundle, which is installed: FastHenry2 through its automation interface, FasterCap in batch mode.
2. **Board and placement.** The two-layer stack-up and the placement of Section 2, with the drivers on the main heat sink as Section 3.1 recommends.
3. **Base stoppers.** Pads in the layout for all four (RX13–RX16), values set in the netlist, so that runs D can try them.
4. **Decoupling capacitors.** Open: the manufacturer's model of a chosen MLCC, or the inductance of the geometry's block. Until it is decided, the geometry's block is used.
5. **Drawing code.** In this package, with no dependence on another project.
6. **Scope.** Design A first, the MOSFET variant afterwards.
7. **The capacitance model.** Open. FasterCap fails on a trace over the pour through the FR-4 (Section 6, check 6), which is the configuration of almost every capacitance in the layout. Possible routes: try FastCap2 from the same bundle, which reads the same files but needs a mesh refined in advance; ask FastFieldSolvers, after reading their white paper on dielectrics; or compute the capacitances that matter by other means (microstrip formulas and two-dimensional solutions for traces over the pour, parallel plates for the pads under the tabs) and keep FasterCap for what lies in air.
8. **The TO-220's inside.** Open. Calibrate it to Vishay's 7.5 nH and 4.5 nH (Section 3), which would need a shorter collector path and a longer emitter path than the drawing-based model has, or keep the geometric model and bracket it with the sensitivity runs of Section 7.

## 12. The heat sink in the field models

The heat sink is the largest conductor near the output stage. Every lead loop and every tab faces it, so it affects both the inductances and the capacitances, and its electrical connection is a choice of the build: insulated and grounded, insulated and floating, or "hot", with a tab bolted to it directly. The question is whether that choice changes the field problems or only the circuit. The numbers below come from `scripts/heat_sink_numbers.py`.

**What the connection does not change.** FasterCap solves for the charges on conductors held at given potentials. Its result, the Maxwell capacitance matrix, depends only on the geometry and the dielectrics, not on the potentials. The heat sink is one conductor of the model, with its own row and column. Whether it is grounded, strapped, floating or tied to a collector is decided by how the netlist connects its node `hs`. A floating heat sink is that node with no DC path; a 1 GΩ resistor to ground keeps ngspice's DC solution defined without changing the AC result. Mounting a tab hot merges two conductors, and merging conductors is exactly the sum of their rows and columns, for the same geometry. FastHenry's eddy currents are set by the time-varying field of the loops, the heat sink's conductivity and its shape, not by its potential. The same two field models therefore serve every connection.

**What the mounting does change: the geometry.**
- *The pad.* A hot tab touches the heat sink, so the pad's capacitance disappears into the merged conductor and the leads lie 0.15 mm closer to the heat sink's face. In this design a shared hot heat sink would short the rails (Q15's collector is the positive rail, Q16's the negative one), and QB's collector is the bias node. A hot mounting would therefore need a separate heat sink for each collector net, at the rail voltage and so touchable at 120 V, and an insulated QB. The reference layout uses the insulated mounting.
- *The pads' capacitance.* With the pads, each tab couples to the heat sink through $C = \varepsilon_0 A / \sum_i (t_i/\varepsilon_{r,i})$.
  - The TO-220's bare back is $A = D\,H_1 - \pi P^2/4 + D_1 (E_1 - H_1) = 10.10 \times 6.22 - \pi \times 3.85^2/4 + 8.63 \times 6.56 = 107.8$ mm². Through 0.15 mm of pad with $\varepsilon_r = 4.5$ (assumed until a pad is chosen) this gives 28.6 pF, without fringing.
  - The TO-126's paddle (assumed 6 × 7 mm less the hole, 34.0 mm²) lies 0.30 mm inside the body, behind moulding of $\varepsilon_r = 3.55$. Through that and the pad it couples 2.6 pF.
  - $R_S$'s element couples 3.0 pF to its tab through 0.6 mm of alumina. Since that tab is on the heat sink, the heat sink couples about 1.5 pF to each of outi and out.
- *The leads' image.* Two leads $b$ apart, carrying opposite currents in a plane parallel to a conducting face at distance $d$, have images that carry the opposite currents $2d$ behind them. The images take $M' = (\mu_0/2\pi)\ln\left(1 + b^2/4d^2\right)$ from the pair's inductance per unit length $L' = (\mu_0/\pi)\ln(b/\mathrm{GMR})$, which holds above about 1 MHz, where the aluminium is many skin depths thick.
  - TO-220, pins 1 and 3: $b$ = 5.08 mm and $L'$ = 1.148 nH/mm. With $d$ = 2.815 mm (insulated) the image takes 10.4 %, with $d$ = 2.665 mm (hot) 11.3 %. Over the 3.5 mm of lead that faces the heat sink this is 0.42 nH against 0.45 nH.
  - TO-126: 13.5 % insulated against 15.0 % hot.

  The mounting changes these lead pairs' inductance by about 1 %, which is negligible. The heat sink's presence (10–15 %) is not.
- *The tab's image.* The TO-220's bond wires run from 1.39 mm (at the posts) to 0.25 mm (at the die) in front of the tab's front face. There the image takes 29 % and 42 % of $L'$ per unit length. These are bounds for long lines, since the wires are 2.8 mm long and converge, but they show that the tab must carry induced currents in the model whatever the mounting (Section 4).

**One effect that needs both solvers together.** With the heat sink grounded through a strap of inductance $L_s$, the node `hs` sees two things in parallel with $L_s$: the pads of the tabs on the rails ($2 \times 28.6 + 2 \times 2.6 = 62$ pF, the rails being AC grounds through their decoupling) and the heat sink's own capacitance to its surroundings (perhaps 20 pF). The node resonates at $f = 1/(2\pi\sqrt{L_s C_{hs}})$, which is 83–285 MHz for $L_s$ = 5–45 nH. Near that frequency the heat sink floats, and the signal nodes coupled to it are coupled to each other through it: QB's collector, $R_S$'s element at the output, and the base leads by fractions of a picofarad. Neither solver alone shows this. FasterCap's matrix with the node `hs`, FastHenry's inductance of the strap and the heat sink, and the netlist together do, which is why run B includes the three connections.

**Validity.** The heat sink's 96 mm length is a tenth of a wavelength at 312 MHz and half a wavelength at 1.56 GHz. The quasi-static models hold for couplings through the heat sink up to about 300 MHz. The small loops, a few millimetres across, stay quasi-static to several gigahertz. The drivers' oscillation frequencies estimated in Section 5.14 (0.7–1 GHz for the KSC3503 with the card's base resistance) lie above 300 MHz. Any coupling through the heat sink found there would need a full-wave check, for example with openEMS, before it is believed.

**What the model does about it.**
- The heat sink is the conductor `hs` in FasterCap's model and a plane facing the parts in FastHenry's, with one run without it to show its effect.
- The tabs, the paddles and $R_S$'s tab are planes too (Section 4).
- The strap is a FastHenry segment from the heat sink to the pour.
- The netlist offers the three connections, each documented as Section 5 requires.
- The model assumes clip mounting. A screw through a tab's hole, at the heat sink's potential, adds a path that is not modelled.
