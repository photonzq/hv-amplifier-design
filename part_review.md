# Part-by-part review of the designs

This file lists every part of every design in `HV_piezo_amplifier.md`, what the note says about it now, whether that reasoning holds under all the conditions that matter (DC, small signal, sustained full power, overload, tolerance and temperature), and what the revision of the note must add. It is the plan for the revision, not part of the note.

Each part gets one of four verdicts:

- **Fails**: the reasoning does not hold, and the design must change.
- **Unchecked**: the reasoning is plausible but has not been derived or simulated for the condition that decides it.
- **Undocumented**: the choice is sound, but the note does not say why, or omits the part's type or rating.
- **Adequate**: the note derives the value and a simulation checks it.

## 1. The finding that started this review: the drivers' link RD and CDD

The output pair's collector-base capacitance must be recharged through the link between the drivers' emitters, because each driver is a follower that can move its node in one direction only. On a rising edge, Q16's collector-base capacitance needs current into d2, which only the link from d1 can supply. On a falling edge, Q15's capacitance pushes charge into d1, and only the link to d2 can remove it. The link therefore carries the collector-base charge from d1 to d2 on both edges, and on average

$$\bar I_{\mathrm{link}} \ge (Q_{cb,15} + Q_{cb,16})\, f .$$

From the onsemi cards' junction law over $V_{CB}$ = 19.5–219 V, $Q_{cb,15}$ = 6.0 nC and $Q_{cb,16}$ = 8.9 nC per period, so at 2 MHz the link must carry 29.9 mA on average. A capacitor carries no average current, so in steady state all of it must pass through RD. With RD = 68 Ω and 1.285 V across the link, RD carries 18.9 mA. The shortfall charges CDD, and the voltage across CDD is the output pair's bias. The rule for RD is therefore

$$R_D \le \frac{V_{\mathrm{link}}}{(Q_{cb,15} + Q_{cb,16})\, f} = \frac{1.285\ \mathrm{V}}{29.9\ \mathrm{mA}} = 43\ \Omega$$

at 2 MHz and full swing, with no margin. CDD's value then sets only the ripple within a period.

The note's full-power runs last 10 periods (5 µs), and every one of them was still drifting. The runs of `scripts/cdd_long_runs.py` last 1000 periods (500 µs) with the same 0.25 ns step, at 2 MHz with the full ±100 V input range:

| Design A, 2 MHz, ±100 V | RD 68 Ω, no load | RD 68 Ω, 300 pF | RD 33 Ω, no load | RD 33 Ω, 300 pF |
|---|---|---|---|---|
| Voltage across CDD, first period → last | 1.288 → 2.053 V | 1.289 → 2.100 V | 1.286 → 1.330 V | 1.286 → 1.335 V |
| Time to settle | about 300 µs | about 300 µs | about 10 µs | about 10 µs |
| Current through both output transistors, mean / max, last period | 368 / 445 mA | 279 / 417 mA | 58 / 120 mA | 11 / 83 mA |
| Each output transistor, NPN / PNP, last period | 44.5 / 44.2 W | 46.0 / 45.0 W | 7.4 / 7.2 W | 14.1 / 12.6 W |
| THD, periods 7–10 → 997–1000 | 0.447 → 0.797 % | 0.484 → 0.918 % | 0.444 → 0.440 % | 0.509 → 0.495 % |
| Ripple across CDD, peak to peak | 2.8 mV | 2.9 mV | 3.0 mV | 3.1 mV |

So design A as built cross-conducts about 0.3 A at continuous full power at 2 MHz, and Table 5's 14.4/12.8 W are snapshots of a drift. With RD = 68 Ω the voltage across CDD settles 0.77–0.82 V above its idle value of 1.285 V. With RD = 33 Ω it settles 46–51 mV above its idle value of 1.284 V, and the dissipation into 300 pF is within 0.3 W of Table 5's. The ripple across 1 µF is 3 mV, as estimated from $0.42\,\bar C_{cb} V_p + \tfrac12 |Q_{cb,16} - Q_{cb,15}| \approx 3$ nC.

What it means for each design:

- **Designs A, B, C1, C2 and A1, and the four-module amplifier.** These are single-ended on ±120 V with RD = 68 Ω, and all fail at continuous full power at 2 MHz. At 1 MHz the link needs 15.0 mA, so they pass with 26 % margin.
- **Design A2.** RD = 100 Ω gives 12.2 mA against 29.9 mA, so it fails by a wider margin.
- **The bridges on ±65 V.** Each side swings ±50 V, so the charge is 8.7 nC per period and the link needs 17.4 mA against about 19 mA. That passes by about 8 %, which is unverified.
- **The MOSFET version.** RD = 430 Ω gives 19.6 mA. The off-going MOSFET's gate-drain and gate-source charge must cross the link instead. Its 5 µs runs drift about a fifth as fast as the bipolar ones. That is unverified and needs the same long run.

What a fix costs:

- **RD = 33 Ω.** The drivers' standing current becomes 38.9 mA, about 4.7 W per driver at idle instead of 2.3 W. That is at the limit of a TO-126 part: the KSC3503 is rated 7 W at a 25 °C case, about 5 W at a 60 °C case.
- **A clamp across RD.** A $V_{BE}$ multiplier set a few tens of millivolts above the idle 1.285 V would conduct only the shortfall. Idle dissipation would stay at 2.3 W, and at full drive the drivers dissipate the charge transfer anyway (Eq. 39). This has not been simulated.
- **Output devices with less collector-base charge.** This also relieves Eq. (39).

## 2. The output stage (Figure 2, Table A)

| Part | Value | What the note says now | Verdict | What the revision adds |
|---|---|---|---|---|
| Rails | ±120 V | 15 V of headroom; 227 V span, so 350 V parts (Section 3.1) | Adequate | Local decoupling at the output pair and drivers, which the note does not mention (Undocumented). |
| QB | 2N3904 | $V_{BE}$ multiplier, Eq. (7); on the output transistors' heat sink | Unchecked | The thermal balance of the bipolar stage. The multiplier falls by about 3.7 × 2.2 mV/K ≈ 8 mV/K, while the four junctions it spans sit on two parts of different temperature. Section 6.2 does this only for the MOSFETs. |
| RB1 | ≈ 2.72 kΩ trimmer | Eq. (8): 1 % moves the idle current 12.5 % | Adequate | The trimmer's range for the junctions' spread, and the setting-up order (start at minimum idle). |
| RB2 | 1 kΩ | sets the 0.72 mA chain current | Adequate | Why not smaller or larger: the chain current against QB's base-current error in RB1. |
| CB | 10 nF | holds $V_{BB}$ while the VAS currents differ; "any value from 10 nF to 100 nF" | Unchecked | The derivation. On each edge the spreader carries the opposite half-node's capacitance current, about 7 pF × 1257 V/µs ≈ 8.8 mA in a full-power 2 MHz sine and about 16 mA on a full step, above its 7 mA standing current. QB, being active, takes the excess with a logarithmic rise of $V_{BB}$, about 20 mV and 80 mV respectively if QB carries it alone. So no drift builds up, unlike in the link, and CB only smooths. Any dielectric will do, because CB sees 2.7 V (9.8 V with MOSFETs). |
| CC1, CC2 | 3 pF | Eqs. (22)–(24), Section 3.5, Table F | Undocumented | They must be C0G/NP0: a voltage-dependent dielectric at the node would add exactly the distortion of Section 5.10. They must be rated for at least 250 V, because they carry the node's full swing. Their tolerance matters too (±10 % was tested in Section 5.8), so 2 % parts. |
| Q13, Q14 | KSC3503, KSA1381 | 300 V, low capacitance; 2.25 W idle, 4.3 W at full drive (Eq. 39) | Adequate | Their dissipation after the RD fix, and their mounting on the main heat sink (Section 7). |
| RD | 68 Ω | Eq. (11); "lowered from 150 Ω to 68 Ω together with CDD" | Fails | The charge rule of Section 1 above, and the chosen fix. |
| CDD | 1 µF | "found in simulation: 100 nF left 45 W, 1 µF fixed it" | Fails as reasoned | Its real job: it supplies the edge current that RD cannot, up to $C_{cb}$·SR = 36–54 mA at the zero crossing. The value then follows from the ripple: 3 mV with 1 µF and about 30 mV with 100 nF, that is ±1 % and ±10 % of the idle current by Eq. (8). The 100 nF/1 µF comparison was made at RD = 150 Ω with drifting runs. A ceramic part is fine at 1.2 V (8.4 V with MOSFETs). |
| Q15, Q16 | MJE15034, MJE15035 | 350 V, $f_T$, safe operating area (Sections 3.1, 5.5) | Adequate | Nothing beyond the open pulse-rating question. |
| RO1, RO2 | 1 Ω | ballast and current sense, Eq. (17) | Undocumented | The power rating (up to about 1.4 W peak in limiting at 1.2 A), and that they must be non-inductive (no wirewound). |
| QL1, QL2, RL1, RL2 | 2N3904, 2N3906, 100 Ω | onset 0.7–0.8 A; RL only limits base current | Adequate | Why small-signal parts suffice: they see only the 1–2 V between bp/bn and outi and carry at most the VAS current. |
| RS | 47 Ω | Table 6, Eq. (5), damping Eq. (38) | Undocumented | Its dissipation: $(0.365\ \mathrm{A}/\sqrt2)^2 \times 47\ \Omega$ = 3.1 W at full power into 300 pF, 2.3 W per module in the four-module amplifier. It must be non-inductive. |

## 3. Design A's front end (Figure 3, Table B)

| Part | Value | What the note says now | Verdict | What the revision adds |
|---|---|---|---|---|
| Q1–Q4 | 2N3904/2N3906 | low voltage, fast, matched; $V_{CE}$ = 6 V | Undocumented | Matched or dual parts, and thermal coupling of each pair: the offset and its drift are the pair's mismatch times 40. |
| RE1–RE4 | 100 Ω | Eqs. (20), (24) | Adequate | — |
| QTN, QTP, RTN, RTP, ±10 V | 66.5 Ω | Eq. (18) | Undocumented | The tail current rises about 0.16 %/K with the tail transistor's $V_{BE}$ (2 mV/K over 1.27 V), and so does the slew rate. |
| Q5–Q8, ±6 V | KSC3503/KSA1381 | voltage standoff | Undocumented | 1.07 W each (Section 5.7) needs a heat sink or copper area in TO-126 too, not only in SOT-223. |
| RC1, RC3 / RC2, RC4 | 100 Ω | Eq. (19) / equal collector voltages | Adequate | — |
| Q9, Q10, REV1, REV2 | 2N3906/2N3904, 33 Ω | Eq. (19); role in the distortion (Section 5.10) | Adequate | — |
| Q11, Q12, ±114 V | KSA1381/KSC3503 | standoff; removes the VAS's capacitance from the node | Undocumented | 0.8–1.1 W each needs heat sinking. |
| CC1, CC2 | 3 pF | as in Section 2 above | Undocumented | Dielectric and voltage rating, as above. |
| RF | 3.9 kΩ | Eq. (25), noise, 1.28 W for a full-scale sine | Undocumented | Its type and rating. A voltage coefficient $\alpha$ makes the closed-loop gain vary as $1 + \alpha\lvert v\rvert$ outside the loop's control. Since $\sin\theta\,\lvert\sin\theta\rvert$ holds $8/(15\pi)$ of third harmonic against $8/(3\pi)$ of fundamental, the third harmonic is about $0.17\,\alpha V_p$: 0.08 % for 50 ppm/V and 0.16 % for 100 ppm/V at the 97.5 V across RF. A metal- or thin-film part of a few ppm/V, rated for at least 3 W (2.56 W at 100 V DC), makes it negligible. |
| RG | 100 Ω | the ratio sets the gain | Undocumented | Temperature tracking with RF (gain drift). |
| RTERM | 50 Ω | terminates the cable | Adequate | — |
| References | ±6, ±114, ±10 V | zener or diode chains, not simulated (Section 3.2) | Unchecked | The noise and bypassing each needs, and the ±114 V zeners' dissipation. |

## 4. Design B's front end (Figure 4, Table C)

| Part | Value | Verdict | What the revision adds |
|---|---|---|---|
| Q1, Q2, QI1, QI2, RI1, RI2 | 135 Ω | Adequate | — |
| Q3, Q4, R3, R4 | 3.3 Ω | Adequate | — |
| Q5, Q6 | KSC3503/KSA1381 | Adequate | Heat sinking, as in design A. |
| Q7–Q10, RM7–RM10 | 100 Ω | Unchecked | The mirrors have no current limit, so design B's output limiter is overpowered (Section 5.4). The part discussion must state that the mirrors need limiting. |
| RF | 1.5 kΩ | Undocumented | "Chosen in simulation" with Eq. (28) as support. It dissipates 3.3 W for a full-scale sine and 6.7 W at 100 V DC, so its self-heating, and with it its temperature coefficient, matters more than in design A; its voltage coefficient enters as in design A. |
| RG | 38.46 Ω | Adequate | — |

## 5. The servo (Figure 5, Table D)

All values follow from Eq. (29) and are adequate. The revision adds that CSI should be C0G or film, for low leakage and dielectric absorption, and that U1 needs input protection against the 2.5 V of a full-scale input.

## 6. Designs A1 and A2 (Section 5.7)

The FZT458/FZT558 in the fixed-voltage positions are adequate. A2's 4.7 Ω ballast resistors are adequate. **A2's RD = 100 Ω fails** the charge rule by the widest margin. Meeting it would raise each SOT-223 driver's standing current about threefold, which defeats A2's purpose, so A2 needs a clamp or must be dropped.

## 7. Four modules and the bridges (Sections 5.8–5.9)

The series resistors (47 Ω, 22 Ω) are adequate as ballast and isolation; their power ratings are undocumented. The bridges' RB1 = 2759 Ω is adequate. The modules inherit the link's failure: the single-ended amplifier on ±120 V fails, and the bridges on ±65 V pass by about 8 % (unverified). The inverter EINV is ideal, and the practical inverting drive is still to be chosen (Section 5.9).

## 8. Design C (Section 5.10, Table 12)

U1, RFB, RL/RIN, RF/RG, C2's RP/RN and C2's cascode bases are adequate. C1's mirrors use 47 Ω where design B's use 100 Ω; the reason (headroom at 55 mA against ratio accuracy) is only implied. The op amp's ±15 V rails and decoupling are undocumented. The output stage inherits the link's failure.

## 9. The MOSFET output stage (Section 6.2, Figure 33)

The device choice, the gate stoppers, the 0.82 Ω source resistors and RB1 with its thermal behaviour are adequate. **RD = 430 Ω is unchecked** against the charge rule, as described in Section 1. The gate zeners are specified and sized in the note (Section 6.2).

## 10. What the revision of the note needs

1. A decision on the link: RD = 33 Ω, which is simulated and works but costs about 2.4 W more per driver at idle, or a clamp, which has to be designed and simulated.
2. After that decision, every full-power result re-run for 1000 periods, because every result that depends on the output stage's bias was taken from drifting runs. That covers Tables 5, 8, 9, 10, 13, 28 and 29 and Figures 10, 16 and 18.
3. A discussion of each part in Section 3 and in the parts tables, adding a column for the part's type and rating (dielectric, power, voltage, inductance).
4. The checks marked unchecked: the spreader's edge charge (calculation), RF's voltage coefficient (calculation), the bipolar stage's thermal balance (calculation), and the MOSFET and bridge links (long runs).

## 11. Where the revision stands

1. **The link.** The clamp was chosen: a 2N3904 $V_{BE}$ multiplier across d1–d2 (RCA 820 Ω, RCB 1 kΩ, 5.0 mA at idle) in every bipolar design, A2 and the bridges included; RB1 re-set for 50 mA in each (Figure 2's caption). The MOSFET stage keeps RD = 430 Ω without a clamp; its link settles 72–74 mV higher within 25 µs. Note: Section 3.1 (Eqs. 9–16), Section 5.2 (Table 7, Figure 12).
2. **The re-runs.** Every full-power sine now settles for 45 µs before ten periods are stored, which the 1000-period runs of Section 5.2 justify (the clamp version settles within 19 µs). All 45 steps of `scripts/rerun_all.py` ran without error, and no run is flagged as unsettled. Tables 5, 8–15, 26–29, E and F and all figures are updated.
3. **The part discussion.** Section 3 discusses every part, Tables A–D and 11 carry the type and rating, and Section 3.6 (Table G) lists what must be adjusted in each built amplifier.
4. **The checks.** The spreader's edge charge, RF's voltage coefficient (Eq. 26), the thermal loop gain (Eq. 10) and the reference noise (Eq. 27) are derived in Section 3; the MOSFET and bridge links are covered at the end of Section 5.2.
5. **Step responses.** Section 5.11 (Figure 25, Table 15) shows every version's ±100 V step, with the limiter currents probed (`scripts/step_limiter_probe.py`).
6. **Distortion away from the design point and the second harmonic (Section 5.12).** Designs A, B and C2 were swept from 0.1 to 3 MHz at full swing and from 10 to 100 V at 2 MHz (Tables 16–17, Figure 26): below 1 MHz the distortion falls in proportion to the frequency, as Section 5.10's capacitance term predicts within 0.5 dB. The second harmonic into a capacitive load was traced with mirrored PNP models to the MJE15035 card's base resistance of 3.6 Ω (Table 18, Figure 27, Eq. 52), at every amplitude; the data sheet gives no base resistance, so a bench measurement into 300 pF against no load is the open check.
7. **Gate zeners (Section 6.2, "Gate protection" to "How large the zeners must be").** A back-to-back 12 V pair from each gate to its source, at the pins on the MOSFET side of the 22 Ω stopper; essential at the FQP3P50 (no internal diode), optional at the FDD5N50NZ (internal ESD diode, no clamp below 25 V). Sized: in a sustained short $|V_{GS}|$ stays at 6–7 V (the current is capped at 1.2 A by the limiter and at 2.55 A by $R_S$), below the 8.5 V working voltage, so the zeners never conduct; only fast events reach them, at most about 10 A through the stopper. The recommended part is now the pulse-rated MMBZ12VALT1G (dual common anode in SOT-23, 40 W for 10/1000 µs, ±30 kV contact ESD; about 57 pF, 0.3–1.4 mA); the BZX84C12 has no pulse rating. Not simulated.
8. **Sustained short and large capacitive loads (Section 5.13, Eqs. 53–57, Tables 19–21, Figure 28).** As designed, a short behind $R_S$ puts up to 75 W into one output transistor (60–77 V, 2.0–2.4 times the MJE15034's DC line) and 38–68 W into $R_S$; not survivable. A larger $R_S$ (≈ 200 Ω, the commercial amplifier's choice) breaks the 2 MHz / 300 pF specification; more pairs cost distortion and margin. A dissipation-sensing shutdown is needed, acting within about 1 ms (0.2–0.3 ms with the FDD5N50NZ); heat limits the short, second breakdown does not (sister-part data, since the MJE15034's data sheet stops at 100 ms). Full-scale steps into ≳ 1–10 µF risk second breakdown at 162 V and 1.2 A. Section 5.5's 100 ms value at 164 V corrected from 0.16 A to 0.12 A (re-read at 600 dpi).
9. **Model sources and language pass.** `sim/models/README.md` gives every model's source page, file link and the ngspice patches. The whole note was edited for language and organisation in seven parts, each checked token by token (`scripts_archive/check_language_pass.py`, `scripts_archive/language_pass/`). Fixes beyond wording: Section 3.1's $V_{BB}$ given as 2.68 V simulated against 2.63 V from Eq. (7) (was 2.67 V); the decoupling charge recomputed for a half-sine of half a period, $0.38\ \mathrm{A} \times (2/\pi) \times 250\ \mathrm{ns}$ ≈ 60 nC (was "a quarter period"); the four modules' extra idle heat $3 \times 12.5\ \mathrm{W}$ = 37.5 W (was 33 W in Section 5.8's summary and 37 W in its derivation); Section 3.5's driver capacitance comparison made explicit (62.5 pF against the drivers' 1.70 + 1.98 = 3.68 pF); the 14.4 W and 12.8 W output-transistor dissipations and 36 K junction rise cited to Table A; the duplicated opening of Section 6.1 removed; K/W used throughout; every figure and table now cited in its own section (`scripts_archive/check_cited_in_own_section.py`). The 90 bare equation references of the note's own ("(Eq. 23)", "Eq. 7 gives") were then rewritten in the form "Eq. (n)" that the build links (`scripts_archive/convert_bare_eq_refs.py`); Fleming's "Eq. 12" stays bare. The build now links 278 equation references instead of 179.
10. **Lead and trace inductance (Section 5.14).** The hand estimates of what lead and trace inductance would change were added as Section 5.14 (Eqs. (58)–(68), Tables 25–26, Figure 33; `scripts/lead_inductance_numbers.py`, `scripts/make_lead_inductance_figure.py`), without new simulation: closed forms with Section 3.5's operating point, plus the saved step and 2 MHz runs. Findings: the main loop tolerates tens of nH (1.1° for 20 nH at the output); the drivers are the likely local oscillators (threshold Eq. (64): 6.4–11.8 nH for the KSC3503 with its card's 0.90 Ω at 0.7–1 GHz, 85–145 nH for the KSA1381's 10.2 Ω; within 25 % of the full half circuit; emitter-side inductance raises it 6–13-fold; a base resistor adds 7–14 nH per ohm and costs 0.15–0.25° at 47 Ω); the output transistors' own C_cb shunts the negative resistance of an open output (−2.6 Ω at 100 MHz at the die base); the limiter tolerates about 10 nH (the 300 pF edge rises at most 21.4 mA/ns, at 10 ns and 0.16 A); shared or mutual inductance with one rail's return gives −62.9 dBc per nH at 2 MHz (I_2 = 70.3 mA), so the layout's share must stay below 0.34 nH; the MOSFET followers' 0.83 GHz resonance would fall to about 0.3 GHz with the TO-220's data-sheet leads. Two earlier estimates were corrected before they went in: the limiter's critical inductance (5–13 nH from an assumed exponential current rise; the simulated edge gives about 15–22 nH for 3–10 mA) and the output transistors with an open output (negative, but shunted by their C_cb). Section 6.2's model lead inductances corrected from 1.0–1.5 to 0.5–1.4 nH per lead (model files). Numbers after Section 5.13 moved up: Eqs. 58–63 are now 69–74, Tables 21–25 now 23–27, Figures 28–30 now 29–31 (`scripts_archive/renumber_for_section514.py`); the items above keep the numbers of their time. Checks: numbering, own-section citations, 1002 maths spans with latex2mathml and KaTeX, previewer rules and the build's cross-references all clean.
11. **Still open.** A practical inverting drive for the bridges (EINV is ideal); a current limit for design B's mirrors (stated as needed, not designed); the real MJE15035's base resistance (above); the shutdown circuit of Section 5.13 (not designed or simulated); whether full-scale steps into µF loads must be supported (delayed $V_{CE}$-dependent limit, MOSFET pair or a series resistor of about 200 Ω) or a maximum load capacitance is stated; the phase margin's dependence on the transistors' speed (Section 7, item 11: by Eqs. 35–36 the margin with 10 nF could fall from 55.6° to about 35° with output transistors at their guaranteed 30 MHz and drivers at 100 MHz); local oscillation of the followers (item 12 and Section 5.14: the drivers' base circuits are the risk; a resistor at each driver's base is proposed but not in Figure 2 or the simulations; a simulation with a two-layer reference layout extracted with FastHenry and FasterCap is in preparation (`layout_parasitics_plan.md`: the geometry is drawn and the solver interface checked; FastHenry passes its checks, FasterCap fails on a trace over the pour through the FR-4, so the capacitance route and the TO-220's calibration are open, Section 11), then a bench check); the current limiter's own loop (item 13: sustained limiting into a short never simulated).
