"""One-off edit: Sections 3.2 and 3.5 of the note after the re-run with the clamp across the
drivers' link (logs sim/runs/rerun_logs/08_value_rationale, 09/10_node_impedance,
11_pole_budget, 12_pole_plan).  Every replacement must match exactly once.

Usage: python update_section3_poles_after_clamp.py <note.md>
"""
import sys
from pathlib import Path

R = [
    # Section 3.2: the node capacitance from the slewing current (08_value_rationale)
    ("node bp rises at 2283 V/µs while Q9 carries 32.4 mA",
     "node bp rises at 2278 V/µs while Q9 carries 32.4 mA"),
    ("$C_{\\mathrm{node}}$ = 32.2 mA / 2283 V/µs = 14.1 pF",
     "$C_{\\mathrm{node}}$ = 32.2 mA / 2278 V/µs = 14.1 pF"),
    ("the same ratio has a median of 14.2 pF", "the same ratio has a median of 14.3 pF"),
    ("4.0 mA / 2283 V/µs = 1.77 pF", "4.0 mA / 2278 V/µs = 1.77 pF"),
    # Section 3.5: the dominant pole (09_node_impedance_A, 11_pole_budget)
    ("the simulation gives 2.22 MΩ at 1 kHz.", "the simulation gives 1.75 MΩ at 1 kHz."),
    ("With 2.22 MΩ and 13.4 pF, $f_d$ = 5.3 kHz, and the simulated loop gain's phase passes −45° at 5.5 kHz. "
     "With the simulated transconductance of 25.5 mS, $T_0$ = 25.5 mS × 2.22 MΩ / 40 = 1416, or 63.0 dB, "
     "which is the simulated value.",
     "With 1.75 MΩ and 13.4 pF, $f_d$ = 6.8 kHz, and the simulated loop gain's phase passes −45° at 6.9 kHz. "
     "With the simulated transconductance of 25.5 mS, $T_0$ = 25.5 mS × 1.75 MΩ / 40 = 1116, or 61.0 dB, "
     "against 60.9 dB simulated."),
    # the front end's poles (12_pole_plan)
    ("Q11, with 260.5 mS / (2π × 286.5 pF) = 145 MHz", "Q11, with 260.4 mS / (2π × 286.5 pF) = 145 MHz"),
    ("= 4.12° + 2.86° + 3.00° + 3.16° = 13.1°", "= 4.11° + 2.85° + 3.00° + 3.16° = 13.1°"),
    # the output stage's pole at the node
    ("Here $f_{T,\\mathrm{drv}}$ = 153 MHz is the drivers' transition frequency at the operating point "
     "(155 MHz for Q13 and 150 MHz for Q14)",
     "Here $f_{T,\\mathrm{drv}}$ = 153.7 MHz is the drivers' mean transition frequency at the operating point "
     "(156.1 MHz for Q13 and 151.3 MHz for Q14)"),
    ("With $f_{T,\\mathrm{out}}$ = 60.7 MHz (59.5 and 61.8 MHz) and $R_S$ = 47 Ω, the reflected term is at most "
     "55.8 pF, so $C_{\\mathrm{eq}}$ is 62.5 pF without load, 83.8 pF with 300 pF, 100.1 pF with 1 nF and "
     "115.7 pF with 10 nF.",
     "With $f_{T,\\mathrm{out}}$ = 60.5 MHz (59.3 and 61.6 MHz) and $R_S$ = 47 Ω, the reflected term is at most "
     "56.0 pF, so $C_{\\mathrm{eq}}$ is 62.5 pF without load, 83.9 pF with 300 pF, 100.2 pF with 1 nF and "
     "115.9 pF with 10 nF."),
    ("153 MHz × 13.4/62.5 = 32.9 MHz without load, and 153 MHz × 13.4/115.7 = 17.8 MHz with 10 nF.",
     "153.7 MHz × 13.43/62.45 = 33.1 MHz without load, and 153.7 MHz × 13.43/115.9 = 17.8 MHz with 10 nF."),
    ("against −8.1 kΩ and −4.4 kΩ from Eq. (25)", "against −8.2 kΩ and −4.4 kΩ from Eq. (25)"),
    ("13.0° without load and 22.1° with 10 nF (Table E)", "12.9° without load and 22.1° with 10 nF (Table E)"),
    # Table E
    ("| none | 62.5 pF | 32.9 MHz | 7.59 MHz | 13.1° | 13.0° | 63.9° | 7.24 MHz | 60.9° |",
     "| none | 62.5 pF | 33.1 MHz | 7.59 MHz | 13.1° | 12.9° | 64.0° | 7.24 MHz | 61.0° |"),
    ("| 300 pF | 83.8 pF | 24.5 MHz | 7.46 MHz | 12.9° | 16.9° | 60.2° | 7.24 MHz | 55.0° |",
     "| 300 pF | 83.9 pF | 24.6 MHz | 7.46 MHz | 12.9° | 16.9° | 60.3° | 7.24 MHz | 55.2° |"),
    ("| 1 nF | 100.1 pF | 20.5 MHz | 7.35 MHz | 12.7° | 19.7° | 57.6° | 6.92 MHz | 52.9° |",
     "| 1 nF | 100.2 pF | 20.6 MHz | 7.35 MHz | 12.7° | 19.6° | 57.7° | 6.92 MHz | 53.1° |"),
    ("| 10 nF | 115.7 pF | 17.8 MHz | 7.23 MHz | 12.5° | 22.1° | 55.4° | 6.61 MHz | 55.4° |",
     "| 10 nF | 115.9 pF | 17.8 MHz | 7.23 MHz | 12.5° | 22.1° | 55.5° | 6.61 MHz | 55.6° |"),
    ("from 64° to 55° in the analysis and from 61° to 53–55° in the simulation",
     "from 64.0° to 55.5° in the analysis and from 61.0° to 53.1–55.6° in the simulation"),
    # the compensation trade-off and Table F
    ("$f_{os}$ falls to 18.2 MHz without load and 9.8 MHz with 10 nF",
     "$f_{os}$ falls to 18.3 MHz without load and 9.9 MHz with 10 nF"),
    ("but the slew rate would fall to 1580 V/µs", "but the slew rate would fall to 1570 V/µs"),
    ("The slew rate is the simulated 2283 V/µs at 3 pF scaled by $1/C_{\\mathrm{node}}$ (Eq. 16), and $|T|$ at "
     "2 MHz is without load. At 3 pF the simulation gives margins of 60.9° and 55.4°, "
     "$|T(2\\ \\mathrm{MHz})|$ = 3.6 and 2250–2280 V/µs.*",
     "The slew rate is node bp's simulated 2278 V/µs at 3 pF (Section 3.2) scaled by $1/C_{\\mathrm{node}}$ "
     "(Eq. 16), and $|T|$ at 2 MHz is without load. At 3 pF the simulation gives margins of 61.0° and 55.6°, "
     "$|T(2\\ \\mathrm{MHz})|$ = 3.6 and an output slew rate of 2250–2270 V/µs without load.*"),
    ("| 0 | 7.4 pF | 14.2 MHz | 11.7 / 9.9 MHz | 18.2 / 9.8 MHz | 37° / 28° | 7.0 | 4130 V/µs |",
     "| 0 | 7.4 pF | 14.2 MHz | 11.7 / 9.9 MHz | 18.3 / 9.9 MHz | 37° / 28° | 7.0 | 4120 V/µs |"),
    ("| 1.5 pF | 10.4 pF | 10.1 MHz | 9.4 / 8.5 MHz | 25.5 / 13.8 MHz | 54° / 44° | 5.0 | 2940 V/µs |",
     "| 1.5 pF | 10.4 pF | 10.1 MHz | 9.4 / 8.5 MHz | 25.7 / 13.8 MHz | 54° / 44° | 5.0 | 2930 V/µs |"),
    ("| 3 pF | 13.4 pF | 7.8 MHz | 7.6 / 7.2 MHz | 32.9 / 17.8 MHz | 64° / 55° | 3.9 | 2280 V/µs |",
     "| 3 pF | 13.4 pF | 7.8 MHz | 7.6 / 7.2 MHz | 33.1 / 17.8 MHz | 64° / 55° | 3.9 | 2280 V/µs |"),
    ("| 4.5 pF | 16.4 pF | 6.4 MHz | 6.3 / 6.1 MHz | 40.2 / 21.7 MHz | 70° / 64° | 3.2 | 1870 V/µs |",
     "| 4.5 pF | 16.4 pF | 6.4 MHz | 6.3 / 6.2 MHz | 40.4 / 21.8 MHz | 70° / 64° | 3.2 | 1860 V/µs |"),
    ("| 6 pF | 19.4 pF | 5.4 MHz | 5.4 / 5.3 MHz | 47.6 / 25.7 MHz | 74° / 69° | 2.7 | 1580 V/µs |",
     "| 6 pF | 19.4 pF | 5.4 MHz | 5.4 / 5.3 MHz | 47.8 / 25.8 MHz | 74° / 69° | 2.7 | 1570 V/µs |"),
    # design B (10_node_impedance_B, 11_pole_budget)
    ("The node's resistance is 0.84 MΩ, so by Eq. (23) the dominant pole is at 16 kHz and the loop gain at DC "
     "is 0.84 MΩ / 1680 Ω = 498, or 53.9 dB (53.8 dB simulated).",
     "The node's resistance is 0.76 MΩ, so by Eq. (23) the dominant pole is at 18 kHz and the loop gain at DC "
     "is 0.76 MΩ / 1680 Ω = 452, or 53.1 dB (52.9 dB simulated)."),
    ("$f_{os}$ = 153 MHz × 11.7/62.5 = 28.7 MHz without load and 15.5 MHz with 10 nF",
     "$f_{os}$ = 153.7 MHz × 11.74/62.45 = 28.9 MHz without load and 15.6 MHz with 10 nF"),
    ("and the simulated margin is 62.9°, 53.5° and 55.7°", "and the simulated margin is 63.1°, 53.8° and 56.0°"),
]


def main(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    assert "\r" not in text
    for old, new in R:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{n} matches for: {old[:90]}")
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(R)} replacements applied")


if __name__ == "__main__":
    main(sys.argv[1])
