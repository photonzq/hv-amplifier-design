"""One-off edit of the note: adds Section 6.4 (designs A and C2 with a MOSFET output pair: the
models against their data sheets, the circuit, the results and their mechanisms; Eqs. 42-46,
Tables 15-16, Figures 23-24) and updates the places that refer to it: the opening summary,
Table 4's clipping level, Section 4 (how ngspice reads the MOSFET models), Section 6.3 (the parts'
status, the simulated clipping levels, the pointer to Section 6.4), Figure 1's caption, Section 7,
Section 8 and the references.  Every replacement must match exactly once, or nothing is written.

Usage: python add_section64_mosfet.py <note.md>
"""
import sys
from pathlib import Path

SECTION_64 = r"""
### 6.4 Designs A and C2 with a MOSFET output pair

Section 6.3 found one MOSFET pair worth a closer look and estimated, from data-sheet capacitances, that it would relieve the drivers enough to buy roughly 10° of phase margin. An estimate of that kind leaves out what the data sheets do not state at the operating point: the gate-source capacitance at 50 mA, how far the source followers bootstrap it, and what else the MOSFETs bring into the circuit. This section therefore simulates designs A and C2 with a MOSFET output pair, with the bipolar pair in the same runs as the reference (`scripts/mosfet_output_stage.py`).

**The parts and their models.** onsemi now lists the FQP3N50C as obsolete and publishes no SPICE model for it (product page and model library, read on 6 November 2026). It does publish a model for the P-channel FQP3P50, which it lists as active, and models for two N-channel parts of the same class. The first is the FDP5N50NZ, a UniFET II part in TO-220. onsemi lists it as obsolete, but it sells what is very likely the same die as the DPAK FDD5N50NZ, which is active: the two data sheets give the same 500 V rating, the same on-resistance (1.38 Ω typical), gate charge (9 nC typical) and reverse-transfer capacitance (4 pF typical) (FDP5N50NZ/FDPF5N50NZ data sheet, Rev. C1, p. 1; FDD5N50NZ data sheet, Rev. C1, pp. 1–2). The second is the FQP5N50C, a TO-220 QFET like the FQP3P50, whose input capacitance (480 pF at 25 V) is close to the FQP3P50's 510 pF; onsemi no longer lists it. Both are simulated: the FDP5N50NZ model stands for a part that can be bought, and the FQP5N50C for the FQP3P50's own family. Section 4 explains how ngspice reads these PSpice models.

Table 15 compares the three models with their data sheets, as Table 3 does for the bipolar ones (`scripts/fet_model_check.py`). The gate-source voltages come from each data sheet's transfer curve at 25 °C (Figure 2, read off the rendered page), the capacitances from the tables at 25 V and from each data sheet's Figure 5 at 1 V and 10 V. The model's capacitances are measured from the gate current at 1 MHz, with one terminal driven at a time.

*Table 15. The MOSFET models against their data sheets at 25 °C: model value / data-sheet value. The data sheets are onsemi's FQP3P50 (Rev. 4, 2026), the FDD5N50NZ (Rev. C1, 2013) for the FDP5N50NZ model, and Fairchild's FQP5N50C (Rev. A, 2003); their tables are on p. 2 and their Figures 2 and 5 on p. 3. The last row is the models' small-signal parameters at the output stage's idle point.*

| | FQP3P50 (P-channel) | FDP5N50NZ (N) against FDD5N50NZ | FQP5N50C (N) |
|---|---|---|---|
| Threshold at 250 µA | 3.49 V / 3.0–5.0 V | 3.97 V / 3.0–5.0 V | 3.52 V / 2.0–4.0 V |
| $\lvert V_{GS}\rvert$ at 0.15, 0.5 and 2 A | 4.28, 4.68, 5.70 V / 4.61, 4.98, 5.71 V (at 50 V) | 4.75, 4.98, 5.41 V / 4.90, 5.16, 5.63 V (at 20 V) | 4.11, 4.30, 4.63 V / 4.07, 4.34, 4.79 V (at 40 V) |
| $g_{fs}$ at the data sheet's test point | 1.62 S / 2.35 S (50 V, 1.35 A) | 4.68 S / 3.54 S (20 V, 2 A) | 6.66 S / 5.2 S (40 V, 2.5 A) |
| $C_{iss}$ at 25 V | 558 pF / 510 pF | 321 pF / 330 pF | 474 pF / 480 pF |
| $C_{oss}$ at 1, 10 and 25 V | 597, 249, 169 pF / 862, 261, 70 pF | 302, 100, 62 pF / 381, 117, 50 pF | 494, 257, 194 pF / 772, 288, 80 pF |
| $C_{rss}$ at 1, 10 and 25 V | 157, 47, 30 pF / 503, 129, 9.5 pF | 64, 21, 14 pF / 111, 17, 4 pF | 35, 4.2, 3.1 pF / 394, 132, 15 pF |
| Model at 50 mA and 100 V: $\lvert V_{GS}\rvert$, $g_m$, $C_{gs}$, $C_{gd}$ | 4.01 V, 0.329 S, 561 pF, 15.2 pF | 4.40 V, 0.346 S, 294 pF, 8.2 pF | 3.81 V, 0.407 S, 443 pF, 2.3 pF |

The transfer curves agree to within 0.34 V. The FQP3P50 model needs 0.30–0.34 V less gate drive than its data sheet up to 0.5 A and the same at 2 A, the FDP5N50NZ model 0.15–0.22 V less, and the FQP5N50C model agrees within 0.04 V up to 0.5 A. These offsets are smaller than the parts' threshold spread, which the bias trim must absorb anyway (below). The transconductance at the data sheets' test currents is 0.69–1.32 times the typical value, and the input capacitance agrees within 10 %.

The output and reverse-transfer capacitances do not agree. In all three data sheets, $C_{oss}$ and $C_{rss}$ drop steeply between about 8 V and 15 V (Figure 5 of each), the mark of a planar cell whose drift region between the body wells depletes at a few volts. The models describe $C_{oss}$ by the body diode's junction law and $C_{rss}$ by BSIM3's bias-dependent overlap capacitance, and both fall gradually instead. Near 10 V the models' $C_{oss}$ agrees within 15 %, but at 25 V the two FQP models give 2.4 times their data sheets' value and the FDP5N50NZ model 1.25 times. At 25 V the FQP3P50 and FDP5N50NZ models give 3.2 and 3.5 times their data sheets' $C_{rss}$, while the FQP5N50C model gives a fifth of it, and a tenth or less at 1–10 V. Its card sets CKAPPA, the parameter that sets how fast BSIM3's overlap capacitance falls as the drain rises above the gate, to 0.00014 V instead of the 0.2 V of the other two. The data sheets stop at 25–50 V, so the models cannot be checked at the 20–220 V that the output devices see. The results below therefore give the margin's sensitivity to the gate-drain capacitance and the dissipation's dependence on the drain-source capacitance, so that the effect of these errors can be judged.

**The circuit.** Figure 23 shows the output stage with MOSFETs. The N-channel and P-channel source followers take the places of Q15 and Q16, each behind a gate stopper, and three part values change; the front ends, the drivers, CDD, the 1 Ω source resistors, the current limiters and $R_S$ are those of Figure 1.

![Figure 23](figures/schematic_output_stage_mosfet.png)

*Figure 23. The output stage with MOSFET source followers. Q15 is the N-channel FDD5N50NZ, simulated with onsemi's model of the same die in TO-220 (FDP5N50NZ), and Q16 the P-channel FQP3P50, each behind a 22 Ω gate stopper (RG15, RG16). RD is 430 Ω, and RB1 is a trimmer set for 50 mA of idle current: 12688 Ω in design A and 12703 Ω in design C2 (11843 Ω and 11856 Ω with the FQP5N50C as Q15). The symbols show the MOSFETs' body diodes. Everything else is Figure 1's, and bp, bn and outi connect to the front ends of Figures 2 and 18.*

**The bias spreader and the drivers.** At 50 mA the MOSFETs need 3.8–4.4 V of gate-source voltage instead of about 0.6 V of base-emitter voltage, so the spreader must hold

$$
V_{BB} = V_{BE,13} + V_{GS,15} + 2 I_q R_O + V_{SG,16} + V_{EB,14} .
\tag{42}
$$

With the simulated 4.36 V and 3.98 V of the FDP5N50NZ and the FQP3P50 at 50 mA, 0.70 V for each driver junction and 0.10 V across the two source resistors, Eq. (42) gives 9.84 V, against 9.83 V simulated. The $V_{BE}$ multiplier of Eq. (7) multiplies by 13.7 instead of 3.7, and $R_{B1}$ = 12.69 kΩ sets 50 mA (11.84 kΩ with the FQP5N50C, whose gate needs 0.6 V less). Eq. (7) with QB's 0.703 V gives 13.69 × 0.703 V = 9.62 V; the difference from 9.83 V is again QB's base current in $R_{B1}$, now 12.7 kΩ. The drivers' emitter resistor carries, as in Eq. (9),

$$
I_{R_D} = \frac{V_{GS,15} + V_{SG,16} + 2 I_q R_O}{R_D} ,
\tag{43}
$$

so the bipolar stage's 68 Ω would now carry (4.36 + 3.98 + 0.10) V / 68 Ω = 124 mA, and each driver would dissipate about 14 W. $R_D$ = 430 Ω gives (4.36 + 3.98 + 0.10) V / 430 Ω = 19.6 mA, as simulated, close to the bipolar stage's 18.9 mA (18.2 mA with the FQP5N50C). CDD stays at 1 µF, but it now holds 8.4 V instead of 1.2 V and needs a correspondingly higher voltage rating.

**How finely $R_{B1}$ must be set, and its temperature.** A change $\Delta V_{BB}$ now falls across two gate-source voltages, each of which changes by $\Delta I_q / g_m$, and across the two source resistors, so Eq. (8) becomes

$$
\frac{\Delta I_q}{I_q} \approx \frac{\Delta V_{BB}}{I_q/g_{m,15} + I_q/g_{m,16} + 2 I_q R_O} .
\tag{44}
$$

With the models' $g_m$ at 50 mA (0.346 S and 0.329 S, Table 15) the denominator is 50 mA × (2.89 + 3.04) Ω + 100 mV = 396 mV. A 1 % change of $R_{B1}$ changes $V_{BB}$ by 12.69 × 0.703 V × 0.01 = 89 mV, so Eq. (44) gives 22 % of idle current; the simulation gives 24 % (50.0 mA to 62.2 mA), against 13 % in the bipolar stage (Eq. 8). The MOSFETs' larger $I_q/g_m$ helps, but the multiplier's ratio of 13.7 outweighs it. The thresholds also spread from 3.0 V to 5.0 V for both parts (data sheets, p. 2), so the $V_{BB}$ for 50 mA can lie anywhere within about ±2 V of 9.8 V, and the trimmer must cover about 10–16 kΩ. Finally, the thermal tracking changes. Mounted on the heat sink as in Section 3.1, QB lowers $V_{BB}$ by about 13.7 × 2 mV/K = 27 mV per kelvin. The MOSFETs' gate-source voltages fall by about 10 mV/K together (4.2 mV/K for the FQP3P50 and 6.1 mV/K for the FDD5N50NZ at 0.15 A, between the 25 °C and 150 °C curves of the data sheets' Figures 2), and the drivers' junctions by about 4 mV/K. The multiplier would therefore overcompensate about twofold, and the idle current would fall as the heat sink warms. A MOSFET build needs QB only partly coupled to the heat sink, or a multiplier that spans only part of $V_{BB}$.

**The gate stoppers.** A MOSFET follower driven from an emitter follower can oscillate at very high frequency, a known hazard of MOSFET output stages, and a resistor in series with each gate is the usual remedy. Its cost is phase lag, because it forms a pole with the gate capacitance. In the simulation, design A's margin without load and with 10 nF is 68.3° and 65.3° with 10 Ω, 67.8° and 64.4° with 22 Ω, 66.9° and 62.9° with 47 Ω, and 65.1° and 59.6° with 100 Ω, so 22 Ω costs less than 1°. The simulation also shows a resonance of the followers far above the crossover. The output stage's transfer from bp to outi, within 3° of ideal at the crossover, rises to a peak of 5.8 near 0.83 GHz with 22 Ω (6.0 near 0.69 GHz with the FQP5N50C), whereas the bipolar stage's stays below 1.14 up to 1 GHz. In the simulation the stoppers do not damp it: the peak grows from 4.5 at 10 Ω to 7.6 at 100 Ω while its frequency falls from 0.91 GHz to 0.66 GHz. The loop gain there is below −60 dB, so the amplifier's loop is not affected. But the frequency and damping of this resonance are set by the models' lead inductances (1.0–1.5 nH per lead), and in a build by the layout's, which the simulation does not contain. Whether a built MOSFET stage oscillates locally can only be checked on the bench.

**Results.** Table 16 compares the MOSFET versions with the bipolar ones, and Figure 24 shows design A's loop gains.

*Table 16. Designs A and C2 with the bipolar output pair (MJE15034/MJE15035) and with the FQP3P50 paired with the FDP5N50NZ or the FQP5N50C (47 Ω, current limiter, 50 mA of output idle current; `scripts/mosfet_output_stage.py`). The bipolar columns' large-signal rows are Table 11's; their loop-gain rows come from the same runs as the MOSFET columns. The lags are those of the split of Eq. (28) used in Table E: the front end includes the node.*

| | A, bipolar | A, FDP5N50NZ | A, FQP5N50C | C2, bipolar | C2, FDP5N50NZ | C2, FQP5N50C |
|---|---|---|---|---|---|---|
| $R_{B1}$ for 50 mA | 2.72 kΩ | 12.69 kΩ | 11.84 kΩ | 2722 Ω | 12.70 kΩ | 11.86 kΩ |
| Idle current with $R_{B1}$ 1 % higher | 56.8 mA | 62.2 mA | 62.1 mA | 56.3 mA | 62.2 mA | 62.0 mA |
| Crossover, 0 pF to 10 nF | 6.6–7.2 MHz | 6.9–7.6 MHz | 7.2–7.9 MHz | 6.0–6.6 MHz | 6.3–6.9 MHz | 6.6–7.2 MHz |
| Phase margin, 0 pF to 10 nF | 53–61° | 62–68° | 60–67° | 55–63° | 64–69° | 62–69° |
| Gain margin, 0 pF to 10 nF | 15–17 dB | 12–14 dB | 8–11 dB | 15–17 dB | 13–14 dB | 8–11 dB |
| Lag at the crossover: front end / output stage | 27–34° / 0.3–0.9° | 19–23° / 1.1–2.6° | 19–24° / 1.4–3.1° | 27–33° / 0.3–0.8° | 19–23° / 1.0–2.5° | 20–24° / 1.3–2.9° |
| Bandwidth, no load / 300 pF | 13.2 / 11.0 MHz | 13.8 / 9.6 MHz | 25.2 / 11.5 MHz | 12.0 / 10.0 MHz | 12.0 / 8.7 MHz | 20.9 / 10.0 MHz |
| Response at 2 MHz into 300 pF | −0.10 dB | −0.18 dB | −0.19 dB | −0.12 dB | −0.21 dB | −0.22 dB |
| Slew rate, no load / 300 pF | 2250–2280 / 2200–2260 V/µs | 2640–2950 / 1930–2160 V/µs | 3230–3270 / 1760–1920 V/µs | 2740–2750 / 2500–2600 V/µs | 2880–3090 / 2020–2410 V/µs | 3330–3450 / 1890–1990 V/µs |
| Overshoot and 1 % settling into 300 pF | ≤ 0.2 %, 140 ns | none, 147–158 ns | none, 160–161 ns | under 0.1 %, 141–145 ns | none, 150–162 ns | none, 163–164 ns |
| THD at 2 MHz, no load / 300 pF | 0.45 % / 0.48 % | 0.38 % / 0.38 % | 0.39 % / 0.47 % | 0.47 % / 0.53 % | 0.38 % / 0.39 % | 0.40 % / 0.49 % |
| THD at 1 MHz into 300 pF | 0.45 % | 0.49 % | 0.47 % | 0.48 % | 0.53 % | 0.51 % |
| Clipping level, 100 kHz into 300 pF | ±113.2–113.3 V | ±109.4–109.8 V | ±109.7–109.9 V | ±113.2–113.3 V | ±109.4–109.8 V | ±109.7–109.9 V |
| Output noise to 10 MHz | 0.44 mV rms | 0.43 mV rms | 0.43 mV rms | 0.51 mV rms | 0.49 mV rms | 0.50 mV rms |
| Output offset (models, no spread) | 49 mV | 50 mV | 49 mV | −73 mV | −73 mV | −73 mV |
| Power at idle / at 2 MHz into 300 pF | 23 W / 46 W | 23.3 W / 52.9 W | 23.0 W / 61.8 W | 20.6 W / 43.7 W | 20.8 W / 50.3 W | 20.4 W / 59.1 W |
| Each output device (N / P) at that condition | 14.4 W / 12.8 W | 18.1 W / 16.9 W | 22.6 W / 21.8 W | 14.3 W / 12.7 W | 18.1 W / 16.9 W | 22.6 W / 21.6 W |
| Peak instantaneous dissipation of the N device | 48.7 W | 62.8 W | 63.4 W | 48.4 W | 62.3 W | 63.0 W |

![Figure 24](figures/fig12_mosfet_loop_gain.png)

*Figure 24. Design A's simulated loop gain (Eq. 28) with the bipolar output pair and with the FQP3P50 paired with the FDP5N50NZ or the FQP5N50C, without load (solid) and with 10 nF behind the 47 Ω series resistor (dashed). The dots mark the crossovers, and the horizontal line a 50° phase margin. The MOSFET loops cross 5–10 % higher with 6–9° more margin; above the crossover they flatten into a shoulder at 15–40 MHz, most with the FQP5N50C, on which the phase reaches −180° (the gain margins of Table 16).*

**Phase margin: the estimate holds.** With the FDP5N50NZ, design A's margin rises from 53–61° to 62–68° and C2's from 55–63° to 64–69°: 7–9° and 6–9° more, depending on the load. The crossover rises by about 5 %. The split of the loop gain into its blocks shows where the degrees come from. The output stage's own transfer lags slightly more than the bipolar stage's at the crossover, 1.0–2.6° against 0.3–0.9°. The front end, which includes the node, lags 19–23° beyond its −90° instead of 27–34°. The gain is made where Section 3.5 put the output stage's pole: in the drivers' load on the node (Eqs. 25–27), which the MOSFETs reduce. The front end's lag falls by 7.8° without load and by 10.3° with 10 nF. Subtracted from Table E's 13.0° and 22.1°, that leaves the output stage roughly 5° and 12° at the node, against the 4–8° that Section 6.3 estimated. The difference with 10 nF comes from the followers' modest bootstrap at 50 mA ($g_m$ = 0.33–0.35 S, Table 15), and from the models' gate-drain capacitance, which exceeds the data sheets'. Adding 10 pF from each gate to its drain costs 3.5–4.8° of margin with the FDP5N50NZ and 2.9–5.2° with the FQP5N50C. The models' excess $C_{rss}$ therefore makes the FDP5N50NZ pair's margins about 2° too low, and the FQP5N50C model's deficit makes that pair's 1–2° too high.

**Gain margin: lower, and too low with the FQP5N50C.** Above the crossover the MOSFET loops flatten into a shoulder at 15–40 MHz before they fall (Figure 24), because the followers' transfer rises above 1 there (to 1.06–1.26 at 20–40 MHz with the FQP5N50C). The phase reaches −180° on that shoulder, so the gain margin falls from 15–17 dB to 12–14 dB with the FDP5N50NZ and to 8–11 dB with the FQP5N50C. Without load, the FQP5N50C versions' closed-loop response stays within 3 dB up to 21–25 MHz instead of 12–14 MHz, the visible sign of a loop with little gain margin left. Eight decibels leave little room for layout parasitics; only the FDP5N50NZ pair keeps a gain margin near the bipolar stage's.

**Slew rate: faster without load, capped by the limiter into 300 pF.** Without load the MOSFET versions slew 2640–3450 V/µs, against 2250–2750 V/µs with bipolars, because the drivers present less of the output pair to the node while it slews. Into 300 pF they slew only 1760–2410 V/µs, against 2200–2600 V/µs. The current limiter causes this, through the MOSFETs' drain-source capacitance (below): the conducting device's source resistor carries the load current plus the current that charges the other device's drain-source capacitance. On a ±100 V edge into 300 pF at 2200 V/µs that is 0.66 A for the load plus up to 0.34 A for the other device (its model capacitance falls from 153 pF to 56 pF across the edge), beyond the limiter's onset of 0.7–0.8 A (Eq. 10). Without the limiter, design A with the FDP5N50NZ slews 2290 V/µs up and 2260 V/µs down into 300 pF, as fast as the bipolar version (2220 V/µs and 2280 V/µs). A build that wants the full slew rate would lower $R_O$ to about 0.82 Ω, which raises the limit by a fifth (Eq. 10); that version was not simulated.

**Distortion: about the same.** At 2 MHz into 300 pF the MOSFET versions distort 0.38–0.49 %, against 0.48–0.53 % with bipolars, and at 1 MHz 0.47–0.53 % against 0.45–0.48 %. The MOSFET pair adds second harmonic, −56 to −57 dBc without load against −63 to −66 dBc, because its N-channel and P-channel halves differ (Table 15); its third harmonic at 2 MHz is 1–4 dB lower. These differences are within the bias sensitivity of the cancellation discussed in Section 5.10 (0.49–0.58 % for ±40 mV on C2's cascode bases), so a build could not count on either sign.

**Power: the MOSFETs' own capacitance.** At idle the MOSFET versions draw the same 20–23 W. At 2 MHz into 300 pF, design A draws 52.9 W with the FDP5N50NZ and 61.8 W with the FQP5N50C instead of 46 W, and each output device dissipates 18.1 W and 16.9 W (22.6 W and 21.8 W) instead of 14.4 W and 12.8 W. A probe of the output devices' channel currents (`scripts/mosfet_cross_conduction.py`) shows that this is not cross-conduction. At the instants of largest load current the channel of the device that should be off carries at most 1 mA, while 81 mA (131 mA with the FQP5N50C) flows through its source resistor into its drain-source capacitance, the junction of its body diode, which sits between the output and a rail. On a rising edge the N-channel's channel therefore carries 474 mA for a 362 mA load. Each half cycle the conducting device charges the other's drain-source capacitance across the swing, from $V_S - V_p$ to $V_S + V_p$ of drain-source voltage. With the models' junction law $C_{ds}(V) = C_{J0}/(1 + V/V_J)^M$, the charge $Q_{ds} = \int C_{ds}\,\mathrm{d}V$ over that range is

$$
Q_{ds} = \frac{C_{J0} V_J}{1 - M}\left[\left(1 + \frac{V_S + V_p}{V_J}\right)^{1 - M} - \left(1 + \frac{V_S - V_p}{V_J}\right)^{1 - M}\right] ,
\tag{45}
$$

and it passes from one rail to the other once per cycle, which costs

$$
\Delta P = 2 V_S Q_{ds} f .
\tag{46}
$$

For the FQP3P50 ($C_{J0}$ = 652 pF, $M$ = 0.42, $V_J$ = 0.65 V in its model), Eq. (45) gives 16.0 nC between 20 V and 220 V, an average of 80 pF, and Eq. (46) gives 2 × 120 V × 16.0 nC × 2 MHz = 7.7 W. The FDP5N50NZ (452 pF, 0.56, 0.47 V) gives 4.7 nC and 2.3 W, and the FQP5N50C (620 pF, 0.32, 0.64 V) 24.8 nC and 11.9 W (`scripts/mosfet_numbers.py`). The bipolar pair has no such capacitance. Its collector-base capacitance, which the drivers charge across the same swing, is larger than the MOSFETs' gate-drain capacitance, which is why the drivers dissipate 3.3–3.4 W each at full power instead of 4.3 W. The net is 6.5 W more with the FDP5N50NZ and 15.4 W more with the FQP5N50C. Both FQP models give 2.4 times their data sheets' output capacitance at 25 V (Table 15), so with those parts the real penalty would be roughly half; the FDP5N50NZ model is within 25 % of its data sheet. With the FDD5N50NZ's junction-to-case resistance of 2.0 °C/W (maximum, data sheet p. 1), 18 W raise its junction 36 K above its case, and in a DPAK the case is the tab, which must pass the 18 W through solder into the board. That needs an insulated-metal board or a copper area tied to the heat sink. The FQP3P50 (1.47 °C/W, data sheet p. 2) runs 25 K above its case at 16.9 W. The peak instantaneous dissipation at the stress point of Section 5.5 rises from 49 W to 63 W, because the conducting device carries the other's capacitive current while it sees most of the rail voltage.

**The other figures.** The output clips at ±109.4–109.9 V instead of ±113.2–113.3 V (100 kHz into 300 pF), 3.6 V less, which is the difference between a gate-source and a base-emitter voltage at the peaks; ±100 V remains available. The bandwidth into 300 pF falls from 11.0 MHz to 9.6 MHz in design A with the FDP5N50NZ. The bipolar version's response at outi peaks by 0.7 dB near 8 MHz, which partly offsets the 47 Ω and 300 pF filter of Eq. (5); the MOSFET version's higher margin removes that peak. Noise and offset do not change.

**What the comparison shows.** The simulation confirms what Section 6.3 estimated and shows what the estimate left out. The planar 500 V MOSFET pair buys 6–9° of phase margin and about 5 % of crossover. Against that it brings:
- 6.5 W more at full power into 300 pF, most of it from the FQP3P50's drain-source capacitance, which its model probably overstates about twofold;
- a slew rate into 300 pF that the current limiter caps unless $R_O$ is lowered;
- 12–14 dB of gain margin instead of 15–17 dB, and a resonance of the followers near 0.8 GHz whose behaviour depends on the layout;
- a bias trim twice as sensitive, with thermal tracking to redesign;
- an N-channel part that is in production only as a DPAK.

With the FQP5N50C the gain margin (8–11 dB) and the dissipation (22–23 W per device) are worse still. On balance the comparison favours the bipolar MJE15034/MJE15035 for this amplifier. A MOSFET version would be worth building only where the extra margin is to be spent on a higher crossover, and only after a bench prototype of its output stage has shown no local oscillation.
"""

SECTION4_MOS = r"""**The MOSFET models.** Section 6.4's output MOSFETs use onsemi's models as downloaded from its model library on 6 November 2026 (FQP3P50, FDP5N50NZ and FQP5N50C, in `sim/models/onsemi/`), unchanged. Each is a PSpice subcircuit around a BSIM3 core, with lead inductances and their damping resistors, a gate resistance, a drain resistance with a temperature coefficient, a body diode and a controlled source that sets the breakdown voltage. The core is written as LEVEL=7, PSpice's number for BSIM3 version 3. ngspice's PSpice-compatibility mode, which the scripts set, translates LEVEL=7 into ngspice's own BSIM3 (level 8). ngspice-46 has no version 3.1 of BSIM3, so it runs the cards' VERSION=3.1 as version 3.2.4 and says so in a warning. It also ignores the junction parameter FC, which has no effect here because the cards set the junction capacitance CJ to zero; the drain-source capacitance comes from the separate body diode. The level must not be changed to 8 by hand: in the compatibility mode ngspice reads LEVEL=8 as PSpice's level 8, which is BSIM4, and then ignores TOX, NCH and five other parameters of the card. The FQP5N50C card lacks the closing parenthesis of its model statement, which ngspice accepts with the same warnings as the other two cards. Table 15 (Section 6.4) compares the three models with their data sheets (`scripts/fet_model_check.py`).

**Loop gain.**"""

REPLACEMENTS = [
    # opening paragraph and summary
    ("Section 6 answers whether GaN or SiC would help and explains how the output transistors were chosen among bipolar and MOSFET pairs, and Section 7 lists what is not yet verified.",
     "Section 6 answers whether GaN or SiC would help, explains how the output transistors were chosen among bipolar and MOSFET pairs, and simulates the best MOSFET pair; Section 7 lists what is not yet verified."),
    ("without it the distortion would be about 0.9 % (Section 5.10). The remaining risks",
     "without it the distortion would be about 0.9 % (Section 5.10). A planar 500 V MOSFET output pair, the FQP3P50 with the die of the FDD5N50NZ, adds 6–9° of phase margin to designs A and C2, as Section 6.3 estimated. But its own output capacitance adds about 6.5 W at full power and lets the current limiter cap the slew rate into 300 pF, its gain margin is lower, and its source followers show a resonance near 0.8 GHz that only a bench test can settle; on balance the comparison favours the bipolar pair (Section 6.4). The remaining risks"),
    # Table 4's clipping level (simulated in Section 6.4)
    ("| Output range | ±130 V | ±100 V (about ±105 V before clipping) | ±100 V |",
     "| Output range | ±130 V | ±100 V (clips at about ±113 V, at 100 kHz into 300 pF) | ±100 V |"),
    # Figure 1's caption
    ("Design A2 replaces Q13, Q14 and RD with the paired drivers of Figure 11.*",
     "Design A2 replaces Q13, Q14 and RD with the paired drivers of Figure 11. Figure 23 shows the version with MOSFET outputs (Section 6.4).*"),
    # Section 4: the MOSFET models
    ("\n\n**Loop gain.**", "\n\n" + SECTION4_MOS),
    # Section 6.3: status of the parts, clipping levels, pointers to Section 6.4
    ("| 0.55 A / 0.34–0.27 A | not verified |",
     "| 0.55 A / 0.34–0.27 A | obsolete (onsemi, 6 November 2026) |"),
    ("| 0.86 A / 0.54–0.43 A | long lead times |",
     "| 0.86 A / 0.54–0.43 A | active at onsemi; long lead times at distributors |"),
    ("The bias spreader must hold about 9 V instead of 2.7 V, and the threshold spread widens its trim range.",
     "The bias spreader must hold about 9 V instead of 2.7 V, and the threshold spread widens its trim range. The simulations of Section 6.4 put the clipping levels at ±109.4–109.9 V with MOSFETs and ±113.2–113.3 V with bipolars (100 kHz into 300 pF)."),
    ("These are estimates from data-sheet capacitances at 25 V, not simulations.",
     "These are estimates from data-sheet capacitances at 25 V; Section 6.4 simulates the stage."),
    ("the STD3PK50Z is listed as obsolete, and the FQP3P50 has long lead times.",
     "the STD3PK50Z is listed as obsolete, and the FQP3P50 has long lead times. onsemi lists the FQP3P50 as active, but the FQP3N50C, the N-channel half of the pair, as obsolete (product pages, read on 6 November 2026). Its TO-220 alternatives FDP5N50NZ and FQP5N50C are obsolete or no longer listed, and onsemi's 500 V planar N-channel parts in production come in DPAK, such as the FDD5N50NZ."),
    ("It is the natural next variant to simulate. That needs the FQP3N50C/FQP3P50 models; whether onsemi still publishes them was not checked, because its site blocked automated downloads.",
     "Section 6.4 simulates it, with the FDD5N50NZ's die or the FQP5N50C in place of the FQP3N50C."),
    # the new section, before Section 7
    ("\n---\n\n## 7. What is not yet verified", SECTION_64 + "\n---\n\n## 7. What is not yet verified"),
    # Section 7
    ("or a planar 500 V MOSFET pair such as the FQP3N50C/FQP3P50 (Section 6.3).",
     "or a planar 500 V MOSFET pair such as the FDD5N50NZ/FQP3P50 (Sections 6.3–6.4), which removes second breakdown but raises the peak stress at full drive from 49 W to 63 W (Section 6.4)."),
    ("so design C needs the servo of Section 3.4 or a trim as much as design A does.\n",
     "so design C needs the servo of Section 3.4 or a trim as much as design A does.\n"
     "10. **The MOSFET output stage** (Section 6.4). Its simulation rests on models whose output and reverse-transfer capacitances differ from their data sheets by factors of 0.2–3.5 at 25 V (Table 15), which shifts the margins by 1–2° and the dissipation by a few watts. The source followers' resonance near 0.7–0.9 GHz depends on lead and layout inductances that the simulation does not contain, and only a bench prototype can show whether the stage oscillates locally. The bias spreader's thermal tracking must be redesigned, because a multiplier mounted as in Section 3.1 would overcompensate about twofold, and the DPAK FDD5N50NZ must pass 18 W through the board into the heat sink.\n"),
    # Section 8
    ("and designs C1 (`designC1_opamp_mirrors.cir`) and C2 (`designC2_opamp_cascodes.cir`). They include the model files from `sim/models/_lib/` and run in ngspice (`ngspice -b <file>`) and LTspice; the design C netlists, which also include TI's THS3001 model (`ti_opamps.lib`), were run in ngspice only |",
     "designs C1 (`designC1_opamp_mirrors.cir`) and C2 (`designC2_opamp_cascodes.cir`), and designs A and C2 with the MOSFET output pair of Section 6.4 (`designA_vfa_mosfet.cir`, `designC2_opamp_cascodes_mosfet.cir`). They include the model files from `sim/models/_lib/` and run in ngspice (`ngspice -b <file>`) and LTspice; the design C netlists, which also include TI's THS3001 model (`ti_opamps.lib`), and the MOSFET netlists, which include onsemi's MOSFET models (`onsemi_mos.lib`), were run in ngspice only |"),
    ("| the schematics of Figures 1–4, 11, 13, 15, 17 and 18, and the check of every drawing against its netlist; `scripts/check_schematic_checker.py` shows that the check reports planted errors |",
     "| the schematics of Figures 1–4, 11, 13, 15, 17, 18 and 23, and the check of every drawing against its netlist; `scripts/check_schematic_checker.py` shows that the check reports planted errors, and `scripts_archive/check_designC_planted.py` and `scripts_archive/check_mosfet_planted.py` do the same for the design C and MOSFET sheets |"),
    ("| `scripts/ths3001_model_check.py` | Section 4's check of TI's THS3001 model in ngspice and against its data sheet |",
     "| `scripts/ths3001_model_check.py` | Section 4's check of TI's THS3001 model in ngspice and against its data sheet |\n"
     "| `scripts/fet_model_check.py` | the MOSFET models against their data sheets (Table 15) |\n"
     "| `scripts/mosfet_output_stage.py`, `scripts/mosfet_cross_conduction.py`, `scripts/mosfet_numbers.py`, `scripts/make_mosfet_figure.py` | Section 6.4: bias trim, loop gain and its split into blocks, the gate-stopper and gate-drain capacitance sensitivities, the large-signal checks and the clipping level of designs A and C2 with each output pair (Table 16); the output devices' channel and terminal currents at 2 MHz; Eqs. (42)–(46); Figure 24 |"),
    ("| vendor transistor models as downloaded (onsemi, Diodes, Vishay, Nexperia), not for redistribution; `_lib/` holds the prepared copies |",
     "| vendor transistor models as downloaded (onsemi, Diodes, Vishay, Nexperia), among them onsemi's FQP3P50, FDP5N50NZ and FQP5N50C MOSFET models, not for redistribution; `_lib/` holds the prepared copies |"),
    ("| `figures/` | Figures 1–22 as PNG and PDF; the schematics are the files `schematic_*` |",
     "| `figures/` | Figures 1–24 as PNG and PDF; the schematics are the files `schematic_*` |"),
    ("| `refs/datasheets/` | Diodes FZT458 and FZT558 data sheets; TI's THS3001 (SLOS217I) and LM7171 (SNOS760D) data sheets for Section 5.10 |",
     "| `refs/datasheets/` | Diodes FZT458 and FZT558 data sheets; TI's THS3001 (SLOS217I) and LM7171 (SNOS760D) data sheets for Section 5.10; the output-device surveys of Section 6.3 with their data sheets (`output_device_survey/`), among them the FQP3P50, FDD5N50NZ, FDP5N50NZ/FDPF5N50NZ and FQP5N50C data sheets of Section 6.4 |"),
    # references
    ("- Linear Technology LT1028/LT1128 (Rev. D).",
     "- Linear Technology LT1028/LT1128 (Rev. D).\n"
     "- MOSFETs of Section 6.4: onsemi FQP3P50 (Rev. 4, May 2026); Fairchild (onsemi) FDD5N50NZ (Rev. C1, November 2013), FDP5N50NZ/FDPF5N50NZ (Rev. C1, December 2013) and FQP5N50C/FQPF5N50C (Rev. A, April 2003); onsemi's PSpice models of the FQP3P50, FDP5N50NZ and FQP5N50C (model library, downloaded on 6 November 2026). The other data sheets of the MOSFET survey are listed in `refs/datasheets/output_device_survey/fet_survey.md`."),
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
