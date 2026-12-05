"""Compare protected tokens between two versions of a Markdown part.

Usage: python compare_tokens.py ORIGINAL.md EDITED.md

Prints, per check, the tokens that differ between the two files (as
multisets), so that a language edit can be confirmed to leave numbers,
mathematics, code spans, cross-references, table rows and headings intact.
"""
import re
import sys
from collections import Counter

UNITS = [
    "V/µs", "mV/K", "%/K", "kΩ", "MΩ", "Ω", "pF", "nF", "µF", "mA", "µA", "A",
    "mV", "µV", "V", "kHz", "MHz", "GHz", "Hz", "dB", "mS", "W", "ns", "µs",
    "ms", "°C", "°", "%", "K",
]


def read(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    return raw, raw.decode("utf-8")


def split_sections(text):
    parts = re.split(r"(?m)^(#{2,3} .*)$", text)
    sections = {"(preamble)": parts[0]}
    for i in range(1, len(parts), 2):
        sections[parts[i].strip()] = parts[i + 1]
    return sections


def tokens(text):
    out = {}
    lines = text.split("\n")
    out["table rows"] = Counter(l for l in lines if l.startswith("|"))
    out["headings"] = Counter(l for l in lines if l.startswith("#"))
    out["images"] = Counter(re.findall(r"!\[[^\]]*\]\([^)]*\)", text))
    body = "\n".join(l for l in lines if not l.startswith("|"))
    display = re.findall(r"\$\$(.*?)\$\$", body, flags=re.S)
    out["display math"] = Counter(d.strip() for d in display)
    body = re.sub(r"\$\$(.*?)\$\$", " DISPLAYMATH ", body, flags=re.S)
    inline = re.findall(r"\$([^$\n]+?)\$", body)
    out["inline math"] = Counter(inline)
    body = re.sub(r"\$([^$\n]+?)\$", " INLINEMATH ", body)
    out["code spans"] = Counter(re.findall(r"`([^`]+)`", body))
    body = re.sub(r"`([^`]+)`", " CODESPAN ", body)
    out["urls"] = Counter(re.findall(r"https?://\S+", body))
    ref_re = (r"Eqs?\.\s*\(?\d+\)?(?:\s*(?:–|and|-)\s*\(?\d+\)?)*"
              r"|Tables?\s+[A-Z0-9]+\b|Figures?\s+\d+|Sections?\s+\d+(?:\.\d+)*"
              r"(?:\s+and\s+\d+(?:\.\d+)*)?|Fig\.\s*[\d-]+|p\.\s*\d+")
    out["cross-references"] = Counter(re.findall(ref_re, body))
    words = []
    for w in body.split():
        w = w.strip(",.;:()[]*'\"")
        w = re.sub(r"'s$", "", w)
        if re.search(r"\d", w):
            words.append(w)
    out["words with digits"] = Counter(words)
    unit_alt = "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True))
    num = r"[−±+]?\d+(?:[.,]\d+)?(?:\s?\d{3})*(?:[–-]\d+(?:\.\d+)?)?"
    pairs = re.findall(r"(" + num + r")\s?(" + unit_alt + r")(?![A-Za-z])", body)
    out["number-unit pairs"] = Counter(f"{a} {b}" for a, b in pairs)
    return out


def compare(label, a, b):
    ok = True
    for key in a:
        only_a = a[key] - b[key]
        only_b = b[key] - a[key]
        if only_a or only_b:
            ok = False
            print(f"[{label}] {key}: DIFFERENT")
            for t, n in sorted(only_a.items()):
                print(f"    only in original ({n}x): {t}")
            for t, n in sorted(only_b.items()):
                print(f"    only in edited   ({n}x): {t}")
    return ok


def format_checks(raw, text):
    print("CR characters:", raw.count(b"\r"))
    print("\\( or \\[ outside display blocks:",
          len(re.findall(r"\\\(|\\\[", text)))
    body = re.sub(r"\$\$(.*?)\$\$", " ", text, flags=re.S)
    bad_space, glued = [], []
    for m in re.finditer(r"\$([^$\n]+?)\$", body):
        inner = m.group(1)
        if inner != inner.strip():
            bad_space.append(m.group(0))
        if m.start() > 0 and re.match(r"[A-Za-z0-9]", body[m.start() - 1]):
            glued.append(body[max(0, m.start() - 10):m.end()])
    print("inline math with space just inside $:", bad_space)
    print("letter or digit glued before opening $:", glued)
    prev_blank = True
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\d+\. ", line) and not prev_blank:
            print(f"numbered item without blank line before it, line {i}")
        prev_blank = (line.strip() == "")


def main():
    raw_a, a = read(sys.argv[1])
    raw_b, b = read(sys.argv[2])
    print("== whole file ==")
    ok = compare("whole", tokens(a), tokens(b))
    print("whole-file tokens identical:", ok)
    print("== per section ==")
    sa, sb = split_sections(a), split_sections(b)
    print("section headings identical:", list(sa) == list(sb))
    for name in sa:
        if name in sb:
            same = compare(name, tokens(sa[name]), tokens(sb[name]))
            print(f"{name}: {'identical' if same else 'DIFFERENT'}")
    print("== format of edited file ==")
    format_checks(raw_b, b)


if __name__ == "__main__":
    main()
