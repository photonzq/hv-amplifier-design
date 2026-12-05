"""One-off edit: renumber equations, tables and figures in reading order after add_rayleigh_explanation.py added
the Rayleigh law for the small-signal stroke per volt (Eq. (Q1)) to Section 5.16's position noise.

The script numbers every equation tag, every numbered table caption and every figure image in the order in
which they appear in the note, maps old numbers (and placeholders) to new ones, and rewrites every reference in
the note and in the other files given, printing each change with its context.  References to other documents
are protected: the THS3001 data sheet's "Table 7-1", Fleming's "Eq. 12" (cited as "Fig. 2 and Eq. 12") and the
input cascode Q5 in "Eq. (33) and Q5".  Bassiri-Gharb et al.'s Eq. (2), written "their Eq. (2)" in Section 5.16 and
"its Eq. (2)" in the references, is protected as well; that entry was added after this run, which mapped Eq. (2) to
itself, so that later copies of the script keep it.  Lettered tables (A-G) are not numbered and stay as they are.
Same logic as renumber_for_position_noise.py.

Usage: python renumber_for_rayleigh.py <note.md> [other files ...] [--dry]
"""
import re
import sys
from pathlib import Path

PROTECT = {"Table 7-1": "\x00T71\x00", "Fig. 2 and Eq. 12": "\x00F2E12\x00", "Eq. (33) and Q5": "\x00E33Q5\x00",
           "their Eq. (2) (N. Bassiri-Gharb": "\x00BGE2T\x00", "its Eq. (2) on p. 124104-1": "\x00BGE2R\x00"}
TOK = r"\(?[PQ]?\d+\)?"
SEP = r"\s*(?:–|-|,|and|or|to)\s*"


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
