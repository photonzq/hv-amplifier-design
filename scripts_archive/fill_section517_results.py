import re
import sys
from pathlib import Path

d = Path(sys.argv[1])
fills = {
    "⟪LD_FH⟫": "19.17 nH", "⟪LD_PC⟫": "+3.9 %",
    "⟪LN_FH⟫": "14.84 nH", "⟪LN_PC⟫": "+10.1 %",
    "⟪LP_FH⟫": "14.86 nH", "⟪LP_PC⟫": "+10.0 %",
    "⟪CB_FH⟫": "23.11 nH", "⟪CB_PC⟫": "−27.4 %",
    "⟪CB_TEXT⟫": "23.1 nH for the link through $C_B$,",
    "⟪LOOP_SENTENCE⟫": ("and within +3.9 % to +10.1 % on the layout's loops closed through the planes: 19.17 nH "
                        "against 19.91 nH for the driver's input loop, and 14.84 nH and 14.86 nH against 16.34 nH "
                        "for the two halves' output loops, which FastHenry thus finds equal within 0.02 nH, as the "
                        "closed form does."),
    "⟪SUMMARY_FH⟫": ("FastHenry confirms the closed form within 4–10 % on whole loops closed through the planes, "
                     "and shows that a branch whose return does not flow in the planes beneath it keeps up to twice "
                     "the closed form's value."),
    "⟪ITEM12_FH⟫": ("within 4–10 % on whole loops closed through the planes, while a branch whose return does not "
                    "flow in the planes beneath it keeps up to twice the closed form's value, so the ground "
                    "connections at the ends of the branches are part of the design."),
}
edits = [
    ("and the output connector's shell beside the star.", "and the output connector's shell in front of $R_S$."),
    ("On four layers they lie on opposite sides of the planes, which screen them from each other (Eq. (P2)), and each "
     "piece couples mainly to its own image.",
     "On four layers they lie on opposite sides of the planes, which screen them from each other (Eq. (P2)), and each "
     "piece couples mainly to its own image. FastHenry confirms the equality on the closed output loops, 14.84 nH and "
     "14.86 nH (Table Q2)."),
    ("- leaves the packages' floor of 9.5 nH in each driver's base circuit, so the base stoppers stay;",
     "- needs each loop's ground connections at the ends of its branches, so that the return flows in the planes "
     "beneath them; a branch without that return keeps up to twice the closed form's value (Table Q2);\n"
     "- leaves the packages' floor of 9.5 nH in each driver's base circuit, so the base stoppers stay;"),
]
for name in ("section517.md", "summary517.txt", "item12_517.txt"):
    p = d / name
    s = p.read_text(encoding="utf-8")
    for k, v in fills.items():
        s = s.replace(k, v)
    if name == "section517.md":
        for a, b in edits:
            assert s.count(a) == 1, a[:60]
            s = s.replace(a, b)
    left = re.findall("⟪[A-Z_0-9]+⟫", s)
    assert not left, (name, left)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(name, "filled")
