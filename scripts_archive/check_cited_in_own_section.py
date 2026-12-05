"""Check that every numbered or lettered figure and table is cited in the body text
of the section (## or ### heading) that holds its caption.

Usage: python check_cited_in_own_section.py <note.md>

Captions ('*Table N. ...*', '*Figure N. ...*') and image lines ('![Figure N](...)')
do not count as citations. Lists such as 'Tables 21-22', 'Figures 12, 14 and 16'
and 'Tables E and F' are expanded.
"""
import re
import sys

ITEM = r"(?:\d+|[A-G])"
TAIL = r"(" + ITEM + r"(?:\s*(?:–|-|,|and|or|to)\s*" + ITEM + r")*)"


def expand(body):
    names = set()
    for a, b in re.findall(r"(\d+|[A-G])(?:\s*[–-]\s*(\d+|[A-G]))?", body):
        if b and a.isdigit() and b.isdigit() and 0 <= int(b) - int(a) < 60:
            names |= {str(n) for n in range(int(a), int(b) + 1)}
        elif b and a.isalpha() and b.isalpha():
            names |= {chr(c) for c in range(ord(a), ord(b) + 1)}
        else:
            names.add(a)
            if b:
                names.add(b)
    return names


def main(path):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lines = open(path, encoding="utf-8").read().split("\n")
    sections = []  # (heading, start, end)
    starts = [i for i, l in enumerate(lines) if re.match(r"^#{2,3} ", l)]
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        sections.append((lines[s], s, e))
    problems = 0
    for heading, s, e in sections:
        block = lines[s:e]
        owned = []
        for l in block:
            m = re.match(r"^\*(Table|Figure) (" + ITEM + r")\.", l)
            if m:
                owned.append((m.group(1), m.group(2)))
        if not owned:
            continue
        body = "\n".join(
            l for l in block
            if not re.match(r"^\*(Table|Figure) " + ITEM + r"\.", l)
            and not re.match(r"^!\[Figure " + ITEM + r"\]", l)
        )
        cited = {"Table": set(), "Figure": set()}
        for word in ("Table", "Figure"):
            for m in re.finditer(r"\b" + word + r"s?\s+" + TAIL, body):
                cited[word] |= expand(m.group(1))
        for word, name in owned:
            if name not in cited[word]:
                problems += 1
                print(f"{word} {name} is not cited in its own section: {heading}")
    print("problems:", problems)


if __name__ == "__main__":
    main(sys.argv[1])
