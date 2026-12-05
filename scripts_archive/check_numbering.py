"""Numbering checks of the note: equations in order, unique and each one cited; every numbered
table and figure in order and cited outside its own caption (and, for a figure, outside its image
line); no placeholder numbers (P1, Q1 ...) left.

Usage: python check_numbering.py <note.md>
"""
import re
import sys


def expand(body):
    """Numbers named in a reference such as '7', '7–9', '4, 6 and 8' or '(38)–(41)'."""
    nums = set()
    for a, b in re.findall(r"\(?(\d+)\)?(?:\s*[–-]\s*\(?(\d+)\)?)?", body):
        lo, hi = int(a), int(b) if b else int(a)
        if hi >= lo and hi - lo < 60:
            nums |= set(range(lo, hi + 1))
    return nums


def main(path):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t = open(path, encoding="utf-8").read()
    ref_tail = r"((?:\(?\d+\)?)(?:\s*(?:–|-|,|and|or|to)\s*\(?\d+\)?)*)"

    eqs = [int(m) for m in re.findall(r"\\tag\{(\d+)\}", t)]
    print("equations:", len(eqs), "in order:", eqs == list(range(1, len(eqs) + 1)),
          "unique:", len(set(eqs)) == len(eqs))
    cited = set()
    for m in re.finditer(r"\bEqs?\.\s*" + ref_tail, t):
        cited |= expand(m.group(1))
    print("equations never cited:", sorted(set(eqs) - cited))

    for word, head in (("Table", r"^\*Table (\d+)\."), ("Figure", r"^!\[Figure (\d+)\]")):
        nums = [int(n) for n in re.findall(head, t, re.M)]
        print(f"{word.lower()}s:", len(nums), "in order:", nums == list(range(1, len(nums) + 1)))
        # remove the captions and image lines, then collect every reference
        body = re.sub(r"^\*(?:Table|Figure) \d+\..*$", "", t, flags=re.M)
        body = re.sub(r"^!\[Figure \d+\]\(.*\)$", "", body, flags=re.M)
        cited = set()
        for m in re.finditer(rf"\b{word}s?\s+" + ref_tail, body):
            cited |= expand(m.group(1))
        print(f"   {word.lower()}s never cited outside their caption:", sorted(set(nums) - cited))
        print(f"   {word.lower()} numbers cited that do not exist:", sorted(n for n in cited if n not in nums))

    left = re.findall(r"\b(?:Eqs?\.|Tables?|Figures?)\s*\(?[PQ]\d+", t) + re.findall(r"\\tag\{[PQ]\d+\}", t)
    print("placeholders left:", left)


if __name__ == "__main__":
    main(sys.argv[1])
