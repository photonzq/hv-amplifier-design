"""One-off edit of the note: Section 5.17 gains why the boards' copper costs what it does, what a different
pole arrangement and a larger front end win back, how to make the poles adjustable on a prototype and the
layout rules for the node (with the field solution of a ground cut-out); a new Section 5.18 treats the
cable to the load (coaxial cables of five impedances, open balanced lines, two coaxial cables, twinax,
triax with a driven guard, and the commercial amplifiers' documents); pointers are added in the summary,
Sections 1, 5.1, 7 and 8 and the references.  New tables, figures and equations carry placeholder
numbers (Table Q1, Figure Q1, Eq. (Q1), ...), which renumber_for_layout_cable.py replaces.

Usage: python add_layout_cable_sections.py <note.md>
"""
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
assert "\r\n" not in text


def replace_once(old, new):
    global text
    n = text.count(old)
    assert n == 1, (n, old[:120])
    text = text.replace(old, new)


# ---------------------------------------------------------------- the summary at the top
replace_once(
    "against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board, so the node's copper must be kept small or the front end scaled up with it. FastHenry",
    "against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board. The copper over-compensates the loop: it lowers the crossover in proportion to $1/C_{\\mathrm{node}}$ but raises the output stage's pole in proportion to $C_{\\mathrm{node}}$, and it raises the distortion because the VAS must deliver more current while the copper dilutes the junction capacitance whose distortion the VAS used to cancel. Raising the input pairs' transconductance alone, which a trimmer between each pair's emitters can set on a prototype, restores the 13.2 MHz bandwidth at no cost in power; scaling the whole front end and trimming its tail current also restores the slew rate, to 2430–2480 V/µs, and lowers the distortion to 0.27–0.29 %, for 2.4–4.0 W more at idle. Removing the ground beneath the node's traces roughly halves their capacitance on two layers with a cut-out 10 mm wide, and cuts it to 35–43 % on the 7628 board with L2 cut out over 3 mm. FastHenry")
replace_once(
    "keeps up to twice the closed form's value.\n\n---\n\n## 1. What a capacitive load demands",
    "keeps up to twice the closed form's value.\n\n"
    "The cable to the load is part of the load (Section 5.18). Behind the 47 Ω series resistor, a cable of higher impedance has less capacitance per metre but more inductance, which resonates with a 300 pF load: a 93 Ω cable such as RG-62 does not peak up to about 1 m and has less than half the capacitance of RG-58, whereas 125 Ω and 185 Ω cables peak beyond 0.7 m and 0.5 m. A long run needs a series resistor equal to the cable's impedance and then gives the load only $1/(2\\pi Z_0 C_L)$. Open balanced lines radiate only nanowatts to microwatts but peak beyond 0.17–0.34 m, a 100 Ω twinax charges about 100 pF/m per side in a bridge, and a driven triax guard hands the cable's charging current to a larger driver instead of removing it. The commercial amplifiers' documents count the cable as part of the load and ask for it to be short.\n\n---\n\n## 1. What a capacitive load demands")

# ---------------------------------------------------------------- Sections 1 and 5.1: pointers
replace_once(
    "and Fleming gives an inductance of 250 nH per metre for RG-58 (Rev. Sci. Instrum. 80, 104701 (2009), p. 104701-1).",
    "and Fleming gives an inductance of 250 nH per metre for RG-58 (Rev. Sci. Instrum. 80, 104701 (2009), p. 104701-1). Section 5.18 works out what the cable's capacitance and inductance do behind the series resistor.")
replace_once(
    "where $f_r$ is the resonance frequency. For a 1 nF piezo resonating at 2–5 MHz, Eq. (38) gives 80–32 Ω.\n",
    "where $f_r$ is the resonance frequency. For a 1 nF piezo resonating at 2–5 MHz, Eq. (38) gives 80–32 Ω.\n\n"
    "The cable between $R_S$ and the load adds capacitance and inductance of its own, and Section 5.18 treats it.\n")

# ---------------------------------------------------------------- Section 5.17: the cut-out's width
replace_once(
    "The closed form takes the cut-out to be wide enough that L2's edges do not matter, which needs a clearance of the order of the distance to the far plane, about 1.3 mm, beside the node's copper. The actual width is a layout decision, and the capacitance it leaves should be checked with a field solver.",
    "The closed form takes the cut-out to be wide enough that L2's edges do not matter. A two-dimensional field solution (Table Q3) puts that width at about 3 mm for the node's traces of 0.4–0.8 mm, a clearance of 1.1–1.3 mm on either side, of the order of the distance to the far plane, and there confirms the closed form as an upper bound within 4 %.")

# ---------------------------------------------------------------- Section 5.17: the remedies paragraph and the new paragraphs
OLD_REMEDIES = ("Design A thus keeps its stability on these boards with room to spare, but loses part of what the stability was bought for: the node's copper acts as compensation capacitors that cannot be removed. Eqs. (22) and (23) leave two remedies. One is a smaller node: CC1 = CC2 = 0, the cut-out extended beneath the drivers' base pins, and short node traces, with the VAS cascodes placed nearer the drivers (Section 5.15). The other is a front end whose transconductance and slewing current grow in proportion to $C_{\\mathrm{node}}$, by 25 % on two layers and 49 % on the 7628 board with the cut-out. That would restore the design's crossover and slew rate and, since $f_{os}$ grows with $C_{\\mathrm{node}}$ as well (Eq. (36)), keep the output stage's lag near the design's, at the cost of proportionally more current, and heat, in the input stage and the VAS. This note has not made or simulated that change.\n\n")
NEW_517 = r"""Design A thus keeps its stability on these boards with room to spare, but loses part of what the stability was bought for: the node's copper acts as compensation capacitors that cannot be removed. The next paragraphs explain why each figure falls by as much as it does, show what a different pole arrangement and a larger front end win back and how a prototype can be trimmed, and draw the rules for the layout.

**Why the copper costs so much.** Three mechanisms act at once, and each accounts for part of Table 31.

*The node's copper is long rather than wide.* On the two-layer board, the 9.4 pF of Table 30 are 8.7 pF of trace on about 160 mm of bp and bn (100 mm and 62 mm), 0.3 pF of pads and 0.4 pF of the drivers' base pins (`scripts_archive/node_trace_lengths.py`). The node must reach the VAS taps, CC1 and CC2, $C_B$, the two limiters, the drivers' stoppers and QB, which sits on the heat sink between the output transistors (Section 3.1). QB's collector alone runs about 45 mm back to the NPN driver's stopper and holds 2.2 pF. The limiters' runs hold 1.2 pF and 0.8 pF, $C_B$'s two runs 0.8 pF each, and the runs from the VAS taps to the stoppers 1.1 pF each. Over the pour, 1.53 mm below, a trace holds 44 pF/m at 0.3 mm width and 66 pF/m at 1 mm by Hammerstad and Jensen's formula, so narrowing the traces gains little; only shorter runs, or less ground beneath them, help (below).

*The copper over-compensates the loop.* With $G_m$ unchanged, Eq. (22) lowers the crossover in proportion to $1/C_{\mathrm{node}}$, while Eq. (36) raises the output stage's pole in proportion to $C_{\mathrm{node}}/C_{\mathrm{eq}}$. The ratio $f_{os}/f_c$, which sets the output stage's lag at the crossover, therefore grows as $C_{\mathrm{node}}^2/C_{\mathrm{eq}}$: by $1.251^2/1.122$ = 1.39 times on two layers and by $1.488^2/1.448$ = 1.53 times on the 7628 board with the cut-out. Here 1.251 and 1.488 are the boards' $C_{\mathrm{node}}$ over the design's 13.43 pF, and 1.122 and 1.448 their $C_{\mathrm{eq}}$ of Eq. (85) without load, 70.1 pF and 90.5 pF, over the design's 62.5 pF. Hence the higher margins of Table 31. The closed-loop bandwidth falls for two reasons. The crossover drops by 21 % and 31 %, and the higher margin removes the peaking that put the design's −3 dB point at 13.2/7.24 = 1.82 times its crossover (Section 3.5), against 9.6/5.75 = 1.67 and 7.6/5.01 = 1.52 times on the two boards.

*The slew rate is a charge balance.* Eq. (23) holds whatever the poles are. The VAS still delivers 32 mA, so 16.8 pF and 20.0 pF slew at 1840 V/µs and 1550 V/µs.

*The distortion loses its cancellation.* Section 5.10 traced design A's 0.48 % to two third-harmonic terms of opposite sign that nearly cancel: the VAS's compression (Eq. (50)) and the node's voltage-dependent junction capacitance (Eq. (47)). The board changes both. The node current that the full-power sine needs at its fundamental, $I_1 = \omega V A_1$ with $A_1$ from Eq. (48), grows with the copper, whereas each VAS half idles at 7.0 mA and so stays in class A only up to about 14 mA of node current. Beyond that, the off-going half cuts off near the current's peaks, and the VAS's third harmonic grows steeply. The copper itself is linear, so it leaves the junctions' third-harmonic current unchanged and only dilutes it against the fundamental. Table Q1 recomputes both terms with each board's copper added to Eq. (47) and with each case's own loop gain at 6 MHz (`scripts/board_distortion_model.py`), and compares them with the third harmonic of the simulated waveforms. Where the VAS term dominates, the two agree within 0.2 percentage points, and the simulated third harmonic lies at +16° to +36° against the fundamental, the VAS's sign as Section 5.10 defines it. In the design, the remainder of the cancellation, 0.10 % predicted against 0.34 % simulated, lies within the model's accuracy, as it did in Section 5.10. The loop cannot help: $\lvert 1 + T(6\ \mathrm{MHz})\rvert$ is 0.91–1.15 in every case, so the distortion at 2 MHz is set by the front end alone.

*Table Q1. The two third-harmonic terms of Section 5.10 (Eqs. (47)–(50)) with the boards' node copper added, at the amplitude of each simulated full-power 2 MHz sine into 300 pF (`scripts/board_distortion_model.py`). The node current is the fundamental that the sine needs, $\omega V A_1$; the drive is the amplitude per side of Eq. (50) over the converter's 9.36 mA. The VAS term is a third of the VAS current's third harmonic, and the junction term is $\lvert A_3 \rvert/(3A_1)$, each divided by the case's $\lvert 1 + T(6\ \mathrm{MHz})\rvert$; the two have opposite signs. The simulated third harmonic is read at the load, with its phase $\arg(X_3) - 3\arg(X_1)$ as in `scripts/harmonic_phases.py`.*

| Case | $C_{\mathrm{node}}$, Eq. (84) | Amplitude at outi | Node current at 2 MHz | Drive per side | VAS current's third harmonic | VAS term | Junction term | $\lvert 1 + T(6\ \mathrm{MHz})\rvert$ | Predicted third harmonic | Simulated third harmonic (phase) | THD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No board (the design) | 13.4 pF | 99.9 V | 17.4 mA | 0.37 | −3.8 % | 1.11 % | 1.02 % | 1.15 | 0.10 % | 0.34 % (+52°) | 0.48 % |
| Two layers, CC1 = CC2 = 0 | 16.8 pF | 97.0 V | 21.0 mA | 0.48 | −6.4 % | 2.05 % | 0.82 % | 1.04 | 1.23 % | 1.41 % (+36°) | 1.45 % |
| 7628, cut out | 20.0 pF | 93.8 V | 24.0 mA | 0.59 | −7.3 % | 2.51 % | 0.66 % | 0.97 | 1.85 % | 1.92 % (+29°) | 1.97 % |
| 1080, cut out | 22.6 pF | 90.7 V | 26.1 mA | 0.66 | −7.5 % | 2.72 % | 0.56 % | 0.91 | 2.16 % | 2.14 % (+25°) | 2.20 % |
| 7628, planes beneath the node | 38.0 pF | 70.6 V | 33.9 mA | 0.94 | −6.8 % | 2.42 % | 0.17 % | 0.94 | 2.25 % | 2.27 % (+16°) | 2.33 % |

**What a different pole arrangement can win back.** Multiplying Eq. (22) by Eq. (36) removes the node's capacitance:

$$
f_c\, f_{os} = \frac{\beta\, G_m\, f_{T,\mathrm{drv}}}{2\pi\, C_{\mathrm{eq}}} .
\tag{Q1}
$$

The node's capacitance thus decides only how this product splits between the crossover and the output stage's pole. A given margin fixes the ratio $r = f_{os}/f_c$, 33.1 MHz/7.59 MHz = 4.36 for the design without load (Table E), and Eq. (36) then gives

$$
f_c = \frac{f_{T,\mathrm{drv}}\, C_{\mathrm{node}}}{r\, C_{\mathrm{eq}}} ,
\tag{Q2}
$$

reached with the transconductance $G_m = 2\pi f_c C_{\mathrm{node}}/\beta$ of Eq. (22). Eliminating $C_{\mathrm{node}}$ with Eq. (23), $SR = I_{\mathrm{net}}/C_{\mathrm{node}}$, gives

$$
f_c \cdot SR = \frac{f_{T,\mathrm{drv}}\, I_{\mathrm{net}}}{r\, C_{\mathrm{eq}}} .
\tag{Q3}
$$

For the design, Eq. (Q3) gives $153.7\ \mathrm{MHz} \times 32.2\ \mathrm{mA}/(4.36 \times 62.45\ \mathrm{pF}) = 1.82 \times 10^{16}\ \mathrm{V/s^2}$, against $7.59\ \mathrm{MHz} \times 2278\ \mathrm{V/\mu s} = 1.73 \times 10^{16}\ \mathrm{V/s^2}$ from Table E and Section 3.2. Three conclusions follow. First, the node's copper costs no bandwidth at a given margin if $G_m$ grows with it; on two layers, Eq. (Q2) even allows $7.59\ \mathrm{MHz} \times 1.251/1.122$ = 8.5 MHz at the design's margin, with $G_m$ raised 1.39 times (not simulated). Second, the board capacitance that does cost bandwidth is the drivers' emitter copper in $C_{\mathrm{eq}}$, which lowers the product of Eq. (Q3) by 11 % on two layers and by 31 % on the 7628 board. Third, no arrangement of the poles restores the slew rate, which Eq. (23) ties to the current, or the distortion, which the loop does not reach (Table Q1).

Table Q2 and Figure Q1 test this on the two-layer board and on the 7628 board with the cut-out, both without CC1 and CC2, with three adjustments of the front end (`scripts/pole_rearrangement_sim.py` and `scripts/vas_idle_sweep.py`). RB1 is trimmed again for 50 mA wherever the VAS's idle current changes, because QB carries it (Section 3.1).
- *$G_m$ alone.* The input pairs' emitter resistors are lowered so that $G_m$ grows by $k = C_{\mathrm{node}}/13.43\ \mathrm{pF}$: by Eq. (20), $r_e + R_E$ = 102.8 Ω/$k$, so $R_E$ = 79.4 Ω on two layers and 66.3 Ω on the 7628 board (nearest E96 values 78.7 Ω and 66.5 Ω), with every current unchanged. Both boards then cross at 7.24 MHz as the design does, the loop gain at 2 MHz is 3.61–3.62, and the bandwidth is 13.2 MHz again. The margins, 55.8–62.2° and 56.0–61.2°, lie slightly above the design's, because $f_{os}$ grew with the copper (Eq. (36)). This costs no power. The slew rate stays at 1840 V/µs and 1550 V/µs, however, and the distortion falls only from 1.45 % to 1.38 % and from 1.97 % to 1.82 %.
- *The whole front end scaled.* With $R_E$, $R_C$, $R_{EV}$ and $R_T$ all divided by $k$, the tail current, the VAS currents and $G_m$ grow with $k$. The slew rate returns to 2217–2259 V/µs and the bandwidth to 13.2 MHz, and the distortion falls to 0.73 % and 1.00 %. It falls no further because the VAS's idle current grows by only 1.20 and 1.37 times instead of $k$: by Eq. (19) it is the difference between the drop across $R_C$, which the scaling leaves unchanged, and Q9's emitter-base voltage, which rises with the current, divided by $R_{EV}$.
- *The tail current raised by a further 6 %.* Lowering $R_T$ by another 6 % raises the VAS's idle current by about a quarter, to 10.3 mA and 11.8 mA, for the same reason. The distortion then falls to 0.29 % and 0.27 %, below the design's 0.48 %, and the slew rate rises to 2457–2482 V/µs. The copper is why this beats the design: it dilutes the junction term (Table Q1), so the VAS has less to cancel. Section 5.10's model, with the converter and the VAS scaled together, places the cancellation at a VAS idle current of about 9.5 mA on two layers and 11.6 mA on the 7628 board; the simulations find the third harmonic changing sign between 8.3 mA and 10.3 mA and between 11.8 mA and 14.5 mA.

The current has a price. Each VAS cascode dissipates 1.17 W on two layers and 1.35 W on the 7628 board instead of 0.79 W, each input cascode 1.43 W and 1.69 W instead of 1.08 W, and the amplifier draws 26.9 W and 28.5 W at idle instead of 24.5 W. The VAS cascodes' floating heat sinks sit on the node (Section 3.2), so larger ones add some of the capacitance they serve. The distortion's minimum is also narrow (Figure Q1). On the 7628 board, a VAS idle current of 9.6 mA gives 1.00 %, 11.8 mA gives 0.27 % and 14.5 mA gives 0.36 %. With the drift of 0.9 %/K found in Section 3.2, the trim of Table G should therefore sit slightly above the minimum, where the third harmonic has the capacitance's sign and the distortion rises slowly, from 0.36 % to 0.46 % between 14.5 mA and 17.5 mA. The gain margins of every adjusted front end stay at 13.9–16.9 dB, against the design's 14.8–17.0 dB.

*Table Q2. Design A on the two-layer board and on the 7628 board with the node cut out, both with CC1 = CC2 = 0, with its front end adjusted as described above (`scripts/pole_rearrangement_sim.py`, collected by `scripts/compensation_table.py`). $R_E$, $R_C$, $R_{EV}$ and $R_T$ are the input pairs' emitter resistors, the collector loads, the VAS emitter resistors and the tail resistors (Section 3.2). A resistor $R_t$ from emitter to emitter of each input pair, with $R_E$ = 100 Ω, gives the same results as the lowered $R_E$ it replaces (Eq. (Q4)). The slew rate gives both edges of the ±100 V step without load, the margin covers loads of 0 pF to 10 nF, and the settling is to 1 % on the step into 300 pF. The last column gives the full-power 2 MHz sine into 300 pF, with its third harmonic and that harmonic's phase. Read on the sweeps' grids as in Table 31.*

| Board and front end | $R_E$ / $R_C$ / $R_{EV}$ / $R_T$ | Tail / VAS idle current | Idle power | Slew rate | Crossover, no load | Phase margin | Bandwidth, no load / 300 pF | Settling, 300 pF | THD at 2 MHz (third harmonic, phase) |
|---|---|---|---|---|---|---|---|---|---|
| No board (the design) | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 2252–2272 V/µs | 7.24 MHz | 53.1–61.0° | 13.2 / 11.0 MHz | 139–141 ns | 0.48 % (0.34 %, +52°) |
| Two layers, the design's front end | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1833–1843 V/µs | 5.75 MHz | 61.6–68.0° | 9.6 / 8.3 MHz | 174 ns | 1.45 % (1.41 %, +36°) |
| Two layers, $R_E$ lowered (or $R_t$ = 770 Ω) | 79.4 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1836–1845 V/µs | 7.24 MHz | 55.8–62.2° | 13.2 / 10.5 MHz | 157–159 ns | 1.38 % (1.34 %, +44°) |
| Two layers, front end scaled by 1.25 | 79.9 / 79.9 / 26.4 / 53.2 Ω | 23.6 / 8.3 mA | 26.0 W | 2240–2259 V/µs | 7.24 MHz | 56.1–62.5° | 13.2 / 10.5 MHz | 142–143 ns | 0.73 % (0.66 %, +47°) |
| Two layers, scaled, $R_T$ 6 % lower | 79.9 / 79.9 / 26.4 / 50.0 Ω | 25.1 / 10.3 mA | 26.9 W | 2457–2481 V/µs | 7.24 MHz | 56.2–62.6° | 13.2 / 10.5 MHz | 135 ns | 0.29 % (0.14 %, −111°) |
| 7628 cut out, the design's front end | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1549–1550 V/µs | 5.01 MHz | 66.7–70.3° | 7.6 / 6.6 MHz | 208–210 ns | 1.97 % (1.92 %, +29°) |
| 7628 cut out, $R_E$ lowered (or $R_t$ = 393 Ω) | 66.3 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1552–1554 V/µs | 7.24 MHz | 56.0–61.2° | 13.2 / 10.5 MHz | 175–177 ns | 1.82 % (1.78 %, +43°) |
| 7628 cut out, front end scaled by 1.49 | 67.2 / 67.2 / 22.2 / 44.7 Ω | 28.0 / 9.6 mA | 27.5 W | 2217–2250 V/µs | 6.92 MHz | 56.4–62.9° | 13.2 / 10.5 MHz | 144–145 ns | 1.00 % (0.95 %, +46°) |
| 7628 cut out, scaled, $R_T$ 6 % lower | 67.2 / 67.2 / 22.2 / 42.0 Ω | 29.7 / 11.8 mA | 28.5 W | 2434–2482 V/µs | 7.24 MHz | 56.5–61.7° | 13.2 / 10.5 MHz | 138 ns | 0.27 % (0.11 %, +32°) |

![Figure Q1](figures/fig25_board_compensation.png)

*Figure Q1. Design A on the two-layer board (grey) and on the 7628 board with the node cut out (blue), against the VAS's idle current (`scripts/make_compensation_figure.py`, from Tables 31 and Q2 and `scripts/vas_idle_sweep.py`). (a) The THD of the full-power 2 MHz sine into 300 pF. (b) The slew rate of the ±100 V step without load, the mean of both edges, with the 1257 V/µs of Eq. (1). Circles: the design's front end on each board. Triangles: $G_m$ raised alone by lowering $R_E$; in (b) they lie behind the circles, at the same slew rate. Squares: the front end scaled by $k$, then the tail current raised in steps of 6 % of $R_T$. In (a), filled squares have a third harmonic with the VAS's sign and open squares one with the capacitance's (Section 5.10). The diamond is the design without board.*

**Adjusting the poles on a prototype.** The two adjustments that matter can be made trimmable, so that a prototype is tuned on its own board rather than on estimates of its copper.
- *The crossover, with one trimmer per input pair.* A resistor $R_t$ from emitter to emitter of an input pair lies in parallel with the pair's two emitter resistors for the differential signal, but it carries no DC, because both emitters sit at the same voltage while the pair is balanced. Eqs. (20) and (21) then become

$$
G_m = \frac{2}{2 r_e + \left(2 R_E \parallel R_t\right)} \cdot \frac{R_C}{R_{EV} + r_{e9}} ,
\tag{Q4}
$$

so that $R_t$ raises $G_m$ above its value with $R_E$ alone without moving the tail current, the VAS currents or the slew rate. The $R_t$ that matches a lowered $R_E$ follows from $2R_E \parallel R_t = 2(r_e + R_E)/k - 2r_e$: with $R_E$ = 100 Ω, it is 770 Ω on two layers and 393 Ω on the 7628 board. Simulated with these values (`scripts/hvamp_sim.py`, option `ree`), both boards reproduce the rows of Table Q2 with the lowered $R_E$ in every column. A 5 kΩ trimmer in series with 270 Ω spans $R_t$ from 270 Ω to 5.27 kΩ, which by Eq. (Q4) sets $G_m$ between 1.04 and 1.71 times the design's value; $R_E$ is then chosen for the lowest $G_m$ wanted. The two pairs need equal $R_t$, so that the halves stay symmetric (Section 3): a dual trimmer, or two trimmers set equal with an ohmmeter before power-up. The trimmer's thermal noise appears in parallel with $2R_E$ and lowers the emitter resistors' contribution to the noise of Section 5.16.
- *The VAS's idle current, with the tail references.* Table G already trims it through the ±10 V tail references, and Figure Q1 shows that the same trim sets the distortion's minimum and part of the slew rate. Because QB carries the VAS's idle current, RB1 is trimmed again afterwards, and RCA after it (Section 3.6).
- *The compensation capacitors.* Footprints for CC1 and CC2 remain, for C0G parts of 0.5–3 pF rated for 250 V, should the built board's margin fall short. A capacitor only lowers the crossover, which $R_t$ can then raise again.

On the bench, the crossover is set with the small-signal response rather than with a full loop-gain measurement. Section 3.5 relates the margin to the closed loop's peaking and a small step's overshoot: 1.5 dB and 18 % at 50°, and 0.3 dB and 9 % at 60°. Measured without load and with 1 nF, where Table 31 finds the lowest margins, an overshoot of about 10 % on a step of a few volts marks the design's margin. With a network analyser, the loop gain itself can be measured by injecting through a resistor of a few tens of ohms in series with $R_F$ at outi, where the impedance looking into $R_F$, about 4 kΩ, is far above outi's.

**Layout rules for the node.** Table Q2 shows that every picofarad kept off the node saves front-end current, and the analysis above sorts the nets by what their capacitance costs.
- *The node: bp, bn and the drivers' base pins.* Its capacitance costs slew rate and distortion, and bandwidth unless $G_m$ grows with it. Its runs should be short: removing about 3.4 pF of the two-layer node's 9.4 pF, for example QB's 45 mm run and the limiters' runs, would return $C_{\mathrm{node}}$ to the design's 13.4 pF without CC1 and CC2, and the design's front end would need no change. Coupling to nets that follow the node, namely the drivers' emitters, the output emitters and outi, does not count (Section 3.5), whereas coupling to the rails and to ground counts in full, so the node's runs belong beside their followers rather than beside the rails.
- *The ground beneath the node.* Removing the pour or the plane beneath the node's runs is the direct remedy, and Table Q3 and Figure Q2 give its effect from a two-dimensional field solution of a trace's cross-section (`scripts/pour_cutout_2d.py`). The solution agrees with Hammerstad and Jensen's microstrip within 1.1 % and changes by less than 0.3 % when its finest grid spacing is halved. On the two-layer board, the pour 1.53 mm below holds only part of a thin trace's capacitance, the rest being fringing to the pour around it. A cut-out 10 mm wide beneath a 0.4 mm trace lowers its capacitance from 47.9 pF/m to 26.1 pF/m, by 46 %, and one 20 mm wide lowers it by 57 %; with no pour at all, the trace keeps 14–20 pF/m to an enclosure 10–40 mm away. On the 7628 board, L2 lies 0.21 mm below and holds most of the capacitance. Cutting L2 out over 3 mm beneath a 0.4 mm trace lowers 126 pF/m to 53.7 pF/m, within 3.5 % of the 51.9 pF/m that the far plane L3 leaves, and a 0.8 mm trace falls from 203 pF/m to 70.4 pF/m. Eq. (83) counts a trace over the cut-out as a microstrip over the far plane alone, 54.2 pF/m and 70.2 pF/m, which the field solution confirms as an upper bound within 4 % once the cut-out is 3 mm wide or more; at 1 mm, L2's edges keep 72.0 pF/m and 113 pF/m.
- *What a cut-out costs.* The ground beneath a trace is also the return path of every loop that runs along it. The node itself carries little current, but the drivers' base circuits run along it from the VAS taps, and on the 7628 board the cut-out raises the driver base from 14.2 nH to 20.1 nH and the link through $C_B$ from 16.8 nH to 26.5 nH (the paragraph on the node above); the base stoppers of Section 5.14 cover that. The ground must stay beneath every loop that carries the output current or the rails' decoupling current, and beneath the drivers' links and the output emitters, whose inductance counts (Section 5.14) and whose capacitance costs little at these low-impedance nodes. On two layers, Eq. (83) counts the node's copper outside the pour, QB's run among it, as if it lay over the pour, an upper bound.
- *The drivers' emitters.* Their copper enters $C_{\mathrm{eq}}$ (Eq. (85)), which is the board capacitance that lowers the bandwidth at a given margin (Eq. (Q3)). It is worth keeping short, but the ground beneath it stays, for the sake of the drivers' links.
- *The VAS cascodes' heat sinks.* They float at the node's potential (Section 3.2), so their capacitance to the surroundings adds to the node, and a scaled front end's larger heat sinks add more.

*Table Q3. Capacitance to ground per metre of one top-layer trace, 35 µm thick, with the ground cut out over a width $W$ centred beneath it, from a two-dimensional field solution (`scripts/pour_cutout_2d.py`), in pF/m. Two layers: 1.53 mm of FR-4 ($\varepsilon_r$ = 4.2) over the pour. 7628: JLCPCB's stack-up of Table 26, with L2 cut out and L3 kept. The trace and the ground sit in a grounded enclosure 50 mm to either side and 20 mm above and below the board; the two-layer trace with no pour at all depends on it, and enclosures of 25 mm/10 mm and 100 mm/40 mm give 20.3 pF/m and 14.1 pF/m for the 0.4 mm trace instead of 16.8 pF/m. The last column is Eq. (83): Hammerstad and Jensen's microstrip over the pour (two layers) or over the far plane (7628, cut out).*

| Board and trace width | $W$ = 0 (ground kept) | 1 mm | 2 mm | 3 mm | 5 mm | 10 mm | 20 mm | 40 mm | No ground beneath | Eq. (83) |
|---|---|---|---|---|---|---|---|---|---|---|
| Two layers, 0.4 mm | 47.9 | — | — | 39.7 | 33.9 | 26.1 | 20.5 | 17.6 | 16.8 | 47.4 |
| Two layers, 0.8 mm | 61.0 | — | — | 48.5 | 40.1 | 29.7 | 22.7 | 19.1 | 18.1 | 60.4 |
| 7628, 0.4 mm | 126.0 | 72.0 | 57.4 | 53.7 | 52.1 | 51.9 | 51.9 | — | — | 54.2 |
| 7628, 0.8 mm | 202.8 | 112.9 | 77.7 | 70.4 | 67.6 | 67.1 | 67.1 | — | — | 70.2 |

![Figure Q2](figures/fig26_pour_cutout.png)

*Figure Q2. The trace capacitances of Table Q3 against the width $W$ of the ground cut out beneath the trace (`scripts/make_cutout_figure.py`). Blue: the two-layer board's pour. Red: the 7628 board's L2, with L3 kept. Solid lines: 0.4 mm trace; dashed lines: 0.8 mm trace. The dotted line is the two-layer 0.4 mm trace with no pour at all, in the 50 mm/20 mm enclosure.*

"""
replace_once(OLD_REMEDIES, NEW_517)

# ---------------------------------------------------------------- Section 5.17: the closing bullet and paragraph
replace_once(
    "against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board (Table 31), unless the node is made smaller or the front end is scaled up with it.",
    "against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board (Table 31). Scaling the front end by 1.49 and trimming its tail current wins all three back, 13.2 MHz, 2430–2480 V/µs and 0.27 %, for 4.0 W more at idle (Table Q2).")
replace_once(
    "The price, the node's capacitance, is paid in slew rate, bandwidth and distortion at full power, which the two-layer board pays too, to a lesser degree.",
    "The price, the node's capacitance, is paid in slew rate, bandwidth and distortion at full power, which the two-layer board pays too, to a lesser degree. A front end scaled with the node, or a smaller node, pays it back (Table Q2).")

# ---------------------------------------------------------------- Section 5.18
SEC_518 = r"""### 5.18 The cable to the load

The load rarely sits at the amplifier's terminals. A piezo actuator or a modulator is reached through a cable, which the amplifier drives through its 47 Ω series resistor $R_S$. The cable's capacitance adds to the load (Table 1), and its inductance forms a resonance with the load's capacitance that the loop cannot correct, because it lies beyond $R_S$, outside the loop. This section works out what the cable's characteristic impedance and length do, examines every kind of cable that came into question, the unsuitable ones included, and collects what the documents of commercial amplifiers say about the output and its cable.

**What sets $R_S$.** $R_S$ = 47 Ω was chosen for the loop's margin with capacitive loads (Table 5) and for the load's corner of 11.3 MHz into 300 pF (Eq. (5)), not to match a 50 Ω cable; that it lies near 50 Ω is a coincidence. Falco Systems' application note on 50 Ω says the same of high-voltage amplifiers in general: their output resistor is there mainly to prevent overshoot with capacitive loads, it need not be 50 Ω, and it is not meant to set up a 50 Ω system free of reflections, which their output current could not support (W. M. van Spengen, "High voltage amplifiers and the ubiquitous 50 Ohm: caveats and benefits", v1.0, September 2017, pp. 4–5). The same note names the one benefit of a resistor equal to the cable's impedance: a reflection from the load is absorbed when it returns, after a single round trip (p. 4).

**The cable as a transmission line.** A cable of characteristic impedance $Z_0$ in which waves travel at the velocity $v$ has, from $Z_0 = \sqrt{L'/C'}$ and $v = 1/\sqrt{L'C'}$, the capacitance and inductance per metre

$$
C' = \frac{1}{v Z_0} , \qquad L' = \frac{Z_0}{v} = Z_0^2\, C' .
\tag{Q5}
$$

At equal velocity, a cable of higher impedance thus has proportionally less capacitance and more inductance. Driven from the amplifier through $R_S$ and loaded by $C_L$ at its far end, a lossless cable of length $\ell$ delivers to the load

$$
\frac{V_L}{V_{\mathrm{amp}}} = \left[\cos\theta + \mathrm{j}\frac{Z_0}{Z_L}\sin\theta + R_S\left(\frac{\mathrm{j}\sin\theta}{Z_0} + \frac{\cos\theta}{Z_L}\right)\right]^{-1} ,
\tag{Q6}
$$

where $\theta = \omega\ell/v$ is the cable's electrical length and $Z_L = 1/(\mathrm{j}\omega C_L)$ the load's impedance. Eq. (Q6) follows from the cable's chain matrix, which relates the voltage and current at its input to those at the load and has $\cos\theta$ on its diagonal and $\mathrm{j}Z_0\sin\theta$ and $\mathrm{j}\sin\theta/Z_0$ off it, with the source $V_{\mathrm{amp}}$ behind $R_S$ (`scripts/cable_options.py`). Table Q4 evaluates it for five coaxial cables, with the impedances and capacitances per metre of their makers' data sheets or of published tables.

**Why a cable of higher impedance resonates with the load.** A cable behaves as a plain capacitance only while it is shorter than about a fortieth of the wavelength in it (Apex Microtechnology, application note AN19U, p. 9), which is 0.5 m at 10 MHz in solid polyethylene. Beyond that, its inductance counts as well. For a cable still much shorter than a wavelength, $\cos\theta \approx 1$ and $\sin\theta \approx \theta$, and Eq. (Q6) reduces to a series inductance $\ell L'$ feeding the load together with the cable's own capacitance $\ell C'$:

$$
\frac{V_L}{V_{\mathrm{amp}}} \approx \frac{1}{1 - \omega^2 L C + \mathrm{j}\omega R_S C} , \qquad L = \ell L' , \quad C = C_L + \ell C' .
\tag{Q7}
$$

This is a second-order low pass with the natural frequency and damping

$$
f_0 = \frac{1}{2\pi\sqrt{LC}} , \qquad \zeta = \frac{R_S}{2}\sqrt{\frac{C}{L}} ,
\tag{Q8}
$$

which peaks for $\zeta < 1/\sqrt{2}$, by $1/(2\zeta\sqrt{1 - \zeta^2})$ at $f_0\sqrt{1 - 2\zeta^2}$. A 300 pF load is much larger than the cable's own capacitance, so $C \approx C_L$, while $L$ grows with $Z_0$ by Eq. (Q5). A cable of higher impedance thus puts more inductance in series with the same load and gets less damping from the same $R_S$. Setting $\zeta = 1/\sqrt{2}$ in Eq. (Q8) gives the longest cable that does not peak:

$$
\ell_{\max} = \frac{R_S^2\, C_L}{2L' - R_S^2\, C'} .
\tag{Q9}
$$

With $R_S$ = 47 Ω and 300 pF it is 2.4 m for RG-58, where the short-cable approximation reaches its limit, 1.1 m for RG-59, 0.99 m for RG-62 (93 Ω), 0.69 m for RG-63 (125 Ω) and 0.47 m for RG-114 (185 Ω). For 2 m of RG-114, for example, $L$ = 2 × 729 nH = 1.46 µH and $C$ = 300 pF + 43 pF = 343 pF, so Eq. (Q8) gives $f_0 = 1/(2\pi\sqrt{1.46\ \mu\mathrm{H} \times 343\ \mathrm{pF}})$ = 7.1 MHz and $\zeta = 23.5\ \Omega \times \sqrt{343\ \mathrm{pF}/1.46\ \mu\mathrm{H}}$ = 0.36. The response therefore peaks by $1/(2 \times 0.36 \times \sqrt{1 - 0.36^2})$ = 1.49, or 3.5 dB, at 6.1 MHz. The exact Eq. (Q6) also gives 3.5 dB, and Eqs. (Q7) and (Q8) agree with it within 0.2 dB for every cable of Table Q4 up to 2 m. Figure Q3 shows the response for the five cables at four lengths. At 5 m the cables are no longer short compared with a wavelength at 10–20 MHz, and the response also shows the cable's own standing waves. RG-58, whose impedance $R_S$ nearly matches, does not peak at any length.

**A long cable needs a matched source.** Where the cable must be long, making $R_S$ equal to $Z_0$ removes the resonance. With $R_S = Z_0$, the bracket of Eq. (Q6) factors as $(\cos\theta + \mathrm{j}\sin\theta)(1 + Z_0/Z_L)$, and at any length

$$
\frac{V_L}{V_{\mathrm{amp}}} = \frac{e^{-\mathrm{j}\omega\ell/v}}{1 + \mathrm{j}\omega Z_0 C_L} ,
\tag{Q10}
$$

a delay and a first-order low pass with the time constant $Z_0 C_L$, as if $R_S = Z_0$ fed the load directly. The −3 dB frequency into 300 pF is then 10.6 MHz for 50 Ω, 7.1 MHz for 75 Ω, 5.7 MHz for 93 Ω, 4.2 MHz for 125 Ω and 2.9 MHz for 185 Ω. The current that the amplifier must supply at the cable's resonances is bounded by $V_{\mathrm{amp}}/Z_0$: 2.0 A, 1.3 A, 1.1 A, 0.80 A and 0.54 A per 100 V. A higher impedance thus trades bandwidth into a capacitive load for current, and no impedance gives 10 MHz into 300 pF within this amplifier's current. A long cable also adds its capacitance at the signal frequency: at 2 MHz behind 47 Ω, 5 m of RG-58 draws 0.98 A per 100 V and 5 m of RG-62 0.69 A, against 0.37 A for 300 pF alone. Full power at 2 MHz therefore needs the amplifier within a metre or two of the load, whatever the cable.

*Table Q4. Coaxial cables between the amplifier and 300 pF, from Eq. (Q6) with an ideal source (`scripts/cable_options.py`). The capacitance per metre is the maker's (RG-58: Belden 8259; RG-59: Belden 8241; RG-62: Belden 9269) or a published table's (RG-63: everything RF, 10 pF/ft; RG-114: Wiremasters, 6.5 pF/ft, which everything RF gives as 7 pF/ft); the inductance follows from Eq. (Q5), and the longest cable that does not peak behind 47 Ω from Eq. (Q9). For each length the entries are the −3 dB frequency at the load, the peaking and the current per 100 V at 2 MHz, behind 47 Ω. The last column has $R_S = Z_0$ (Eq. (Q10)): the −3 dB frequency and the bound on the current. Without cable, 47 Ω and 300 pF give 11.3 MHz, no peaking and 0.37 A.*

| Cable | $Z_0$ | $C'$ | $L'$, Eq. (Q5) | $\ell_{\max}$, Eq. (Q9) | 1 m behind 47 Ω | 2 m behind 47 Ω | 5 m behind 47 Ω | $R_S = Z_0$, any length |
|---|---|---|---|---|---|---|---|---|
| RG-58 | 50 Ω | 101 pF/m | 253 nH/m | 2.4 m | 11.8 MHz, 0 dB, 0.50 A | 11.9 MHz, 0 dB, 0.62 A | 11.0 MHz, 0 dB, 0.98 A | 10.6 MHz, 2.0 A |
| RG-59 | 75 Ω | 66.9 pF/m | 376 nH/m | 1.1 m | 14.3 MHz, 0 dB, 0.46 A | 13.1 MHz, 0.4 dB, 0.55 A | 9.4 MHz, 2.1 dB, 0.82 A | 7.1 MHz, 1.3 A |
| RG-62 | 93 Ω | 44.3 pF/m | 383 nH/m | 0.99 m | 14.9 MHz, 0 dB, 0.43 A | 13.3 MHz, 0.8 dB, 0.49 A | 9.4 MHz, 3.0 dB, 0.69 A | 5.7 MHz, 1.1 A |
| RG-63 | 125 Ω | 32.9 pF/m | 514 nH/m | 0.69 m | 14.9 MHz, 0.3 dB, 0.42 A | 12.3 MHz, 2.0 dB, 0.47 A | 8.3 MHz, 4.7 dB, 0.64 A | 4.2 MHz, 0.80 A |
| RG-114 | 185 Ω | 21.3 pF/m | 729 nH/m | 0.47 m | 13.9 MHz, 1.3 dB, 0.41 A | 10.8 MHz, 3.5 dB, 0.45 A | 7.1 MHz, 6.6 dB, 0.60 A | 2.9 MHz, 0.54 A |

![Figure Q3](figures/fig27_cable_resonance.png)

*Figure Q3. The voltage at a 300 pF load fed through five coaxial cables from the 47 Ω series resistor, at four lengths (Eq. (Q6), `scripts/make_cable_figure.py`): (a) 0.5 m, (b) 1 m, (c) 2 m and (d) 5 m. The dashed curve is the 47 Ω and 300 pF of Eq. (5) without cable, and the grey lines mark 0 dB and −3 dB. A cable of higher impedance carries more inductance per metre (Eq. (Q5)), which resonates with the load (Eqs. (Q7) and (Q8)); RG-58, nearly matched to 47 Ω, does not peak.*

**Open balanced lines: ladder line, window line and twin-lead.** An open two-wire line has the least capacitance per metre of all. The questions are whether it radiates, what field it leaves around it, and what its inductance does. Ari and Giri give the impedance of two round wires of diameter $d$ at the centre spacing $D$ in air as (N. Ari and D. V. Giri, Sensor and Simulation Note 301, 1987, p. 6, Figure 1)

$$
Z_c = 120 \cosh^{-1}\!\left(\frac{D}{d}\right) \approx 120 \ln\!\left(\frac{2D}{d}\right) \quad (D \gg d) ,
\tag{Q11}
$$

in ohms, with $120\ \Omega = \eta_0/\pi$. With their $D$ written $s$ here, the spacing for a given impedance is $s = d\cosh(Z_0/120\ \Omega)$: 5.0 mm for a 300 Ω line of 0.81 mm wire (20 AWG), 21.7 mm for 450 Ω with 1.02 mm wire (18 AWG) and 152 mm for 600 Ω with 2.05 mm wire (12 AWG). In air, Eq. (Q5) gives 11.1, 7.4 and 5.6 pF/m and 1.00, 1.50 and 2.00 µH/m. A flat twin-lead's polyethylene web changes these figures by some tens of per cent, which does not change the conclusions below.

*Radiation.* Storer and King derived the radiation resistance of a balanced two-wire line with any termination by integrating the Poynting vector over a large sphere (J. E. Storer and R. King, Proc. IRE 39, 1408–1412 (1951), Eq. (5)). Ianconescu and Vulfin rewrite their result for a lossless line in terms of the load's reflection coefficient and show the two to be identical with the attenuation set to zero (R. Ianconescu and V. Vulfin, arXiv:1701.04878v3 (2018), p. 6, Eq. (36)):

$$
r_{\mathrm{rad}} = 60\ \Omega\, (kd)^2 \left[1 - \mathrm{sinc}(4kL)\right] \frac{1 + |\Gamma|^2}{\left|1 - \Gamma e^{-4\mathrm{j}kL}\right|^2} .
\tag{Q12}
$$

In their notation, $d$ is the spacing of the wires, the line runs from $z = -L$ to $z = L$, $k$ is the wavenumber, $\Gamma = (Z_L - Z_0)/(Z_L + Z_0)$ is the load's reflection coefficient, $\mathrm{sinc}(x) = \sin x/x$, and $r_{\mathrm{rad}} \equiv P_{\mathrm{rad}}/|I(-L)|^2$ refers the radiated power to the rms current at the generator (their Eq. (35)). In this note's symbols, their $d$ is $s$ and their $2L$ is $\ell$. For a line much shorter than a wavelength, $k\ell \ll 1$, the bracket is $1 - \mathrm{sinc}(2k\ell) \approx (2k\ell)^2/6$ and $e^{-2\mathrm{j}k\ell} \approx 1$. A capacitive load reflects fully, $|\Gamma| = 1$, and $|1 - \Gamma|^2 = 4Z_0^2/(Z_0^2 + |Z_L|^2)$. Eq. (Q12) then becomes

$$
r_{\mathrm{rad}} \approx 20\ \Omega\, (ks)^2 (k\ell)^2 \left(1 + \frac{|Z_L|^2}{Z_0^2}\right) ,
\tag{Q13}
$$

and the radiated power is $P_{\mathrm{rad}} = r_{\mathrm{rad}} I_0^2/2$ for a current of amplitude $I_0$. Eq. (Q13) has a simple reading. Its first term is a small loop of area $s\ell$, formed by the two wires and the load; its second is the electric dipole of the wires' opposite charges, $\pm C'V$ per metre at the spacing $s$, which carry the load's voltage $V = I_0|Z_L|$. That second term is the power $10\ \Omega \times k^4 (c\,p)^2$ of an electric dipole of moment $p = C'V s\ell$. For 3 m of the 300 Ω line at 2 MHz with 100 V across 300 pF, $I_0$ = 0.377 A, $k$ = 0.0419 m⁻¹ and $|Z_L|$ = 265 Ω. Eq. (Q12) then gives $r_{\mathrm{rad}}$ = 2.0 × 10⁻⁸ Ω (Eq. (Q13): 2.4 × 10⁻⁸ Ω) and $P_{\mathrm{rad}}$ = 1.4 nW, against the 18.9 VA of reactive power that the load circulates. At 10 MHz with the same 0.377 A (20 V), the line radiates 0.70 µW, and the 600 Ω line, with 30 times the spacing, radiates 0.99 µW at 2 MHz and 0.72 mW at 10 MHz (Table Q5). A short balanced line therefore radiates nothing that matters.

*Common-mode current.* These figures assume equal and opposite currents in the two wires. Where the line is driven from a single-ended amplifier with its return wire grounded at both ends, or where any second path joins the amplifier's ground to the load's, part of the return current flows elsewhere. That common-mode part radiates as a short wire with uniform current $I_{\mathrm{cm}}$, whose end charges $\pm I_{\mathrm{cm}}/(\mathrm{j}\omega)$ form an electric dipole of moment $I_{\mathrm{cm}}\ell/\omega$. The electric-dipole power of Eq. (Q13), $10\ \Omega \times k^4 (c\,p)^2$ with $c\,p = I_{\mathrm{cm}}\ell/k$, gives the radiation resistance

$$
R_{\mathrm{cm}} = 20\ \Omega\, (k\ell)^2 = 80\pi^2 \left(\frac{\ell}{\lambda}\right)^2 \Omega .
\tag{Q14}
$$

For 3 m at 2 MHz, $R_{\mathrm{cm}}$ = 0.32 Ω, and 10 mA of common-mode current radiates 16 µW, four orders of magnitude more than the line's balanced current. A balanced line therefore belongs with a balanced drive, such as the bridge of Section 5.9.

*The field around the line.* What distinguishes an open line from a coaxial cable is the field it leaves around itself, which a coax keeps between its conductors. At a distance $r$ from the line, with $s \ll r \ll \ell$, the wires' charges $\pm C'V_0$ per metre set up the potential $(C'V_0/2\pi\varepsilon_0)\ln(r_2/r_1)$, where $r_1$ and $r_2$ are the distances to the two wires. For $r \gg s$ this is $C'V_0 s\cos\phi/(2\pi\varepsilon_0 r)$, a two-dimensional dipole, and the two opposite currents give the matching magnetic field by the same superposition. The field's magnitude is the same in every direction around the line:

$$
|E| = \frac{C' V_0\, s}{2\pi\varepsilon_0 r^2} , \qquad |H| = \frac{I_0\, s}{2\pi r^2} .
\tag{Q15}
$$

At 10 cm from the 300 Ω line with 100 V and 0.377 A at 2 MHz, the field is 9.9 V/m and 30 mA/m, which induces $\omega\mu_0|H|A$ = 0.47 mV in a victim loop of 10 cm². The 600 Ω line, with 30 times the spacing, leaves 152 V/m, 0.91 A/m and 14 mV. That matters beside photodiodes and other sensitive inputs, and it falls as $1/r^2$, to a hundredth at 1 m.

*Inductance.* The decisive limit is the line's inductance. An open line has four to eight times the inductance per metre of RG-58, so by Eq. (Q9) it may be only 0.34 m (300 Ω), 0.22 m (450 Ω) or 0.17 m (600 Ω) long behind 47 Ω before it peaks into 300 pF. At 1 m it peaks by 2.5–5.1 dB, and at 3 m by 6.5–9.5 dB (Table Q5). Matching the source to 300–600 Ω (Eq. (Q10)) removes the peak but leaves 0.9–1.8 MHz into 300 pF. The same numbers show why a short open line serves a small load well. For example, 10 cm of the 300 Ω line feeding a 10 pF Pockels cell put 100 nH in series with 11.1 pF, a resonance at 151 MHz, with a one-way delay of 0.33 ns.

*Table Q5. Open two-wire lines in air (Eq. (Q11)) between the amplifier and 300 pF (`scripts/balanced_line_fields.py`). The radiated power is Eq. (Q12) for 3 m, with 100 V across the load at 2 MHz (0.377 A) and the same 0.377 A at 10 MHz (20 V). The field is Eq. (Q15) at 10 cm, at 2 MHz with 100 V and 0.377 A, with the EMF in a victim loop of 10 cm². The response at the load is Eq. (Q6) behind 47 Ω: the −3 dB frequency and the peaking.*

| Line | Spacing $s$ | $C'$ / $L'$, Eq. (Q5) | $\ell_{\max}$, Eq. (Q9) | 0.1 m | 1 m | 3 m | Radiated, 3 m: 2 MHz / 10 MHz | At 10 cm: $E$, $H$, EMF |
|---|---|---|---|---|---|---|---|---|
| 300 Ω, 0.81 mm wire | 5.0 mm | 11.1 pF/m / 1.00 µH/m | 0.34 m | 13.2 MHz, 0 dB | 12.5 MHz, 2.5 dB | 7.9 MHz, 6.5 dB | 1.4 nW / 0.70 µW | 9.9 V/m, 30 mA/m, 0.47 mV |
| 450 Ω, 1.02 mm wire | 21.7 mm | 7.4 pF/m / 1.50 µH/m | 0.22 m | 14.2 MHz, 0 dB | 10.7 MHz, 4.0 dB | 6.5 MHz, 8.3 dB | 22 nW / 14 µW | 29 V/m, 0.13 A/m, 2.1 mV |
| 600 Ω, 2.05 mm wire | 152 mm | 5.6 pF/m / 2.00 µH/m | 0.17 m | 15.1 MHz, 0 dB | 9.5 MHz, 5.1 dB | 5.7 MHz, 9.5 dB | 0.99 µW / 0.72 mW | 152 V/m, 0.91 A/m, 14 mV |

**Two coaxial cables for the bridge.** The bridge of Section 5.9 drives a floating load from both ends. With a coaxial cable from each side, each side drives its own cable, and the pair forms a shielded balanced line of twice the coax's impedance. Each side then charges its own cable's full capacitance to the shield: 66.9 pF/m with two 75 Ω RG-59, a balanced pair of 150 Ω, and 44.3 pF/m with two RG-62, which is therefore the better pair. Each side's resonance is that of Figure Q3 with the side's own $R_S$, with the floating load counted twice, because its middle is a virtual ground. Doubling $C$ in Eq. (Q8) lowers $f_0$ by $\sqrt{2}$ and raises $\zeta$ by $\sqrt{2}$. Conoptics' drivers for modulators with a lumped capacitance use this arrangement, two coaxial cables driving the modulator push-pull (Electro-Optic Components and Systems, product specifications, 2009, p. 4), and its 750 Vpp Model 302RM is specified with two 3 m RG-62 cables (M302RM manual, 2016, p. 3).

**Twinax.** A shielded pair is the one-cable form of the same balanced line. Ari and Giri give the line parameters of two wires of radii $r_1$ and $r_2$, at the distances $D_1$ and $D_2$ from the axis of a circular shield of radius $r_s$ and at the angle $\theta_{1,2}$ to each other (Note 301, p. 10, Figure 10, for $r_i \ll D_{1,2}$ and $r_i \ll r_s - D_i$). The diagonal and off-diagonal elements of their inductance matrix are

$$
L'_{1,1} = \frac{\mu_o}{2\pi} \ln\!\left(\frac{r_s^2 - D_1^2}{r_s\, r_1}\right) ,
\tag{Q16}
$$

$$
L'_{1,2} = \frac{\mu_o}{2\pi} \ln\!\left\{\frac{D_1}{r_s}\sqrt{\frac{(D_1 D_2)^2 + r_s^4 - 2 D_1 D_2 r_s^2 \cos\theta_{12}}{(D_1 D_2)^2 + D_1^4 - 2 D_2 D_1^3 \cos\theta_{12}}}\right\} ,
\tag{Q17}
$$

and their characteristic-impedance matrix is $(\tilde Z_{c\,i,j}) = (c/\sqrt{\varepsilon_r})(L'_{i,j})$, with $c = 1/\sqrt{\mu_o\varepsilon_o}$. A twinax is the symmetric pair, $D_1 = D_2 = s/2$, $\theta_{12} = \pi$, $r_1 = r_2 = d/2$ and $r_s = D/2$, in this note's symbols of wire diameter $d$, centre spacing $s$ and shield diameter $D$. With $\cos\theta_{12} = -1$, the root of Eq. (Q17) becomes $(r_s^2 + D_1^2)/(2D_1^2)$, so that $L'_{1,2} = (\mu_o/2\pi)\ln[(r_s^2 + D_1^2)/(2D_1 r_s)]$. The differential mode carries $+I$ in one wire and $-I$ in the other, so its impedance is $2(\tilde Z_{c\,1,1} - \tilde Z_{c\,1,2})$, and with $\mu_o c/\pi$ = 120 Ω:

$$
Z_{\mathrm{diff}} = \frac{120\ \Omega}{\sqrt{\varepsilon_r}} \ln\!\left[\frac{2s}{d} \cdot \frac{1 - (s/D)^2}{1 + (s/D)^2}\right] .
\tag{Q18}
$$

In antiphase drive each wire's charge per metre is the differential capacitance $C'_{\mathrm{diff}} = 1/(vZ_{\mathrm{diff}})$ times the full voltage between the wires, which is twice the voltage of either side. Each side therefore charges, per metre,

$$
C'_{\mathrm{side}} = 2\, C'_{\mathrm{diff}} = \frac{2}{v Z_{\mathrm{diff}}} ,
\tag{Q19}
$$

as much as a single coaxial cable of half the differential impedance. Belden's 100 Ω twinax 9207 checks Eq. (Q18). Its 20 AWG conductors of 0.036 in (0.91 mm), each insulated to 0.083 in (2.1 mm) of polyethylene and taken as touching, lie under polyethylene of 0.236 in (5.99 mm) over the pair, with a velocity of 66 %, so that $\varepsilon_r$ = 2.30 (data sheet, revision 0.535, p. 1). Eq. (Q18) gives (120 Ω/1.515) × ln[(2 × 2.11/0.914) × (1 − 0.124)/(1 + 0.124)] = 101 Ω, against the specified 100 Ω. Ari and Giri's capacitance matrix gives 78.7 pF/m for one conductor against the other and the shield, against the specified 75.5 pF/m. In antiphase drive, Eq. (Q19) gives about 100 pF/m per side, as much as RG-58. Twinax is thus a shielded and balanced cable for the bridge, and the bridge's two 47 Ω resistors nearly match its differential impedance of 100 Ω, so a long run is source-matched. Its capacitance per side, however, is that of RG-58, and its UL rating of 300 V covers the 141 V rms between its conductors at full swing (p. 2). Conoptics uses twinax for its 100 Ω and 50 Ω balanced-line modulator drivers of 25–100 MHz (2009 specifications, p. 4).

**Triax with a driven inner shield.** A triaxial cable adds a second shield around a coax, and driving the inner shield, the guard, at the signal's voltage removes the signal conductor's capacitance to it, as in electrometers. For a full-power drive it does not help. Belden 9222, a triax of the RG-58 type, has 101 pF/m between its centre conductor and the inner shield, 50 Ω, a velocity of 66 % and a rating of 1400 V rms (data sheet, revision 0.481, pp. 1–2); the capacitance between its two shields is not specified. The shields are separated only by the inner jacket of 0.177 in (4.50 mm), over an insulation of 0.12 in (3.0 mm) and the inner braid. For a polyethylene jacket ($\varepsilon_r$ = 2.3, assumed) over a braid 0.3–0.4 mm thick (assumed), the coaxial capacitance $2\pi\varepsilon_0\varepsilon_r/\ln(b/a)$, with $a$ = 1.82–1.92 mm and $b$ = 2.25 mm, comes to 0.61–0.82 nF/m, six to eight times the signal pair's. Whatever drives the guard must charge that capacitance: for 2 m at 2 MHz with 100 V, it must supply 1.5–2.1 A, against the 0.25 A that a plain coax's 202 pF draw. To cancel the signal conductor's capacitance, the guard must also follow the load's voltage rather than the amplifier's. Driven from outi, it differs from the load by the divider of $R_S$ and $C_L$, $|\mathrm{j}\omega R_S C_L/(1 + \mathrm{j}\omega R_S C_L)|$, which is 0.17 of the voltage at 2 MHz and 0.66 at 10 MHz, and that fraction of the 101 pF/m remains. A driven guard thus hands the cable's charging current to a second, larger driver rather than removing it.

**The cables compared.** Table Q6 collects every cable considered here against this amplifier's 47 Ω output and a 300 pF load.

*Table Q6. The cables of this section against the 47 Ω output and a 300 pF load. The capacitance is the one that each driven side charges per metre; the response follows from Eqs. (Q6) and (Q9) (Tables Q4 and Q5).*

| Cable | Capacitance charged per side | Behind 47 Ω into 300 pF | Assessment |
|---|---|---|---|
| RG-58, 50 Ω coax | 101 pF/m | no peaking at any length; nearly matched by $R_S$ | usable up to 1–2 m; the most capacitance per metre |
| RG-59, 75 Ω coax | 66.9 pF/m | peaks beyond 1.1 m; 0.4 dB at 2 m | usable up to about 1 m |
| RG-62, 93 Ω coax | 44.3 pF/m | peaks beyond 0.99 m; 0.8 dB at 2 m | the best single cable up to 1–2 m |
| RG-63, 125 Ω, and RG-114, 185 Ω coax | 32.9 and 21.3 pF/m | peak beyond 0.69 m and 0.47 m; 2.0 dB and 3.5 dB at 2 m | only with $R_S = Z_0$, and then 4.2 MHz and 2.9 MHz into 300 pF |
| Two RG-59 or two RG-62, for the bridge | 66.9 or 44.3 pF/m | each side as in Figure Q3, with the load doubled | shielded; two RG-62 make the better pair |
| 100 Ω twinax (Belden 9207), for the bridge | about 100 pF/m (Eq. (Q19)) | source-matched by the two 47 Ω resistors | shielded and balanced in one cable, with the capacitance of RG-58 |
| Open line, 300–600 Ω | 11.1–5.6 pF/m single-ended; 22–11 pF/m per side in a bridge | peaks beyond 0.34–0.17 m | negligible radiation, but 10–150 V/m at 10 cm; short runs to small loads, with a balanced drive |
| Triax with a driven inner shield (Belden 9222) | 101 pF/m on the signal; 0.61–0.82 nF/m on the guard (estimate) | — | hands the charging current to a larger guard driver; no gain at full power |

**What the documents of commercial amplifiers say.** The documents collected for this section, the manuals, data sheets and application notes of commercial high-voltage amplifiers and modulator drivers (`refs/commercial_amplifiers/`, with their sources in its README), treat the cable in one of three ways. None of them terminates the cable at a lumped capacitive load.
- *The cable counts as load and must be short.* Trek's data sheet for its 2200 series states that the supplied cable's 30.8 pF/ft must be counted as part of the load and lowers the slew rate and the large-signal bandwidth, that the cable should be kept short, and that it may be cut short and continued with two loose leads (data sheet, p. 2, footnote 2). Pendulum's A400 manual counts about 100 pF/m of coaxial cable in the load and describes how the slew rate falls as the load's capacitance grows (manual, p. 3, printed p. 2). Tabor specifies its 9100A/9200A with a source impedance of 0.1 Ω and states that up to 100 pF of load has minimal effect on the bandwidth, whereas 1 nF reduces the full-power bandwidth to 100 kHz (data sheet, p. 2). NF specifies the output impedance of its HSA42011 as $[0.19 + 0.0155\sqrt{f}\,(1 + \mathrm{j})]$ Ω (specifications, p. 1), the impedance of a closed loop, which rises with frequency.
- *A series resistor for stability, with the cable kept short.* Falco Systems puts a series resistance of about 200 Ω in the output of the WMA-300A, asks for coaxial cable no longer than 3 m to limit radio emission, and notes that the cable's 100 pF per metre can dominate a small load (user manual, p. 2). Its application note gives the reasons for such a resistor quoted above (pp. 4–5).
- *A matched line where the load or the pulse calls for it.* Berkeley Nucleonics' PVX-4140 pulse generator is series-terminated in the 75 Ω of the RG-59 cable supplied with it, and its manual recommends the shortest possible cable (operation manual, web edition, Section 4.1). Conoptics' wideband modulator drivers use 100 Ω and 50 Ω balanced lines on twinax, and its drivers for lumped loads two coaxial cables push-pull (2009 specifications, p. 4).

In the published literature, Müller drove an 82 pF modulator through 25 cm of RG-58 and recommends a low-capacitance cable such as RG-63 for longer runs (Rev. Sci. Instrum. 76, 084701 (2005), https://doi.org/10.1063/1.1988272; arXiv:physics/0506050, p. 2). His amplifier's bandwidth is about 1 MHz (p. 2), and with 82 pF a metre of RG-63 resonates near 20 MHz, far above that band, whereas with 300 pF behind 47 Ω at 10 MHz it peaks (Table Q4).

**What this means for the amplifier.** $R_S$ stays at 47 Ω, which the loop sets. The amplifier belongs within about a metre of the load, connected by a low-capacitance 93 Ω cable such as RG-62, which halves the cable's share of the load against RG-58 and does not peak up to 1 m; RG-58 is the choice where a 50 Ω cable is wanted, up to about 2 m. For the bridge, two RG-62 cables serve best, and a 100 Ω twinax is the one-cable alternative, nearly source-matched by the two 47 Ω resistors. A long single-ended run needs $R_S$ raised to the cable's impedance and accepts the bandwidth of Eq. (Q10). Open balanced lines suit only short runs to small loads, and a driven triax guard does not pay at full power.

"""
replace_once(
    "The planes also bear on the limit of about 0.3 nH that the input and feedback returns may share with the rails' returns (Eq. (67)), which this section has not quantified.\n\n---\n\n## 6. The output devices",
    "The planes also bear on the limit of about 0.3 nH that the input and feedback returns may share with the rails' returns (Eq. (67)), which this section has not quantified.\n\n" + SEC_518 + "---\n\n## 6. The output devices")

# ---------------------------------------------------------------- Section 7: items 4 and 5
replace_once(
    "With the planes beneath the node, a four-layer board would add 30.6 pF and push the slew rate below the specification (Section 5.17). These capacitances are closed-form estimates and remain to be checked with a field solver.",
    "With the planes beneath the node, a four-layer board would add 30.6 pF and push the slew rate below the specification (Section 5.17). Lowering $R_E$, or a trimmer between each input pair's emitters, restores the bandwidth, and a front end scaled with the node's capacitance and trimmed restores the slew rate and the distortion (Table Q2); a prototype is trimmed on the bench (Section 5.17). A two-dimensional field solution confirms the closed form for the four-layer cut-out within 4 % (Table Q3); the two-layer estimate remains an upper bound, and neither includes the heat sink or the mounting.")
replace_once(
    "5. **The cable.** One metre of RG-58 adds about 100 pF and 250 nH. With 300 pF behind 47 Ω, the cable's inductance resonates with the load at $1/(2\\pi\\sqrt{250\\ \\mathrm{nH} \\times 300\\ \\mathrm{pF}})$ = 18 MHz with a quality factor of $\\sqrt{L/C}/R_S$ = 29 Ω / 47 Ω = 0.6, which is harmless. The capacitance of a longer cable counts against the 300 pF.",
    "5. **The cable** (Section 5.18). One metre of RG-58 adds about 100 pF and 250 nH, and with 300 pF behind 47 Ω it does not peak. Cables of higher impedance peak beyond the lengths of Eq. (Q9), and a long run needs $R_S = Z_0$ (Eq. (Q10)). The cable study uses an ideal source and lossless cables; the loop with a cable attached, the cable's loss and the connectors were not simulated, and a bench test should check the response at the load with the cable intended.")

# ---------------------------------------------------------------- Section 8: files
replace_once(
    "| `scripts/four_layer_checks.py`, `scripts/branch_fasthenry.py`, `scripts/branch_freespace_check.py` |",
    "| `scripts/board_distortion_model.py`, `scripts/pole_rearrangement_sim.py`, `scripts/vas_idle_sweep.py`, `scripts/compensation_table.py`, `scripts/make_compensation_figure.py` | Section 5.17: the third-harmonic terms with the boards' copper (Table Q1), design A with its front end adjusted on two boards, the emitter-to-emitter trimmer included through the `ree` option of `scripts/hvamp_sim.py` (Table Q2), the sweep of the VAS's idle current, and Figure Q1; results in `sim/results/` under the scripts' names |\n"
    "| `scripts/pour_cutout_2d.py`, `scripts/make_cutout_figure.py` | Section 5.17: the two-dimensional field solution of a trace with the ground cut out beneath it (Table Q3, Figure Q2) |\n"
    "| `scripts/cable_options.py`, `scripts/make_cable_figure.py`, `scripts/balanced_line_fields.py` | Section 5.18: coaxial cables between the amplifier and the load (Table Q4, Figure Q3), and the open lines, twinax and triax (Table Q5) |\n"
    "| `scripts/four_layer_checks.py`, `scripts/branch_fasthenry.py`, `scripts/branch_freespace_check.py` |")
replace_once(
    "| `refs/benchmark/` | the commercial amplifier's data sheet and manual and the two application notes cited in Section 2 |",
    "| `refs/benchmark/` | the commercial amplifier's data sheet and manual and the two application notes cited in Section 2 |\n"
    "| `refs/commercial_amplifiers/`, `refs/cables/` | the commercial amplifiers' documents of Section 5.18, listed with their sources in `refs/commercial_amplifiers/README.md`, and the cable data sheets, Ari and Giri's note, Storer and King's paper (in the scanned issue of Proc. IRE) and Ianconescu and Vulfin's paper |")

# ---------------------------------------------------------------- References
replace_once(
    "- W. M. van Spengen, \"Driving piezoelectric actuators with high voltage amplifiers, Part II\", application note v1.0 (January 2022).",
    "- W. M. van Spengen, \"Driving piezoelectric actuators with high voltage amplifiers, Part II\", application note v1.0 (January 2022).\n"
    "- W. M. van Spengen, \"High voltage amplifiers and the ubiquitous 50 Ohm: caveats and benefits\", application note v1.0 (September 2017).")
replace_once(
    "- E. Hammerstad and Ø. Jensen,",
    "- J. E. Storer and R. King, \"Radiation resistance of a two-wire line\", Proc. IRE 39, 1408–1412 (1951), https://doi.org/10.1109/JRPROC.1951.273603.\n"
    "- R. Ianconescu and V. Vulfin, \"Radiation from transmission lines PART I: free space transmission lines\", arXiv:1701.04878v3 (2018).\n"
    "- N. Ari and D. V. Giri, \"Review of characteristic impedance of two conductor transmission lines\", Sensor and Simulation Note 301 (22 May 1987).\n"
    "- Apex Microtechnology, application note AN19U, \"Stability for power operational amplifiers\" (the cable as a capacitance, p. 9).\n"
    "- E. Hammerstad and Ø. Jensen,")
replace_once(
    "- Second-breakdown comparison of Section 5.13,",
    "- Cables of Section 5.18: Belden 8259 (RG-58/U type), 8241 (RG-59/U type), 9269 (RG-62A/U type), 9207 (100 Ω twinax, revision 0.535) and 9222 (RG-58A/U-type triax, revision 0.481) technical data sheets, in `refs/cables/`; RG-63 and RG-114 from the tables of everything RF (\"What are RG63 coaxial cables?\", \"What are RG114 coaxial cables?\") and Wiremasters (RG114A/U listing), read on 8 November 2026.\n"
    "- Commercial amplifiers' documents of Section 5.18: Falco Systems WMA-300A/260 user manual (cited above); Trek 2200 series data sheet (ENG-HV-Trek-2200Series-235-01 8.20); Pendulum A400 manual (data sheet revision of 15 February 2019); Tabor 9100A/9200A data sheet; NF HSA42011/42012/42014 specifications (as of 6 November 2024); Berkeley Nucleonics PVX-4140/4141 operation manual (web edition, revision A, read on 8 November 2026); Conoptics product specifications (2009) and M302RM manual (2016); all in `refs/commercial_amplifiers/`, with sources in its README.\n"
    "- Second-breakdown comparison of Section 5.13,")

path.write_text(text, encoding="utf-8", newline="\n")
print("done")
