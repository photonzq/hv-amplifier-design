"""One-off edit of the note: Section 5.19's paragraph on a DC output held near a rail becomes a part on that case
and on an idle current of 30 mA (scripts/idle_current_numbers.py, no simulation), with a figure (Figure Q1) and a
table (Table Q1); the hold's ratio to the MJE15034's DC line now uses the line as digitised for Figure 27 (36 mA at
220 V, 1.39 times at 50 mA) instead of an extrapolation (31 mA, 1.64 times), and the short with an 8 V command sits
at 1.03 of the line; Section 3.1 gains a pointer to the part; Section 7's item 10 and Section 8 follow.
renumber_for_idle_current.py numbers the placeholders.

Usage: python add_idle_current_part.py <note.md>
"""
import sys
from pathlib import Path

OLD_SHORT = ("while a short with an 8 V command sits at 170 mA and 112 V, 1.02 of it.")
NEW_SHORT = ("while a short with an 8 V command sits at 170 mA and 112 V, 1.03 of it.")

OLD_HOLD_START = "The rule also shows a case that the earlier sections did not treat: a DC output near either rail."
OLD_HOLD_END = "would each remove this case (Section 7).\n"

NEW_HOLD = r"""**A DC output near a rail, and an idle current of 30 mA.** The rule also shows a case that the earlier sections did not treat: a DC output held near either rail. With the output at +100 V, as a stack may be held for hours, the PNP output transistor carries the idle current at $V_{CE}$ = 220 V, and the PNP driver carries its standing current at about the same voltage. In the hold the two output transistors dissipate together what they dissipate at idle, because their collector-emitter voltages always add up to the 240 V between the rails, and the bias, which depends on the sum of their base-emitter voltages, keeps the idle current where the trim set it. At 50 mA the PNP dissipates 11 W, and the MJE15034's DC line, as digitised for Figure 27 (data sheet, Fig. 2, case at 25 °C), allows 35.8 mA at 220 V. The idle current is therefore 1.39 times the line, or 1.62 times with the derating to 0.86 for a 60 °C case (Section 5.13). An idle current of 30 mA brings the point under the line: 0.84 of it at 220 V with the case at 25 °C and 0.97 with the 60 °C derating, and at the clipping level of 113 V, 233 V across the transistor, 0.96 and 1.11 (Figure Q1, Table Q1). A margin with a warm case at the clipping level would need about 25 mA.

![Figure Q1](figures/fig39_dc_hold_soa.png)

*Figure Q1. The opposite output transistor's operating point when the output is held at +50 V, +100 V and +113 V, that is with 170 V, 220 V and 233 V across it, for idle currents of 50 mA and 30 mA, against the MJE15034's DC line (data sheet, Fig. 2, case at 25 °C, as digitised for Figure 27) and that line derated by 0.86 for a 60 °C case (`scripts/idle_current_numbers.py`).*

The lower idle current costs little elsewhere (Table Q1, `scripts/idle_current_numbers.py`, no simulation). The output transistors' $f_T$ at the operating point, computed from onsemi's model cards as $g_m/[2\pi(C_\pi + C_\mu)]$ in the way that gives Section 3.5's 59.3 MHz and 61.6 MHz at 50 mA, falls to 43.6 MHz and 47.5 MHz at 30 mA, because the emitter junction's depletion capacitance, some 3 nF, dominates $C_\pi$ at these currents. By Eqs. (35) and (36), the reflected capacitance rises from 56.0 pF to 74.3 pF, and the output stage's lag at the crossover grows by 1.4° with 300 pF, 2.3° with 1 nF and 3.0° with 10 nF; without load it does not change. The pair's output resistance at idle, $(V_T/I_q + R_O)/2$, rises from 0.76 Ω to 0.93 Ω, closer to the $R_O + V_T/I$ = 1.07 Ω of one conducting half at 0.38 A, so the output resistance varies less through the crossover; the two become equal at $I_q = V_T/R_O$ = 26 mA. The distortion at 2 MHz, which rests on the cancellation of Section 5.10, must be simulated again. The bias becomes more sensitive to the trim, 13.8 % of the idle current per 1 % of $R_{B1}$ by Eqs. (8) and (9) instead of 10.1 %, with $R_{B1}$ near 2624 Ω in design A; the thermal loop gain of Eq. (10) falls from 0.47 to 0.39; and the 144 mV of self-heating that Section 3.1 expects after sustained full power raises the crossover current from 30 mA to about 77 mA, against 50 mA to about 103 mA. Each output transistor dissipates 3.6 W at idle instead of 6.0 W, which also lowers the supervisor's reading at full power.

*Table Q1. The output pair's idle current of 50 mA against 30 mA (`scripts/idle_current_numbers.py`: onsemi's model cards, Eqs. (8)–(10) and (34)–(36), and the MJE15034's DC line as digitised for Figure 27; no simulation). The lag is the change at the crossover with respect to 50 mA.*

| Quantity | 50 mA | 30 mA |
|---|---|---|
| $f_T$ of MJE15034 and MJE15035 at the operating point | 59.3 MHz and 61.6 MHz | 43.6 MHz and 47.5 MHz |
| Reflected capacitance, $1/(2\pi f_{T,\mathrm{out}} R_S)$ | 56.0 pF | 74.3 pF |
| Output stage's lag at the crossover, with 300 pF, 1 nF and 10 nF | — | +1.4°, +2.3° and +3.0° |
| Output resistance at idle (one half at 0.38 A: 1.07 Ω) | 0.76 Ω | 0.93 Ω |
| Idle current per 1 % of $R_{B1}$ | 10.1 % | 13.8 % |
| $R_{B1}$ in design A | 2742 Ω | about 2624 Ω |
| Thermal loop gain, Eq. (10) | 0.47 | 0.39 |
| Crossover current after sustained full power | about 103 mA | about 77 mA |
| Dissipation per output transistor at idle | 6.0 W | 3.6 W |
| Output held at +50 V: current over the DC line, case at 25 °C and 60 °C | 0.78 and 0.90 | 0.47 and 0.54 |
| Output held at +100 V | 1.39 and 1.62 | 0.84 and 0.97 |
| Output held at +113 V | 1.60 and 1.86 | 0.96 and 1.11 |

The drivers do not benefit. Their standing current of 24.5 mA (Eq. (9)) is set by the charge that the link must carry at 2 MHz (Eq. (13)), not by the idle current, and in the hold at +100 V the PNP driver dissipates 220 V × 24.5 mA = 5.4 W, which puts its junction 96 K above its case at the 17.9 K/W of Section 3.1: 146 °C with a 50 °C case and 156 °C with a 60 °C case. Besides the lower idle current, a sustained hold near a rail therefore needs a heat sink that keeps the drivers' cases below about 50 °C, a standing current that falls while the 2 MHz drive is not needed, or, for unipolar stacks, a negative rail closer to ground, which keeps every transistor's voltage near 120 V. The MOSFET pair would remove the output pair's second breakdown but not the drivers' heat (Section 7).
"""

S31_ANCHOR = "In the simulations, its value was found by bisection for 50 mA in each design."
S31_NEW = ("In the simulations, its value was found by bisection for 50 mA in each design. Section 5.19 considers 30 mA, "
           "which keeps a DC output held at +100 V within the output transistors' DC safe operating area up to a 60 °C "
           "case.")

OLD_ITEM10 = ("A DC output near either rail puts the opposite transistor at about 220 V with the 50 mA idle current, 1.64 "
              "times the extrapolated DC line, which calls for a lower idle current, a bias that falls near the rails, "
              "the MOSFET pair or, for unipolar stacks, a negative rail closer to ground.")
NEW_ITEM10 = ("A DC output held near either rail puts the opposite output transistor at about 220 V with the idle current, "
              "1.39 times the DC line at 50 mA and 0.84 of it at 30 mA (0.97 with a 60 °C case), and the opposite driver "
              "at 5.4 W, which a 60 °C case cannot carry (Section 5.19). The idle current of 30 mA, and for the drivers a "
              "case below about 50 °C, a standing current that falls without the 2 MHz drive or, for unipolar stacks, a "
              "negative rail closer to ground, remain to be chosen and simulated.")

ROW_ANCHOR = "| `scripts/flow_supervisor.py`, `scripts/flow_style.py` |"
ROW_NEW = ("| `scripts/idle_current_numbers.py` | Section 5.19: the output pair at 50 mA and 30 mA idle without "
           "simulation: $f_T$ from the model cards, the output stage's lag (Eqs. (34)–(36)), the output resistance, the "
           "trim, the thermal loop gain and the warm crossover current, and a DC output held near a rail against the DC "
           "line (Table Q1, Figure Q1); results in `sim/results/idle_current_numbers.json` |\n")


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert "\r\n" not in s
    for old, new in ((OLD_SHORT, NEW_SHORT), (S31_ANCHOR, S31_NEW), (OLD_ITEM10, NEW_ITEM10)):
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    a = s.index(OLD_HOLD_START)
    assert s.count(OLD_HOLD_START) == 1
    b = s.index(OLD_HOLD_END, a) + len(OLD_HOLD_END)
    s = s[:a] + NEW_HOLD + s[b:]
    k = s.index(ROW_ANCHOR)
    e = s.index("\n", k) + 1
    s = s[:e] + ROW_NEW + s[e:]
    p.write_text(s, encoding="utf-8", newline="\n")
    print("hold part replaced; Section 3.1 pointer, item 10 and the Section 8 row updated")


if __name__ == "__main__":
    main(sys.argv[1])
