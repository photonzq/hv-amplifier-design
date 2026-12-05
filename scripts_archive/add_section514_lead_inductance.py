"""One-off edit of the note: inserts Section 5.14 (the inductance of the leads and traces) before
Section 6, and makes the edits that go with it elsewhere in the note: a paragraph in the opening
summary, a pointer in Section 3.1's paragraph on the emitter resistors, the MOSFET models' lead
inductances in Section 6.2 corrected to the model files' 0.5-1.4 nH and the resonance's estimate
with real leads, Section 7's items 4, 9, 12 and 13, a row of Section 8's file table and the IRF830
data sheet in the references.  The new section is read from a separate file and carries
placeholder numbers (equations P1-P11, Tables Q1-Q2, Figure Q1), which renumber_for_section514.py
then resolves.  Every replacement must match exactly once.

Usage: python add_section514_lead_inductance.py <note.md> <section_5_14.md>
"""
import sys
from pathlib import Path

SUMMARY_OLD = "The second is everything a simulation leaves out, chiefly layout capacitance and heat.\n"
SUMMARY_NEW = SUMMARY_OLD + (
    "\nLead and trace inductance, which the simulations leave out, matters most in the drivers' base circuits "
    "(Section 5.14). With the cards' base resistances, 6–12 nH there meets the condition for a local oscillation "
    "of the KSC3503 driver, although at frequencies where its model is least reliable, whereas the output "
    "transistors' own collector-base capacitance shunts the negative resistance that an open output gives them. "
    "A resistor of a few tens of ohms at each driver's base would remove the risk for about 0.2° of phase margin. "
    "The current limiter tolerates about 10 nH in its sense loop, but to keep the layout's second harmonic 20 dB "
    "below the simulated one, the input and feedback returns may share at most about 0.3 nH with the rails' "
    "returns.\n")

RO_OLD = ("They sit in the followers' emitters, where 0.1 µH would add 6 Ω at 10 MHz, six times their resistance, "
          "and would change both the followers' output impedance and the current limit.")
RO_NEW = RO_OLD + (" The current limiter itself tolerates up to about 10 nH in this path on the ±100 V step into "
                   "300 pF (Section 5.14), which a film resistor with short leads meets.")

MOS_OLD = ("The frequency and damping of this resonance, however, are set by the models' lead inductances "
           "(1.0–1.5 nH per lead), and in a build by those of the layout, which the simulation does not contain. "
           "Whether a built MOSFET stage oscillates locally can therefore only be checked on the bench.")
MOS_NEW = ("The frequency and damping of this resonance, however, are set by the models' lead inductances "
           "(0.5–1.4 nH per lead), and in a build by those of the layout, which the simulation does not contain. "
           "Whether a built MOSFET stage oscillates locally can therefore only be checked on the bench. With the "
           "TO-220's data-sheet lead inductances, the resonance would fall to about 0.3 GHz (Section 5.14).")

ITEM4_OLD = ("The output transistors need low-inductance decoupling, because they draw peaks of 0.38 A at 2 MHz "
             "from the rails (Section 3.1).\n")
ITEM4_NEW = ("The output transistors need low-inductance decoupling, because they draw peaks of 0.38 A at 2 MHz "
             "from the rails (Section 3.1). Section 5.14 estimates what the leads' and traces' inductance does. It "
             "matters most in the drivers' base circuits and at the collectors' decoupling, and the input and "
             "feedback returns may share at most about 0.3 nH with the rails' returns (Eq. (P10)).\n")

ITEM9_OLD = ("The source followers' resonance near 0.7–0.9 GHz depends on lead and layout inductances that the "
             "simulation does not contain, so only a bench prototype can show whether the stage oscillates locally.")
ITEM9_NEW = ITEM9_OLD + (" With the TO-220's data-sheet lead inductances, it would lie near 0.3 GHz "
                         "(Section 5.14).")

ITEM12_START = "12. **Local oscillation of the bipolar output stage** (Sections 4 and 6.2)."
ITEM12_NEW = (
    "12. **Local oscillation of the followers** (Sections 5.14 and 6.2). An emitter follower whose emitter sees "
    "capacitance presents a negative resistance at its base, and with inductance in its base circuit it can "
    "oscillate at hundreds of megahertz, far above the loop's crossover. The simulated bipolar stage shows no "
    "such resonance: its transfer from bp to outi stays below 1.14 up to 1 GHz (Section 6.2). However, onsemi's "
    "bipolar cards are plain Gummel-Poon models without lead inductances, and the simulations contain no layout "
    "(Section 4). Section 5.14 estimates by hand that the drivers, not the output transistors, are the likely "
    "oscillators. With the cards' base resistances, 6–12 nH in the KSC3503's base circuit meets the oscillation "
    "condition (Eq. (P7)), although at frequencies where the card is least reliable, whereas the output "
    "transistors' own collector-base capacitance shunts most of the negative resistance that an open output "
    "gives them. A resistor of a few tens of ohms at each driver's base would remove the risk for about 0.2° of "
    "phase margin, and pads for a few ohms in series with each output base can be kept in reserve. Neither is in "
    "Figure 1 or in the simulations. The estimates take every collector as an AC ground and leave out excess "
    "phase. The next steps are a simulation with the inductances and capacitances of a two-layer reference "
    "layout, extracted with the field solvers FastHenry and FastCap, and a bench test of the output stage "
    "without load and with capacitive loads. The bench test should search up to 1 GHz with a near-field probe "
    "and a spectrum analyser, because an oscilloscope can miss an oscillation at several hundred megahertz.\n")

ITEM13_OLD = "and leave the shutdown of Section 5.13 its millisecond.\n"
ITEM13_NEW = ("and leave the shutdown of Section 5.13 its millisecond. Inductance in the limiter's sense loop adds "
              "$L_s\\,\\mathrm{d}i/\\mathrm{d}t$ to the sensed voltage (Eq. (P9)). On the ±100 V step into 300 pF it "
              "matters only above about 10–15 nH (Section 5.14), and the same filter would suppress it.\n")

FILES_ANCHOR = "| `scripts/short_circuit_numbers.py`, `scripts/series_resistor_tradeoff.py`, `scripts/make_short_circuit_figure.py` |"
FILES_ROW = (
    "| `scripts/lead_inductance_numbers.py`, `scripts/make_lead_inductance_figure.py` | Section 5.14, without "
    "simulation: the inductance of leads, traces and parts (Table Q1); the main loop's lags; the followers' input "
    "impedance, the output transistors with an open output, the drivers' threshold base inductance from Eq. (P7) "
    "and from the full loop (Table Q2), and the cost of a base resistor at the crossover; the limiter's sense "
    "voltage and the injected second harmonic from the saved step and sine runs; Figure Q1 |\n")

REF_OLD = "- Vishay: IRFR310 (91272 Rev. F) and IRFR9310 (91284 Rev. E).\n"
REF_NEW = ("- Vishay: IRFR310 (91272 Rev. F) and IRFR9310 (91284 Rev. E); IRF830 (91063 Rev. D, August 2021), "
           "for the TO-220 lead inductances of Section 5.14.\n")

SECTION6 = "\n---\n\n## 6. The output devices, and alternatives to a linear stage\n"


def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one match, found {n}")
    print(f"{label}: replaced")
    return text.replace(old, new)


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    note_path, sec_path = Path(args[0]), Path(args[1])
    note = note_path.read_text(encoding="utf-8")
    assert "\r\n" not in note
    sec = sec_path.read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n") + "\n"
    note = once(note, SUMMARY_OLD, SUMMARY_NEW, "summary")
    note = once(note, RO_OLD, RO_NEW, "Section 3.1, emitter resistors")
    note = once(note, MOS_OLD, MOS_NEW, "Section 6.2, lead inductances")
    note = once(note, ITEM4_OLD, ITEM4_NEW, "Section 7, item 4")
    note = once(note, ITEM9_OLD, ITEM9_NEW, "Section 7, item 9")
    # item 12 is replaced whole, up to the start of item 13
    i = note.index(ITEM12_START)
    j = note.index("13. **The current limiter's own loop**", i)
    assert note.count(ITEM12_START) == 1
    note = note[:i] + ITEM12_NEW + note[j:]
    print("Section 7, item 12: replaced")
    note = once(note, ITEM13_OLD, ITEM13_NEW, "Section 7, item 13")
    k = note.index(FILES_ANCHOR)
    end = note.index("\n", k) + 1
    note = note[:end] + FILES_ROW + note[end:]
    print("Section 8: row added")
    note = once(note, REF_OLD, REF_NEW, "references")
    note = once(note, SECTION6, "\n" + sec + SECTION6, "Section 5.14 inserted")
    note_path.write_text(note, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
