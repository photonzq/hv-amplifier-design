"""One-off edit of Section 5.16's position noise: explain why noise sees a smaller stroke per volt than the full
stroke (the Rayleigh law of Bassiri-Gharb, Trolier-McKinstry and Damjanovic, J. Appl. Phys. 110, 124104 (2011),
Eq. (2), quoted as printed and then carried over to displacement against voltage), correct the bracket of the
small-signal coefficient from the data sheet's two reversal points (about 33 nm/V at 150 V, about 60 nm/V at 0 V,
so 0.54-1.0 times the results with 60.7 nm/V), and update Table 26's caption, the closing sentence, Figure 32's
caption, the references (with DOI and other links) and the reference-folder row.  The new equation carries the
placeholder Eq. (Q1); renumber_for_rayleigh.py numbers it.  The paper's own Eq. (2) is written "their Eq. (2)" in the
text and "its Eq. (2)" in the reference, so that the build leaves it as text instead of linking the note's Eq. (2).

Usage: python add_rayleigh_explanation.py <note.md>
"""
import sys
from pathlib import Path

OLD_PARA = ("The data sheet's 9.1 µm at 150 V gives $d$ = 60.7 nm/V on average over the full stroke. Noise moves the stack by "
            "picometres along a minor loop of its hysteresis, whose slope the data sheet does not give; its displacement curve "
            "(p. 2) leaves 150 V on the decreasing branch with a slope of about 30–37 nm/V, read by eye, which is closer to the "
            "small-signal value. The results below use 60.7 nm/V in Eq. (81) and scale in proportion to $d$.")

NEW_PARA = r"""The data sheet's 9.1 µm at 150 V gives $d$ = 60.7 nm/V on average over the full stroke. Noise, however, moves the stack by picometres around its bias, and for such small excursions the stroke per volt is smaller. The strain of a ferroelectric ceramic has a reversible part, from the lattice and from domain walls that move within their pinning sites, and an irreversible part, from walls that jump between pinning sites, which causes the hysteresis. Below the coercive field the Rayleigh law describes both. Bassiri-Gharb, Trolier-McKinstry and Damjanovic write it for the strain $S$ under a field $E_{ac} = E_0\sin(\omega t)$ as their Eq. (2) (N. Bassiri-Gharb, S. Trolier-McKinstry and D. Damjanovic, J. Appl. Phys. 110, 124104 (2011), p. 124104-1, https://doi.org/10.1063/1.3665410)

$$
S(E_{ac}) = \left(d_{init} + \alpha_d E_0\right)E_{ac} \pm \frac{\alpha_d}{2}\left(E_0^2 - E_{ac}^2\right) \quad \text{and} \quad d(E_0) = d_{init} + \alpha_d E_0 ,
\tag{Q1}
$$

with the sign + for a descending and − for an ascending field. The reversible coefficient $d_{init}$ is the sum of the lattice's contribution and that of the walls' reversible motion, and the irreversible coefficient $\alpha_d$ stems mostly from the walls' irreversible, hysteretic motion (p. 124104-1); the same paper reports that the strain nonlinearity of PZT ceramics follows the Rayleigh law (p. 124104-4, citing its ref. 9). In a stack, the displacement is the strain times the stack's length $L$, and the field is the voltage over one layer's thickness $t$, so Eq. (Q1) holds for $x$ against $V$ once $d_{init}$ is multiplied by $L/t$ and $\alpha_d$ by $L/t^2$. Along a branch, Eq. (Q1) has the slope $d_{init} + \alpha_d E_0 \mp \alpha_d E_{ac}$, which is $d_{init}$ just after each reversal, where $E_{ac} = \pm E_0$, whereas the average slope over the loop is $d(E_0) = d_{init} + \alpha_d E_0$. A full stroke is a large loop, whose average includes the irreversible part. Noise traces a minor loop around the bias with $E_0 \to 0$, and its stroke per volt is the reversible coefficient alone.

The data sheet's curve (p. 2) is the steady loop between 0 and 150 V and holds two reversals. Read by eye, it leaves 150 V on the decreasing branch at about 30–37 nm/V, close to the slope with which it arrives there, and it leaves 0 V on the increasing branch at about 60 nm/V, after arriving there at about 97 nm/V. The reversible coefficient is therefore about 33 nm/V at 150 V and about 60 nm/V at 0 V: it falls with the bias, and the irreversible part shows mainly at low voltage. At the +50 V used here it lies between the two, if it falls steadily with the bias. The results below use 60.7 nm/V in Eq. (81) and scale in proportion to $d$, so they are upper estimates, and the true values lie between 0.54 and 1.0 times them."""

EDITS = [
    (OLD_PARA, NEW_PARA),
    ("With the small-signal slope of about 30–37 nm/V read off the data sheet's curve, the displacements scale by 0.49–0.61.*",
     "The displacements are upper estimates: at the +50 V bias the small-signal slope lies between the data sheet's reversal "
     "slopes of about 33 and 60 nm/V (Eq. (Q1)), which puts the true values at 0.54 to 1.0 times these.*"),
    ("The amplifier alone thus moves a 9.1 µm stack by a few picometres rms, 2–5 × 10⁻⁷ of its stroke.",
     "The amplifier alone thus moves a 9.1 µm stack by 1.0–4.3 pm rms between 1 Hz and 1 MHz, 1–5 × 10⁻⁷ of its stroke, "
     "depending on the slope of the 1/f noise and on the small-signal coefficient."),
    ("with the data sheet's 60.7 nm/V (`scripts/positioning_noise.py`)",
     "with the data sheet's 60.7 nm/V, an upper estimate of the small-signal coefficient (Eq. (Q1)) "
     "(`scripts/positioning_noise.py`)"),
    ("method for resistive and capacitive contacts\", arXiv:1108.5006 (2011) (the capacitance",
     "method for resistive and capacitive contacts\", arXiv:1108.5006 (2011), https://arxiv.org/abs/1108.5006 (the capacitance"),
    ("1 m of coaxial cable, p. 4 and the captions of Figs. 4 and 5).\n",
     "1 m of coaxial cable, p. 4 and the captions of Figs. 4 and 5).\n"
     "- N. Bassiri-Gharb, S. Trolier-McKinstry and D. Damjanovic, \"Strain-modulated piezoelectric and electrostrictive "
     "nonlinearity in ferroelectric thin films without active ferroelastic domain walls\", J. Appl. Phys. 110, 124104 "
     "(2011), https://doi.org/10.1063/1.3665410 (the Rayleigh law for strain, its Eq. (2) on p. 124104-1; PZT ceramics, "
     "p. 124104-4).\n"),
    ("- Piezo stack of Section 5.16: Thorlabs PC4QM, co-fired stack, 150 V, 9.1 µm (DOC-104739 Rev D, 22 June 2026); "
     "the product page of the discontinued AE0505D08F (thorlabs.com, read on 19 November 2026).",
     "- Piezo stack of Section 5.16: Thorlabs PC4QM, co-fired stack, 150 V, 9.1 µm (DOC-104739 Rev D, 22 June 2026, "
     "https://media.thorlabs.com/globalassets/items/p/pc/pc4/pc4qm/doc-104739.pdf); the product page of the "
     "discontinued AE0505D08F (https://www.thorlabs.com/item/AE0505D08F, read on 19 November 2026)."),
    ("| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/`, `refs/piezo_actuators/` |",
     "| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/`, `refs/piezo_actuators/`, `refs/piezo_rayleigh/` |"),
    ("the PC4QM stack's data sheet of Section 5.16 and KEMET's sheet of the AE0505D08DF stack |",
     "the PC4QM stack's data sheet of Section 5.16, KEMET's sheet of the AE0505D08DF stack, and Bassiri-Gharb et al.'s "
     "paper with the Rayleigh law |"),
]


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    for old, new in EDITS:
        assert s.count(old) == 1, old[:70]
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{len(EDITS)} edits applied")


if __name__ == "__main__":
    main(sys.argv[1])
