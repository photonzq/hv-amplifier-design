"""Print every 'Table(s) <list>' match whose numbers exceed a limit, with context.

Usage: python find_table_refs.py <note.md> <largest table number>
"""
import re
import sys

REF_TAIL = r"((?:\(?\d+\)?)(?:\s*(?:–|-|,|and|or|to)\s*\(?\d+\)?)*)"


def expand(body):
    nums = set()
    for a, b in re.findall(r"\(?(\d+)\)?(?:\s*[–-]\s*\(?(\d+)\)?)?", body):
        lo, hi = int(a), int(b) if b else int(a)
        if hi >= lo and hi - lo < 60:
            nums |= set(range(lo, hi + 1))
    return nums


def main(path, limit):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t = open(path, encoding="utf-8").read()
    for m in re.finditer(r"\bTables?\s+" + REF_TAIL, t):
        nums = expand(m.group(1))
        if any(n > limit for n in nums):
            line = t.count("\n", 0, m.start()) + 1
            print(line, repr(t[max(0, m.start() - 120): m.end() + 80]))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
