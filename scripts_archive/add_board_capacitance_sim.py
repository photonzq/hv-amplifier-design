"""One-off edit: write the simulation of design A with the boards' capacitance into Section 5.17 of the
note, and correct the closed form of Table 30 and Eq. (84) for the drivers' base pins (b13, b14).

The new table and figure carry the placeholder numbers Table Q1 and Figure Q1; renumber_for_board_sim.py
numbers them afterwards.  Every replacement is checked to match exactly once; paragraphs that are
rewritten whole are found by their opening words.

Usage: python add_board_capacitance_sim.py <note.md> [--dry]
"""
import sys
from pathlib import Path

SIM_BLOCK = r"""
**Design A with the boards' capacitance, simulated.** Table 30 scales the design's figures with $1/C_{\mathrm{node}}$ and charges the output stage through Eq. (36). To check both, the boards' capacitances were added to design A's netlist as capacitors to ground (`scripts/board_capacitance_sim.py`). The node's copper and the NPN driver's base pin go to bp, their PNP copies to bn, each driver's emitter net together with its output transistor's base pin (b15, b16) to d1 and d2, the output emitters' copper (e15, e16) to the emitters ahead of $R_O$, and outi's copper to outi. The stoppers are not in the netlist; a picofarad behind a few tens of ohms would add a pole at gigahertz. The netlist holds no lead or trace inductance either, so the runs test the loop, not the followers' local stability, for which Section 5.14 and Table 30's input resistances stand. Each case repeats the runs behind Table 4 with $R_S$ = 47 Ω: the loop gain without load and with 300 pF, 1 nF and 10 nF, the closed-loop response, the ±100 V step and the full-power 2 MHz sine. Table Q1 lists the results and Figure Q1 plots them against $C_{\mathrm{node}}$.

*Table Q1. Design A simulated with the boards' capacitance to ground (`scripts/board_capacitance_sim.py`), with the 47 Ω series resistor, ±120 V rails and the current limiter, as in Table 4. The capacitances are those of Table 30. The slew rate gives both edges of the ±100 V step without load, and $\lvert T(2\ \mathrm{MHz})\rvert$ is the loop gain without load; the closed form of Table 30 follows in brackets. The crossover and the bandwidth are read at the first point of the 50-point-per-decade sweeps where $\lvert T \rvert < 1$ or the gain is 3 dB down, so values 4.7 % apart can stand for the same crossing. The last column gives the full-power 2 MHz sine into 300 pF: the fundamental's amplitude and the THD.*

| Board and compensation | $C_{\mathrm{node}}$, Eq. (84) | Slew rate, ±100 V step, no load | $\lvert T(2\ \mathrm{MHz})\rvert$, no load | Crossover, no load / 10 nF | Phase margin, 0 pF to 10 nF | Small-signal bandwidth, no load / 300 pF | 2 MHz into 300 pF, full input |
|---|---|---|---|---|---|---|---|
| No board (the design), CC1 = CC2 = 3 pF | 13.4 pF | 2252–2272 V/µs (2278) | 3.61 (3.90) | 7.24 / 6.61 MHz | 53.1–61.0° | 13.2 / 11.0 MHz | 98.3 V, 0.48 % |
| Two layers, CC1 = CC2 = 3 pF | 22.8 pF | 1383–1386 V/µs (1342) | 2.16 (2.30) | 4.37 / 4.17 MHz | 71.6–75.2° | 6.0 / 5.5 MHz | 88.7 V, 2.08 % |
| Two layers, CC1 = CC2 = 0 | 16.8 pF | 1833–1843 V/µs (1821) | 2.90 (3.12) | 5.75 / 5.50 MHz | 61.6–68.0° | 9.6 / 8.3 MHz | 95.6 V, 1.45 % |
| 7628, planes beneath the node, CC1 = CC2 = 0 | 38.0 pF | 844–863 V/µs (804) | 1.30 (1.38) | 2.63 / 2.63 MHz | 80.3–81.9° | 3.2 / 3.0 MHz | 69.5 V, 2.33 % |
| 7628, cut out, CC1 = CC2 = 0 | 20.0 pF | 1549–1550 V/µs (1531) | 2.44 (2.62) | 5.01 / 4.57 MHz | 66.7–70.3° | 7.6 / 6.6 MHz | 92.3 V, 1.97 % |
| 7628, cut out, CC1 = CC2 = 3 pF | 26.0 pF | 1213 V/µs (1177) | 1.89 (2.02) | 3.80 / 3.63 MHz | 73.8–76.6° | 5.3 / 4.6 MHz | 84.8 V, 2.22 % |
| 2116, cut out, CC1 = CC2 = 0 | 21.0 pF | 1462–1467 V/µs (1454) | 2.30 (2.49) | 4.57 / 4.37 MHz | 67.1–71.2° | 7.3 / 6.3 MHz | 91.2 V, 2.09 % |
| 3313, cut out, CC1 = CC2 = 0 | 21.6 pF | 1422–1427 V/µs (1415) | 2.24 (2.42) | 4.57 / 4.37 MHz | 67.0–71.0° | 6.9 / 6.0 MHz | 90.5 V, 2.13 % |
| 1080, cut out, CC1 = CC2 = 0 | 22.6 pF | 1356–1363 V/µs (1353) | 2.14 (2.32) | 4.37 / 4.17 MHz | 67.9–71.5° | 6.6 / 5.8 MHz | 89.3 V, 2.20 % |

![Figure Q1](figures/fig24_board_capacitance.png)

*Figure Q1. Design A simulated with the boards' capacitance (Table Q1, `scripts/make_board_capacitance_figure.py`), against the node capacitance of Eq. (84). (a) The slew rate of the ±100 V step without load, both edges, with the closed form of Eq. (23) scaled from the design's 2278 V/µs (dashed) and the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)). (b) The lowest phase margin over loads of 0 pF, 300 pF, 1 nF and 10 nF, with the 50° aim. (c) The small-signal bandwidth without load, with the benchmark's 10 MHz. (d) The THD of the full-power 2 MHz sine into 300 pF. The colours are Figure 32's boards; circles have CC1 = CC2 = 0, squares CC1 = CC2 = 3 pF, and the triangle is the 7628 board with the planes beneath the node.*

The simulation bears out the closed form's scaling:
- *The slew rate follows $1/C_{\mathrm{node}}$.* The simulated steps agree with Eq. (23) within 1.3 % on every board without CC1 and CC2 and with the node cut out where there are planes, within 3.3 % with the capacitors kept, and within 7.3 % on the 7628 board with the planes beneath the node, the simulation being slightly the faster on every board.
- *So does the loop gain at 2 MHz.* The simulated $\lvert T(2\ \mathrm{MHz})\rvert$ lies 5–8 % below the scaled value on every board, as the design's 3.61 lies 7 % below Table F's 3.9, so its ratio to the design's value follows $1/C_{\mathrm{node}}$ within 2.1 %. The crossover follows within the sweep's steps.
- *The margin rises.* On every board the lowest margin over the four loads lies above the design's 53.1°: at 61.6° on two layers without CC1 and CC2, 66.7° on the 7628 board with the cut-out and 67.0–67.9° on the thinner prepregs. The larger node capacitance lowers the crossover faster than the drivers' emitter nets lower $f_{os}$, so the output stage's lag at the crossover falls on every board, as the lags of Table 30 foretell.

What Table 30 does not show is what the lower crossover and slew rate cost:
- *Bandwidth and settling.* The small-signal bandwidth without load falls from 13.2 MHz to 9.6 MHz on two layers without CC1 and CC2 and to 6.6–7.6 MHz on the four-layer boards with the cut-out, below the benchmark's 10 MHz (Table 4) on every board. The ±100 V step into 300 pF still does not overshoot, but it settles to 1 % in 174 ns on two layers and 208 ns on the 7628 board with the cut-out, against the design's 141 ns.
- *Distortion at full power.* A full-power 2 MHz sine needs 1257 V/µs at its zero crossings (Eq. (1)). The design reaches that with 56 % of its slew rate and distorts by 0.48 % into 300 pF. On two layers without CC1 and CC2 the sine needs 69 % of the slew rate and distorts by 1.45 %; on the 7628 board with the cut-out, 81 % and 1.97 %, with 92.3 V of fundamental instead of 98.3 V; on the thinner prepregs, 86–93 % and 2.1–2.2 %. Keeping CC1 and CC2 on the 7628 board with the cut-out puts the slew rate below the requirement, and with the planes beneath the node the amplifier delivers only 69.5 V of fundamental.

Design A thus keeps its stability on these boards with room to spare, but loses part of what the stability was bought for: the node's copper acts as compensation capacitors that cannot be removed. Eqs. (22) and (23) leave two remedies. One is a smaller node: CC1 = CC2 = 0, the cut-out extended beneath the drivers' base pins, and short node traces, with the VAS cascodes placed nearer the drivers (Section 5.15). The other is a front end whose transconductance and slewing current grow in proportion to $C_{\mathrm{node}}$, by 25 % on two layers and 49 % on the 7628 board with the cut-out. That would restore the design's crossover and slew rate and, since $f_{os}$ grows with $C_{\mathrm{node}}$ as well (Eq. (36)), keep the output stage's lag near the design's, at the cost of proportionally more current, and heat, in the input stage and the VAS. This note has not made or simulated that change.
"""

REPLACE = [
    # opening summary paragraph
    ("The planes' capacitance is the price. Beneath the high-impedance node they would add 28.5 pF and push the "
     "slew rate below what a full-power 2 MHz sine needs, so the planes must be cut out beneath the node, which "
     "leaves the drivers' base circuits at 20 nH against 23 nH on two layers. Even the two-layer layout's node "
     "copper, estimated at up to 9 pF, exceeds the 6 pF of the compensation capacitors, which therefore become "
     "trims set on the built board.",
     "The planes' capacitance is the price. Beneath the high-impedance node they would add 30.6 pF and push the "
     "slew rate below what a full-power 2 MHz sine needs, so the planes must be cut out beneath the node, which "
     "leaves the drivers' base circuits at 20 nH against 23 nH on two layers. Even the two-layer layout's node "
     "copper, estimated at up to 9.4 pF, exceeds the 6 pF of the compensation capacitors, which therefore become "
     "trims, to be fitted only if the built board's margin calls for them. Simulated with the boards' capacitances "
     "and without the compensation capacitors, design A keeps a phase margin of at least 61.6° for every load, but "
     "its slew rate, small-signal bandwidth and distortion at full power at 2 MHz become 1830–1840 V/µs, 9.6 MHz "
     "and 1.45 % on two layers and 1550 V/µs, 7.6 MHz and 1.97 % on the 7628 board with the cut-out, against "
     "2250–2270 V/µs, 13.2 MHz and 0.48 % without board, so the node's copper must be kept small or the front end "
     "scaled up with it."),
    # Eq. (84)
    (r"C_{\mathrm{node}} = C_{C1} + C_{C2} + C_{\mu,11} + C_{\mu,12} + C_{\mu,13} + C_{\mu,14} + C_{bp} + C_{bn} ,",
     r"C_{\mathrm{node}} = C_{C1} + C_{C2} + C_{\mu,11} + C_{\mu,12} + C_{\mu,13} + C_{\mu,14} + C_{bp} + C_{bn} + C_{b13} + C_{b14} ,"),
    # 'Which stack-up'
    ("With the cut-out, the node behaves alike on all four (Table 30), and the drivers' emitters and outi decide "
     "in favour of the thickest prepreg.",
     "With the cut-out, the node's traces and pads hold about the same on all four, but the drivers' base pins, "
     "over which the planes remain, add 2.1 pF on the 7628 board and 5.0 pF on the 1080 board (Table 30), and the "
     "simulated slew rate falls from 1550 V/µs to 1360 V/µs (Table Q1). The node, the drivers' emitters and outi "
     "thus all favour the thickest prepreg."),
    # the closing bullets
    ("- adds 20 pF at the drivers' emitters and 17 pF at outi, which the loop's margin and the output transistors' "
     "damping tolerate on this stack-up.",
     "- adds 20 pF at the drivers' emitters and 17 pF at outi, which the loop's margin and the output transistors' "
     "damping tolerate on this stack-up;\n"
     "- still leaves 12.6 pF on the node, with which design A, without CC1 and CC2, keeps margins of 66.7–70.3° but "
     "slews at 1550 V/µs, has 7.6 MHz of bandwidth and distorts by 1.97 % at full power at 2 MHz, against "
     "2250–2270 V/µs, 13.2 MHz and 0.48 % without board (Table Q1), unless the node is made smaller or the front "
     "end is scaled up with it."),
    ("The largest gains thus fall on the output branches and the drivers' links, where Section 5.14 found the "
     "inductance harmless or even protective, while the drivers' base circuits gain little.",
     "The largest gains thus fall on the output branches and the drivers' links, where Section 5.14 found the "
     "inductance harmless or even protective, while the drivers' base circuits gain little. The price, the node's "
     "capacitance, is paid in slew rate, bandwidth and distortion at full power, which the two-layer board pays "
     "too, to a lesser degree."),
    # Section 7, item 4
    ("The reference layout's node copper adds an estimated 9.0 pF on two layers (an upper bound) and 10.4 pF on a "
     "four-layer board with the planes cut out beneath the node, more than the 6 pF of CC1 and CC2, which therefore "
     "become trims set on the built board. With the planes beneath the node, a four-layer board would add 28.5 pF "
     "and push the slew rate below the specification (Section 5.17).",
     "The reference layout's node copper, the drivers' base pins included, adds an estimated 9.4 pF on two layers "
     "(an upper bound) and 12.6 pF on a four-layer board with the planes cut out beneath the node, more than the "
     "6 pF of CC1 and CC2, which therefore become trims, to be fitted only if the built board's margin calls for "
     "them. Simulated with these capacitances and without CC1 and CC2, design A keeps margins above 61° but slews "
     "at 1830–1840 V/µs and 1550 V/µs, has 9.6 MHz and 7.6 MHz of small-signal bandwidth and distorts by 1.45 % "
     "and 1.97 % at full power at 2 MHz (Table Q1). With the planes beneath the node, a four-layer board would add "
     "30.6 pF and push the slew rate below the specification (Section 5.17)."),
    # Section 8
    ("its branches and their breakdown (Tables 28 and 29), the nets' capacitance to ground and its effect on the "
     "loop (Table 30), and Figure 32; results in `sim/results/inductance_breakdown_4layer.json` and "
     "`sim/results/four_layer_loop_effects.json` |",
     "its branches and their breakdown (Tables 28 and 29), the nets' capacitance to ground and its effect on the "
     "loop in closed form (Table 30), with the ratio of Eq. (64) and the cut-out extended beneath the drivers' base "
     "pins, and Figure 32; results in `sim/results/inductance_breakdown_4layer.json` and "
     "`sim/results/four_layer_loop_effects.json` |\n"
     "| `scripts/board_capacitance_sim.py`, `scripts/make_board_capacitance_figure.py` | Section 5.17: design A "
     "simulated with the boards' capacitance to ground, entered through the `cboard` option of "
     "`scripts/hvamp_sim.py` (Table Q1), and Figure Q1; results in `sim/results/board_capacitance_sim.json` and "
     "`sim/results/board_capacitance_curves.json` |"),
]

# paragraphs rewritten whole, found by their opening words
WHOLE = [
    ("where $C_{bp}$ and $C_{bn}$ are the capacitances of bp's and bn's copper to ground from Eq. (83).",
     r"where $C_{bp}$ and $C_{bn}$ are the capacitances of bp's and bn's copper to ground from Eq. (83), and $C_{b13}$ and $C_{b14}$ those of the drivers' base pins behind their stoppers, which a stopper of a few tens of ohms does not separate from the node at the crossover. On two layers they come to 9.4 pF, an upper bound, of which 0.4 pF are the base pins, and on the 7628 board to 30.6 pF. Even with CC1 and CC2 removed, the 7628 board then gives $C_{\mathrm{node}}$ = 7.43 pF + 30.61 pF = 38.0 pF, and by Eq. (23) the slew rate falls to 2278 V/µs × 13.43/38.04 = 804 V/µs, below the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)). On the thinner prepregs, the node's copper holds 47–63 pF and the slew rate falls to 433–566 V/µs. A four-layer board with the planes beneath the node therefore cannot meet the specification. Cutting the planes out beneath the node's copper, L2 under its traces and pads on L1 and L3 above its rows C0 and C2 on L4, leaves the far plane across the core as the reference. The node's copper then holds 12.6 pF on the 7628 board: 6.3 pF for bp, 4.2 pF for bn and 2.1 pF for the drivers' base pins, over which the planes remain. With CC1 = CC2 = 0, $C_{\mathrm{node}}$ = 20.0 pF, the slew rate is 1531 V/µs, and the loop gain at 2 MHz is 2.6 instead of 3.9 (scaled as in Table F). Extending the cut-out beneath the base pins leaves them 0.46 pF and lowers $C_{\mathrm{node}}$ to 18.3 pF, for 0.3 nH more in each driver's base circuit. The cut-out costs inductance where it matters most: the driver base rises from 14.2 nH to 20.1 nH and the link through $C_B$ from 16.8 nH to 26.5 nH, although both stay below the two-layer board's 22.8 nH and 29.5 nH. The closed form takes the cut-out to be wide enough that L2's edges do not matter, which needs a clearance of the order of the distance to the far plane, about 1.3 mm, beside the node's copper. The actual width is a layout decision, and the capacitance it leaves should be checked with a field solver."),
    ("The two-layer board shares the problem.",
     r"The two-layer board shares the problem. Its estimated 9.4 pF already exceeds the 6 pF of CC1 and CC2. With both capacitors kept, $C_{\mathrm{node}}$ would be 22.8 pF and the slew rate 1342 V/µs; with both removed, 16.8 pF and 1821 V/µs, with a loop gain at 2 MHz of 3.1. On either board, the copper takes over the role of CC1 and CC2, which become trims, to be fitted only if the built board's margin calls for them. The simulation below finds margins above 61° without them on every board (Table Q1), and every millimetre of node copper that the layout saves raises the slew rate."),
    ("These nets hold 7.6 pF on two layers and 28.0 pF on the 7628 board,",
     r"These nets hold 7.6 pF on two layers and 28.0 pF on the 7628 board, against the 62.5 pF of the output transistors' collector-base capacitances. On the 7628 board with the cut-out and CC1 = CC2 = 0, the node's larger capacitance more than offsets them in Eq. (36): $f_{os}$ = 153.7 MHz × 19.985/90.475 = 34.0 MHz without load and 153.7 MHz × 19.985/143.93 = 21.3 MHz with 10 nF, against the design's 33.1 MHz and 17.8 MHz. Because the larger node capacitance also lowers the crossover, to 5.1 MHz and 4.8 MHz, the output stage's lag at the crossover falls from 12.9° and 22.0° to 8.5° and 12.8°, and the phase margin rises (Table Q1). The planes also lower the drivers' links from 34.2 nH to 21.6 nH, which Eq. (64) counts as protection of the drivers. With the boards' capacitances and CC1 = CC2 = 0, the ratio $C_E/C_n'$ of Eq. (64) falls by at most 17 % from its design value, 5.9 for the NPN half and 6.9 for the PNP half: to 5.1 and 6.0 on the 7628 board with the cut-out and to 4.9 and 5.8 on two layers, with the drivers' base pins counted in $C_n'$, which bounds the ratio from below. A stopper of a few tens of ohms therefore keeps the drivers' threshold at hundreds of nanohenries (Table 22)."),
]

TABLE30_CAPTION_START = "*Table 30. The boards' capacitance to ground and what it does to design A's loop"
TABLE30_NEW = r"""*Table 30. The boards' capacitance to ground and what it does to design A's loop in closed form (`scripts/four_layer_loop_effects.py`, from the closed-form capacitances of Eq. (83)). Every board column has CC1 = CC2 = 0; the design column is the circuit without board, with CC1 = CC2 = 3 pF. The crossover, the loop gain at 2 MHz and the slew rate scale with $1/C_{\mathrm{node}}$ as in Table F; $f_{os}$ follows from Eq. (36) with $C_{\mathrm{eq}}$ from Eq. (85), and the output stage's lag is $\arctan(f_c/f_{os})$, which reproduces Table E's 12.9° and 22.1° for the design within 0.1°. The output pair's input resistance is Eq. (62) without $r_b$, with $R_S$ = 47 Ω and $f_{T,\mathrm{out}}$ = 60.5 MHz; the design column uses the 15 pF at outi of Section 5.14. Table Q1 compares the slew rate and the loop gain with the simulation.*

| Quantity | Design, no board | Two layers | 7628 | 7628, cut out | 2116, cut out | 3313, cut out | 1080, cut out |
|---|---|---|---|---|---|---|---|
| Node's traces and pads, $C_{bp} + C_{bn}$ | — | 9.0 pF | 28.5 pF | 10.4 pF | 10.1 pF | 10.2 pF | 10.2 pF |
| Drivers' base pins, $C_{b13} + C_{b14}$ | — | 0.4 pF | 2.1 pF | 2.1 pF | 3.5 pF | 4.0 pF | 5.0 pF |
| $C_{\mathrm{node}}$, Eq. (84) | 13.4 pF | 16.8 pF | 38.0 pF | 20.0 pF | 21.0 pF | 21.6 pF | 22.6 pF |
| Slew rate, Eq. (23) | 2278 V/µs | 1821 V/µs | 804 V/µs | 1531 V/µs | 1454 V/µs | 1415 V/µs | 1353 V/µs |
| Loop gain at 2 MHz, no load | 3.9 | 3.1 | 1.4 | 2.6 | 2.5 | 2.4 | 2.3 |
| Drivers' emitters, $C_{d1} + C_{d2} + C_{b15} + C_{b16}$ | — | 7.6 pF | 28.0 pF | 28.0 pF | 43.7 pF | 49.5 pF | 59.9 pF |
| $f_{os}$, no load / 10 nF, Eq. (36) | 33.1 / 17.8 MHz | 36.8 / 20.9 MHz | 64.6 / 40.6 MHz | 34.0 / 21.3 MHz | 30.5 / 20.3 MHz | 29.7 / 20.1 MHz | 28.4 / 19.8 MHz |
| Output stage's lag, no load / 10 nF | 12.9° / 22.0° | 9.4° / 15.4° | 2.4° / 3.6° | 8.5° / 12.8° | 9.0° / 12.8° | 9.0° / 12.6° | 9.0° / 12.2° |
| outi's copper | 15 pF (assumed) | 5.8 pF | 22.4 pF | 22.4 pF | 35.4 pF | 40.2 pF | 48.8 pF |
| Output pair's input resistance, 100 / 400 MHz, large load | +28.8 / +8.3 Ω | +40.9 / +28.7 Ω | +19.6 / +3.5 Ω | +19.6 / +3.5 Ω | +8.3 / +0.9 Ω | +5.5 / +0.6 Ω | +2.0 / +0.2 Ω |
"""


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    dry = "--dry" in args
    path = Path([a for a in args if a != "--dry"][0])
    raw = path.read_text(encoding="utf-8")
    assert "\r\n" not in raw, "note expected with LF line endings"
    s = raw
    for old, new in REPLACE:
        n = s.count(old)
        assert n == 1, (n, old[:80])
        s = s.replace(old, new)
        print("replaced:", old[:70])
    lines = s.split("\n")
    for start, new in WHOLE:
        hits = [i for i, ln in enumerate(lines) if ln.startswith(start)]
        assert len(hits) == 1, (len(hits), start)
        lines[hits[0]] = new
        print("rewrote paragraph:", start[:70])
    # Table 30: caption, blank line, header, rule and ten rows (the old table has nine rows)
    i0 = [i for i, ln in enumerate(lines) if ln.startswith(TABLE30_CAPTION_START)]
    assert len(i0) == 1, i0
    i = i0[0]
    assert lines[i + 1] == "" and lines[i + 2].startswith("| Quantity |"), lines[i + 1: i + 3]
    j = i + 2
    while lines[j].startswith("|"):
        j += 1
    old_rows = j - (i + 4)
    assert old_rows == 9, old_rows
    assert lines[j - 1].startswith("| Output pair's input resistance"), lines[j - 1]
    new_block = TABLE30_NEW.rstrip("\n").split("\n") + SIM_BLOCK.rstrip("\n").split("\n")
    lines[i:j] = new_block
    print(f"Table 30 replaced ({old_rows} rows -> 10) and the simulation block inserted after it")
    s = "\n".join(lines)
    assert s.count("Table Q1") >= 5 and s.count("Figure Q1") == 4, (s.count("Table Q1"), s.count("Figure Q1"))
    if not dry:
        path.write_text(s, encoding="utf-8", newline="\n")
        print("written", path)


if __name__ == "__main__":
    main(sys.argv[1:])
