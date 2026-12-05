"""One-off edit of the note: add Section 5.19, a digital protection supervisor (what it samples and why slow averaged
signals suffice, the covariance error of the slow estimates and its floors, the two cases of the threshold, the
averaging time with the PC4QM stack's step, a rule for second breakdown and the DC operating point near a rail,
temperature protection, the sampled signals, switching the stage off, the designs considered and the passive
protection), with Tables Q1-Q3, Eqs. (Q1)-(Q9) and Figures Q1-Q6; rewrite Section 7's item 10 around the open points;
add the new scripts to Section 8.  Numbers from scripts/supervisor_estimates.py and
scripts_archive/supervisor_estimate_checks.py; diagrams from scripts/flow_supervisor.py.
renumber_for_supervisor.py numbers the placeholders.

Usage: python add_supervisor_section.py <note.md>
"""
import sys
from pathlib import Path

ANCHOR = "\n---\n\n## 6. The output devices, and alternatives to a linear stage\n"

BLOCK = r"""
### 5.19 A digital protection supervisor

Section 5.13 found that the output stage does not survive a sustained short and needs a shutdown that estimates each output transistor's dissipation and acts within about 1 ms. This section plans that shutdown as a supervisor in the firmware of a small microcontroller, together with the parts around it, and works out what the supervisor must sample. Slow, averaged signals suffice: the current that each output transistor draws from its rail and the output voltage, both averaged over some 10–20 µs and sampled at tens of kilosamples per second. No converter has to resolve the 2 MHz drive. The threshold and the averaging time are set in the firmware, so the section gives their cases rather than fixed values. Figure Q1 shows the supervisor; the circuit has not been built or simulated.

![Figure Q1](figures/fig33_supervisor_flow.png)

*Figure Q1. The recommended protection supervisor (`scripts/flow_supervisor.py`). Each output transistor's collector current, averaged by a shunt and the transistor's local decoupling, reaches a slow multiplexed converter through a difference amplifier for the rail's common-mode voltage and an anti-alias filter; the output voltage at outi reaches it through a divider and the same filter, and the rails and the heat-sink temperature through dividers and a thermistor. The firmware estimates each transistor's dissipation (Eq. (Q2)), averages it, compares the larger estimate with the threshold, applies a rule for second breakdown and watches the rails and the heat sink. An enable line, held by a watchdog and broken by a heat-sink thermostat, switches the VAS cascodes off. The threshold, the averaging time and the rule's contour are left open.*

**The time scales of heat and second breakdown.** The supervisor acts on two dangers that Section 5.13 quantified. The junction temperature follows the dissipation through the transistor's thermal impedance, and Eq. (56) averages the dissipation with a time constant $\tau$ of 0.2–1 ms. Second breakdown limits pulses at high voltage that last about 1 ms or longer, whereas the MJE15034's sister parts show no such limit below their current ratings for pulses of 0.1 ms (Table 20), and the specified load's stresses at high voltage last about 100 ns per edge (Section 5.5). The supervisor therefore needs information on time scales from about 10 µs to 1 ms and nothing faster. Its converter can be slow, and it does not have to resolve the drive waveform or its harmonics.

**The dissipation of an output transistor.** The upper, NPN output transistor carries the current $i_N$ from the positive rail $V_R$ = 120 V through its emitter resistor $R_O$ = 1 Ω to outi, where the voltage is $v_o$; the lower, PNP one carries $i_P$ to the negative rail. Averaged over a time, written $\langle\cdot\rangle$, the upper transistor dissipates

$$
P_N = \langle (V_R - v_o - R_O\, i_N)\, i_N \rangle = V_R \langle i_N \rangle - \langle v_o\, i_N \rangle - R_O \langle i_N^2 \rangle ,
\tag{Q1}
$$

and the lower one $P_P = V_R\langle i_P\rangle + \langle v_o\, i_P\rangle - R_O\langle i_P^2\rangle$. The first term of Eq. (Q1) is the power that the rail delivers through the transistor. The class-AB stage splits the output current between the two rails, each transistor carrying one sign of it plus the idle current, so $\langle i_N\rangle$ and $\langle i_P\rangle$ are averages of the rectified output current, available on the rail side at fixed potentials. The second term is the power that the transistor passes on to outi. It is the only term that needs $v_o$ and the current at the same instant, and for a capacitive load driven symmetrically it reduces to the small power in the output network.

**The load's reactive power misses a short.** A simpler quantity, the reactive power of the load from its rectified voltage and current, does not measure this dissipation, because it scales with the voltage across the load, not with the voltage across the transistor. In a short at the output connector the load voltage is zero and so is the reactive power, while the conducting transistor dissipates up to 75 W (Eq. (54)). A 10 V sine at 2 MHz into 3 nF draws the same 0.377 A peak as full power into 300 pF, so each transistor dissipates the same 12.7 W, yet the load's reactive power is 1.9 var against 18.9 var at full power. The rectified current is the right signal, but taken on the supply side and multiplied by the voltage across the transistor.

**Slow estimates from averaged signals.** The supervisor measures the averaged collector currents $\bar i_N$ and $\bar i_P$ and the averaged output voltage $\bar v_o$, all averaged over the same window of some 10–20 µs, together with the rails. At each sample it forms

$$
\hat P_N = (V_R - \bar v_o)\, \bar i_N , \qquad \hat P_P = (V_R + \bar v_o)\, \bar i_P ,
\tag{Q2}
$$

averages each estimate with the time constant $\tau$ of Eq. (56), and compares the larger with the threshold $P_{th}$. A variant drops the voltage channel and uses $V_R\, \bar i$ for both transistors, the rail voltage times the rectified current. Multiplying averages instead of averaging the product loses one quantity: the average of a product is the product of the averages plus the covariance of the two signals over the window, so that, by Eqs. (Q1) and (Q2),

$$
\hat P_N - P_N = \mathrm{cov}(v_o, i_N) + R_O \langle i_N^2 \rangle , \qquad \hat P_P - P_P = -\mathrm{cov}(v_o, i_P) + R_O \langle i_P^2 \rangle .
\tag{Q3}
$$

When the drive is slower than the window, as for shorts, slow scans and most of a step into a large stack, $v_o$ and the currents hardly change within it, the covariance is small, and the estimate follows the instantaneous dissipation. When the drive is faster than the window, the averages are averages over a period, and Eq. (Q3) gives the covariance over one period. Its sign and size depend on the waveform; Table Q1 collects the cases worked out below.

**The size of the covariance error.** *Sine drive.* With a capacitor $C_L$ behind $R_S$ driven by a sine of amplitude $V_a$, frequency $f$ and offset $V_{dc}$, the output current is $i_o = I_p\cos\theta$ with $I_p = 2\pi f C_L V_a$, the upper transistor carries it for $\lvert\theta\rvert < \pi/2$, and outi is at $v_o = V_{dc} + V_a\sin\theta + R_S\, i_o$. The load voltage is in quadrature with the current and averages out against it; only the drop across $R_S$ does not. Integrating Eqs. (Q1) and (Q2) over a period in the class-B split gives

$$
P_N = (V_R - V_{dc})\, \frac{I_p}{\pi} - (R_S + R_O)\, \frac{I_p^2}{4} , \qquad \hat P_N = (V_R - V_{dc})\, \frac{I_p}{\pi} ,
\tag{Q4}
$$

and the same with $V_R + V_{dc}$ for the lower transistor. For every sine, at any amplitude, offset and frequency, the estimate therefore reads high by $(R_S + R_O)\, I_p^2/4$ and never low. At full power into 300 pF at 2 MHz, $I_p$ = 2π × 2 MHz × 300 pF × 100 V = 0.377 A, and Eq. (Q4) gives a true dissipation of 120 V × 0.377 A/π − 48 Ω × (0.377 A)²/4 = 14.40 W − 1.71 W = 12.69 W against a reading of 14.40 W. Added to the simulated 14.4 W and 12.8 W of Table A, the 1.71 W makes the NPN read 16.1 W and the PNP 14.5 W.

*Shorts and resistive loads.* In a short behind $R_S$, outi is at $R_S$ times the current, so $v_o$ is high when the transistor conducts and the covariance is positive. With a 40 V command, 0.851 A flows at $V_{CE}$ = 79.1 V; the transistor dissipates 67.4 W and the estimate reads 68.1 W. A resistive load draws its current in phase with $v_o$, and the estimate again reads high.

*Two-level drive.* A square wave between $V_1$ and $V_2$ that spends the fraction $D$ of its time at $V_2$ moves the charge $Q = C_L\,(V_2 - V_1)$ through each transistor per period, on the rising edge through the upper one and on the falling edge through the lower one. With transitions at a constant current $I_t$, Eqs. (Q1) and (Q2) give the energies per period

$$
E_N = Q\left(V_R - \frac{V_1 + V_2}{2} - (R_S + R_O)\, I_t\right) , \qquad \hat E_N = Q\, (V_R - \bar v_o) ,
\tag{Q5}
$$

with $\bar v_o = V_1 + D\,(V_2 - V_1)$, and the same with $V_R + \ldots$ for the lower transistor. By Eq. (Q5), at 50 % duty the averaged output voltage equals the mean level of the transitions and the estimate is exact apart from the $R_S$ term; away from 50 %, one transistor reads high and the other low. For a stack driven between 0 and 100 V with slow transitions of 50 mA, the larger estimate is 0.75, 1.01 and 1.28 times the larger true dissipation at duties of 5 %, 50 % and 95 %; for bipolar drive between −100 V and +100 V it is 1.02–1.78 (Figure Q2). The worst two-level case is drive between 0 and 113 V with a vanishing duty: the hotter, lower transistor conducts at the mean level of 56.5 V while $\bar v_o$ tends to zero, and the ratio tends to 120 V/(120 V + 56.5 V) = 0.68.

![Figure Q2](figures/fig34_supervisor_estimate.png)

*Figure Q2. The larger of the two slow estimates divided by the larger true dissipation, against the duty of two-level drive faster than the averaging, with transitions at 50 mA (`scripts/supervisor_estimates.py`, Eqs. (Q2) and (Q5)): stack drive between 0 and 100 V and bipolar drive between −100 V and +100 V, with the averaged output voltage (solid) and with the rail voltage alone (dashed). The horizontal lines mark the floor for two-level drive, 0.68, and the floor for any waveform, 0.515 (Eq. (Q6)).*

*Any waveform.* For a load without a DC path, such as a capacitor, a piezo stack or an open cable, both transistors move the same charge $Q$ per period. The hotter one dissipates at most $(V_R + V_{max})\,Q$, because its $V_{CE}$ never exceeds $V_R + V_{max}$, where $V_{max}$ = 113 V is the clipping level; the larger estimate is $(V_R + \lvert\bar v_o\rvert)\,Q \ge V_R\, Q$. Hence

$$
\frac{\max(\hat P_N, \hat P_P)}{\max(P_N, P_P)} \ge \frac{V_R}{V_R + V_{max}} = \frac{120\ \mathrm{V}}{233\ \mathrm{V}} = 0.515 .
\tag{Q6}
$$

The bound of Eq. (Q6) holds for the variant with the rail voltage alone as well, for each transistor and for any load. Only contrived drive approaches it. Among 200,000 random piecewise-linear waveforms the smallest ratio was 0.75, and a long dwell near −113 V followed by many small fast cycles near +113 V gives 0.92, 0.67 and 0.60 with 10, 100 and 1000 cycles (`scripts_archive/supervisor_estimate_checks.py`). The variant without the voltage channel reads 0.72 in ordinary stack drive and over-reads a resistive load at high output: a 1 kΩ load at +100 V DC reads 18.0 W where the NPN dissipates 3.0 W (Table Q1). The averaged output voltage is therefore worth its channel, and the rule for second breakdown needs it anyway.

*Table Q1. The slow estimates against the true dissipation (`scripts/supervisor_estimates.py`, class-B split plus the idle current; the second row with the simulated dissipation of Table A). Rows marked "ratio" give the larger estimate divided by the larger true dissipation, for drive faster than the averaging.*

| Case | True dissipation | Averaged output voltage, Eq. (Q2) | Rail voltage only | Load's reactive power |
|---|---|---|---|---|
| Full power, 300 pF at 2 MHz, closed form, Eq. (Q4) | 12.69 W | 14.40 W | 14.40 W | 18.9 var |
| Full power, 300 pF at 2 MHz, simulated | 14.4 W (NPN), 12.8 W (PNP) | 16.1 W, 14.5 W | 16.1 W, 14.5 W | 18.9 var |
| 10 V at 2 MHz into 3 nF | 12.69 W | 14.40 W | 14.40 W | 1.9 var |
| Short behind $R_S$, 40 V command | 67.4 W | 68.1 W | 102.1 W | 0 |
| 1 kΩ at +100 V DC, NPN with the idle current | 3.0 W | 3.0 W | 18.0 W | 0 |
| Stack drive, 0 to 100 V, duty 5 %, 50 %, 95 % (ratio) | — | 0.75, 1.01, 1.28 | 0.72 | — |
| Bipolar drive, ±100 V, duty 5 %, 50 %, 95 % (ratio) | — | 1.78, 1.02, 1.78 | 1.02 | — |
| Worst two-level drive (ratio) | — | 0.68 | 0.68 | — |
| Worst waveform, Eq. (Q6) (ratio) | — | 0.515 | 0.515 | — |

**The threshold and its temperature dependence.** Two conditions bound the threshold. First, it must protect: a transistor that runs at its steady limit, $(T_{J,max} - T_C)/R_{\theta JC}$ = (150 °C − 60 °C)/(2.5 K/W) = 36 W with the case at the 60 °C assumed in Section 5.13, must read at least $P_{th}$. Since the estimate reads at least the fraction $r$ of the true dissipation,

$$
P_{th} \le r\, \frac{T_{J,max} - T_C}{R_{\theta JC}} .
\tag{Q7}
$$

Second, it must not trip in specified operation. At full power into 300 pF the NPN reads 16.1 W (Table Q1). The crossover current, which Section 3.1 expects to roughly double after sustained full power, would add about its present share again, 14.4 W − 12.7 W = 1.7 W, for about 17.8 W when warm; this is an estimate, not a simulation. The threshold is set in the firmware and can follow the heat-sink temperature through $T_C$, and Table Q2 gives the two cases that bracket it. With $r$ = 0.515, the floor for any waveform, the threshold protects against every drive but leaves 0.7 W above the warm reading at a 60 °C case. With $r$ = 0.68, the floor for two-level drive, it leaves 6.7 W, but contrived drive can then reach 1.32 times the steady limit before the supervisor acts, and shorts behind $R_S$ with DC commands of 8.0–10.5 V, which leave the DC line (Table 18) at 19–24.5 W, stay below the threshold and are left to the rule for second breakdown.

*Table Q2. Two cases for the threshold $P_{th}$, which the firmware sets (Eq. (Q7), `scripts/supervisor_estimates.py`). The margins are those of the NPN's reading at full power into 300 pF, 16.1 W, and about 17.8 W when warm.*

| | Any waveform, $r$ = 0.515 | Sine and two-level drive, $r$ = 0.68 |
|---|---|---|
| Ceiling at a case of 40 °C, 60 °C, 80 °C | 22.7 W, 18.5 W, 14.4 W | 29.9 W, 24.5 W, 19.0 W |
| Margin over the full-power reading at 60 °C, cold and warm | 2.4 W and 0.7 W | 8.4 W and 6.7 W |
| Drive that can exceed the steady limit before a trip | none | contrived multi-level drive, up to 1.32 times |
| Shorts behind $R_S$ beyond the DC line (19 W and more) | all trip | those of 19–24.5 W (commands of 8.0–10.5 V) do not |
| 75 W short trips after, $\tau$ = 0.3 ms and 1 ms | 0.085 ms and 0.28 ms | 0.12 ms and 0.40 ms |

**The averaging time and large stacks.** The averaging time $\tau$ is a firmware setting as well. For an event much shorter than $\tau$, the averaged estimate rises by about the event's energy divided by $\tau$, so a single event trips the supervisor once its energy exceeds roughly

$$
E \approx P_{th}\, \tau .
\tag{Q8}
$$

By Eq. (Q8) that is 5.6–7.3 mJ with $\tau$ = 0.3 ms and 18.5–24.5 mJ with $\tau$ = 1 ms for the two cases of Table Q2. A full-scale step on the PC4QM stack of Section 5.16, 650 nF, is such an event. Falling from 100 V to 0 V at the 1.2 A limit, it starts the PNP at $V_{CE}$ = 120 V + 100 V − 1.2 A × 48 Ω = 162.4 V and holds the limit for $C_L\,(100\ \mathrm{V} - I_{lim}R_S)/I_{lim}$ = 650 nF × 43.6 V/1.2 A = 23.6 µs, after which the stack discharges through $R_S$ with outi held at 0 V. The rail delivers $Q V_R$ with $Q$ = 65 µC, the stack gives up $Q$ × 50 V, and $R_S$ takes $E_{R_S} = I_{lim}^2 R_S\,(t_{lim} + R_S C_L/2)$ = 2.63 mJ, so the PNP takes 65 µC × 170 V − 2.63 mJ = 8.42 mJ; the rising step costs the NPN 65 µC × 70 V − 2.63 mJ = 1.92 mJ. Averaged with $\tau$ = 0.3 ms, the falling step's dissipation peaks at 21.4 W, which trips the first case of Table Q2 and not the second; with $\tau$ = 1 ms it peaks at 7.5 W and trips neither. With $\tau$ = 1 ms the 75 W short still trips after 0.28–0.40 ms, within the 1 ms that Section 5.13 asks for the MJE15034; the FDD5N50NZ needs 0.2–0.3 ms.

**A rule for second breakdown.** The same averaged signals give each transistor's averaged operating point, $\bar V_{CE}$ and $\bar i$, and the firmware can trip when that point stays above a contour for longer than a hold time. The rule is meant for long, large events: a full-scale step into a large capacitor holds 1.2 A at about 160 V for 120 µs per microfarad (Eq. (57)), about 17 times the DC line at that voltage. It cannot separate mild faults from full-power drive, because averaging hides the short pulses: the specified 2 MHz drive sits on average at 120 mA and 120 V, 0.86 of the DC line there, while a short with an 8 V command sits at 170 mA and 112 V, 1.02 of it. The contour and the hold time need pulsed safe-operating data that onsemi does not publish (Section 7, item 2), and they decide whether full-scale steps into stacks of 0.5–1 µF are allowed.

The rule also shows a case that the earlier sections did not treat: a DC output near either rail. With the output held at +100 V, as a stack may be for hours, the PNP carries the 50 mA idle current at $V_{CE}$ = 220 V and dissipates 11 W. The MJE15034's DC line, extrapolated on log–log axes from 0.07 A at 164 V and 0.04 A at 200 V (Section 5.5), allows about 31 mA at 220 V, so the idle current is 1.64 times the line before any derating for a warm case; at +50 V it is 0.79 of the line at 170 V. An idle current near 30 mA, a bias that falls as the output approaches a rail, the MOSFET pair, or a negative rail closer to ground for unipolar stacks would each remove this case (Section 7).

**Temperature protection.** A temperature protection belongs beside the dissipation estimate. A thermistor on the heat sink between the output transistors gives the firmware the case temperature of Eq. (Q7), so that the threshold can fall as the heat sink warms, and lets it switch the stage off at a heat-sink temperature set in the firmware. A thermostat on the same heat sink, in series with the enable line, does the same in hardware and does not depend on the firmware. Together they catch what the dissipation estimate does not treat as a fault: a failed fan or blocked airflow, a hot room, sustained operation inside the specification that still warms the heat sink, and firmware that has stopped. A thermistor on each output transistor's tab would follow the case more closely, but the junction's rise above the case, the dissipation times $R_{\theta JC}$, still has to come from the estimate. The thermostat's temperature follows from the heat sink's design, a little above the case temperature that full power produces; Section 5.13 assumes 60 °C.

**The signals and their scaling.** Table Q3 lists the signals. Each output transistor's collector is fed through a shunt of about 0.5 Ω, with the transistor's local decoupling between the shunt and the collector, so that the decoupling supplies the 2 MHz pulses and the shunt carries the average current. The shunt develops 60 mV at the 0.12 A of full power and 0.6 V at 1.2 A, where it dissipates 0.72 W; the drivers keep their own feeds. A difference amplifier rated for at least 150 V of common-mode voltage refers each shunt voltage to ground. The output voltage comes from a divider at outi; in design A the servo's divider by 40 (Table D) can serve if it is buffered. The current and voltage paths get the same anti-alias filter, a second-order low-pass at about 20 kHz, which attenuates 2 MHz by $(2\ \mathrm{MHz}/20\ \mathrm{kHz})^2 = 10^4$ and sets the averaging window. Sampled at 50–100 kS/s per channel with 12 bits, the eight channels need no simultaneous sampling. The offset of each current path, including its common-mode error, is measured with the stage switched off at each start and subtracted.

*Table Q3. The signals the supervisor samples (Figure Q1).*

| Signal | Where it is taken | Range at the sense point | Averaging | Sampling | Used for |
|---|---|---|---|---|---|
| NPN collector current | 0.5 Ω shunt in its collector feed, decoupling on the collector side; difference amplifier for at least 150 V of common mode | 60 mV at 0.12 A, 0.6 V at 1.2 A | the shunt with the decoupling, then the anti-alias filter | 50–100 kS/s | Eq. (Q2); the rule for second breakdown |
| PNP collector current | the same at the negative rail | the same | the same | 50–100 kS/s | the same |
| Output voltage $v_o$ | divider at outi (in design A, the servo's divider by 40, buffered) | ±113 V, divided to the converter's range | the same anti-alias filter as the currents | 50–100 kS/s | $V_{CE}$ of both transistors |
| Four rails | dividers | ±120 V and ±12 V | low-pass | about 1 kS/s | $V_R$ in Eq. (Q2); the window that holds the enable |
| Heat-sink temperature | thermistor between the output transistors | — | — | about 10 S/s | the temperature trip; $T_C$ in Eq. (Q7) |

**Switching the stage off.** The firmware acts through one enable line. A watchdog holds the line only while the firmware keeps toggling it, so that a stalled controller switches the stage off, and the heat-sink thermostat breaks it in series. The line drives two small transistors across the 6 V zeners that bias the VAS cascodes Q11 and Q12 at ±114 V (Section 3.2). Pulling each cascode's base to its rail cuts the current into bp and bn, and both halves of the output stage lose their base current within microseconds, whatever the signal. The zeners sit at fixed potentials on the rails, so the logic reaches them through 300 V level-shift transistors at DC, away from the output's 2200 V/µs, and the noise-critical tail references of Eq. (27) stay untouched. Switching off the input pairs' tails, in the ±12 V domain, would be simpler, but the tail references' 100 µF filters slow the turn-off unless the switch sits behind a base resistor. Three points need care. With the drive off, bp and bn float, and the cascodes' leakage when hot, multiplied by the drivers' and output transistors' current gains, could keep a few milliamperes flowing; a resistor of about 100 kΩ from bp and from bn to outi gives that leakage another path. While the loop is open the servo winds up, but its correction is limited to ±0.39 V at the output (Table D). And with the stage off, the load discharges through $R_F + R_G$ in parallel with the servo's divider, 3.6 kΩ, which for the 650 nF stack is a time constant of 2.4 ms towards 0 V. After a trip the firmware either retries after a pause, so that a permanent short costs 75 W for about 0.3 ms per attempt, or latches until a manual reset, another firmware setting; it also keeps the stage off until all four rails have been in their window for a set time.

**The designs considered.** Four other ways to obtain the dissipation were considered, each drawn as a flow diagram like the recommended one of Figure Q1.

- *The load's reactive power from its rectified voltage and current* (Figure Q3) is rejected, because it is zero in a short.
- *The output voltage and the voltage across $R_S$, sampled together at random instants* (Figure Q4), estimates $\langle v_o\, i\rangle$ without the covariance error of Eq. (Q3) and without resolving the drive. It is exact, but limited by its front ends.
- *A wideband analog multiplier ahead of an average and a slow converter* (Figure Q5) needs the same front ends and forms the product in analog. It works, but it is the analog circuit that the digital supervisor replaces.
- *A fast converter that resolves the drive*, sampling well above its harmonics and forming the product sample by sample (Figure Q6), is unnecessary: the protection needs nothing faster than about 10 µs, and such a converter adds fast front ends, programmable logic and power for no gain.

The design with random instants shows why even the exact product needs no fast converter. If each pair is taken at an instant drawn uniformly within its sampling slot of length $T_s$, its expected product is the average of the instantaneous dissipation $p$ over that slot, and the mean of the $N$ products within the averaging time scatters by

$$
\mathrm{E}[p(t_n)] = \frac{1}{T_s}\int_{\mathrm{slot}\ n} p\, \mathrm{d}t , \qquad \sigma_{\hat P} \approx \frac{\sigma_p}{\sqrt{N}} , \quad N \approx 2 f_s \tau ,
\tag{Q9}
$$

where $\sigma_p$ = 17.8 W is the spread of the NPN's instantaneous dissipation at full power and $f_s$ the sampling rate. By Eq. (Q9), 0.5 MS/s with $\tau$ = 1 ms gives $N$ = 1000 and a scatter of 0.56 W, and 0.1 MS/s with $\tau$ = 0.3 ms gives 2.3 W. The converter is slow, but the front ends are not. They must pass both voltages with delays matched within about 8.5 ns, for an error of 1 W at full power, and reject the ±100 V common mode across $R_S$; and the split of the current between the transistors must come from a model of the class-AB stage.

:::: pair
::: half
![Figure Q3](figures/fig35_alt_reactive_power.png)

*Figure Q3. Rejected: the load's reactive power from its rectified voltage and current (`scripts/flow_supervisor.py`). The load voltage, dashed in red, is zero in a short behind $R_S$, where the conducting transistor dissipates up to 75 W.*

:::

::: half
![Figure Q4](figures/fig36_alt_random_instants.png)

*Figure Q4. Limited: the output voltage and the load current sampled together at random instants by a slow converter, with the mean of the products as the estimate (Eq. (Q9)). The wideband, delay-matched front ends, dashed in red, limit the design, and the split of the current between the transistors needs a model of the class-AB stage.*

:::
::::

:::: pair
::: half
![Figure Q5](figures/fig37_alt_multiplier.png)

*Figure Q5. Limited: a wideband analog multiplier ahead of an average and a slow converter. It needs the same front ends as Figure Q4 and forms the product in analog.*

:::

::: half
![Figure Q6](figures/fig38_alt_nyquist.png)

*Figure Q6. Unnecessary: a fast converter that resolves the drive waveform and forms the product in programmable logic, dashed in red. The protection needs nothing faster than about 10 µs.*

:::
::::

**Passive protection around the stage.** A few parts protect what the supervisor cannot. Fast diodes from outi to each rail, rated for at least 400 V because they see up to 233 V in reverse, clamp outi to the rails when charge comes in from outside, from a charged stack plugged in or an electrostatic discharge, with $R_S$ limiting the current; at outi their few picofarads load a low impedance and cost nothing. Diodes from each high-voltage rail to ground, reverse-biased in operation, stop the output stage from pulling a dead rail to the wrong polarity during start-up or a fault. A fuse of about 1 A in each high-voltage rail clears the one fault that no shutdown can: an output transistor that fails short and pins outi to a rail. A unipolar stack such as the PC4QM, which reverse bias may damage (data sheet, p. 2), gets a fast diode across it that clamps a reverse voltage at about −1 V; any negative drive then becomes a short behind $R_S$, which the supervisor clears, and a resistor of 1–10 MΩ across the stack discharges it when it is unplugged. The input termination RTERM should be rated 1 W rather than the 0.25 W of Table B: a generator set to +5 V into 50 Ω puts 0.5 W into it.
"""

ITEM10_PREFIX = "10. **Protection against a sustained short and large capacitive loads** (Section 5.13)."
ITEM10_NEW = ("10. **Protection against a sustained short and large capacitive loads** (Sections 5.13 and 5.19). As "
              "designed, the output stage does not survive a sustained short: a short behind $R_S$ puts up to 75 W into "
              "one output transistor at 60–77 V and 38–68 W into $R_S$, 2.0–2.4 times the MJE15034's DC current at that "
              "voltage. Section 5.19 plans a digital supervisor that estimates each output transistor's dissipation from "
              "slow averaged signals, the collector currents and the output voltage, and switches the VAS cascodes off. "
              "Its estimate reads high for every sine, at least 0.68 of the true value for two-level drive and never "
              "less than 0.515 for any waveform. It has not been built or simulated. Open are the threshold and the "
              "averaging time, which the firmware sets and for which Section 5.19 gives the cases (Table Q2); the "
              "contour of its second-breakdown rule, which needs pulsed safe-operating data (item 2); the switch at the "
              "cascodes and the stage's behaviour while switched off and on restart, including the off-state leakage at "
              "temperature and the servo; the sense chain's calibration; and whether the amplifier must take full-scale "
              "steps into capacitors of several microfarads, which would probably destroy the MJE15034 through second "
              "breakdown, or a maximum load capacitance is stated, or the MOSFET pair is used. A DC output near either "
              "rail puts the opposite transistor at about 220 V with the 50 mA idle current, 1.64 times the extrapolated "
              "DC line, which calls for a lower idle current, a bias that falls near the rails, the MOSFET pair or, for "
              "unipolar stacks, a negative rail closer to ground. A series resistor of about 200 Ω would remove the "
              "short-circuit and large-capacitor risks without a shutdown, at the cost of full swing at 2 MHz into "
              "300 pF on ±120 V rails (Section 5.13).")

ROW_ANCHOR = "| `scripts/general_load_sim.py`, `scripts/make_general_load_figure.py`, `scripts/make_load_models_schematic.py` |"
ROWS = ("| `scripts/supervisor_estimates.py` | Section 5.19: the slow dissipation estimates against the true "
        "dissipation (Table Q1, Figure Q2), the two cases of the threshold (Table Q2), the averaging time with the "
        "PC4QM stack's step, the alternative with random instants, and the operating points against the DC line; "
        "results in `sim/results/supervisor_estimates.json` |\n"
        "| `scripts/flow_supervisor.py`, `scripts/flow_style.py` | Section 5.19: the flow diagrams of the supervisor and "
        "of the four designs compared with it (Figures Q1 and Q3–Q6), each checked for overlaps before it is saved |\n")


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, BLOCK + ANCHOR)
    lines = s.split("\n")
    hits = [i for i, ln in enumerate(lines) if ln.startswith(ITEM10_PREFIX)]
    assert len(hits) == 1, hits
    lines[hits[0]] = ITEM10_NEW
    s = "\n".join(lines)
    k = s.index(ROW_ANCHOR)
    e = s.index("\n", k) + 1
    s = s[:e] + ROWS + s[e:]
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"inserted {len(BLOCK)} characters; item 10 rewritten; two rows added to Section 8")


if __name__ == "__main__":
    main(sys.argv[1])
