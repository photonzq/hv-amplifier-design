"""One-off edit of HV_piezo_amplifier.md: replaces Section 3 with the version that carries the
schematics and the part-value rationale, renumbers the figures and equations elsewhere in the
note, and inserts the schematics of Sections 5.7, 5.8 and 5.9.

Usage: python splice_section3_schematics.py <note.md> <new_section3.md>
"""
import re
import sys
from pathlib import Path

FIG = {1: 5, 2: 6, 3: 7, 4: 8, 5: 10, 6: 12, 7: 14}
EQ = {7: 12, 8: 21, 9: 22, 10: 23, 11: 24}

A2_FIG = """
![Figure 9](figures/schematic_designA2_drivers.png)

*Figure 9. Design A2's driver stage, which replaces Q13, Q14 and RD of Figure 1: two FZT458 and two FZT558 drivers, each with a 4.7 Ω emitter resistor, and RD raised to 100 Ω. d1 and d2 drive the output transistors' bases in Figure 1; bp and bn come from the front end.*

**Why the paired drivers need emitter resistors.** Two transistors in parallel share their current only as well as their base-emitter voltages match. With $R_D$ = 100 Ω, Eq. (9) gives the drivers' class-A current as $1.22\\ \\mathrm{V}/100\\ \\Omega$ = 12.2 mA, or 6.1 mA per driver, which keeps each SOT-223 at 0.77 W at idle (Table 6). A difference $\\Delta V_{BE}$ between two paired drivers moves the current between them by $\\Delta I/I \\approx \\Delta V_{BE}/[I\\,(R_E + r_e)]$, where $R_E$ = 4.7 Ω is the emitter resistor and $r_e$ = 25.9 mV / 6.1 mA = 4.2 Ω. A 5 mV mismatch then shifts 9 % of the current, against 20 % without the resistors. The resistors also stop a hotter driver, whose $V_{BE}$ falls by about 2 mV/K, from taking ever more of the current. Their value is not critical: 3.3–10 Ω does, and they drop only 29 mV at idle.
"""

X4_FIG = """
![Figure 11](figures/schematic_four_modules.png)

*Figure 11. Four design-A1 modules in parallel for 1 nF. X1–X4 are complete amplifiers (Figures 1 and 2 with A1's parts), each with its own RF and RG and its own 47 Ω series resistor into the common load node. All run from the same ±120 V and ±12 V rails, which are not drawn.*
"""

BR_FIG = """
![Figure 13](figures/schematic_bridge.png)

*Figure 13. Bridge drive of a floating 1 nF load, drawn for four modules per side. Each triangle marked A1 is one complete design-A1 module with its own RF and RG (gain 40), as in Figure 11; all run from ±65 V and ±12 V rails, which are not drawn, with RB1 = 2759 Ω. EINV is the ideal inverter of the simulation. The two-per-side version has only Xa1, Xa2, Xb1 and Xb2, each behind 22 Ω.*
"""


def renumber(text: str) -> str:
    text = re.sub(r"(!\[Figure |\*Figure |Figure )(\d+)\b",
                  lambda m: m.group(1) + str(FIG.get(int(m.group(2)), int(m.group(2)))), text)
    text = re.sub(r"Figures (\d+)\u2013(\d+)",
                  lambda m: f"Figures {FIG.get(int(m.group(1)), int(m.group(1)))}\u2013"
                            f"{FIG.get(int(m.group(2)), int(m.group(2)))}", text)
    text = re.sub(r"(Eqs?\. \()(\d+)(\))", lambda m: m.group(1) + str(EQ.get(int(m.group(2)), int(m.group(2))))
                  + m.group(3), text)
    text = re.sub(r"(\(Eqs?\. )(\d+)(\))", lambda m: m.group(1) + str(EQ.get(int(m.group(2)), int(m.group(2))))
                  + m.group(3), text)
    text = re.sub(r"(\\tag\{)(\d+)(\})", lambda m: m.group(1) + str(EQ.get(int(m.group(2)), int(m.group(2))))
                  + m.group(3), text)
    return text


def main():
    note, sec3 = Path(sys.argv[1]), Path(sys.argv[2])
    s = note.read_text(encoding="utf-8")
    new3 = sec3.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
    a = s.index("## 3. The two designs")
    b = s.index("## 4. How the prototypes were simulated")
    head, tail = s[:a], s[b:]
    tail_marker = "---\n\n"
    head, tail = renumber(head), renumber(tail)
    out = head + new3 + tail_marker + tail
    # schematics of Sections 5.7, 5.8, 5.9
    k = out.index("*How the numbers are derived.* Each row is a full run of `scripts/swap_runs.py`.")
    k = out.index("\n\n", k) + 1
    out = out[:k] + A2_FIG + out[k:]
    k = out.index("### 5.8 Four modules in parallel for 1 nF at full swing")
    k = out.index("\n\n", out.index("\n\n", k) + 2) + 1
    out = out[:k] + X4_FIG + out[k:]
    k = out.index("- eight modules, four per side, each behind 47 Ω as in Section 5.8.")
    k = out.index("\n\n", k) + 1
    out = out[:k] + BR_FIG + out[k:]
    note.write_text(out, encoding="utf-8", newline="\n")
    print("written", note, len(out), "characters")


if __name__ == "__main__":
    main()
