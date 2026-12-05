"""One-off edit: Section 6.2 (Tables 16 and 17 and their text) and the opening summary after the
re-run of every full-power result with settling, and of the bipolar reference columns with the
clamp across the drivers' link (logs sim/runs/rerun_logs/27_opamp_both, 34-42_mos_*; the
harmonics from ../scripts/harmonic_phases.py).  Every replacement must match exactly once.

Usage: python update_section62_after_clamp.py <note.md>
"""
import sys
from pathlib import Path

R = [
    # opening summary
    ("But its own output capacitance adds about 6.5 W at full power",
     "But its own output capacitance adds about 4.7 W at full power"),
    # Table 16
    ("| $R_{B1}$ for 50 mA | 2.72 kΩ | 12.69 kΩ | 11.84 kΩ | 2722 Ω | 12.70 kΩ | 11.86 kΩ |",
     "| $R_{B1}$ for 50 mA | 2742 Ω | 12.69 kΩ | 11.84 kΩ | 2746 Ω | 12.70 kΩ | 11.86 kΩ |"),
    ("| Idle current with $R_{B1}$ 1 % higher | 56.8 mA | 62.2 mA | 62.1 mA | 56.3 mA | 62.2 mA | 62.0 mA |",
     "| Idle current with $R_{B1}$ 1 % higher | 55.3 mA | 62.2 mA | 62.1 mA | 55.4 mA | 62.2 mA | 62.0 mA |"),
    ("| Phase margin, 0 pF to 10 nF | 53–61° | 62–68° | 60–67° | 55–63° | 64–69° | 62–69° |",
     "| Phase margin, 0 pF to 10 nF | 53–61° | 62–68° | 60–67° | 56–63° | 64–69° | 62–69° |"),
    ("| Lag at the crossover: front end / output stage | 27–34° / 0.3–0.9° | 19–23° / 1.1–2.6° | 19–24° / 1.4–3.1° "
     "| 27–33° / 0.3–0.8° | 19–23° / 1.0–2.5° | 20–24° / 1.3–2.9° |",
     "| Lag at the crossover: front end / output stage | 27–34° / 0.3–0.8° | 19–23° / 1.1–2.6° | 19–24° / 1.4–3.1° "
     "| 26–33° / 0.3–0.8° | 19–23° / 1.0–2.5° | 20–24° / 1.3–2.9° |"),
    ("| Slew rate, no load / 300 pF | 2250–2280 / 2200–2260 V/µs | 2640–2950 / 1930–2160 V/µs | 3230–3270 / 1760–1920 V/µs "
     "| 2740–2750 / 2500–2600 V/µs |",
     "| Slew rate, no load / 300 pF | 2250–2270 / 2200–2260 V/µs | 2640–2950 / 1930–2160 V/µs | 3230–3270 / 1760–1920 V/µs "
     "| 2740–2750 / 2490–2600 V/µs |"),
    ("| Overshoot and 1 % settling into 300 pF | ≤ 0.2 %, 140 ns | none, 147–158 ns | none, 160–161 ns "
     "| under 0.1 %, 141–145 ns |",
     "| Overshoot and 1 % settling into 300 pF | ≤ 0.2 %, 140 ns | none, 147–158 ns | none, 160–161 ns "
     "| none, 142–145 ns |"),
    ("| THD at 2 MHz, no load / 300 pF | 0.45 % / 0.48 % | 0.38 % / 0.38 % | 0.39 % / 0.47 % | 0.47 % / 0.53 % "
     "| 0.38 % / 0.39 % | 0.40 % / 0.49 % |",
     "| THD at 2 MHz, no load / 300 pF | 0.44 % / 0.48 % | 0.38 % / 0.37 % | 0.38 % / 0.45 % | 0.47 % / 0.53 % "
     "| 0.38 % / 0.38 % | 0.39 % / 0.47 % |"),
    ("| Output offset (models, no spread) | 49 mV | 50 mV | 49 mV | −73 mV | −73 mV | −73 mV |",
     "| Output offset (models, no spread) | 52 mV | 50 mV | 49 mV | −70 mV | −73 mV | −73 mV |"),
    ("| Power at idle / at 2 MHz into 300 pF | 23 W / 46 W | 23.3 W / 52.9 W | 23.0 W / 61.8 W | 20.6 W / 43.7 W "
     "| 20.8 W / 50.3 W | 20.4 W / 59.1 W |",
     "| Power at idle / at 2 MHz into 300 pF | 24.5 W / 46.6 W | 23.3 W / 51.3 W | 23.0 W / 60.3 W | 22.0 W / 44.0 W "
     "| 20.8 W / 48.6 W | 20.4 W / 57.6 W |"),
    ("| Each output device (N / P) at that condition | 14.4 W / 12.8 W | 18.1 W / 16.9 W | 22.6 W / 21.8 W "
     "| 14.3 W / 12.7 W | 18.1 W / 16.9 W | 22.6 W / 21.6 W |",
     "| Each output device (N / P) at that condition | 14.4 W / 12.8 W | 18.3 W / 17.0 W | 22.8 W / 21.8 W "
     "| 14.4 W / 12.8 W | 18.2 W / 17.0 W | 22.7 W / 21.7 W |"),
    ("| Peak instantaneous dissipation of the N device | 48.7 W | 62.8 W | 63.4 W | 48.4 W | 62.3 W | 63.0 W |",
     "| Peak instantaneous dissipation of the N device | 48.4 W | 62.9 W | 63.7 W | 48.1 W | 62.5 W | 63.3 W |"),
    # phase margin paragraph
    ("design A's margin rises from 53–61° to 62–68° and C2's from 55–63° to 64–69°: 7–9° and 6–9° more",
     "design A's margin rises from 53–61° to 62–68° and C2's from 56–63° to 64–69°: 7–9° and 6–8° more"),
    ("1.0–2.6° against 0.3–0.9°", "1.0–2.6° against 0.3–0.8°"),
    ("lags 19–23° beyond its −90° instead of 27–34°", "lags 19–23° beyond its −90° instead of 26–34°"),
    ("The front end's lag falls by 7.8° without load and by 10.3° with 10 nF. Subtracted from Table E's 13.0° and 22.1°,",
     "The front end's lag falls by 7.7° without load and by 10.2° with 10 nF. Subtracted from Table E's 12.9° and 22.1°,"),
    # distortion paragraph
    ("At 2 MHz into 300 pF the MOSFET versions distort 0.38–0.49 %, against 0.48–0.53 % with bipolars",
     "At 2 MHz into 300 pF the MOSFET versions distort 0.37–0.47 %, against 0.48–0.53 % with bipolars"),
    ("The MOSFET pair adds second harmonic, −56 to −57 dBc without load against −63 to −66 dBc, because its N-channel "
     "and P-channel halves differ (Table 15); its third harmonic at 2 MHz is 1–4 dB lower.",
     "Without load the MOSFET pair adds second harmonic, −55.4 to −56.2 dBc against −63.5 and −66.4 dBc with "
     "bipolars, because its N-channel and P-channel halves differ (Table 15). Into 300 pF the order reverses: the "
     "bipolar versions show −51.4 to −52.2 dBc of second harmonic and the MOSFET versions −54.1 to −56.4 dBc. The "
     "MOSFET versions' third harmonic at 2 MHz is 3.1–4.0 dB lower without load and 0.4–2.3 dB lower into 300 pF "
     "(`scripts/harmonic_phases.py`)."),
    # power paragraph
    ("At idle the MOSFET versions draw the same 20–23 W. At 2 MHz into 300 pF, design A draws 52.9 W with the "
     "FDP5N50NZ and 61.8 W with the FQP5N50C instead of 46 W, and each output device dissipates 18.1 W and 16.9 W "
     "(22.6 W and 21.8 W) instead of 14.4 W and 12.8 W.",
     "At idle the MOSFET versions draw 20.4–23.3 W, 1.2 W less than the bipolar versions, whose clamp passes 5 mA "
     "from rail to rail through the drivers. At 2 MHz into 300 pF, design A draws 51.3 W with the FDP5N50NZ and "
     "60.3 W with the FQP5N50C instead of 46.6 W, and each output device dissipates 18.3 W and 17.0 W (22.8 W and "
     "21.8 W) instead of 14.4 W and 12.8 W."),
    ("while 81 mA (131 mA with the FQP5N50C) flows", "while 81 mA (132 mA with the FQP5N50C) flows"),
    ("which is why the drivers dissipate 3.3–3.4 W each at full power instead of 4.3 W. The net is 6.5 W more with the "
     "FDP5N50NZ and 15.4 W more with the FQP5N50C.",
     "which is why the MOSFET versions' drivers dissipate 2.3–2.5 W each at full power instead of 4.3–4.4 W. The net "
     "is 4.7 W more with the FDP5N50NZ and 13.7 W more with the FQP5N50C."),
    ("18 W raise its junction 36 K above its case", "18.3 W raise its junction 37 K above its case"),
    ("runs 25 K above its case at 16.9 W.", "runs 25 K above its case at 17.0 W."),
    ("rises from 49 W to 63 W, because the conducting device", "rises from 48 W to 63 W, because the conducting device"),
    # Eq. 44 paragraph: the sensitivity to RB1 (42_mos_numbers)
    ("A 1 % change of $R_{B1}$ changes $V_{BB}$ by 12.69 × 0.703 V × 0.01 = 89 mV, so Eq. (44) gives 22 % of idle "
     "current; the simulation gives 24 % (50.0 mA to 62.2 mA), against 13 % in the bipolar stage (Eq. 8).",
     "A 1 % change of $R_{B1}$ changes $V_{BB}$ by 12.69 × 0.718 V × 0.01 = 91 mV, where 0.718 V is "
     "$V_{BB}/(1 + R_{B1}/R_{B2})$, QB's base-emitter voltage together with the drop of its base current across "
     "$R_{B1}$. Eq. (44) then gives 23 % of idle current; the simulation gives 24 % (50.0 mA to 62.2 mA), against "
     "11 % in the bipolar stage with its clamp (Section 3.1)."),
    # source resistors of 0.82 ohm
    ("Margins, bandwidth and distortion do not change, and the full-power dissipation rises by 0.2 W per device.",
     "Margins, bandwidth and distortion do not change, and the full-power dissipation rises by at most 0.2 W per "
     "device."),
    ("each output device dissipates 32.2 W and 30.3 W instead of 29.9 W and 28.3 W",
     "each output device dissipates 32.2 W and 30.2 W instead of 29.8 W and 28.2 W"),
    # Table 17
    ("| THD at 2 MHz / 1 MHz into 300 pF | 0.38 % / 0.49 % | 0.38 % / 0.49 % | 0.39 % / 0.53 % | 0.39 % / 0.53 % |",
     "| THD at 2 MHz / 1 MHz into 300 pF | 0.37 % / 0.49 % | 0.37 % / 0.49 % | 0.38 % / 0.53 % | 0.38 % / 0.53 % |"),
    ("| Power at 2 MHz into 300 pF; each output device | 52.9 W; 18.1 / 16.9 W | 53.1 W; 18.3 / 17.0 W "
     "| 50.3 W; 18.1 / 16.9 W | 50.5 W; 18.2 / 16.9 W |",
     "| Power at 2 MHz into 300 pF; each output device | 51.3 W; 18.3 / 17.0 W | 51.5 W; 18.5 / 17.1 W "
     "| 48.6 W; 18.2 / 17.0 W | 48.8 W; 18.4 / 17.0 W |"),
    ("| Each output device into 1 nF; largest instantaneous | 29.9 / 28.3 W; 105 W | 32.2 / 30.3 W; 117 W | — | — |",
     "| Each output device into 1 nF; largest instantaneous | 29.8 / 28.2 W; 105 W | 32.2 / 30.2 W; 117 W | — | — |"),
    # the comparison's summary
    ("- 6.5 W more at full power into 300 pF, most of it from the FQP3P50's drain-source capacitance",
     "- 4.7 W more at full power into 300 pF, most of it from the FQP3P50's drain-source capacitance"),
]


def main(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    assert "\r" not in text
    for old, new in R:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{n} matches for: {old[:100]}")
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(R)} replacements applied")


if __name__ == "__main__":
    main(sys.argv[1])
