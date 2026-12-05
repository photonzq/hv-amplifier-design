"""One-off edit: renumber tables and figures in reading order after add_benchmark2_section.py added Section 2.1 on
benchmark 2 (Table Q1, Figure Q1).

The script numbers every equation tag, every numbered table caption and every figure image in the order in
which they appear in the note, maps old numbers (and placeholders) to new ones, and rewrites every reference in
the note and in the other files given, printing each change with its context.  References to other documents
are protected: the THS3001 data sheet's "Table 7-1", Fleming's "Eq. 12" (cited as "Fig. 2 and Eq. 12") and the
input cascode Q5 in "Eq. (33) and Q5".  Bassiri-Gharb et al.'s Eq. (2), written "their Eq. (2)" in Section 5.16 and
"its Eq. (2)" in the references, is protected as well.  Lettered tables (A-G) are not numbered and stay as they are.
Afterwards the range of all figures in Section 8's row for figures/, which the mapping turns into "Figures 2-52", is
set back to start at 1.  Same logic as renumber_for_idle_current.py.

Usage: python renumber_for_benchmark2.py <note.md> [other files ...] [--dry]
"""
import re
import sys
from pathlib import Path

PROTECT = {"Table 7-1": "\x00T71\x00", "Fig. 2 and Eq. 12": "\x00F2E12\x00", "Eq. (33) and Q5": "\x00E33Q5\x00",
           "their Eq. (2) (N. Bassiri-Gharb": "\x00BGE2T\x00", "its Eq. (2) on p. 124104-1": "\x00BGE2R\x00",
           # other documents' figures and tables, which this renumbering would otherwise shift for the first time
           "2N3903/D, Figure 9, p. 5": "\x00X01\x00", "2N3903-D, Figure 9, p. 5": "\x00X02\x00",
           "Rev. 1.2.2, Figure 7, printed p. 5": "\x00X03\x00", "Note 301, 1987, p. 6, Figure 1": "\x00X04\x00",
           "Note 301, p. 10, Figure 10": "\x00X05\x00", "at 25 °C (Figure 2, read off the plot)": "\x00X06\x00",
           "data sheet's Figure 5": "\x00X07\x00", "their Figures 2 and 5 on p. 3": "\x00X08\x00",
           "data sheets' Figures 2)": "\x00X09\x00", "Note 301, 1987, Figure 1": "\x00X10\x00",
           "Note 301, Figure 10": "\x00X11\x00", "Giri's Figure 10": "\x00X12\x00",
           "data sheet's Figure 2": "\x00X13\x00", "technical data sheet, Table 3": "\x00X14\x00",
           # the review log's record of an earlier renumbering stays as written
           "Eqs. 58–63 are now 69–74, Tables 21–25 now 23–27, Figures 28–30 now 29–31": "\x00X15\x00"}
TOK = r"\(?[PQ]?\d+\)?"
SEP = r"\s*(?:–|-|,|and|or|to)\s*"
ALL_FIGURES = ("Figures 2–52 as PNG and PDF", "Figures 1–52 as PNG and PDF")


def maps(note):
    eq = [m.group(1) for m in re.finditer(r"\\tag\{([^}]+)\}", note)]
    tab = [m.group(1) for m in re.finditer(r"^\*Table ([PQ]?\d+)\.", note, re.M)]
    fig = [m.group(1) for m in re.finditer(r"^!\[Figure ([PQ]?\d+)\]", note, re.M)]
    out = []
    for items in (eq, tab, fig):
        assert len(items) == len(set(items)), items
        out.append({old: str(i + 1) for i, old in enumerate(items)})
    return out


def remap_group(text, word_re, mapping, label, log):
    pat = re.compile(r"\b(" + word_re + r")(\s*)(" + TOK + r"(?:" + SEP + TOK + r")*)")

    def sub(m):
        body = m.group(3)

        def one(t):
            k = t.group(2)
            return t.group(1) + mapping.get(k, k) + t.group(3)
        new_body = re.sub(r"(\(?)([PQ]?\d+)(\)?)", one, body)
        if new_body != body:
            a, b = max(0, m.start() - 40), min(len(text), m.end() + 20)
            log.append(f"  {label}: '{m.group(0)}' -> '{m.group(1)}{m.group(2)}{new_body}'   ...{text[a:b]}...".replace("\n", " "))
        return m.group(1) + m.group(2) + new_body
    return pat.sub(sub, text)


def apply(text, eqm, tabm, figm, log):
    for k, v in PROTECT.items():
        text = text.replace(k, v)
    text = re.sub(r"\\tag\{([^}]+)\}", lambda m: "\\tag{" + eqm.get(m.group(1), m.group(1)) + "}", text)
    text = remap_group(text, r"Eqs?\.", eqm, "eq", log)
    text = remap_group(text, r"Tables?", tabm, "table", log)
    text = remap_group(text, r"Figures?", figm, "figure", log)
    for k, v in PROTECT.items():
        text = text.replace(v, k)
    if ALL_FIGURES[0] in text:
        text = text.replace(*ALL_FIGURES)
        log.append(f"  range of all figures: '{ALL_FIGURES[0]}' -> '{ALL_FIGURES[1]}'")
    return text


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    dry = "--dry" in args
    files = [Path(a) for a in args if a != "--dry"]
    note_path = files[0]
    note = note_path.read_text(encoding="utf-8")
    eqm, tabm, figm = maps(note)
    for name, m in (("equations", eqm), ("tables", tabm), ("figures", figm)):
        changed = {k: v for k, v in m.items() if k != v}
        print(f"{name}: {len(m)} in order; changed {changed}")
    for p in files:
        raw = p.read_text(encoding="utf-8")
        crlf = "\r\n" in raw
        log = []
        new = apply(raw.replace("\r\n", "\n"), eqm, tabm, figm, log)
        print(f"{p.name}: {len(log)} references changed")
        for line in log:
            print(line)
        if not dry and new != raw.replace("\r\n", "\n"):
            p.write_text(new.replace("\n", "\r\n") if crlf else new, encoding="utf-8", newline="")
    if not dry:
        after = note_path.read_text(encoding="utf-8")
        tags = [m.group(1) for m in re.finditer(r"\\tag\{([^}]+)\}", after)]
        assert tags == [str(i + 1) for i in range(len(tags))], tags
        assert not re.search(r"\b(Eqs?\.|Tables?|Figures?)\s*\(?[PQ]\d", after), "placeholder left"
        print("note: tags 1..%d in order, no placeholders left" % len(tags))


if __name__ == "__main__":
    main(sys.argv[1:])
