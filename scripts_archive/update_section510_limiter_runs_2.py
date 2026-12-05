"""One-off edit of the note, second part of the update after design C was re-run with its current
limiter: the 316/113-ohm version with an idealised op amp (re-run, distortion_trace.py
C2:linear_vas_ideal_op), C1's margin with ideal mirrors (re-run, opamp_front_end.py opc1
path=ideal_mirror), Table 9's cascode bases as the sweep sets them and why the sweep reads 0.58 %
at a gain of 5, Table 11's crossover row, and the temperature equivalent of the bias sensitivity.
Each replacement must match exactly once; nothing is written otherwise.

Usage: python update_section510_limiter_runs_2.py ../HV_piezo_amplifier.md
"""
import sys

REPLACEMENTS = [
    ("That version has the same phase margin, but 0.89 % distortion at 2 MHz into 300 pF",
     "That version has the same phase margin, but 0.90 % distortion at 2 MHz into 300 pF"),
    ("in place of the THS3001 gave 0.87 %, so the op amp was not the cause.",
     "in place of the THS3001 gave 0.87 % (with $R_{B1}$ unchanged, at 37 mA of output idle current), so the op amp was not the cause."),
    ("With design A's 100 Ω and 33 Ω the distortion is 0.53 %, at a gain of 5 (above) or of 2.3 (0.51 %).",
     "With design A's 100 Ω and 33 Ω the distortion is 0.53 % at a gain of 5, and 0.57–0.59 % at the four gains of Table 9; the next paragraph explains the difference at a gain of 5."),
    ("The phase margin (55–63°) and the distortion (0.57–0.59 %) do not move.",
     "The phase margin (55–63°) and the distortion (0.57–0.59 %) do not move. At a gain of 5 the sweep reads 0.58 %, against Table 11's 0.53 % with the same resistors. The sweep sets the bases with an assumed base-emitter voltage of 0.68 V, 40 mV less than the cascodes' actual 0.72 V, so its bases sit at 11.26 V instead of Table 10's 11.3 V, and its converter idles at 9.33 mA per side instead of 9.36 mA. The cancellation described under \"How the two terms combine\" is that sensitive."),
    ("3.5 favours the slew rate (about 3000 V/µs), 5 the noise and offset.",
     "3.5 favours the slew rate (2840–3060 V/µs into 300 pF), 5 the noise and offset."),
    ("and the offset of the models from −117 mV to −65 mV.", "and the offset of the models from −117 mV to −64 mV."),
    ("at a constant crossover; into 300 pF unless stated (`scripts/gain_allocation.py`).*",
     "at a constant crossover; the cascode bases are set to $9.36\\ \\mathrm{mA} \\times R_P$ + 0.68 V. Into 300 pF unless stated (`scripts/gain_allocation.py`).*"),
    ("| 2.5 | 400 Ω, 565 Ω, 70.9 Ω | ±6.0 V |", "| 2.5 | 400 Ω, 565 Ω, 70.9 Ω | ±5.97 V |"),
    ("| 3.5 | 286 Ω, 791 Ω, 77.3 Ω | ±8.1 V |", "| 3.5 | 286 Ω, 791 Ω, 77.3 Ω | ±8.08 V |"),
    ("| 5 | 200 Ω, 1130 Ω, 83.0 Ω | ±11.3 V |", "| 5 | 200 Ω, 1130 Ω, 83.0 Ω | ±11.26 V |"),
    ("| 6 | 167 Ω, 1356 Ω, 85.4 Ω | ±13.4 V |", "| 6 | 167 Ω, 1356 Ω, 85.4 Ω | ±13.37 V |"),
    ("| 0.49 mV | −65 mV | 5.2 / 13.3 V |", "| 0.49 mV | −64 mV | 5.2 / 13.3 V |"),
    ("| Crossover, 0 pF to 10 nF | 6.6–7.2 MHz | 6.0–6.9 MHz | 6.0–6.9 MHz |",
     "| Crossover, 0 pF to 10 nF | 6.6–7.2 MHz | 6.0–6.6 MHz | 6.0–6.6 MHz |"),
    ("and slews about 20 % faster, because the op amp's swing", "and slews 14–21 % faster, because the op amp's swing"),
    ("add a pole that costs about 7° (with ideal mirrors its margin would be 64° without load and 57° with 300 pF)",
     "add a pole that costs 5–7° (with ideal mirrors its margin would be 55–64° instead of 50–57°)"),
    ("The VAS's idle current drifts by 0.9 % per kelvin (Section 3.2).",
     "The VAS's idle current drifts by 0.9 % per kelvin (Section 3.2), so about 1.5 K in the VAS transistors moves it as far as these ±40 mV do."),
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
