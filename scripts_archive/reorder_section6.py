"""One-off edit: retitle Section 6 and reorder its subsections.

Old order: 6.1 inside the linear amplifier (GaN, SiC), 6.2 switched-mode and hybrid
amplifiers, 6.3 how the output pair was chosen, 6.4 the MOSFET pair simulated.
New order: 6.1 how the output pair was chosen (old 6.3), 6.2 the MOSFET pair (old 6.4),
6.3 GaN and SiC inside the linear amplifier (old 6.1, opening with the section's old
introduction), 6.4 switched-mode and hybrid amplifiers (old 6.2).  Old 6.1 and 6.2 hold no
numbered equation, table or figure, so those numbers keep their reading order.

Every "Section(s) 6.x" reference in the note and in the live files given on the command
line is mapped old -> new; each substitution is printed with its context.

Usage: python reorder_section6.py <note.md> [other files ...]
"""
import re
import sys
from pathlib import Path

MAP = {"1": "3", "2": "4", "3": "1", "4": "2"}
REF = re.compile(r"(Sections? )6\.([1-4])(–6\.([1-4]))?")


def remap(text, label):
    n = 0

    def sub(m):
        nonlocal n
        n += 1
        new = m.group(1) + "6." + MAP[m.group(2)] + (("–6." + MAP[m.group(4)]) if m.group(3) else "")
        a, b = max(0, m.start() - 50), min(len(text), m.end() + 30)
        ctx = text[a:b].replace("\n", " ")
        print(f"  {label}: '{m.group(0)}' -> '{new}'   ...{ctx}...")
        return new
    out = REF.sub(sub, text)
    return out, n


def split_once(text, marker):
    assert text.count(marker) == 1, marker
    i = text.index(marker)
    return text[:i], text[i:]


def main(note, others):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t = note.read_text(encoding="utf-8")
    assert "\r" not in t
    h6 = "## 6. Would GaN or SiC help?\n"
    h61 = "### 6.1 Inside the linear amplifier\n"
    h62 = "### 6.2 Switched-mode and hybrid amplifiers for large capacitive loads\n"
    h63 = "### 6.3 How the output pair was chosen, and why bipolar\n"
    h64 = "### 6.4 Designs A and C2 with a MOSFET output pair\n"
    h7 = "## 7. What is not yet verified"
    pre, rest = split_once(t, h6)
    intro, rest = split_once(rest[len(h6):], h61)
    b1, rest = split_once(rest[len(h61):], h62)
    b2, rest = split_once(rest[len(h62):], h63)
    b3, rest = split_once(rest[len(h63):], h64)
    b4, post = split_once(rest[len(h64):], h7)

    print("references outside Section 6 and inside each block:")
    total = 0
    parts = {}
    for name, txt in (("pre", pre), ("intro", intro), ("old 6.1", b1), ("old 6.2", b2),
                      ("old 6.3", b3), ("old 6.4", b4), ("post", post)):
        parts[name], n = remap(txt, name)
        total += n

    # the section's old introduction opens the GaN/SiC subsection, now 6.3
    old_intro = parts["intro"].strip()
    assert old_intro.startswith("The question is whether the limits found in Section 5 come from silicon itself.")
    moved = old_intro.replace("The question is whether the limits found in Section 5 come from silicon itself.",
                              "This subsection asks whether the limits found in Section 5 come from silicon itself.", 1)
    assert moved.endswith("for loads far larger than 300 pF.")
    moved = moved[:-1] + " (Section 6.4)."
    new_intro = ("The output pair sets three of the amplifier's limits: the current it can push into the load, "
                 "the stress that Section 5.5 leaves open, and, through the capacitance the drivers see, part of "
                 "the loop's phase (Section 3.5). This section explains how the MJE15034/MJE15035 were chosen "
                 "from a survey of bipolar and MOSFET pairs (Section 6.1), simulates designs A and C2 with the "
                 "closest MOSFET pair that has models (Section 6.2), asks whether GaN or SiC transistors would "
                 "help inside a linear amplifier (Section 6.3), and looks at switched-mode and hybrid amplifiers "
                 "for loads far larger than 300 pF (Section 6.4).")
    new = (parts["pre"]
           + "## 6. The output devices, and alternatives to a linear stage\n\n" + new_intro + "\n\n"
           + "### 6.1 How the output pair was chosen, and why bipolar\n" + parts["old 6.3"]
           + "### 6.2 Designs A and C2 with a MOSFET output pair\n" + parts["old 6.4"]
           + "### 6.3 GaN and SiC inside the linear amplifier\n\n" + moved + "\n\n" + parts["old 6.1"].lstrip("\n")
           + "### 6.4 Switched-mode and hybrid amplifiers for large capacitive loads\n" + parts["old 6.2"]
           + parts["post"])
    # the overview in the opening paragraph follows the new order
    old_ov = ("Section 6 answers whether GaN or SiC would help, explains how the output transistors were chosen "
              "among bipolar and MOSFET pairs, and simulates the best MOSFET pair;")
    new_ov = ("Section 6 explains how the output transistors were chosen among bipolar and MOSFET pairs, "
              "simulates the best MOSFET pair, and asks whether GaN, SiC or a switched-mode stage would help;")
    assert new.count(old_ov) == 1
    new = new.replace(old_ov, new_ov)
    note.write_text(new, encoding="utf-8", newline="\n")
    print(f"note: {total} references remapped; Section 6 retitled and reordered")

    for f in others:
        p = Path(f)
        txt = p.read_text(encoding="utf-8")
        crlf = "\r\n" in txt
        out, n = remap(txt.replace("\r\n", "\n"), p.name)
        if n:
            p.write_text(out.replace("\n", "\r\n") if crlf else out, encoding="utf-8", newline="")
        print(f"{p.name}: {n} references remapped")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
