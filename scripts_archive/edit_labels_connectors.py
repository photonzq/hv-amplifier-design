"""One-off edit of the note's Section 5.18: say where R_S sits in every general-load case (text, Table 38's
header and rows, Figure 39's caption, matching the figure's unified legend), and add a paragraph on connectors
and adapters (Eq. (90) per centimetre of 50 ohm PTFE line, and the BNC adapters measured by Kim et al.,
arXiv:1108.5006) before the analysis of the unterminated cable.

Usage: python edit_labels_connectors.py <note.md>
"""
import sys
from pathlib import Path

EDITS = [
    ("Figure 38 shows the circuit and the three loads compared here, on RG-62 and at 2 MHz unless stated: (a) the "
     "300 pF of the rest of the note; (b) a series termination at the load, $R_T$ = 93 Ω in series with 300 pF; and "
     "(c) a piezo.",
     "Figure 38 shows the circuit and the three loads compared here, on RG-62 and at 2 MHz unless stated: (a) the "
     "300 pF of the rest of the note; (b) a series termination at the load, $R_T$ = 93 Ω in series with 300 pF; and "
     "(c) a piezo. In every case $R_S$ sits at the amplifier's end of the cable, between outi and the cable, and the "
     "load at its far end. A case called unterminated keeps $R_S$ = 47 Ω there and adds nothing at the load's end, "
     "and a series termination at the source raises $R_S$ to 93 Ω."),
    ("| Load and cable | $R_S$ | Crossover | Phase margin |",
     "| Load at the far end, cable | $R_S$ at the amplifier | Crossover | Phase margin |"),
    ("| 93 Ω + 300 pF, 5 m |", "| 93 Ω in series with 300 pF, 5 m |"),
    ("| 93 Ω + 300 pF, 24.4 m |", "| 93 Ω in series with 300 pF, 24.4 m |"),
    ("needs more than 0.9 A behind $R_S$ = 47 Ω (Eq. (99)); dashed outline: the same behind 93 Ω.",
     "needs more than 0.9 A with $R_S$ = 47 Ω at the amplifier (Eq. (99)); dashed outline: the same with "
     "$R_S$ = 93 Ω at the amplifier."),
    ("The piezo coincides with 300 pF unterminated except at its resonance, and the dotted curve is 300 pF without "
     "cable.*",
     "The piezo coincides with 300 pF behind $R_S$ = 47 Ω except at its resonance, and the dotted curve is 300 pF "
     "without cable. Panels (b)–(d) share the legend below them: each case names $R_S$, at the amplifier's end of the "
     "cable, and the load at its far end.*"),
    ("- N. Ari and D. V. Giri, \"Review of characteristic impedance of two conductor transmission lines\", Sensor and "
     "Simulation Note 301 (22 May 1987).\n",
     "- N. Ari and D. V. Giri, \"Review of characteristic impedance of two conductor transmission lines\", Sensor and "
     "Simulation Note 301 (22 May 1987).\n"
     "- B. S. Kim, W. Zhou, Y. D. Shah, C. Zhou, N. Işık and M. Grayson, \"Generalized four-point characterization "
     "method for resistive and capacitive contacts\", arXiv:1108.5006 (2011) (the capacitance of BNC adapters and of "
     "1 m of coaxial cable, p. 4 and the captions of Figs. 4 and 5).\n"),
    ("| `refs/commercial_amplifiers/`, `refs/cables/` | the commercial amplifiers' documents of Section 5.18, listed "
     "with their sources in `refs/commercial_amplifiers/README.md`, and the cable data sheets, Ari and Giri's note, "
     "Storer and King's paper (in the scanned issue of Proc. IRE) and Ianconescu and Vulfin's paper |",
     "| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/` | the commercial amplifiers' documents of "
     "Section 5.18, listed with their sources in `refs/commercial_amplifiers/README.md`, the cable data sheets, Ari and "
     "Giri's note, Storer and King's paper (in the scanned issue of Proc. IRE) and Ianconescu and Vulfin's paper, and "
     "Kim et al.'s paper with the BNC adapters' capacitance |"),
]

CONNECTORS = r"""**Connectors and adapters.** A coaxial connector or adapter is a short piece of line of nearly its own impedance, a few centimetres long against wavelengths of 20 m and more in this band, so it acts as a small capacitance with a small series inductance. Eq. (90) gives its capacitance as $\ell/(vZ_0)$ and its inductance as $\ell Z_0/v$. For a 50 Ω section filled with PTFE ($\varepsilon_r$ = 2.07, so that $v = c/\sqrt{\varepsilon_r}$ = 0.695 $c$), that is 0.96 pF and 2.4 nH per centimetre of length. Measured values agree. Kim et al. fitted a BNC barrel with two male ends as 2 pF, a BNC tee with one male and two female ends as 3 pF, a tee with three male ends as 7 pF, and 1 m of their coaxial cable as 98 pF (B. S. Kim et al., arXiv:1108.5006, p. 4 and the captions of Figs. 4 and 5, fitted between 1 Hz and 10 kHz, p. 3). A connector or adapter at either end of the cable thus adds 1–7 pF, at most 2.3 % of the 300 pF and the capacitance of up to 7 cm of RG-58. Its inductance, below 20 nH even for the 7 pF tee taken as 50 Ω line, has at most about 1 Ω of reactance at 10 MHz, against the 47 Ω of $R_S$. The connectors therefore change none of the results of this section, whereas the cable does: every metre of RG-58 adds 101 pF, every metre of RG-62 44 pF, and the cable's length sets the resonances and the overload of Eqs. (96)–(99). Bare wire leads are different, because what matters there is their inductance. From Eq. (106), a pair of wires has $L' = Z_c/c$ = 0.8–1.2 µH per metre for spacings of 4–10 times the wire diameter, so 10 cm of such leads to the piezo resonates with 300 pF at 26–32 MHz, above the amplifier's band but close enough to keep them as short as the connectors.

"""

ANCHOR = "**A long cable left unterminated.**"


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    for old, new in EDITS:
        assert s.count(old) == 1, old[:70]
        s = s.replace(old, new)
    assert s.count(ANCHOR) == 1
    s = s.replace(ANCHOR, CONNECTORS + ANCHOR)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{len(EDITS)} label edits and the connectors paragraph applied")


if __name__ == "__main__":
    main(sys.argv[1])
