"""One-off edit: add the analysis of loads that are not a pure capacitance, and of series termination at
either end, to Section 5.18 of the note, after the unterminated cable (Figure 37) and before the open
balanced lines.  New equations, tables and figures carry the placeholders Eq. (P1)-(P6), Table P1-P2 and
Figure P1-P2, which renumber_for_general_load.py then numbers in reading order.  Also extends the summary,
the conclusion of Section 5.18, item 5 of Section 7 and the script table of Section 8.

Usage: python add_general_load.py <note.md>
"""
import sys
from pathlib import Path

BLOCK = r"""**Loads that are not a pure capacitance, and series termination.** A piezo is a capacitance only away from its mechanical resonances; near one, it absorbs power and its impedance swings through a resistance. A resistor in series with the load at the far end of the cable, a series termination at the load, is the usual way to damp a cable that rings. Both change the load that the cable transforms, and the analysis above extends to them once the load is described by its reflection on the cable instead of by a capacitance.

Along the cable, with $z$ the distance from the amplifier's end and $\beta = \omega/v$, the lossless telegrapher's equation has the solution $V(z) = A\,e^{-\mathrm{j}\beta z} + B\,e^{\mathrm{j}\beta z}$ and $I(z) = (A\,e^{-\mathrm{j}\beta z} - B\,e^{\mathrm{j}\beta z})/Z_0$, a wave travelling to the load and one travelling back. A load $Z_L$ at $z = \ell$ requires $V(\ell) = Z_L I(\ell)$, which fixes the ratio of the two waves at the load, $B\,e^{\mathrm{j}\theta}/(A\,e^{-\mathrm{j}\theta}) = \Gamma_L$ with $\theta = \beta\ell$. At the cable's input, $V(0) = A(1 + \Gamma_c)$ and $I(0) = A(1 - \Gamma_c)/Z_0$, and therefore

$$
\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0} , \qquad \Gamma_c = \Gamma_L\, e^{-2\mathrm{j}\theta} , \qquad Z_c = Z_0\,\frac{1 + \Gamma_c}{1 - \Gamma_c} ,
\tag{P1}
$$

where $\Gamma_L$ is the load's reflection coefficient on the cable and $\Gamma_c$ the reflection coefficient at the cable's input. At the amplifier's end, the Thevenin voltage drives the cable through $Z_s = R_S + Z_o$, so that $V_{\mathrm{th}} = Z_s I(0) + V(0) = (A/Z_0)\left[(Z_s + Z_0) - \Gamma_c(Z_s - Z_0)\right]$. With the source's reflection coefficient $\Gamma_s = (Z_s - Z_0)/(Z_s + Z_0)$, this gives $A = V_{\mathrm{th}}(1 - \Gamma_s)/[2(1 - \Gamma_s\Gamma_c)]$, and with $V(\ell) = A\,e^{-\mathrm{j}\theta}(1 + \Gamma_L)$ the current into the cable and the voltage at the load are

$$
I(0) = \frac{V_{\mathrm{th}}}{Z_s + Z_0}\cdot\frac{1 - \Gamma_c}{1 - \Gamma_s\Gamma_c} , \qquad
\frac{V_L}{V_{\mathrm{th}}} = \frac{(1 - \Gamma_s)(1 + \Gamma_L)\,e^{-\mathrm{j}\theta}}{2\,(1 - \Gamma_s\Gamma_c)} .
\tag{P2}
$$

For the capacitor, $\Gamma_L = (1 - \mathrm{j}\omega C_L Z_0)/(1 + \mathrm{j}\omega C_L Z_0) = e^{-2\mathrm{j}\theta_L}$, so that $\Gamma_c = e^{-2\mathrm{j}\Theta}$, and Eqs. (P1) and (P2) become Eqs. (96) and (97). The factor $1/(1 - \Gamma_s\Gamma_c)$ holds the cable's resonances: a wave reflected at the load returns to the amplifier's end, is reflected there by $\Gamma_s$ and adds to the next. The resonances are weak wherever $|\Gamma_s\Gamma_L|$ is small, so a match at either end removes them. Eqs. (P1) and (P2) hold for any load; with loss, $\mathrm{j}\theta$ becomes $(\alpha + \mathrm{j}\beta)\ell$, and the cable reduces $|\Gamma_c|$ to $|\Gamma_L|\,e^{-2\alpha\ell}$.

Figure P1 shows the circuit and the three loads compared here, on RG-62 and at 2 MHz unless stated: (a) the 300 pF of the rest of the note; (b) a series termination at the load, $R_T$ = 93 Ω in series with 300 pF; and (c) a piezo. Near a mechanical resonance, a piezo is commonly represented by the Butterworth–Van Dyke circuit: its clamped capacitance $C_0$ in parallel with a motional branch of resistance $R_m$, inductance $L_m$ and capacitance $C_m$, which stand for the resonator's loss, mass and stiffness. Its impedance is

$$
Z_L = \left[\mathrm{j}\omega C_0 + \left(R_m + \mathrm{j}\omega L_m + \frac{1}{\mathrm{j}\omega C_m}\right)^{-1}\right]^{-1} ,
\tag{P3}
$$

with the series resonance $f_s = 1/(2\pi\sqrt{L_m C_m})$, at which the motional branch is the resistance $R_m$ alone, the parallel resonance $f_p = f_s\sqrt{1 + C_m/C_0}$, at which the motional branch resonates with $C_0$, and the mechanical quality factor $Q_m = 2\pi f_s L_m/R_m$. The piezo used here is an illustration, not a particular part (Table P1). Its clamped capacitance, $C_0$ = 300 pF, equals the capacitive load of the rest of the note; $C_m/C_0$ = 0.1 gives a moderate coupling; $f_s$ = 2 MHz puts the resonance at the frequency of the full-power tests; and $Q_m$ = 30 stands for a transducer loaded by its medium. These give $L_m = 1/[(2\pi f_s)^2 C_m]$ = 211.1 µH, $R_m = 2\pi f_s L_m/Q_m$ = 88.42 Ω and $f_p$ = 2.098 MHz. At $f_s$, Eq. (P3) reduces to $Z_L = R_m/(1 + \mathrm{j}2\pi f_s C_0 R_m)$ = 79.6 − j26.5 Ω, since $2\pi f_s C_0 R_m$ = 0.333. In the simulation the piezo is the four elements `CL lnd 0 3e-10`, `RM lnd bm1 88.4194`, `LM bm1 bm2 0.000211086` and `CM bm2 0 3e-11` at the end of the cable (node `lnd`), or at `out` without cable. For a real piezo, the four values follow from a measured impedance curve: $C_0 + C_m$ from the capacitance well below $f_s$, $C_m/C_0 = (f_p/f_s)^2 - 1$ from the two resonances, $L_m$ from $f_s$ and $C_m$, and $R_m = 1/\mathrm{Re}\,Y_L(f_s)$, the inverse of the real part of the admittance at $f_s$. A piezo with several modes adds one motional branch per mode in parallel.

*Table P1. The illustrative piezo of Figure P1c, the Butterworth–Van Dyke circuit of Eq. (P3), as simulated in `scripts/general_load_sim.py` and computed in `scripts/make_general_load_figure.py`. The first four values were chosen and the others follow from them; the piezo is not a particular part.*

| Quantity | Value | Chosen or derived |
|---|---|---|
| Clamped capacitance $C_0$ | 300 pF | chosen, equal to the capacitive load of the rest of the note |
| Motional capacitance $C_m$ | 30 pF | chosen, $C_m/C_0$ = 0.1 for a moderate coupling |
| Series resonance $f_s$ | 2.000 MHz | chosen, the frequency of the full-power tests |
| Mechanical quality factor $Q_m$ | 30 | chosen, a transducer loaded by its medium |
| Motional inductance $L_m$ | 211.1 µH | $1/[(2\pi f_s)^2 C_m]$ |
| Motional resistance $R_m$ | 88.42 Ω | $2\pi f_s L_m/Q_m$ |
| Parallel resonance $f_p$ | 2.098 MHz | $f_s\sqrt{1 + C_m/C_0}$ |
| Effective coupling $k_{\mathrm{eff}}^2$ | 0.091 | $1 - (f_s/f_p)^2 = C_m/(C_0 + C_m)$ |
| Impedance at $f_s$ | 79.6 − j26.5 Ω | $R_m/(1 + \mathrm{j}2\pi f_s C_0 R_m)$, from Eq. (P3) |
| Smallest $\lvert Z_L \rvert$ | 80.4 Ω at 1.990 MHz | Eq. (P3) |
| Largest $\lvert Z_L \rvert$ | 796 Ω at 2.107 MHz | Eq. (P3) |
| Reflection on RG-62 at $f_s$ | $\Gamma_L$ = −0.05 − j0.16, $S$ = 1.41 | Eq. (P1) |

![Figure P1](figures/fig30_load_models.png)

*Figure P1. The circuit of the general-load analysis (`scripts/make_load_models_schematic.py`). Top: the amplifier as its Thevenin voltage $V_{\mathrm{th}}$ behind its closed-loop output impedance $Z_o$ at outi, the series resistor $R_S$ (47 Ω, or 93 Ω for a series termination at the source), and the cable of characteristic impedance $Z_0$, velocity $v$ and length $\ell$, ending in the load $Z_L$. Bottom: the three loads. (a) 300 pF. (b) A series termination at the load, $R_T$ = 93 Ω in series with 300 pF. (c) The illustrative piezo, the Butterworth–Van Dyke circuit of Eq. (P3) with the values of Table P1.*

*Stability.* The argument of Eq. (98) used only $\mathrm{Re}\,Z_c \ge 0$. A passive load has $|\Gamma_L| \le 1$, a cable keeps or reduces it, $|\Gamma_c| \le |\Gamma_L|$, and Eq. (P1) gives $\mathrm{Re}\,Z_c = Z_0(1 - |\Gamma_c|^2)/|1 - \Gamma_c|^2$, which is not negative for $|\Gamma_c| \le 1$. Eq. (98) therefore covers any passive load at the end of any cable, a piezo's resonances and a series resistor at either end included, and the amplifier stays stable with all of them. The simulated loop gains of Table P2 bear this out: all eight cases keep phase margins of 55.2–60.3° and gain margins of 13.5–15.9 dB, each with a single crossing of unity. The piezo keeps the margins of 300 pF alone, 55.2° without cable and 58.4° behind 5 m of RG-62, because its motional branch has 8.9 kΩ of reactance at the 7.24 MHz crossover, against 73 Ω for $C_0$, and leaves $C_0$ alone in the loop.

*The largest current over all lengths.* In the plane of $\Gamma_c$, every passive cable and load lies within the unit circle, and a cable of length $\ell$ turns the load's $\Gamma_L$ clockwise by $2\theta$ on a circle of radius $|\Gamma_L|$ (Eq. (P1)). A cable whose length is not fixed can thus present any point of that circle (Figure P2a). The disc of Eq. (99), mapped by Eq. (P1), covers the side of low impedance, and a circle that reaches into it overloads the amplifier at the lengths that turn $\Gamma_c$ there. In the impedance plane, the circle $|\Gamma_c| = |\Gamma_L|$ passes through $Z_0/S$ and $Z_0 S$ on the real axis, with the voltage standing-wave ratio $S = (1 + |\Gamma_L|)/(1 - |\Gamma_L|)$; it is centred at $Z_0(S^2 + 1)/(2S)$ and has the radius $Z_0(S^2 - 1)/(2S)$. The smallest $|Z_s + Z_c|$ on it is the distance from $-Z_s$ to the centre less the radius. Since that distance is at least $\mathrm{Re}\,Z_s + Z_0(S^2 + 1)/(2S)$, the worst length draws at most

$$
|I(0)|_{\max} = \frac{V_{\mathrm{th}}}{\left|Z_s + Z_0\,\frac{S^2 + 1}{2S}\right| - Z_0\,\frac{S^2 - 1}{2S}} \le \frac{V_{\mathrm{th}}}{\mathrm{Re}\,Z_s + Z_0/S} ,
\tag{P4}
$$

with equality when $Z_s$ is real; with $\mathrm{Im}\,Z_o$ = 0.75 Ω at 2 MHz, the two sides agree to three digits. No length of cable then overloads the amplifier if

$$
R_S + \mathrm{Re}\,Z_o + \frac{Z_0}{S} > \frac{V(f)}{I_{\mathrm{lim}}} ,
\tag{P5}
$$

which is 111 Ω at 2 MHz. A capacitor reflects fully, $S = \infty$, and Eq. (P5) then asks for $R_S + \mathrm{Re}\,Z_o$ above 111 Ω. The 47 Ω falls short, which is why every cable of Figure 37b overloads at some length; with RG-62, the worst length, 23.7 m, draws 2.15 A (Figure P2b). Behind 47 Ω, Eq. (P5) requires $S$ < 1.44, or $|\Gamma_L|$ < 0.18, on RG-62, and behind 93 Ω $S$ < 4.99, or $|\Gamma_L|$ < 0.67 (Figure P2a).

*Series termination at the load.* A resistor $R_T$ in series with $C_L$ at the end of the cable makes $Z_L = R_T + 1/(\mathrm{j}\omega C_L)$. With $R_T = Z_0$, $Z_L - Z_0 = 1/(\mathrm{j}\omega C_L)$ and $Z_L + Z_0 = 2Z_0 + 1/(\mathrm{j}\omega C_L)$, so that Eq. (P1) gives

$$
\Gamma_L = \frac{1}{1 + 2\mathrm{j}\omega C_L Z_0} , \qquad |\Gamma_L| = \frac{1}{\sqrt{1 + (2\omega C_L Z_0)^2}} .
\tag{P6}
$$

The resistor absorbs the reflection only where $2\omega C_L Z_0$ exceeds about 1, above $1/(4\pi C_L Z_0)$ = 2.85 MHz for RG-62 and 300 pF. That covers the resonances of a short cable: 5 m of RG-62 with 300 pF looks like a short at its input at 5.92 MHz, where Eq. (P6) gives $|\Gamma_L|$ = 0.43. The step of 10 V at the load then overshoots by 0.8 % instead of 30 % and settles to 1 % in 132 ns instead of 336 ns, with a rise from 10 % to 90 % in 62 ns instead of 37 ns (Table P2, Figure P2c), and the response at the load no longer peaks (Figure P2d). It does not cover the band of full power. At 2 MHz, $|\Gamma_L|$ = 0.82 and $S$ = 10.0, so Eq. (P4) still draws 1.79 A at the worst length, 24.3 m, and more than 0.9 A from 9.3 m on (Figure P2b); the simulation at 24.4 m holds the current at 0.88 A with 14 % distortion (Table P2). The resistor also costs bandwidth. Across the capacitor, $V_C = V_L/(1 + \mathrm{j}\omega R_T C_L)$, and behind 5 m of RG-62 the response falls by 3 dB at 5.73 MHz, against 6.05 MHz for the same resistance at the amplifier's end. Far above, a capacitor at the end of a cable terminated at the load is charged by the incident current $V_{\mathrm{th}}/(Z_s + Z_0)$ alone, whereas one at the end of a cable matched at the source is charged by twice the incident current $V_{\mathrm{th}}/(2Z_0)$, because the wave reflects at it. Finally, $R_T$ carries the load's current and dissipates $(\omega C_L V_C)^2 R_T/2$ = 6.6 W at 100 V and 2 MHz, at the load.

*Series termination at the source.* $R_S = Z_0$ makes $\Gamma_s$ nearly zero, so the wave reflected at the load is absorbed at the amplifier's end. The response at the load is then that of Eq. (95), without peaking (Figure P2d), and the step settles in 137 ns without overshoot (Table P2). Eq. (P4) bounds the current for any load and any length by $V_{\mathrm{th}}/(Z_0 + \mathrm{Re}\,Z_o)$, which is 1.08 A at 100 V for RG-62. That is still above 0.9 A at the worst lengths, from 12.4 m on at 2 MHz (Figure P2b). The simulation at 23.8 m holds the current at 0.88 A with 18 % distortion, and $R_S$ dissipates 31 W, because at that length nearly all of the amplifier's voltage lies across it (Table P2). A cable whose $Z_0$ exceeds $V/I_{\mathrm{lim}} - \mathrm{Re}\,Z_o$, 111 Ω at 2 MHz, could not overload the amplifier at any length when matched at the source, at the bandwidth of Eq. (95).

*A piezo near its resonance.* On RG-62, the illustrative piezo is nearly matched at its series resonance: Eq. (P1) gives $\Gamma_L$ = −0.05 − j0.16, $|\Gamma_L|$ = 0.17 and $S$ = 1.41 at 2 MHz, within the bound of Eq. (P5) for 47 Ω. Across the resonance, $\Gamma_L$ sweeps a loop from the capacitive edge of the chart through its centre and out towards $f_p$, where $|Z_L|$ peaks at 796 Ω (Figure P2a); away from the resonance, the piezo reflects fully like any capacitor. Near $f_s$ the cable therefore barely transforms the piezo, and the current at 100 V stays between 0.56 A and 0.89 A at any length (Eq. (P4), Figure P2b). The piezo itself sets that current. Without cable, it draws 0.78 A at 100 V, and $|Z_L/(Z_s + Z_L)|$ = 0.65 leaves 65 V across it, while $R_S$ dissipates $|I|^2 R_S/2$ = 14 W and the motional resistance, which stands for the power that the piezo dissipates and radiates, 24 W. Behind 5 m of RG-62, the voltage across the piezo dips by 3.5 dB at its series resonance (Figure P2d). In the simulation, the current limiter already flattens the current's peaks at 0.70 A, where the drop across the NPN output transistor's 1 Ω emitter resistor approaches the limiter transistor's base-emitter voltage. The piezo then receives 61.6 V with 4.6 % distortion without cable, and 60.9 V with 11 % behind 5 m of RG-62 (Table P2). At a piezo's series resonance, the full-power envelope is thus limited by the piezo's own current rather than by the cable, and the measured $R_m$ belongs in Eq. (P3) before a full-power drive near $f_s$ is planned.

A series resistor at the load thus removes a cable's ringing, at slightly more cost in bandwidth than the same resistor at the source, but it neither prevents the overload at the worst lengths nor avoids the dissipation. Near its resonance, a resonant load changes the current more than the cable does. Eqs. (P1)–(P5) need only the load's impedance, measured or modelled, to place any load and cable in Figure P2a and to bound the current, and Eq. (98) keeps the amplifier stable with all of them.

*Table P2. Design A with loads that are not a pure capacitance and with series termination at either end, on RG-62 (`scripts/general_load_sim.py`). Read as Table 36: the loop gain with the cable as a lossless line, and the step of ±5 V at the output and the full-power 2 MHz sine with the cable as a ladder of 0.1 m sections. The step and the load's amplitude are read across the load's capacitance ($C_L$, or $C_0$ of the piezo); the sine also gives the peak current in $R_S$, the power dissipated in $R_S$ and the NPN output transistor's dissipation. At 2 MHz, 23.8 m of RG-62 with 300 pF looks like a short at its input, and 24.4 m with 93 Ω in series with 300 pF presents the lowest input impedance, $Z_0/S$.*

| Load and cable | $R_S$ | Crossover | Phase margin | Gain margin | Step of 10 V at the load | 2 MHz at full power: load amplitude, THD | Peak current | Dissipated in $R_S$ | NPN output transistor |
|---|---|---|---|---|---|---|---|---|---|
| Piezo, no cable | 47 Ω | 7.24 MHz | 55.2° | 14.8 dB | — | 61.6 V, 4.6 % | 0.70 A | 12.7 W | 13.0 W |
| Piezo, 5 m | 47 Ω | 6.31 MHz | 58.4° | 13.5 dB | — | 60.9 V, 11.2 % | 0.75 A | 14.3 W | 14.3 W |
| 300 pF, 5 m | 47 Ω | 6.31 MHz | 58.4° | 13.5 dB | 30 %, 336 ns | — | — | — | — |
| 93 Ω + 300 pF, 5 m | 47 Ω | 6.92 MHz | 57.7° | 15.8 dB | 0.8 %, 132 ns | — | — | — | — |
| 300 pF, 5 m | 93 Ω | 6.61 MHz | 60.0° | 15.4 dB | 0.0 %, 137 ns | — | — | — | — |
| 300 pF, 23.8 m | 47 Ω | 6.31 MHz | 57.5° | 13.9 dB | — | 42.8 V, 57 % | 1.22 A | 16.3 W | 24.5 W |
| 93 Ω + 300 pF, 24.4 m | 47 Ω | 6.61 MHz | 59.4° | 15.8 dB | — | 75.6 V, 14 % | 0.88 A | 20.0 W | 24.9 W |
| 300 pF, 23.8 m | 93 Ω | 6.61 MHz | 60.3° | 15.9 dB | — | 70.4 V, 18 % | 0.88 A | 31.1 W | 16.3 W |

![Figure P2](figures/fig29_general_load.png)

*Figure P2. Loads that are not a pure capacitance, and series termination, on RG-62 (`scripts/make_general_load_figure.py`, from `scripts/general_load_sim.py` and `scripts/cable_stability.py`). (a) The plane of the reflection coefficient at the cable's input, $\Gamma_c$, for $Z_0$ = 93 Ω at 2 MHz. Every passive load lies inside the unit circle, with a short at its left end and an open at its right. Shaded: the inputs at which the full-power envelope, 100 V, needs more than 0.9 A behind $R_S$ = 47 Ω (Eq. (99)); dashed outline: the same behind 93 Ω. A cable turns the load's $\Gamma_L$ clockwise on its dashed circle as its length grows (Eq. (P1)), and the crosses mark the worst length, $\Gamma_c = -|\Gamma_L|$. 300 pF lies on the unit circle itself; the solid curve is the piezo's $\Gamma_L$ from 1.5 to 2.6 MHz. (b) The current at 100 V and 2 MHz against the length of RG-62, from Eqs. (P1) and (P2) with the simulated $Z_o$. The markers give the simulated peak currents of Table P2, which the current limiter holds below the linear current from about 0.7 A (the square at 24.4 m and the triangle at 23.8 m both lie at 0.88 A). (c) The simulated step of 10 V across the load's capacitance behind 5 m of RG-62. (d) $|V_C/V_{\mathrm{th}}|$ behind 5 m of RG-62 from Eq. (P2), across the load's capacitance ($C_L$, or $C_0$ of the piezo), without the amplifier's own closed-loop response. The piezo coincides with 300 pF unterminated except at its resonance, and the dotted curve is 300 pF without cable.*

"""

ANCHOR = "**Open balanced lines: ladder line, window line and twin-lead.**"

SUMMARY_OLD = ("which then leaves the load only $1/(2\\pi Z_0 C_L)$. Open balanced lines radiate only nanowatts to "
               "microwatts")
SUMMARY_NEW = ("which then leaves the load only $1/(2\\pi Z_0 C_L)$. The same holds for any passive load, a piezo's "
               "resonances and a series resistor at the load included; such a resistor removes the ringing but "
               "neither the overload at full power nor its own dissipation, and a piezo near its series resonance "
               "draws a current set by its motional resistance. Open balanced lines radiate only nanowatts to "
               "microwatts")

CONCL_OLD = ("a long run of a cable of higher impedance needs $R_S$ raised to that impedance and accepts the "
             "bandwidth of Eq. (95).")
CONCL_NEW = ("a long run of a cable of higher impedance needs $R_S$ raised to that impedance and accepts the "
             "bandwidth of Eq. (95). A series resistor at the load damps a ringing cable at slightly more cost in "
             "bandwidth than the same resistor at the source, does not prevent the overload at full power and "
             "dissipates up to 6.6 W at the load (Eq. (P6)); a piezo near its series resonance draws a current set "
             "by its motional resistance, which reaches the limiter's onset without any cable (Table P2).")

ITEM5_OLD = ("The simulations use lossless cables and an ideal capacitive load; the cables' loss, a piezo's own "
             "resonances, the connectors and the current limiter's own loop while it conducts were not covered, and "
             "a bench test should check the response at the load with the cable intended.")
ITEM5_NEW = ("Eqs. (P1)–(P5) extend this to any passive load and to series termination at either end: a resistor at "
             "the load removes the ringing but not the overload, and a piezo near its series resonance draws a "
             "current set by its motional resistance (Table P2). The simulations use lossless cables, 300 pF and "
             "one illustrative piezo model (Table P1); the cables' loss, a real piezo's measured impedance, the "
             "connectors and the current limiter's own loop while it conducts were not covered, and a bench test "
             "should check the response at the load with the cable intended.")

ROW_ANCHOR = ("| `scripts/cable_stability.py`, `scripts/make_cable_stability_figure.py` | Section 5.18: a long cable left "
              "unterminated")
ROW_NEW = ("| `scripts/general_load_sim.py`, `scripts/make_general_load_figure.py`, `scripts/make_load_models_schematic.py` "
           "| Section 5.18: loads that are not a pure capacitance (the illustrative piezo of Table P1) and series "
           "termination at either end, with the loop gain, the small step and the full-power sine on RG-62 "
           "(Table P2), the circuit of Figure P1 and Figure P2; results in `sim/results/general_load_sim.json` and "
           "`_curves.json` |\n")


def main(path):
    p = Path(path)
    raw = p.read_text(encoding="utf-8")
    assert "\r\n" not in raw, "note expected with LF"
    s = raw
    assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, BLOCK + ANCHOR)
    for old, new in ((SUMMARY_OLD, SUMMARY_NEW), (CONCL_OLD, CONCL_NEW), (ITEM5_OLD, ITEM5_NEW)):
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    k = s.index(ROW_ANCHOR)
    end = s.index("\n", k) + 1
    s = s[:end] + ROW_NEW + s[end:]
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"inserted {len(BLOCK)} characters of new text; summary, conclusion, item 5 and script row updated")


if __name__ == "__main__":
    main(sys.argv[1])
