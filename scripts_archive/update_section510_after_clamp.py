"""One-off edit: Section 5.10's distortion trace, its derivation and Table 12 after the re-run
with the clamp across the drivers' link (logs sim/runs/rerun_logs/32_distortion_trace and
33_distortion_mechanism; the third harmonic's phases from ../scripts/harmonic_phases.py).
Every replacement must match exactly once.

Usage: python update_section510_after_clamp.py <note.md>
"""
import sys
from pathlib import Path

R = [
    ("and removing the level shifters as well lowers it to 0.93 %.",
     "and removing the level shifters as well lowers it to 0.94 %."),
    ("changes it by 0.04 % (0.83 % against 0.87 %)", "changes it by 0.04 % (0.84 % against 0.88 %)"),
    ("lowers the distortion to 0.42 %", "lowers the distortion to 0.43 %"),
    ("raises it again to 0.89 %", "raises it again to 0.90 %"),
    ("An idealised op amp in place of the THS3001 then changes nothing (0.36 %).",
     "Copying the op amp's output current straight onto the node, with the cascodes' capacitance still "
     "fixed, gives 0.38 %, and an idealised op amp in place of the THS3001 then changes nothing (0.37 %)."),
    ("C2 distorts 0.87 % (third harmonic −42 dBc)", "C2 distorts 0.86 % (third harmonic −42 dBc)"),
    ("at 37 mA of output idle current", "at 40 mA of output idle current"),
    ("is 1.11 at −119°, so $|1 + T|$ = 1.075", "is 1.10 at −119°, so $|1 + T|$ = 1.076"),
    ("3.17\\,\\% / (3 \\times 1.075)", "3.17\\,\\% / (3 \\times 1.076)"),
    ("1.34\\,\\%/1.075", "1.34\\,\\%/1.076"),
    ("The simulations give −47.9 dBc for C2 and −49.3 dBc for design A.",
     "The simulations give −48.1 dBc for C2 and −49.4 dBc for design A."),
    ("sits at −111° to −125° in every case", "sits at −112° to −126° in every case"),
    ("and at +40° to +50° in every case", "and at +40° to +52° in every case"),
    ("opposite to within 15°, the loop rotating both.",
     "their means, −119° and +46°, lie 165° apart, close to the 180° of opposite signs, the loop rotating "
     "both (`scripts/harmonic_phases.py`)."),
    ("they agree within 0.3–3.6 dB", "they agree within 0.2–3.4 dB"),
    ("the simulation gives −42.2 dBc at +47°", "the simulation gives −42.3 dBc at +48°"),
    # Table 12
    ("| C1, cascodes replaced by junctions | capacitance only | −39.8 dBc | −41.4 dBc | −125° |",
     "| C1, cascodes replaced by junctions | capacitance only | −39.8 dBc | −41.4 dBc | −126° |"),
    ("| C1, cascodes' capacitance fixed | drivers' capacitance only | −47.0 dBc | −48.4 dBc | −111° |",
     "| C1, cascodes' capacitance fixed | drivers' capacitance only | −47.0 dBc | −48.3 dBc | −112° |"),
    ("| C2, cascodes' capacitance fixed | VAS minus the drivers' capacitance | −41.9 dBc | −41.6 dBc | +40° |",
     "| C2, cascodes' capacitance fixed | VAS minus the drivers' capacitance | −41.9 dBc | −41.7 dBc | +40° |"),
    ("| C2 as designed | VAS minus all capacitance | −51.5 dBc | −47.9 dBc | +50° |",
     "| C2 as designed | VAS minus all capacitance | −51.5 dBc | −48.1 dBc | +51° |"),
    ("| Design A | VAS minus all capacitance | −51.5 dBc | −49.3 dBc | +50° |",
     "| Design A | VAS minus all capacitance | −51.5 dBc | −49.4 dBc | +52° |"),
    ("| larger VAS term minus all capacitance | −45.7 dBc | −42.2 dBc | +47° |",
     "| larger VAS term minus all capacitance | −45.7 dBc | −42.3 dBc | +48° |"),
    ("against the simulations of Figure 21 (`scripts/distortion_mechanism.py`, `scripts/distortion_trace.py`).*",
     "against the simulations of Figure 21 (`scripts/distortion_mechanism.py`, `scripts/distortion_trace.py`; "
     "the phases from `scripts/harmonic_phases.py`).*"),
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
