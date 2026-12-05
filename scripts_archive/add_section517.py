"""One-off edit of the note: Section 5.17 (the reference layout on a four-layer board) inserted before
Section 6 from a separate file with placeholder numbers (equations P1-P6, Tables Q1-Q5, Figure Q1),
together with a paragraph of the opening summary, three sentences of Section 5.15 that pointed to
the four-layer study and the field-solver checks, additions to items 4 and 12 of Section 7, rows of
Section 8 and entries of the References.  The placeholders are then numbered by
renumber_for_section517.py.

Usage: python add_section517.py <note.md> <section.md> <summary_paragraph.txt> <item12_sentence.txt> [--dry]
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
    note_p, sec_p, summ_p, it12_p = (Path(a) for a in args[:4])
    note = note_p.read_text(encoding="utf-8")
    assert "\r\n" not in note
    sec = sec_p.read_text(encoding="utf-8").rstrip("\n") + "\n"
    assert "⟪" not in sec, "unfilled marker in the section"
    summ = summ_p.read_text(encoding="utf-8").strip()
    it12 = it12_p.read_text(encoding="utf-8").strip()

    # 1. the section, before Section 6
    anchor = "\n---\n\n## 6. The output devices, and alternatives to a linear stage\n"
    note = once(note, anchor, "\n" + sec + anchor, "section 5.17")

    # 2. the opening summary, after the noise paragraph
    old = "matters only below about 30 Hz, even with the output held at 100 V DC.\n\n---\n"
    note = once(note, old, old.replace("\n\n---\n", "\n\n" + summ + "\n\n---\n"), "opening summary")

    # 3. Section 5.15
    note = once(note,
                "The breakdown is computed in closed form from that geometry (`scripts/inductance_breakdown.py`); "
                "no field solver has been run on the layout yet.",
                "The breakdown is computed in closed form from that geometry (`scripts/inductance_breakdown.py`), "
                "and Section 5.17 checks it against FastHenry on four of the branches.",
                "5.15 introduction")
    note = once(note,
                "The third is the pour's finite extent. The values below are therefore upper estimates.",
                "The third is the pour's finite extent. The values below are therefore upper estimates, except where "
                "the return's path is in doubt: FastHenry puts the closed form 6–13 % above its own values for three "
                "of the branches and 10 % below for the drivers' base circuits, where a floating pour cannot carry the "
                "return beneath the branch (Section 5.17, Table Q2).",
                "5.15 caveat")
    note = once(note,
                "A four-layer board with a ground plane on layer 2 under the whole stage would put a return path "
                "beneath them and roughly halve every trace's inductance; this remains to be quantified.",
                "A four-layer board with ground planes on layers 2 and 3 puts a return path beneath them. Section 5.17 "
                "finds that it removes about two thirds of the traces' inductance and lowers every branch by 28–66 %, "
                "at the price of capacitance to ground.",
                "5.15 four-layer lever")

    # 4. Section 7, item 4
    old = ("Each picofarad there lowers the slew rate by about 7 % (Eq. (23)) and the crossover by the same "
           "fraction (Eq. (22)).")
    new = old + (" The reference layout's node copper adds an estimated 9.0 pF on two layers (an upper bound) and "
                 "10.4 pF on a four-layer board with the planes cut out beneath the node, more than the 6 pF of CC1 "
                 "and CC2, which therefore become trims set on the built board. With the planes beneath the node, a "
                 "four-layer board would add 28.5 pF and push the slew rate below the specification (Section 5.17). "
                 "These capacitances are closed-form estimates and remain to be checked with a field solver.")
    note = once(note, old, new, "section 7 item 4")

    # 5. Section 7, item 12
    old = ("extracting that layout with FastHenry and simulating design A with the result "
           "(`layout_parasitics_plan.md`) is the next step.")
    note = once(note, old, old + " " + it12, "section 7 item 12")

    # 6. Section 8
    old = ("| `scripts/noise_budget.py`, `scripts/make_noise_figure.py` | Section 5.16: the analytical noise budget "
           "against ngspice's breakdown (Table 24), the transistors' 1/f noise and the resistors' excess noise "
           "(Table 25), and Figure 31 |\n")
    new = old + (
        "| `scripts/inductance_breakdown.py` (mode `four`), `scripts/four_layer_loop_effects.py`, "
        "`scripts/make_four_layer_figure.py` | Section 5.17: the reference layout on JLCPCB's four-layer "
        "stack-ups (the layout is built with `Board4` from `parasitics/packages.py`), its branches and their "
        "breakdown (Tables Q3 and Q4), the nets' capacitance to ground and its effect on the loop (Table Q5), "
        "and Figure Q1; results in `sim/results/inductance_breakdown_4layer.json` and "
        "`sim/results/four_layer_loop_effects.json` |\n"
        "| `scripts/four_layer_checks.py`, `scripts/branch_fasthenry.py`, `scripts/branch_freespace_check.py` | "
        "Sections 5.15 and 5.17: FastHenry checks of the closed form on a plane transition and a lead loop over "
        "the planes, and on the layout's branches on two and four layers, the latter also with the planes cut "
        "out beneath the node (Table Q2); results in `sim/parasitics/four_layer_checks/` and "
        "`sim/parasitics/branch_checks/` |\n")
    note = once(note, old, new, "section 8 rows")

    # 7. References
    old = ("- Printed-circuit fabrication: Eurocircuits, PCB design classification overview (table of 07/05/2024), "
           "in `refs/pcb_rules/`.")
    new = ("- Printed-circuit fabrication: Eurocircuits, PCB design classification overview (table of 07/05/2024), "
           "and JLCPCB, controlled-impedance stack-ups of its multilayer boards (https://jlcpcb.com/impedance, read "
           "on 8 November 2026, the four-layer stack-ups of Table Q1 copied to a text file), in `refs/pcb_rules/`.")
    note = once(note, old, new, "references, fabrication")
    old = ("- J. Ortiz Gonzalez et al., Microelectron. Reliab. 100–101, 113389 (2019), "
           "https://doi.org/10.1016/j.microrel.2019.06.081.\n")
    new = old + ("- E. Hammerstad and Ø. Jensen, \"Accurate models for microstrip computer-aided design\", 1980 IEEE "
                 "MTT-S International Microwave Symposium Digest, pp. 407–409, "
                 "https://doi.org/10.1109/MWSYM.1980.1124303 (the microstrip formulas of Sections 5.15 and 5.17).\n")
    note = once(note, old, new, "references, papers")

    if not dry:
        note_p.write_text(note, encoding="utf-8", newline="\n")
        print("written", note_p)


if __name__ == "__main__":
    main(sys.argv[1:])
