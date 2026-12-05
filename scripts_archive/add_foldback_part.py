"""One-off edit of the note: Section 5.13 gains a part on a delayed fold-back limit (a passive network around a second
small limiter transistor per side that holds the current averaged over about 10 us under a line that falls with the
averaged collector-emitter voltage), with Figure Q1 (fig41_foldback, scripts/foldback_numbers.py); pointers in Section
5.4, in Section 2.1's paragraph on the protection with 10 ohm and in Section 7's item 10; a row in Section 8.  Written
with a placeholder figure number; renumber_for_foldback.py numbers it.

Usage: python add_foldback_part.py <note.md>
"""
import sys
from pathlib import Path

FIG28_ANCHOR = "*Figure 28. (a) The MJE15034's DC and 100 ms safe-operating lines"
PART = r"""

**A delayed fold-back limit.** The first option in the list above can be built from passive parts around one small transistor per side, like the limiter of Section 3.1, and it answers the objection of Section 5.4 that a fold-back cuts the current where a capacitive load needs it. A second limiter transistor, QF1 for the NPN half, takes current from the node like QL1 when the voltage at its base exceeds its base-emitter voltage, $V_{BE}$ ≈ 0.65 V. A resistor network sets that voltage from the output transistor's current, sensed across a resistor $R_F$, and from its collector-emitter voltage, through a resistor from the rail, and a capacitor low-passes both. With $R_a$ from the sense resistor to QF1's base, $R_b$ from the base to outi, $R_c$ from the base to the rail and $C_f$ from the base to outi, the base sits at $V_B = (\bar i R_F/R_a + \bar V_{CE}/R_c)/G$ above outi, where $G = 1/R_a + 1/R_b + 1/R_c$ and the bars denote averages over the network's time constant $\tau_f = C_f/G$. QF1 therefore holds the averaged current under the fold line $\bar I_f = (V_{BE} - k_V \bar V_{CE})/k_I$, with $k_I = R_F/(R_a G)$ and $k_V = 1/(R_c G)$, while QL1 keeps capping the instantaneous current at 0.9–1.2 A (`scripts/foldback_numbers.py`).

*Why the delay.* The specified load's high-voltage current pulses are short: the 2 MHz sine into 300 pF passes 0.30 A at 164 V for about 100 ns every 0.5 µs (Section 5.5), and the ±100 V step into 300 pF passes 0.66 A at 188 V for less than 0.1 µs. The faults last longer: a full-scale step into 100 nF holds the 1.2 A limit for 12 µs, one into 1 µF for 120 µs (Eq. (57)), and a short indefinitely. With $\tau_f$ = 10 µs, the 300 pF step raises the averaged current by only 0.66 A × 0.1 µs / 10 µs = 6.6 mA, and the 2 MHz ripple reaches QF1's base attenuated to 0.8 %. The fold therefore sees the specified drive only through its averages, where the objection of Section 5.4 does not arise.

*Where the fold line can lie.* Averaged, the specified drive sits at 120 V. Its averaged current is 120 mA for the class-B half-sines alone (Section 5.19) and 134 mA, or 148 mA when warm, with the idle current included, as the supervisor reads it at full power (16.1 W and 17.8 W at 120 V), that is 0.96 and 1.06 of the MJE15034's DC line there. A DC output held at a rail puts the idle current, 50 mA, at 220 V. The fold line must pass above both, which limits its slope $k_V/k_I$ to about 1 mA/V: a line through 0.16 A at 120 V, 8 % above the warm drive, and 0.06 A at 220 V, 20 % above the idle current, is $\bar I_f$ = 0.28 A − 1.00 mA/V × $\bar V_{CE}$ (Figure Q1). A steeper line would fold the idle current at a rail hold; with an idle current of 30 mA the slope could rise to 1.24 mA/V.

*What the fold achieves.* A short settles where its load line, $V_{CE} = V_{rail} - I(R_S + R_O)$, crosses the fold line: at 168 mA and 112 V, or 18.8 W, behind 47 Ω, and at 162 mA and 118 V, or 19.1 W, behind 10 Ω, instead of 69–75 W and 99–128 W. That is the dissipation of full power and about half of the 100 ms line, so the junction no longer races to 150 °C in milliseconds, and a slow protection such as the heat-sink thermostat of Section 5.19 has seconds to act. A full-scale step into a large capacitor holds the 1.2 A limit for only about $\tau_f$, at 162 V behind 47 Ω and at 207 V behind 10 Ω, a tenth of the 0.1 ms at which the sister parts of Table 21 show no second-breakdown limit, and then continues along the fold line at 118 mA or 73 mA. A step into 1 µF then takes 1.2–1.3 ms instead of 0.12–0.16 ms and runs at no more than 1.8 times the DC line once the fold has acted. Steps into 1 µF and 10 µF, which this section judged uncertain and probably destructive, thus become slow but far less stressed.

*What it cannot do.* The averages that let the fold pass the specified drive also tie the fold to that drive, the limitation that Section 5.19 found for its rule for second breakdown. The folded short lies next to the drive in Figure Q1, at 1.02–1.11 of the DC line with a 25 °C case and 1.19–1.30 with the 60 °C derating, so the fold makes a short survivable for seconds but not indefinitely with a warm case. The window between the warm drive and the fold line is 8 %. A threshold referenced to QF1's $V_{BE}$ falls by about 2 mV/K, and with the current term supplying 57 % of $V_{BE}$ at 120 V, about 13 K of warming of QF1 closes the window and folds the specified drive; QF1 must therefore sit away from the heat sink, or the network needs a temperature-compensated reference. The 1 Ω emitter resistor cannot serve as the sense either: the line needs $k_I = V_{BE}/\bar I_f(0)$ = 0.65 V / 0.28 A = 2.3 V/A, and a sense resistor gives at most its own value in volts per ampere. The network therefore needs a sense resistor of about 2.3 Ω or more, for example in series with $R_O$, which raises the stage's emitter resistance and would have to be checked against the bias and thermal design of Section 3.1, or a reference that lowers the threshold below $V_{BE}$. Finally, QF1 closes a second, slow loop through the node, whose stability needs the same check as the limiter's own loop (Section 7, item 13), and in an overload the fold distorts the output instead of switching it off.

On balance, the delayed fold-back is possible and worth building as an analog backstop beside the supervisor. It removes the millisecond race of a short and limits full-scale steps into large capacitors to about 10 µs at high voltage, which no timed shutdown can do, and with it a short behind 10 Ω dissipates the same 19 W as one behind 47 Ω. It does not replace the supervisor or the thermostat, because it cannot hold a short below the DC line with a warm case.

![Figure Q1](figures/fig41_foldback.png)

*Figure Q1. The NPN output transistor's averaged operating points against the MJE15034's DC and 100 ms lines (data sheet, Fig. 2, case at 25 °C), with the fold line of a delayed fold-back limit, $\bar I_f$ = 0.28 A − 1.00 mA/V × $\bar V_{CE}$ (`scripts/foldback_numbers.py`). The dash-dotted lines are the load lines of a short behind 47 Ω and behind 10 Ω (Eq. (53)); the open circles mark the short at the 0.9 A and 1.2 A limits, and the filled circles where it settles under the fold line. The squares mark the start of a full-scale step into a large capacitor at the 1.2 A limit (Eq. (57)), and the arrows the fold pulling it down after about 10 µs. The diamonds are the specified 2 MHz drive into 300 pF, averaged (cold and warm), and the triangles the idle current of 50 mA and 30 mA at a rail hold.*"""

S54_ANCHOR = "(Fleming, Rev. Sci. Instrum. 80, 104701 (2009), p. 104701-3)."
S54_ADD = (" A fold-back that acts on the current and voltage averaged over about 10 µs avoids this objection, within a "
           "narrow window (Section 5.13).")
S21_ANCHOR = "or the MOSFET pair, which has no second breakdown (Section 6.2)."
S21_ADD = " A delayed fold-back limit (Section 5.13) would hold a short behind either resistor at about 19 W."
ITEM10_ANCHOR = ("A series resistor of about 200 Ω would remove the short-circuit and large-capacitor risks without a "
                 "shutdown, at the cost of full swing at 2 MHz into 300 pF on ±120 V rails (Section 5.13).")
ITEM10_ADD = (" A delayed fold-back limit, a passive network around a second small limiter transistor per side, would "
              "add an analog backstop that holds a short at about 19 W and limits full-scale steps into large "
              "capacitors to about 10 µs at high voltage (Section 5.13). It needs a sense resistor of about 2.3 Ω, a "
              "threshold kept within 8 % over temperature and a check of its loop's stability, and it has not been "
              "simulated.")
ROW_ANCHOR = "| `scripts/low_rs_sim.py` |"
ROW = ("| `scripts/foldback_numbers.py` | Section 5.13, without simulation: a delayed fold-back limit, the fold line "
       "through the averaged operating points of the specified drive and of a rail hold, where shorts behind 47 Ω and "
       "10 Ω settle under it, full-scale steps into a large capacitor, the delay, the sense and the temperature window "
       "(Figure Q1); results in `sim/results/foldback_numbers.json` |\n")


def main(path):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    assert "\r\n" not in t and "Figure Q1" not in t
    for a in (FIG28_ANCHOR, S54_ANCHOR, S21_ANCHOR, ITEM10_ANCHOR, ROW_ANCHOR):
        assert t.count(a) == 1, (a[:50], t.count(a))
    i = t.index(FIG28_ANCHOR)
    j = t.index("\n", i)
    t = t[:j] + PART + t[j:]
    t = t.replace(S54_ANCHOR, S54_ANCHOR + S54_ADD)
    t = t.replace(S21_ANCHOR, S21_ANCHOR + S21_ADD)
    t = t.replace(ITEM10_ANCHOR, ITEM10_ANCHOR + ITEM10_ADD)
    i = t.index(ROW_ANCHOR)
    j = t.index("\n", i) + 1
    t = t[:j] + ROW + t[j:]
    p.write_text(t, encoding="utf-8", newline="\n")
    print("done; Figure Q1 x", t.count("Figure Q1"))


if __name__ == "__main__":
    main(sys.argv[1])
