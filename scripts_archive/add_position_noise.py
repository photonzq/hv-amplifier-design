"""One-off edit: add to Section 5.16 the position noise of a real piezo stack, Thorlabs' PC4QM, driven by design A
(scripts/positioning_noise.py): its Butterworth-Van Dyke circuit from the data sheet, the displacement as the
motional branch's voltage, the noise density and the rms in bands, with a table and a figure.  New items carry
the placeholders Eq. (Q1)-(Q3), Table Q1 and Figure Q1 and are inserted before "What would lower the noise";
renumber_for_position_noise.py numbers them.  Also adds the script and the data sheets to Section 8 and the
data sheet to the references.

Usage: python add_position_noise.py <note.md>
"""
import sys
from pathlib import Path

BLOCK = r"""**Position noise with a piezo stack.** A piezo stage moves by the voltage across its stack, so the output noise above becomes position noise, in proportion to the stack's stroke per volt and filtered by the stack's capacitance behind $R_S$. As a common low-voltage example, take Thorlabs' co-fired stack PC4QM (data sheet DOC-104739 Rev D, p. 1): a drive range of 0 to 150 V, a free stroke of 9.1 µm ± 15 % at 150 V, a capacitance $C_T$ = 650 nF ± 15 % and a dissipation factor below 2.0 %, both at 1 kHz and 1 V rms, a resonance at 115 kHz ± 10 % with 300 mΩ there (no load), an anti-resonance at 170 kHz, and a blocking force of 1000 N at 150 V. It is the current counterpart of the AE0505D08F of the same stroke and length, which Thorlabs discontinued on 7 May 2019 (product page, read on 19 November 2026). Reverse bias may damage it (p. 2), so design A drives it between 0 and +100 V; here it is biased at +50 V.

Near and below its resonance, the stack is the Butterworth–Van Dyke circuit of Eq. (102), and its four values follow from the data sheet. The anti-resonance lies at $f_a = f_r\sqrt{1 + C_m/C_0}$, the low-frequency capacitance is $C_0 + C_m$, the motional branch resonates at $f_r$, and at $f_r$ the stack's impedance is $R_m$ in parallel with $C_0$:

$$
\frac{C_m}{C_0} = \left(\frac{f_a}{f_r}\right)^2 - 1 , \qquad C_0 + C_m = C_T , \qquad L_m = \frac{1}{(2\pi f_r)^2 C_m} , \qquad |Z(f_r)| = \frac{R_m}{\sqrt{1 + (2\pi f_r C_0 R_m)^2}} .
\tag{Q1}
$$

With the data sheet's values, $C_m/C_0 = (170/115)^2 - 1$ = 1.185, so that $C_0$ = 297 nF and $C_m$ = 353 nF; then $L_m$ = 5.43 µH, $R_m$ = 0.30 Ω and $Q_m = 2\pi f_r L_m/R_m$ = 13.1. The stroke follows the charge on the motional branch, which at low frequency equals that of $C_m$ at the terminal voltage, so the displacement is

$$
x = d\,V_{C_m} ,
\tag{Q2}
$$

with $V_{C_m}$ the voltage across $C_m$, equal to the terminal voltage at DC, and $d$ the stroke per volt. The data sheet's 9.1 µm at 150 V gives $d$ = 60.7 nm/V on average over the full stroke. Noise moves the stack by picometres along a minor loop of its hysteresis, whose slope the data sheet does not give; its displacement curve (p. 2) leaves 150 V on the decreasing branch with a slope of about 30–37 nm/V, read by eye, which is closer to the small-signal value. The results below use 60.7 nm/V and scale in proportion to $d$.

Design A drives the stack through $R_S$ = 47 Ω, with 1.25 V at the input for +50.0 V at the output (`scripts/positioning_noise.py`). ngspice's noise analysis gives the white noise at $C_m$ with every generator, including $R_m$, whose thermal noise is the stack's own thermomechanical noise. The 1/f noise of Eq. (77) and the resistors' excess noise of Eq. (78), both referred to the input, reach $C_m$ through the simulated transfer $H(f) = V_{C_m}/V_{\mathrm{in}}$:

$$
S_x(f) = d^2\left[S_{\mathrm{w}}(f) + |H(f)|^2\,\frac{A_\gamma + C_{\mathrm{ex}}}{f}\right] ,
\tag{Q3}
$$

where $S_{\mathrm{w}}$ is ngspice's white density at $C_m$, $A_\gamma$ the coefficient of $1/f$ in the input-referred density for the slope $\gamma$ of Eq. (77), 5.07 × 10⁻¹⁴ V² for $\gamma$ = 1 and 3.44 × 10⁻¹³ V² for $\gamma$ = 1.83 (the 22.5 and 58.7 nV/√Hz at 100 Hz above), and $C_{\mathrm{ex}}$ = 2.9 × 10⁻¹⁶ V² the excess noise of the metal-film resistors with the output at 50 V.

The stack's capacitance and $R_S$ form a low-pass at $1/(2\pi R_S C_T)$ = 5.2 kHz, where $|H|$ falls from 39.98 to 28.3, so most of the wideband noise of Table 24 never reaches the stack. The white density at $C_m$ is 143 nV/√Hz below 1 kHz, 66 nV/√Hz at 10 kHz and 11 nV/√Hz at 100 kHz. Behind 47 Ω the stack is driven almost as by a current source well above the corner, so its mechanical resonance appears at the anti-resonance, 170 kHz, and not at 115 kHz (Figure Q1a). The displacement noise is 8.7 fm/√Hz white; with the 1/f noise it is 55–143 fm/√Hz at 100 Hz and 0.55–1.4 pm/√Hz at 1 Hz. Integrated from 1 Hz, it is 1.2–3.1 pm rms to 100 Hz, 1.5–3.8 pm to 1 kHz and 1.8–4.3 pm to 1 MHz, of which the white noise alone gives 0.27 pm to 1 kHz and 0.91 pm to 1 MHz (Table Q1, Figure Q1b). The transistors' 1/f noise therefore sets the position noise of a slow stage, just as it sets the voltage noise below the corners of 4–28 kHz above. The stack's own thermomechanical noise, through $R_m$, is 0.004 fm/√Hz, more than three orders of magnitude below the white noise, and the resistors' excess noise has less than 1 % of the transistors' 1/f power.

*Table Q1. Position noise of Thorlabs' PC4QM stack driven by design A at +50 V through $R_S$ = 47 Ω, from Eq. (Q3) with $d$ = 60.7 nm/V (`scripts/positioning_noise.py`): the rms voltage at $C_m$ and the rms displacement, integrated from 1 Hz, white only and with the transistors' 1/f noise for the two slopes of Eq. (77). With the small-signal slope of about 30–37 nm/V read off the data sheet's curve, the displacements scale by 0.49–0.61.*

| Band | Voltage at $C_m$, white | With 1/f, $\gamma$ = 1 | With 1/f, $\gamma$ = 1.83 | Displacement, white | With 1/f, $\gamma$ = 1 | With 1/f, $\gamma$ = 1.83 |
|---|---|---|---|---|---|---|
| 1 Hz to 100 Hz | 1.42 µV | 19.4 µV | 50.4 µV | 0.09 pm | 1.18 pm | 3.06 pm |
| 1 Hz to 1 kHz | 4.48 µV | 24.1 µV | 61.8 µV | 0.27 pm | 1.46 pm | 3.75 pm |
| 1 Hz to 10 kHz | 10.8 µV | 28.4 µV | 69.0 µV | 0.65 pm | 1.72 pm | 4.19 pm |
| 1 Hz to 1 MHz | 15.0 µV | 30.4 µV | 70.4 µV | 0.91 pm | 1.84 pm | 4.27 pm |

![Figure Q1](figures/fig32_positioning_noise.png)

*Figure Q1. Position noise of Thorlabs' PC4QM stack driven by design A at +50 V through $R_S$ = 47 Ω, with the data sheet's 60.7 nm/V (`scripts/positioning_noise.py`). (a) The displacement noise density from Eq. (Q3): ngspice's white noise at $C_m$ (dashed), the same with the transistors' 1/f noise for the two slopes of Eq. (77), and the stack's own thermomechanical noise through $R_m$ (dotted). The vertical line marks $1/(2\pi R_S C_T)$ = 5.2 kHz; the peak near 170 kHz is the stack's mechanical resonance with its terminals driven through 47 Ω. (b) The rms displacement integrated from 1 Hz up to the frequency on the axis.*

The amplifier alone thus moves a 9.1 µm stack by a few picometres rms, 2–5 × 10⁻⁷ of its stroke. A source at the input with a white density $e_{\mathrm{src}}$ adds $40\,e_{\mathrm{src}}\,d$ to the white floor; 10 nV/√Hz would add 24 fm/√Hz, nearly three times the amplifier's 8.7 fm/√Hz. In practice, therefore, the source that commands the stage, with its own 1/f noise, usually sets the floor, together with the ground and mains pickup of the wiring, which no model here includes.

"""

ANCHOR = "**What would lower the noise.**"
ROW_ANCHOR = "| `scripts/cable_stability.py`, `scripts/make_cable_stability_figure.py` |"
ROW_NEW = ("| `scripts/positioning_noise.py` | Section 5.16: position noise of Thorlabs' PC4QM stack driven by design A at "
           "+50 V: the stack's Butterworth–Van Dyke circuit from its data sheet (Eq. (Q1)), ngspice's white noise at the "
           "motional capacitance and the transfer to it, the 1/f and excess noise of the noise budget, Table Q1 and "
           "Figure Q1; results in `sim/results/positioning_noise.json` |\n")
REFS_OLD = ("| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/` |")
REFS_NEW = ("| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/`, `refs/piezo_actuators/` |")
REFS_TAIL_OLD = "and Kim et al.'s paper with the BNC adapters' capacitance |"
REFS_TAIL_NEW = ("and Kim et al.'s paper with the BNC adapters' capacitance; the PC4QM stack's data sheet of Section 5.16 "
                 "and KEMET's sheet of the AE0505D08DF stack |")
DS_ANCHOR = "- Cables of Section 5.18: Belden 8259"
DS_NEW = ("- Piezo stack of Section 5.16: Thorlabs PC4QM, co-fired stack, 150 V, 9.1 µm (DOC-104739 Rev D, 22 June 2026); "
          "the product page of the discontinued AE0505D08F (thorlabs.com, read on 19 November 2026).\n")


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, BLOCK + ANCHOR)
    k = s.index(ROW_ANCHOR)
    e = s.index("\n", k) + 1
    s = s[:e] + ROW_NEW + s[e:]
    for old, new in ((REFS_OLD, REFS_NEW), (REFS_TAIL_OLD, REFS_TAIL_NEW)):
        assert s.count(old) == 1, old[:50]
        s = s.replace(old, new)
    assert s.count(DS_ANCHOR) == 1
    s = s.replace(DS_ANCHOR, DS_NEW + DS_ANCHOR)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"inserted {len(BLOCK)} characters; script row, reference folders and data sheet added")


if __name__ == "__main__":
    main(sys.argv[1])
