"""One-off edit of the note: in Section 5.16, the list of noise groups (which holds display
equations, and so cannot stay a Markdown list) becomes paragraphs with italic lead-ins; the
indented continuation lines lose their indent, and each paragraph is set off by a blank line.

Usage: python fix_section516_group_list.py <note.md> [--dry]
"""
import re
import sys
from pathlib import Path


def main(args):
    p = Path(args[0])
    s = p.read_text(encoding="utf-8")
    a = s.index("The groups of sources are as follows")
    b = s.index("The analytical densities are carried to the output")
    block = s[a:b]
    lines = block.split("\n")
    out = []
    for ln in lines:
        m = re.match(r"^- (\*[^*]+\.\*)(.*)$", ln)
        if m:
            if out and out[-1] != "":
                out.append("")
            out.append(m.group(1) + m.group(2))
            continue
        if ln.startswith("  ") and not ln.startswith("   "):
            ln = ln[2:]
        out.append(ln)
    new = "\n".join(out)
    new = re.sub(r"\n{3,}", "\n\n", new)
    n_items = len(re.findall(r"^- \*", block, re.M))
    print(f"{n_items} list items turned into paragraphs")
    if "--dry" in args:
        print(new[:1500])
        return
    p.write_text(s[:a] + new + s[b:], encoding="utf-8", newline="\n")
    print("written", p)


if __name__ == "__main__":
    main(sys.argv[1:])
