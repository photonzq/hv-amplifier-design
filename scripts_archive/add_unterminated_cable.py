"""One-off edit of the note: Section 5.18 gains the analysis of a long cable left unterminated behind
R_S (the cable and load as an open stub, the voltage at the load, the amplifier's closed-loop output
impedance as the criterion for stability with any passive cable, the overload disc, the simulations of
cable_stability.py), with a new table and figure; the matched-source paragraph says what termination
means here; the summary, the closing paragraph of Section 5.18, the comparison table, Section 7 item 5
and Section 8 are brought in line.  New items carry the placeholders Eq. (P1)-(P4), Table P1 and
Figure P1, which renumber_for_unterminated.py replaces.

Usage: python add_unterminated_cable.py <note.md>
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


# ---------------------------------------------------------------- summary
replace_once(
    "A long run needs a series resistor equal to the cable's impedance and then gives the load only $1/(2\\pi Z_0 C_L)$. Open balanced lines",
    "Left unterminated, no cable of any length or impedance can make the amplifier oscillate, because its closed-loop output impedance plus the 47 Ω keeps a real part of at least 43.7 Ω at every frequency. A long cable instead overloads the amplifier where its input looks like a short (for RG-58 with 300 pF at full power and 2 MHz, between 4.3 m and 39 m), and a cable of higher impedance than 47 Ω rings with the load unless the series resistor is raised to match it, which then leaves the load only $1/(2\\pi Z_0 C_L)$. Open balanced lines")

# ---------------------------------------------------------------- the matched-source paragraph
replace_once(
    "**A long cable needs a matched source.** Where the cable must be long, making $R_S$ equal to $Z_0$ removes the resonance.",
    "**A long cable with a matched source.** Terminating a cable here means a series resistor at the amplifier equal to $Z_0$, a source termination. A resistor across the load equal to $Z_0$ would need 2 A at 100 V with a 50 Ω cable and is out of the question, and the 47 Ω of $R_S$ already terminates a 50 Ω cable at its source. Where a cable of higher impedance must be long, making $R_S$ equal to $Z_0$ removes its resonance.")

# ---------------------------------------------------------------- the new subsection, after Figure 36
ANCHOR = "RG-58, nearly matched to 47 Ω, does not peak.*\n\n**Open balanced lines: ladder line, window line and twin-lead.**"
NEW = r"""RG-58, nearly matched to 47 Ω, does not peak.*

**A long cable left unterminated.** A cable of any impedance can also be left behind the 47 Ω without a matching resistor. That raises three questions: whether the amplifier stays stable, how much current it must supply, and what reaches the load. The telegrapher's equation answers all three. A capacitor $C_L$ behaves like an open-circuited stub of electrical length $\theta_L = \arctan(\omega C_L Z_0)$, because such a stub has the input impedance $-\mathrm{j}Z_0\cot\theta_L = 1/(\mathrm{j}\omega C_L)$. The cable and its load thus form one open stub of electrical length $\Theta = \theta + \theta_L$, with the input impedance

$$
Z_c = -\mathrm{j} Z_0 \cot\Theta , \qquad \Theta = \frac{\omega\ell}{v} + \arctan(\omega C_L Z_0) .
\tag{P1}
$$

$Z_c$ is a pure reactance. It is capacitive while $\Theta < \pi/2$, zero at $\Theta = \pi/2$, where the cable's input looks like a short, and infinite at $\Theta = \pi$, where it looks open, and the pattern repeats every $\pi$. Along an open stub, the voltage varies as the cosine of the electrical distance from its open end, so the load, at the distance $\theta_L$ from that end, receives $\cos\theta_L/\cos\Theta$ times the voltage at the cable's input. With the amplifier at outi a source $V_{\mathrm{th}}$ behind its closed-loop output impedance $Z_o$, the cable's input receives $V_{\mathrm{th}} Z_c/(Z_o + R_S + Z_c)$, and the load

$$
\frac{V_L}{V_{\mathrm{th}}} = \frac{-\mathrm{j} Z_0\cos\theta_L}{(R_S + Z_o)\sin\Theta - \mathrm{j} Z_0\cos\Theta} .
\tag{P2}
$$

With $Z_0 = R_S$ and $Z_o \approx 0$, Eq. (P2) reduces to $\cos\theta_L = 1/\sqrt{1 + (\omega C_L Z_0)^2}$, the magnitude of Eq. (95), with no resonance at any length. With $Z_0 > R_S$, the load's voltage peaks where the cable's input looks like a short, $\Theta = \pi/2$, at $(Z_0/R_S)\cos\theta_L$ times the amplifier's.

*Stability.* The amplifier is linear and stable without load, so outi carries $V_{\mathrm{th}}(R_S + Z_c)/(Z_o + R_S + Z_c)$, and the loaded amplifier's poles are the zeros of $Z_o + R_S + Z_c$. A passive cable and load has $\mathrm{Re}\,Z_c \ge 0$ on the $\mathrm{j}\omega$ axis, and a lossless one $\mathrm{Re}\,Z_c = 0$. A pole can therefore reach the $\mathrm{j}\omega$ axis, and the amplifier oscillate, only at a frequency where $\mathrm{Re}\,Z_o = -(R_S + \mathrm{Re}\,Z_c)$. If

$$
\mathrm{Re}\,Z_o(\mathrm{j}\omega) + R_S > 0 \quad \text{at every frequency} ,
\tag{P3}
$$

no such frequency exists. Because the amplifier is stable with a short cable, and a cable's length can grow from there without a pole crossing the axis, no passive cable and load of any length, impedance or reflection can then make it oscillate. This is the counterpart of an RF amplifier's unconditional stability. The simulated output impedance (`scripts/cable_stability.py`: the input grounded, 1 A injected into outi, $R_S$ open at its far end) has its most negative real part, −3.3 Ω, at 6.9 MHz near the crossover, so the left side of Eq. (P3) never falls below 43.7 Ω (Figure P1c). In the impedance plane of Figure P1a, the only load that could make the amplifier oscillate at each frequency, $-(R_S + Z_o)$, stays at least 43.7 Ω inside the half-plane that no passive load reaches. Simulated loop gains with eight cables left unterminated bear this out (Table P1). Among them are 21.8 m of RG-58, whose input looks like a short at 2 MHz, and 2.25 m of RG-114, whose input looks like a short near the crossover. All eight keep margins of 53.0–63.9° and gain margins of 13.1–19.4 dB, with a single crossing of unity each.

*Overload.* The current that the amplifier supplies is $V/|Z_o + R_S + Z_c|$, so a load needs more than the limiter's $I_{\mathrm{lim}}$ wherever

$$
\left| Z_c + R_S + Z_o \right| < \frac{V(f)}{I_{\mathrm{lim}}} , \qquad V(f) = \min\!\left(100\ \mathrm{V},\ \frac{SR}{2\pi f}\right) ,
\tag{P4}
$$

a disc in the impedance plane centred at $-(R_S + Z_o)$; $V(f)$ is the full-power envelope, the amplitude that the slew rate $SR$ allows at each frequency. With $I_{\mathrm{lim}}$ = 0.9 A and $SR$ = 2250 V/µs, the disc's radius is 111 Ω at 2 MHz, 80 Ω at 5 MHz and 40 Ω at 10 MHz (Figure P1a). At full power and 2 MHz, any cable whose input reactance lies within ±100 Ω therefore overloads the amplifier. With 300 pF, Eqs. (P1) and (P4) put that at 2 MHz between 4.3 m and 39 m for RG-58, between 7.8 m and 40 m for RG-62 and between 9.3 m and 29 m for RG-114. Below these lengths the cable is a moderate capacitance, and near the length at which its input looks open the current falls again (Figure P1b). The simulations bear this out (Table P1, Figure P1d). At full power and 2 MHz, 5 m of RG-58 drives the current to the limiter, 0.84 A, and delivers 81 V with 10 % distortion, and 21.8 m clips the current at 1.17 A and delivers 32 V with 48 %. The NPN output transistor then dissipates 23–24 W instead of 14 W, which, sustained, is the short-circuit case of Section 5.13.

*Ringing.* A cable of higher impedance than $R_S$ rings at the load. For 5 m of RG-114, the cable's input looks like a short at 4.55 MHz, where $\theta_L = \arctan(2\pi \times 4.55\ \mathrm{MHz} \times 300\ \mathrm{pF} \times 185\ \Omega)$ = 1.01 rad and Eq. (P2) gives a peak of $(185/47)\cos(1.01)$ = 2.1, or +6.4 dB (Table 35: 6.6 dB, read at the response's maximum). At full power and 2 MHz it delivers 120 V for the 100 V commanded. A step of 10 V overshoots by 48 % at the load and settles to 1 % in 722 ns, against 4.9 % and 142 ns without cable, 8.6 % and 231 ns through RG-58 and 30 % and 336 ns through RG-62. That is the cable's own resonance outside the loop, not instability.

Stability is therefore no reason to terminate a cable. A cable of higher impedance than $R_S$ rings with the load unless $R_S$ is raised to match it, and the match costs the bandwidth of Eq. (95). A cable of any impedance overloads the amplifier at the lengths at which its input looks like a short at a frequency that needs a large amplitude. A 50 Ω cable is already matched by the 47 Ω.

*Table P1. Design A with 300 pF at the end of cables left unterminated behind $R_S$ = 47 Ω (`scripts/cable_stability.py`). The loop gain was run with each cable as a lossless line (crossover and phase margin read as in Table 31, and the gain margin); the step of ±5 V at the output and the full-power 2 MHz sine with each cable as a ladder of 0.1 m sections. The step is read at the load: overshoot and settling to 1 %. The sine gives the load's amplitude and THD, the peak current in $R_S$ and the NPN output transistor's dissipation. 21.8 m of RG-58 looks like a short at 2 MHz, and 2.25 m of RG-114 near the crossover.*

| Cable | Crossover | Phase margin | Gain margin | Step of 10 V at the load | 2 MHz at full power: load amplitude, THD | Peak current | NPN output transistor |
|---|---|---|---|---|---|---|---|
| None | 7.24 MHz | 55.2° | 14.8 dB | 4.9 %, 142 ns | 98.3 V, 0.48 % | 0.37 A | 14.4 W |
| RG-58, 1 m | 7.24 MHz | 53.0° | 19.4 dB | — | 98.7 V, 0.53 % | 0.49 A | 17.6 W |
| RG-58, 5 m | 6.61 MHz | 56.2° | 17.9 dB | 8.6 %, 231 ns | 81.4 V, 10.4 % | 0.84 A | 23.4 W |
| RG-58, 21.8 m | 6.31 MHz | 58.7° | 13.1 dB | — | 32.1 V, 48 % | 1.17 A | 23.9 W |
| RG-58, 5 m, no load | 6.92 MHz | 53.2° | 13.6 dB | — | — | — | — |
| RG-62, 5 m | 6.31 MHz | 58.4° | 13.5 dB | 30 %, 336 ns | — | — | — |
| RG-114, 2.25 m | 6.61 MHz | 55.1° | 16.1 dB | — | — | — | — |
| RG-114, 5 m | 6.61 MHz | 63.9° | 13.7 dB | 48 %, 722 ns | 120.4 V, 0.65 % | 0.60 A | 20.1 W |

![Figure P1](figures/fig28_cable_impedance_map.png)

*Figure P1. A cable left unterminated behind $R_S$ = 47 Ω (`scripts/make_cable_stability_figure.py`, from `scripts/cable_stability.py`). (a) The impedance plane of the cable's input, $Z_c$. Passive cables and loads lie in the right half-plane, and a lossless cable with a capacitive load on its imaginary axis. The curve in the left half-plane is $-(R_S + Z_o)$ from 10 kHz to 1 GHz, the only load at each frequency that would make the amplifier oscillate; it stays at least 43.7 Ω from the axis (Eq. (P3)). The shaded discs are the loads that need more than 0.9 A at the full-power envelope (Eq. (P4)) at 2, 5 and 10 MHz, and the markers give 300 pF behind 5 m and 21.8 m of RG-58 at 2 MHz. (b) Cable length against frequency: inside each contour the full-power envelope needs more than 0.9 A into 300 pF (Eqs. (P1) and (P4)); the kink near 3.6 MHz is where the envelope leaves 100 V. (c) The simulated closed-loop output impedance at outi and the left side of Eq. (P3). (d) The simulated current in $R_S$ over the last periods of the full-power 2 MHz sine into 300 pF behind 1 m and 21.8 m of RG-58, against the limiter's 0.9–1.2 A.*

**Open balanced lines: ladder line, window line and twin-lead.**"""
replace_once(ANCHOR, NEW)

# ---------------------------------------------------------------- comparison table rows
replace_once(
    "| RG-58, 50 Ω coax | 101 pF/m | no peaking at any length; nearly matched by $R_S$ | usable up to 1–2 m; the most capacitance per metre |",
    "| RG-58, 50 Ω coax | 101 pF/m | no peaking at any length; nearly matched by $R_S$ | usable up to 1–2 m; the most capacitance per metre; at full power and 2 MHz, overloads between 4.3 m and 39 m (Eq. (P4)) |")
replace_once(
    "| RG-62, 93 Ω coax | 44.3 pF/m | peaks beyond 0.99 m; 0.8 dB at 2 m | the best single cable up to 1–2 m |",
    "| RG-62, 93 Ω coax | 44.3 pF/m | peaks beyond 0.99 m; 0.8 dB at 2 m | the best single cable up to 1–2 m; at full power and 2 MHz, overloads between 7.8 m and 40 m |")
replace_once(
    "| only with $R_S = Z_0$, and then 4.2 MHz and 2.9 MHz into 300 pF |",
    "| only with $R_S = Z_0$, and then 4.2 MHz and 2.9 MHz into 300 pF; RG-114 at full power and 2 MHz overloads between 9.3 m and 29 m |")

# ---------------------------------------------------------------- what this means
replace_once(
    "A long single-ended run needs $R_S$ raised to the cable's impedance and accepts the bandwidth of Eq. (95).",
    "A long single-ended run of RG-58 needs no termination beyond the 47 Ω and cannot make the amplifier oscillate (Eq. (P3)), but at full power and 2 MHz it overloads the amplifier between 4.3 m and 39 m (Eq. (P4)); a long run of a cable of higher impedance needs $R_S$ raised to that impedance and accepts the bandwidth of Eq. (95).")

# ---------------------------------------------------------------- Section 7 item 5
replace_once(
    "5. **The cable** (Section 5.18). One metre of RG-58 adds about 100 pF and 250 nH, and with 300 pF behind 47 Ω it does not peak. Cables of higher impedance peak beyond the lengths of Eq. (94), and a long run needs $R_S = Z_0$ (Eq. (95)). The cable study uses an ideal source and lossless cables; the loop with a cable attached, the cable's loss and the connectors were not simulated, and a bench test should check the response at the load with the cable intended.",
    "5. **The cable** (Section 5.18). One metre of RG-58 adds about 100 pF and 250 nH, and with 300 pF behind 47 Ω it does not peak. Cables of higher impedance peak beyond the lengths of Eq. (94), and a long run of such a cable needs $R_S = Z_0$ (Eq. (95)). Left unterminated, no passive cable can make the amplifier oscillate (Eq. (P3), with eight cables simulated in Table P1), but a long cable overloads it where its input looks like a short (Eq. (P4)). The simulations use lossless cables and an ideal capacitive load; the cables' loss, a piezo's own resonances, the connectors and the current limiter's own loop while it conducts were not covered, and a bench test should check the response at the load with the cable intended.")

# ---------------------------------------------------------------- Section 8
replace_once(
    "| `scripts/cable_options.py`, `scripts/make_cable_figure.py`, `scripts/balanced_line_fields.py` | Section 5.18: coaxial cables between the amplifier and the load (Table 35, Figure 36), and the open lines, twinax and triax (Table 36) |",
    "| `scripts/cable_options.py`, `scripts/make_cable_figure.py`, `scripts/balanced_line_fields.py` | Section 5.18: coaxial cables between the amplifier and the load (Table 35, Figure 36), and the open lines, twinax and triax (Table 36) |\n"
    "| `scripts/cable_stability.py`, `scripts/make_cable_stability_figure.py` | Section 5.18: a long cable left unterminated, with design A's closed-loop output impedance, the loop gain, the small step and the full-power sine with cables between $R_S$ and the load (Table P1), and Figure P1; results in `sim/results/cable_stability.json` and `_curves.json` |")

path.write_text(text, encoding="utf-8", newline="\n")
print("done")
