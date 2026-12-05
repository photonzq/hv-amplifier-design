"""One-off edit of the note: Section 5.10's numbers after design C was re-run with design A's
current limiter fitted (it had been left out of design C's defaults), and Figure 1's caption
extended with design C's RB1 values.  Each replacement must match exactly once; nothing is
written otherwise.

Usage: python update_section510_limiter_runs.py ../HV_piezo_amplifier.md
"""
import sys

REPLACEMENTS = [
    ("in phase margin (56–63°)", "in phase margin (55–63°)"),
    ("the simulation gives 4310–4370 V/µs without load", "the simulation gives 4300–4370 V/µs without load"),
    ("which leaves it 4–6° below C2", "which leaves it 5–6° below C2"),
    ("| Phase margin, 0 pF to 10 nF | 53–61° | 50–57° | 56–63° |", "| Phase margin, 0 pF to 10 nF | 53–61° | 50–57° | 55–63° |"),
    ("| 4310–4370 / 3560–3850 V/µs | 2740–2750 / 2580–2720 V/µs |", "| 4300–4370 / 3130–3440 V/µs | 2740–2750 / 2500–2600 V/µs |"),
    ("| ≤ 0.2 %, 140 ns | 1.6–2.6 %, 136–163 ns | under 0.1 %, 132–134 ns |", "| ≤ 0.2 %, 140 ns | 0.9–2.1 %, 121–163 ns | under 0.1 %, 141–145 ns |"),
    ("| 0.45 % / 0.48 % | 1.18 % / 1.11 % | 0.47 % / 0.53 % |", "| 0.45 % / 0.48 % | 1.18 % / 1.12 % | 0.47 % / 0.53 % |"),
    ("| ±6.0 V | 56–63° | 3120–3450 V/µs | 0.56 % |", "| ±6.0 V | 55–63° | 2940–3240 V/µs | 0.57 % |"),
    ("| ±8.1 V | 56–63° | 2990–3250 V/µs | 0.58 % |", "| ±8.1 V | 55–63° | 2840–3060 V/µs | 0.59 % |"),
    ("| ±11.3 V | 56–63° | 2570–2710 V/µs | 0.57 % |", "| ±11.3 V | 55–63° | 2490–2600 V/µs | 0.58 % |"),
    ("| ±13.4 V | 56–63° | 2300–2390 V/µs | 0.58 % |", "| ±13.4 V | 55–63° | 2270–2340 V/µs | 0.59 % |"),
    ("The phase margin (56–63°) and the distortion (0.56–0.58 %) do not move. The slew rate into 300 pF falls from 3120–3450 V/µs at a gain of 2.5 to 2300–2390 V/µs at 6.",
     "The phase margin (55–63°) and the distortion (0.57–0.59 %) do not move. The slew rate into 300 pF falls from 2940–3240 V/µs at a gain of 2.5 to 2270–2340 V/µs at 6."),
    ("lower C1's distortion from 1.11 % to 0.98 %", "lower C1's distortion from 1.12 % to 0.98 %"),
    ("lowers the distortion to 0.43 %", "lowers the distortion to 0.42 %"),
    ("then changes nothing (0.37 %)", "then changes nothing (0.36 %)"),
    ("C2 distorts 0.86 % (third harmonic −42 dBc); with its voltage dependence restored, 0.47 % (−49 dBc).",
     "C2 distorts 0.87 % (third harmonic −42 dBc); with its voltage dependence restored, 0.48 % (−49 dBc)."),
    ("The version with 316 Ω and 113 Ω distorts 0.89 % for the opposite reason", "The version with 316 Ω and 113 Ω distorts 0.90 % for the opposite reason"),
    ("so $|1 + T|$ = 1.08.", "so $|1 + T|$ = 1.075."),
    ("$3.17\\,\\% / (3 \\times 1.08)$ = 0.98 %", "$3.17\\,\\% / (3 \\times 1.075)$ = 0.98 %"),
    ("the result is 1.02 % (−39.9 dBc)", "the result is 1.02 % (−39.8 dBc)"),
    ("$1.34\\,\\%/1.08$ = 1.25 %", "$1.34\\,\\%/1.075$ = 1.25 %"),
    ("The simulations give −48.1 dBc for C2 and −49.3 dBc for design A.", "The simulations give −47.9 dBc for C2 and −49.3 dBc for design A."),
    ("they agree within 0.1–3.4 dB", "they agree within 0.3–3.6 dB"),
    ("the simulation gives −42.4 dBc at +47°", "the simulation gives −42.2 dBc at +47°"),
    ("| capacitance only | −39.9 dBc | −41.4 dBc | −125° |", "| capacitance only | −39.8 dBc | −41.4 dBc | −125° |"),
    ("| drivers' capacitance only | −47.1 dBc | −48.3 dBc | −111° |", "| drivers' capacitance only | −47.0 dBc | −48.4 dBc | −111° |"),
    ("| VAS minus the drivers' capacitance | −41.9 dBc | −41.8 dBc | +40° |", "| VAS minus the drivers' capacitance | −41.9 dBc | −41.6 dBc | +40° |"),
    ("| C2 as designed | VAS minus all capacitance | −51.5 dBc | −48.1 dBc | +50° |", "| C2 as designed | VAS minus all capacitance | −51.5 dBc | −47.9 dBc | +50° |"),
    ("| larger VAS term minus all capacitance | −45.7 dBc | −42.4 dBc | +47° |", "| larger VAS term minus all capacitance | −45.7 dBc | −42.2 dBc | +47° |"),
    ("That cancellation was not designed. It depends on the VAS's emitter resistors and idle current, on the cascodes' capacitance law, and probably on temperature and part spread.",
     "That cancellation was not designed. It depends on the VAS's emitter resistors and idle current, on the cascodes' capacitance law, and probably on temperature and part spread. It is also sensitive. Moving C2's input-cascode bases by ±40 mV changes the converter's idle current by ±0.35 % and the VAS's by about ±1.3 %, and that moves the distortion from 0.49 % to 0.58 %. The VAS's idle current drifts by 0.9 % per kelvin (Section 3.2)."),
    ("2.8 kΩ in design B and 2759 Ω in the bridges of Section 5.9.", "2.8 kΩ in design B, 2759 Ω in the bridges of Section 5.9, and 2758 Ω and 2722 Ω in designs C1 and C2 (Section 5.10)."),
]


def main():
    path = sys.argv[1]
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8")
    bad = [o[:70] for o, _ in REPLACEMENTS if text.count(o) != 1]
    if bad:
        sys.exit("not found exactly once (nothing written):\n" + "\n".join(bad))
    for o, n in REPLACEMENTS:
        text = text.replace(o, n)
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))
    print(f"{len(REPLACEMENTS)} replacements applied")


if __name__ == "__main__":
    main()
