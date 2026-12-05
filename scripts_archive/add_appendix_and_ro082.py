"""One-off edit of the note: adds the Appendix (ngspice pitfalls and SPICE techniques) before the
references, and the 0.82-ohm source-resistor variant of the MOSFET stage to Section 6.4 (why the
value, Eq. 47, Table 17, Figure 25), with the places that refer to them (opening paragraphs,
Section 4, Section 6.4's slew paragraph and summary list, Section 7, Section 8).  Every replacement
must match exactly once, or nothing is written.

Usage: python add_appendix_and_ro082.py <note.md>
"""
import sys
from pathlib import Path

RO_PARAGRAPH = r"""**Source resistors of 0.82 Ω.** The limiter starts to act when the drop across a source resistor reaches its base-emitter voltage (Eq. 10). On a rising edge into the load the upper resistor carries the load current and the current that charges the lower device's drain-source capacitance, so an edge of slew rate $SR$ stays clear of the limiter only if

$$
R_O \le \frac{V_{BE,\mathrm{QL}}}{(C_L + \bar{C}_{ds})\,SR} ,
\tag{47}
$$

where $\bar{C}_{ds}$ is the other device's drain-source capacitance averaged over the edge. With $V_{BE,\mathrm{QL}}$ = 0.7–0.8 V (the limiter's onset with 1 Ω, Section 3.1), $C_L$ = 300 pF, the FQP3P50 model's average of 80 pF (Eq. 45) and $SR$ = 2200 V/µs, the edge needs (300 + 80) pF × 2200 V/µs = 0.84 A, and Eq. (47) gives $R_O$ ≤ 0.84–0.96 Ω, depending on the limiter transistor's base-emitter voltage. The largest standard value that satisfies the lower bound is 0.82 Ω (in both the E12 and the E24 series; the E24 value 0.91 Ω would satisfy only the upper one). The bipolar stage has no drain-source capacitance: its edge needs 300 pF × 2200 V/µs = 0.66 A, and Eq. (47) allows 1.06–1.21 Ω, which is why 1 Ω suffices there. A value lower than needed is not free, because $R_O$ also sets the fault current (Eq. 10) and steadies the idle current (Eqs. 8 and 44).

Table 17 and Figure 25 show the result for the FDP5N50NZ pair. With 0.82 Ω and RB1 re-trimmed for 50 mA (12663 Ω in design A, 12678 Ω in C2), design A slews 2210–2250 V/µs into 300 pF instead of 1930–2160 V/µs, as fast as the bipolar version, and C2 2380–2640 V/µs instead of 2020–2410 V/µs. On the rising edge the limiter now takes at most 1.7 mA from the node instead of 6.9 mA (the bipolar stage's takes 1.0 mA), while the source resistor carries up to 814 mA. Margins, bandwidth and distortion do not change, and the full-power dissipation rises by 0.2 W per device. The price is paid in overload. Driven to full scale at 2 MHz into 1 nF, design A now limits at 0.87 A of load current instead of 0.76 A and delivers 76.5 V of amplitude instead of 67.0 V, but each output device dissipates 32.2 W and 30.3 W instead of 29.9 W and 28.3 W, and the largest instantaneous dissipation rises from 105 W to 117 W. Into 10 nF the load current rises from 1.08 A to 1.17 A, and a ±100 V step into 10 nF slews at 109–128 V/µs instead of 90–111 V/µs. The fault current thus rises by 8–21 %, depending on the test. For comparison, the bipolar stage limits at 0.89 A into 1 nF and delivers 66.7 V (Section 5.4); with MOSFETs at 1 Ω the load sees less of the limited current, because part of the source resistor's current charges the other device's capacitance. The idle current also becomes slightly more sensitive to RB1, 26 % per 1 % instead of 24 %, because the source resistors' share of the denominator of Eq. (44) shrinks.

*Table 17. Designs A and C2 with the FQP3P50 and FDP5N50NZ, with 1 Ω and 0.82 Ω source resistors (`scripts/mosfet_output_stage.py`; the 1 Ω columns are Table 16's). The overload rows are design A's, under the conditions of Section 5.4.*

| | A, 1 Ω | A, 0.82 Ω | C2, 1 Ω | C2, 0.82 Ω |
|---|---|---|---|---|
| $R_{B1}$ for 50 mA | 12.69 kΩ | 12.66 kΩ | 12.70 kΩ | 12.68 kΩ |
| Idle current with $R_{B1}$ 1 % higher | 62.2 mA | 62.9 mA | 62.2 mA | 62.9 mA |
| Phase margin, 0 pF to 10 nF | 62–68° | 62–68° | 64–69° | 64–69° |
| Slew rate, no load / 300 pF | 2640–2950 / 1930–2160 V/µs | 2690–2970 / 2210–2250 V/µs | 2880–3090 / 2020–2410 V/µs | 2880–3100 / 2380–2640 V/µs |
| 1 % settling into 300 pF | 147–158 ns | 144–150 ns | 150–162 ns | 144–152 ns |
| THD at 2 MHz / 1 MHz into 300 pF | 0.38 % / 0.49 % | 0.38 % / 0.49 % | 0.39 % / 0.53 % | 0.39 % / 0.53 % |
| Power at 2 MHz into 300 pF; each output device | 52.9 W; 18.1 / 16.9 W | 53.1 W; 18.3 / 17.0 W | 50.3 W; 18.1 / 16.9 W | 50.5 W; 18.2 / 16.9 W |
| Largest limiter current on the rising edge into 300 pF | 6.9 mA | 1.7 mA | — | — |
| Full scale at 2 MHz into 1 nF: load current, amplitude, THD | 0.76 A, 67.0 V, 6.8 % | 0.87 A, 76.5 V, 4.7 % | — | — |
| Each output device into 1 nF; largest instantaneous | 29.9 / 28.3 W; 105 W | 32.2 / 30.3 W; 117 W | — | — |
| Load current, full scale at 2 MHz into 10 nF | 1.08 A | 1.17 A | — | — |
| Slew rate of a ±100 V step into 10 nF | 90–111 V/µs | 109–128 V/µs | — | — |

![Figure 25](figures/fig13_mosfet_limiter_edge.png)

*Figure 25. The rising edge of design A's ±100 V step into 300 pF with the bipolar pair, and with the FQP3P50 and FDP5N50NZ at $R_O$ = 1 Ω and 0.82 Ω: (a) the voltage across the load, (b) the collector current of the limiter QL1, which it takes from the high-impedance node. With 1 Ω the limiter takes up to 6.9 mA of the voltage amplifier's 34 mA and slows the second half of the edge; with 0.82 Ω it takes 1.7 mA, and the edge is as fast as the bipolar stage's.*

**What the comparison shows.**"""

APPENDIX = r"""## Appendix. ngspice pitfalls and SPICE techniques

The simulations behind this note ran more than 1600 decks through ngspice. A few behaviours of ngspice and of the vendor models cost time or produced wrong numbers before they were understood, and a few techniques decided what the simulations could show. This appendix collects both, with the remedy or the script where each is used, for anyone who reruns or extends the simulations. Section 4 summarises the method, and the scripts carry the details in their comments.

### Running ngspice from Python

- *Which ngspice.* The scripts load ngspice-46 as the shared library that KiCad 10 installs (`bin/ngspice.dll` on Windows) through `scripts/ngspice_shared.py`, so no separate installation is needed. The library is found from an explicit path, the `NGSPICE_LIBRARY` environment variable, the system's library search or KiCad's default folder, in that order.
- *Code models.* The shared library reads no start-up file, so the XSPICE code models (`*.cm` in KiCad's `lib/ngspice`) must be loaded one by one with the `codemodel` command. Without them, any model that contains a PSpice switch fails, because ngspice translates PSpice switches into the code model `pswitch`. On Windows the command needs an absolute path, in its short (8.3) form when the long one contains spaces, and KiCad's `bin` folder must be on the process's `PATH`, where the code models find their runtime libraries.
- *PSpice compatibility.* The command `set ngbehavior=psa` must be sent before the first deck is read; TI's and onsemi's PSpice models need it. It does more than accept PSpice syntax: it also translates PSpice's MOSFET level numbers (next section).
- *Reading the console output.* The library passes each line of output to a callback, without a line end and prefixed with `stdout ` or `stderr `. The scripts split the collected text in front of each prefix, with the regular expression `(?=std(?:out|err) )`, and search the pieces for "error", "singular", "timestep too small", "no convergence" and "aborted". A word-boundary anchor in front of the prefix makes the split silently drop every line. Values printed with `print` are read back from the log by their names.
- *`print` evaluates expressions.* `print v(g) -i(vd)` prints the single expression v(g) − i(vd), not two values. Separate the vectors by spaces only, or give each value its own `print`.
- *Data files.* Bulk results are written with `wrdata` after `set wr_singlescale` and `set wr_vecnames`, which give one shared first column (time or frequency) and a header line. An AC vector takes two columns, real and imaginary; a transient vector takes one.
- *Decks and folders.* Each deck is sourced from its own folder, so that relative `wrdata` paths land there, and the circuit and its plots are removed afterwards (`destroy all`, `remcirc`), so that nothing accumulates over thousands of decks. Model files are included by their absolute path in quotes, because the Google Drive volume that holds this folder has a space in its name and offers no short names.
- *Quantities inside devices.* Device currents are not kept unless a `save` command names them before the analysis, and once `save` is given only the named vectors exist, so the node voltages needed afterwards must be named as well. Devices inside subcircuits are named by their path: `@q.x1.xq13.q1[ic]` is the collector current of the transistor Q1 inside the wrapper XQ13 inside the amplifier X1, and `@m.x1.xq15.m_bsim3[id]` is the channel current of the BSIM3 core inside the MOSFET subcircuit XQ15.
- *Terminal currents include displacement currents.* A bipolar transistor's collector terminal current includes the displacement current of its own collector-base capacitance. The current that charges the node through a voltage-amplifier cascode is therefore the voltage-amplification transistor's collector current, not the cascode's collector terminal current (`scripts/value_rationale_numbers.py`). For the same reason a MOSFET's source current includes the current into its drain-source capacitance, which looked like cross-conduction until the BSIM3 core's channel current was saved (Section 6.4, `scripts/mosfet_cross_conduction.py`).
- *Currents from a resistor's drop.* An expression that divides a resistor's voltage by a fixed value misreads the current as soon as the resistor changes: a `/1` written for the 1 Ω source resistors reads the 0.82 Ω variant's idle current 18 % low. The scripts divide by the resistor's actual value.
- *Line ends on Windows.* Python's `Path.write_text` writes CRLF line ends on Windows; the decks, the results and this note are written with `newline="\n"`.
- *BSIM3's check file.* For cards with PARAMCHK=1, ngspice writes `b3v32check.log` into the working folder; for onsemi's MOSFET cards it contains warnings about zero junction perimeters and PSCBE2 = 0. The model checks of Table 15 were made with these warnings present.

### Vendor models

- *Cleaning LTspice cards.* The 2N3904 and 2N3906 cards come from LTspice's `standard.bjt`, a UTF-16 file whose cards carry LTspice-only fields (Vceo, Icrating, mfg); `scripts/models.py` removes them.
- *Shared internal names.* Nexperia's PMBTA42 and PMBTA92 files give their internal models the same names, which clash when both files are included in one deck. Each prepared copy prefixes the internal names with its part number.
- *Wrapping cards as subcircuits.* The onsemi and Diodes transistor cards are wrapped as subcircuits with the pins C, B and E (the XQ instances), so that every position can take any part by name, as the substitutions of Section 5.7 do.
- *Checking every card against its data sheet.* The onsemi KSA1381 card's zero-bias collector capacitance (1.147 pF) gives 0.30 pF at 30 V, a tenth of the data sheet's 3.1 pF; the prepared copy scales it to 11.7 pF (Section 4, Table 3). The checks use each data sheet's own definitions: $f_T$ as $|h_{fe}|$ at 1 MHz times 1 MHz, and $C_{ob}$ at $V_{CB}$ = 30 V with the emitter open (`scripts/device_check.py`).
- *Testing a PSpice construct.* TI's THS3001 file contains a resistor with a model (`Re 28 29 Rt 50`) and model names that include the bare words NPN and PNP. Whether ngspice reads such a construct correctly is best settled by comparing the file with a copy in which the construct is rewritten in plain SPICE; here both gave the same operating point to six digits (`scripts/ths3001_model_check.py`, Section 4).
- *PSpice's level numbers.* onsemi's MOSFET cards write BSIM3 as LEVEL=7, PSpice's number for it. In the PSpice mode ngspice translates it into its own BSIM3 (level 8) and, having no version 3.1, runs the cards' VERSION=3.1 as version 3.2.4, with a warning. Editing a card to LEVEL=8 breaks it: the mode reads that as PSpice's level 8, which is BSIM4, and then ignores TOX, NCH and five other parameters (`scripts_archive/fet_ngspice_probe.py`).
- *Capacitances of charge-based models.* In a BSIM3 model in saturation, the drain current's response to the gate voltage is a transcapacitance, not the gate-drain capacitance; read that way, the FQP3P50's gate-drain capacitance came out at 377 pF instead of 15 pF. The scripts measure capacitances from the gate current at 1 MHz, with one terminal driven at a time: the gate for $C_{gg}$, the drain for $C_{gd}$ (and $C_{oss}$ from the drain current), and the source for $C_{gs}$ (`scripts/fet_model_check.py`).
- *Where models are weakest.* The MOSFET models reproduce their transfer curves within 0.34 V but miss the steep fall of $C_{oss}$ and $C_{rss}$ near 10 V by factors of 0.2–3.5 (Table 15). Results that depend on these capacitances are therefore given with their sensitivity (Section 6.4).
- *Temperature.* ngspice simulates at 27 °C, and the cards' nominal temperature is also 27 °C unless a card sets it. The amplifier runs use 27 °C; the model checks set `.temp 25` to match the data sheets' 25 °C curves.
- *A behavioural op amp in a few lines.* The servo's op amp (`OPBEH` in `scripts/models.py`) is a behavioural current source $I = I_{\max}\tanh\left[g_m (v_+ - v_-)/I_{\max}\right]$ into a capacitor $C_1$, with a resistor that sets the DC gain and an output clamped 1.5 V inside the supplies. Its gain-bandwidth product is $g_m/(2\pi C_1)$ and its slew rate $I_{\max}/C_1$.

### Convergence and operating points

- *Options.* Every deck sets `.options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200`.
- *Seeding every deck.* With ±120 V rails and a high loop gain, ngspice's own search for the DC solution sometimes failed in decks with injection sources or behavioural op amps, and in one case found a false state. Every deck is therefore started from the operating point of the plain closed-loop bench at the same input, passed as `.nodeset` (`op_nodeset` in `scripts/hvamp_sim.py`, cached per circuit and input). The seed must be taken at the input where the transient starts: a seed taken at 0 V for a step that starts at −2.5 V put a deck with a behavioural input buffer into a false state, which relaxed slowly and looked like a 3 % sag of the output.
- *Stepping is normal.* Even with the seeds, ngspice reached the operating point by gmin stepping in 339 of the 1648 deck logs of this project and by source stepping in 48. That alone is no fault; the slowly relaxing false state above was the failure to watch for.
- *No latch-up state.* Without a seed, ngspice finds the same operating point at −100 V and +100 V of output, with the bias spreader at 2.67 V (Section 4).

### Measurement techniques

- *Loop gain.* Middlebrook's double injection (Eq. 28), a voltage and a current source between outi and RF, gives the true loop gain for a loop broken at any point. Crossover and margins are read at the first point of a 50-per-decade sweep where $|T| < 1$; interpolating between sweep points would give margins 0.5–1.3° higher (Table E).
- *Splitting the loop gain.* The voltage-injection run also saves internal nodes, so that $T$ can be written as the product of the feedback network, the front end with the node, and the output stage, and each block's lag at the crossover read off (`scripts/pole_budget.py`). This located the bipolar output stage's lag at the node rather than in the followers (Section 3.5), and the MOSFETs' gain in the same place (Section 6.4).
- *A node's impedance with the loop open for AC only.* The feedback resistor is fed through a 1 MH inductor and the inverting input held at AC ground by 1 F, so that the operating point is the normal one while the loop is open at signal frequencies. An AC current injected into the node then gives its impedance, and from it the node's capacitance and the followers' negative resistance (`scripts/node_impedance.py`, Section 3.5). Such extreme parts are harmless for voltages; in the companion photodiode-amplifier notes they quantised small currents, so currents are best taken from voltages.
- *Steps and sines.* Steps use 1 ns input edges and a largest time step of 0.2 ns, and the slew rate is the largest derivative of the output. Sines run ten periods with a largest time step of 0.25 ns. The last four periods are resampled onto 4096 uniform points, so that the fundamental falls on the fourth bin of the FFT and harmonic $k$ on bin $4k$, and no window is needed; the distortion counts harmonics 2–10.
- *Noise.* The noise analysis runs in a deck of its own; in the companion notes, `setplot noise1` found no noise plot when other analyses preceded it in the same control block. The sweep starts at 10 Hz with 20 points per decade, so 1, 10 and 100 MHz are grid points and the band integrals need no interpolation at their edges.
- *Dissipation.* An output device's dissipation is its emitter (or source) resistor's current times its collector-emitter (or drain-source) voltage, averaged over the last four periods, and the supply power is each rail's voltage times its source's current. For the MOSFETs the saved channel current separates the conduction current from the capacitive currents.
- *Bias trims.* RB1 is found by bisection on the output idle current for every variant (`scripts/tune_bias.py`, `scripts/opamp_front_end.py`, `scripts/mosfet_output_stage.py`).

### Diagnosis with ideal elements

- *Replacing a part by its ideal function.* To find which part causes an effect, parts are replaced one at a time by ideal elements that keep the operating point: current-controlled current sources (`F` elements) as exact current mirrors, fixed capacitors in place of a transistor's collector-base capacitance, reverse-biased junction diodes with the card's capacitance law to restore only that capacitance's voltage dependence, behavioural current sources (`B` elements) that steer a sensed current between two paths, and an idealised op amp (`scripts/distortion_trace.py`, Section 5.10). Each substitution removes one property, so the change in the result is that property's share.
- *Measuring a sensitivity by adding a part.* Adding 10 pF from each MOSFET gate to its drain measured how much the margin depends on the models' $C_{rss}$ (Section 6.4).
- *Switching a function off.* Removing the current limiter showed that it, not the output devices, capped the MOSFET stage's slew rate into 300 pF, and saving its collector current showed by how much (Figure 25).

### Keeping simulations, netlists and drawings consistent

- *One generator for everything.* The standalone netlists in `netlists/` are written by the same functions that build the simulated decks, and each is run once after writing (`scripts/export_netlists.py`). After a change to the generators, the netlists that should not change are regenerated and compared byte for byte with the files.
- *Variants under their own names.* Every variant is run and stored under a name that contains its changed parameters, in its own run folder and under its own key in the results, so that no variant can overwrite the runs behind a table or figure.
- *Drawings checked against netlists.* Every schematic is rebuilt into nets from its own geometry and compared part by part, value by value and pin by pin with its netlist, and the check is itself tested by planting errors (`scripts/make_schematics.py`, `scripts/check_schematic_checker.py`). The comparison cannot judge whether a symbol is drawn in the conventional style, so every new symbol is also inspected by eye at high magnification.

### Pitfalls met with the same setup in other work

The companion notes on photodiode transimpedance amplifiers use the same ngspice setup with other vendor models and met the following pitfalls. None of them affects this note's results, but each would affect an extension of it.
- *Noiseless resistors in TI models.* A PSpice resistor with T_ABS = x gets, in ngspice, the noise of (27 + x) °C whatever the simulation temperature. TI's "noiseless" resistors (T_ABS = −273.15) therefore come out as noisy as at 27 K, and the op amp's noise several times too high; they must be translated to resistors with `noisy=0`. The THS3001 model contains no such resistors.
- *Two TI libraries in one deck.* Two TI models can define helper subcircuits with the same name and different parameters. ngspice keeps the first definition and the second model fails; the helper names of one library must be prefixed.
- *ADI models in AC analysis.* Some ADI models stop every AC sweep with a singular matrix while the noise analysis runs. A large shunt resistance on every node (`.options rshunt=1e12`) cures it without changing the noise.
- *PSpice JFET cards.* ngspice's JFET ignores ISR, NR, ZXTI, ALPHA, VK and MJ, and accepts M without effect, so the capacitance exponent stays 0.5 and a PSpice JFET card can give a different gate capacitance.
- *Models that say noise is not modelled.* Old National Semiconductor macromodels say so in their comments, but ngspice gives their internal resistors thermal noise. Such a model must be measured on its own before noise is added to it.
- *A fatal deck error.* After a fatal error in a deck, such as a missing include file, the shared library could not run further decks until it was loaded again.
- *Voltage injection alone.* A loop gain from a voltage injection alone gave the right phase margin but gain margins wrong by up to 18 dB, and false second crossings; the double injection of Eq. (28) avoids both.

---

## References"""

REPLACEMENTS = [
    ("Section 7 lists what is not yet verified.",
     "Section 7 lists what is not yet verified, and the Appendix collects the pitfalls of ngspice and of vendor models that this work met, with the simulation techniques."),
    ("and lets the current limiter cap the slew rate into 300 pF,",
     "and lets the current limiter cap the slew rate into 300 pF unless the source resistors are lowered from 1 Ω to 0.82 Ω,"),
    ("and overload into 1 nF and 10 nF with the limiter fitted.",
     "and overload into 1 nF and 10 nF with the limiter fitted. The Appendix collects the pitfalls of ngspice and of vendor models that this work met, and the measurement techniques in more detail."),
    ("A build that wants the full slew rate would lower $R_O$ to about 0.82 Ω, which raises the limit by a fifth (Eq. 10); that version was not simulated.",
     "Lowering $R_O$ to 0.82 Ω removes the cap (below, Table 17)."),
    ("**What the comparison shows.**", RO_PARAGRAPH),
    ("- a slew rate into 300 pF that the current limiter caps unless $R_O$ is lowered;",
     "- a slew rate into 300 pF that the current limiter caps unless $R_O$ is lowered to 0.82 Ω, which raises the fault current by 8–21 %;"),
    ("and the DPAK FDD5N50NZ must pass 18 W through the board into the heat sink.",
     "and the DPAK FDD5N50NZ must pass 18 W through the board into the heat sink. The 0.82 Ω source resistors that restore the slew rate raise the overload dissipation by about 2 W per device; their effect on the safe operating area has not been assessed."),
    ("Section 6.4: bias trim, loop gain and its split into blocks, the gate-stopper and gate-drain capacitance sensitivities, the large-signal checks and the clipping level of designs A and C2 with each output pair (Table 16); the output devices' channel and terminal currents at 2 MHz; Eqs. (42)–(46); Figure 24 |",
     "Section 6.4: bias trim, loop gain and its split into blocks, the gate-stopper and gate-drain capacitance sensitivities, the large-signal checks and the clipping level of designs A and C2 with each output pair (Table 16), the 0.82 Ω variant with its overload tests and the rising edge of Figure 25 (Table 17); the output devices' channel and terminal currents at 2 MHz; Eqs. (42)–(47); Figures 24 and 25 |"),
    ("| `figures/` | Figures 1–24 as PNG and PDF; the schematics are the files `schematic_*` |",
     "| `figures/` | Figures 1–25 as PNG and PDF; the schematics are the files `schematic_*` |"),
    ("\n---\n\n## References", "\n---\n\n" + APPENDIX),
]


def main():
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    assert "\r\n" not in text, "the note is expected with LF line endings"
    for old, new in REPLACEMENTS:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"expected one match, found {n}: {old[:90]!r}")
    for old, new in REPLACEMENTS:
        text = text.replace(old, new, 1)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"{len(REPLACEMENTS)} replacements written")


if __name__ == "__main__":
    main()
