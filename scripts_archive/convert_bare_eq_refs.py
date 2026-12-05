"""Convert the note's bare equation references to the form that the build links.

"Eq. 23" becomes "Eq. (23)", "Eqs. 31–36" becomes "Eqs. (31)–(36)" and "Eqs. 8 and 60"
becomes "Eqs. (8) and (60)". Mathematics ($...$ and $$...$$) and code spans are left
untouched, and so is every reference whose number is listed with --skip (references to
another document's equations, for example).

Usage:
  python convert_bare_eq_refs.py <note.md>
      lists every bare reference with a running number, its converted form, flags and context
  python convert_bare_eq_refs.py <note.md> --apply <out.md> [--skip 3,17]
      writes the converted note to <out.md>, leaving the listed references as they are

Flags in the listing: "NUMBER>LAST" when a number exceeds the note's last equation tag,
"UNIT?" when a number in the list is followed by something that looks like a unit (so the
list may have swallowed a quantity), "AFTER-POSSESSIVE" when the reference follows a
possessive, "its" or a page number (often another document's equation).
"""
import re
import sys

KW = r"\bEqs?\."
NUMBER = r"\d+[a-z]?(?![\d.]\d)"
SEP = r"\s*(?:–|-|,|and|or|to)\s*"
BARE = re.compile(KW + r"(?P<sp>[ \u00a0]*)(?P<first>" + NUMBER + r")(?P<rest>(?:" + SEP + NUMBER + r")*)")
UNIT_AFTER = re.compile(r"^\s*(?:[pnµm]?[FAVWsK]\b|[kMG]?Hz|[kM]?Ω|%|°|dB|V/µs|ns|µs|ms|mA|mV|pF|nF)")
POSSESSIVE_BEFORE = re.compile(r"(?:\w['’]s|\b[Ii]ts|\b[Tt]heir|\bp\.\s*\d+,?|\bFig\.\s*\d+\s*(?:and|,))\s*$")


def protected_spans(text):
    """Character ranges of display maths, inline maths and code spans."""
    spans = []
    for m in re.finditer(r"\$\$.*?\$\$", text, flags=re.S):
        spans.append((m.start(), m.end()))
    masked = list(text)
    for a, b in spans:
        masked[a:b] = " " * (b - a)
    masked = "".join(masked)
    for m in re.finditer(r"`[^`\n]+`", masked):
        spans.append((m.start(), m.end()))
    masked2 = list(masked)
    for a, b in spans:
        masked2[a:b] = " " * (b - a)
    masked2 = "".join(masked2)
    for m in re.finditer(r"\$[^$\n]+\$", masked2):
        spans.append((m.start(), m.end()))
    return spans


def inside(pos, spans):
    return any(a <= pos < b for a, b in spans)


def convert(match):
    kw_end = match.start("sp")
    head = match.string[match.start():kw_end]
    sp = match.group("sp") or " "
    first = match.group("first")
    rest = re.sub(r"(" + SEP + r")(" + NUMBER + r")", lambda m: m.group(1) + "(" + m.group(2) + ")", match.group("rest"))
    return head + sp + "(" + first + ")" + rest


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    path = sys.argv[1]
    text = open(path, encoding="utf-8", newline="").read()
    last_tag = max(int(t) for t in re.findall(r"\\tag\{(\d+)\}", text))
    spans = protected_spans(text)
    matches = [m for m in BARE.finditer(text) if not inside(m.start(), spans)]

    if "--apply" not in sys.argv:
        for i, m in enumerate(matches, 1):
            line = text.count("\n", 0, m.start()) + 1
            nums = [int(re.match(r"\d+", n).group()) for n in re.findall(NUMBER, m.group("first") + m.group("rest"))]
            flags = []
            if any(n > last_tag for n in nums):
                flags.append("NUMBER>LAST")
            if m.group("rest") and UNIT_AFTER.match(text[m.end():]):
                flags.append("UNIT?")
            if POSSESSIVE_BEFORE.search(text[max(0, m.start() - 40):m.start()]):
                flags.append("AFTER-POSSESSIVE")
            before = text[max(0, m.start() - 70):m.start()].replace("\n", " ")
            after = text[m.end():m.end() + 40].replace("\n", " ")
            print(f"{i:3d} L{line:<5d} {m.group(0)!s:<16} -> {convert(m):<22} {' '.join(flags)}")
            print(f"      ...{before}[{m.group(0)}]{after}...")
        print("bare references:", len(matches), "last equation tag:", last_tag)
        return

    out = sys.argv[sys.argv.index("--apply") + 1]
    skip = set()
    if "--skip" in sys.argv:
        skip = {int(s) for s in sys.argv[sys.argv.index("--skip") + 1].split(",") if s}
    pieces, pos, done = [], 0, 0
    for i, m in enumerate(matches, 1):
        if i in skip:
            continue
        pieces.append(text[pos:m.start()])
        pieces.append(convert(m))
        pos = m.end()
        done += 1
    pieces.append(text[pos:])
    open(out, "w", encoding="utf-8", newline="").write("".join(pieces))
    print("converted:", done, "skipped:", sorted(skip), "of", len(matches))


if __name__ == "__main__":
    main()
