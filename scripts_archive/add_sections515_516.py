"""One-off edit of the note: Sections 5.15 (the reference layout and where its inductance comes from)
and 5.16 (noise) inserted before Section 6 from a separate file with placeholder numbers
(equations P1-P11, Tables Q1-Q3, Figures Q1-Q3), together with two paragraphs of the opening summary,
an addition to item 12 of Section 7, rows of Section 8 and entries of the References.  The
placeholders are then numbered by renumber_for_sections515_516.py.

Usage: python add_sections515_516.py <note.md> <sections.md> [--dry]
"""
import sys
from pathlib import Path


def once(text, old, new, what):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{what}: expected one match, found {n}")
    print(f"  {what}: replaced")
    return text.replace(old, new)


def main(args):
    dry = "--dry" in args
    note_p, sec_p = Path(args[0]), Path(args[1])
    note = note_p.read_text(encoding="utf-8")
    sec = sec_p.read_text(encoding="utf-8").rstrip("\n") + "\n"
    sec = sec.replace("(0.1–1 GHz, Table 22)", "(80 MHz to 1 GHz, Table 22)")
    # 1. the sections, before Section 6
    anchor = "\n---\n\n## 6. The output devices, and alternatives to a linear stage\n"
    note = once(note, anchor, "\n" + sec + anchor, "sections 5.15 and 5.16")
    # 2. the opening summary
    old = ("the input and feedback returns may share at most about 0.3 nH with the rails' returns.\n\n---\n")
    new = ("the input and feedback returns may share at most about 0.3 nH with the rails' returns.\n\n"
           "A reference two-layer layout for a field-solver study (Section 5.15) keeps all four transistors of the "
           "output stage on one face of the heat sink, so the PNP half can only be a shifted copy of the NPN half. "
           "The layout therefore makes the joins between the halves symmetric: the emitter resistors meet at a star "
           "midway between them, with $R_S$ and the feedback taken from there, $C_B$ joins the node at the VAS taps, "
           "and the drivers' links are equally long. Computed in closed form from its geometry, each driver's base "
           "circuit holds 23 nH from the VAS tap, of which 8.5 nH lie in the TO-126 and its lead, more than the "
           "KSC3503's threshold, so the base stopper is needed whatever the layout. The two halves' branches agree "
           "within 0.2 nH, except the output transistors' emitter paths to the star, 32 nH and 42 nH, which differ "
           "through mutual inductance alone.\n\n"
           "Design A's output noise, 443 µV rms to 10 MHz or 3.5 nV/√Hz at the input, comes mainly from the "
           "collector loads (28 %), the voltage amplifier (19 %), the tail sources (15 %), the emitter resistors "
           "(13 %) and the feedback network (12 %), and the analytical budget agrees with ngspice within 2 % in every "
           "group (Section 5.16). The input stage's 1/f noise, extrapolated from the data sheets, puts the corner at "
           "4–28 kHz; it adds only 0.3–1.9 % to the wideband noise but dominates below 1 kHz. With the metal-film "
           "resistors specified, the resistors' excess noise matters only below about 30 Hz, even with the output "
           "held at 100 V DC.\n\n---\n")
    note = once(note, old, new, "opening summary")
    # 3. Section 7, item 12: find the item's paragraph and append a sentence
    i = note.index("12. **Local oscillation of the followers**")
    j = note.index("\n", i)
    item = note[i:j]
    add = (" Section 5.15 draws a reference two-layer layout and breaks down its inductances in closed form; "
           "extracting that layout with FastHenry and simulating design A with the result "
           "(`layout_parasitics_plan.md`) is the next step.")
    note = note[:j] + add + note[j:]
    print("  Section 7, item 12: sentence appended")
    # 4. Section 8, rows after the lead-inductance row
    k = note.index("| `scripts/lead_inductance_numbers.py`, `scripts/make_lead_inductance_figure.py` |")
    k = note.index("\n", k) + 1
    rows = ("| `parasitics/`, `scripts/inductance_breakdown.py`, `scripts/make_layout_plan_figure.py`, "
            "`scripts/make_inductance_figure.py`, `scripts/parasitics_views.py` | Section 5.15: the reference two-layer "
            "layout (`parasitics/layout_two_layer.py`, built from the package drawings in `parasitics/packages.py`), its "
            "plan view (Figure Q1) and drawings from all sides (`figures/layout_views/`, `figures/layout_pages/`), and the "
            "closed-form breakdown of its critical branches (Table Q1, Figure Q2); the field-solver interface and its "
            "checks are described in `parasitics/README.md` and `layout_parasitics_plan.md` |\n"
            "| `scripts/noise_budget.py`, `scripts/make_noise_figure.py` | Section 5.16: the analytical noise budget "
            "against ngspice's breakdown (Table Q2), the transistors' 1/f noise and the resistors' excess noise "
            "(Table Q3), and Figure Q3 |\n")
    note = note[:k] + rows + note[k:]
    print("  Section 8: rows added")
    old = "| `refs/benchmark/` |"
    new = ("| `refs/pcb_rules/` | Eurocircuits' classification table for the vias of Section 5.15 |\n"
           "| `refs/datasheets/resistor_noise/`, `refs/datasheets/small_signal_packages/` | the Vishay resistor "
           "documents behind Table Q3 and the onsemi data sheets with the small-signal transistors' noise figures "
           "and package drawings (Sections 5.15 and 5.16) |\n| `refs/benchmark/` |")
    note = once(note, old, new, "Section 8, reference folders")
    # 5. References
    old = "- Gate zeners of Section 6.2:"
    new = ("- Small-signal transistors and package drawings of Sections 5.15 and 5.16: onsemi 2N3903/2N3904 "
           "(2N3903/D Rev. 9, August 2021) and 2N3904 (2N3904/D Rev. 3, October 2024), Fairchild (onsemi) "
           "2N3906/MMBT3906/PZT3906 (Rev. 1.2.2, April 2014), MMBT3904L (MMBT3904LT1/D Rev. 14, August 2021) and "
           "MMBT3906L (MMBT3906LT1/D Rev. 14, October 2024), in `refs/datasheets/small_signal_packages/`.\n"
           "- Resistor current noise of Section 5.16: Vishay Beyschlag MMU 0102, MMA 0204, MMB 0207 (document 28963, "
           "revision 02-Jun-2026), Vishay TNPW e3 (document 28758, revision 10-Apr-2026), Vishay D/CRCW e3 "
           "(document 20035, revision 14-Apr-2026) and the application note \"Basics of Linear Fixed Resistors\" "
           "(document 28771, revision 11-Nov-08), in `refs/datasheets/resistor_noise/`.\n"
           "- Printed-circuit fabrication: Eurocircuits, PCB design classification overview (table of 07/05/2024), "
           "in `refs/pcb_rules/`.\n"
           "- Gate zeners of Section 6.2:")
    note = once(note, old, new, "References")
    if dry:
        print("dry run: nothing written")
        return
    note_p.write_text(note, encoding="utf-8", newline="\n")
    print("written", note_p)


if __name__ == "__main__":
    main(sys.argv[1:])
