"""Compare protected tokens between the original and the edited Markdown part.

Usage: python -I compare_tokens.py <original.md> <edited.md>
Prints, for each protected category, the items that were lost or gained.
"""
import re
import sys
from collections import Counter
from pathlib import Path


def remove(pattern, text, flags=0):
    return re.sub(pattern, " ", text, flags=flags)


def extract(text):
    out = {}
    code_re = r"`[^`\n]*`"
    out["code spans"] = Counter(re.findall(code_re, text))
    t = remove(code_re, text)
    disp_re = r"\$\$.*?\$\$"
    out["display math"] = Counter(re.findall(disp_re, t, flags=re.S))
    t = remove(disp_re, t, flags=re.S)
    inl_re = r"\$[^$\n]+\$"
    out["inline math"] = Counter(re.findall(inl_re, t))
    t = remove(inl_re, t)
    url_re = r"https?://[^\s,)]+"
    out["urls"] = Counter(re.findall(url_re, text))
    t = remove(url_re, t)
    out["numbers"] = Counter(re.findall(r"[−±+\-]?\d+(?:[.,]\d+)*", t))
    unit = (r"(?:mA/mm|ppm/V|mV/K|°C/W|pF|nF|µF|nH|kΩ|Ω|kW|W|mV|V|mA|A|GHz|MHz|kHz|Hz|"
            r"ns|µs|ms|s|K|°C|°|%|dBc|dB|mm|nC|MH|F|Vpp)")
    out["number+unit"] = Counter(re.findall(r"\d+(?:\.\d+)?(?:[–-]\d+(?:\.\d+)?)?\s?" + unit + r"(?![A-Za-z])", t))
    xref_re = (r"(?:Eqs?\.\s?\(?\d+\)?(?:[–-]\(?\d+\)?)?|Tables?\s[A-Z0-9]+(?:[–-][A-Z0-9]+)?|"
               r"Figures?\s\d+(?:[–-]\d+)?|Figs?\.\s\d+[a-z]?|Sections?\s\d+(?:\.\d+)?(?:[–-]\d+(?:\.\d+)?)?|"
               r"pp?\.\s[\d–\-]+)")
    out["cross-references"] = Counter(re.findall(xref_re, t))
    words = re.findall(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|"
                       r"hundreds?|thousands?|twofold|tenth|fourth|double)\b", t, flags=re.I)
    out["number words"] = Counter(w.lower() for w in words)
    lines = text.split("\n")
    out["headings"] = Counter(l for l in lines if l.startswith("#"))
    out["table rows"] = Counter(l for l in lines if l.startswith("|"))
    out["bold lead-ins"] = Counter(re.findall(r"\*\*[^*]+\*\*", text))
    names = re.findall(r"\b(?:[A-Z][A-Za-z]*\d[A-Za-z0-9\-]*|[A-Z]{2,}[a-z]*|outi|bp|bn|d1|d2)\b", t)
    out["part, node and acronym names"] = Counter(names)
    return out


def formatting_checks(text, label):
    problems = []
    if "\r" in text:
        problems.append("CR characters present")
    if "\\(" in text or "\\[" in text:
        problems.append("\\( or \\[ present")
    t = re.sub(r"`[^`\n]*`", lambda m: "x" * len(m.group(0)), text)
    t = re.sub(r"\$\$.*?\$\$", lambda m: "x" * len(m.group(0)), t, flags=re.S)
    for m in re.finditer(r"\$[^$\n]+\$", t):
        body = m.group(0)[1:-1]
        if body != body.strip():
            problems.append(f"space just inside $: {m.group(0)}")
        if m.start() > 0 and t[m.start() - 1].isalpha():
            problems.append(f"letter glued before $: ...{t[max(0, m.start()-10):m.end()]}")
    for i, l in enumerate(text.split("\n"), 1):
        if re.search(r"\b\w+iz(e|es|ed|ing|ation)\b", l) and not l.startswith("|"):
            problems.append(f"line {i}: possible -ize spelling: {re.findall(r'\b\w+iz(?:e|es|ed|ing|ation)\b', l)}")
    print(f"[{label}] formatting problems: {problems if problems else 'none'}")


def main():
    a = Path(sys.argv[1]).read_text(encoding="utf-8")
    b = Path(sys.argv[2]).read_text(encoding="utf-8")
    ea, eb = extract(a), extract(b)
    all_ok = True
    for key in ea:
        lost = ea[key] - eb[key]
        gained = eb[key] - ea[key]
        if lost or gained:
            all_ok = False
            print(f"== {key}: lost {dict(lost)}; gained {dict(gained)}")
        else:
            print(f"== {key}: identical ({sum(ea[key].values())} items)")
    ref_a = a[a.index("## References"):]
    ref_b = b[b.index("## References"):]
    print("== References block identical:", ref_a == ref_b)
    sec8_a = a[a.index("## 8. Files"):a.index("## Appendix")]
    sec8_b = b[b.index("## 8. Files"):b.index("## Appendix")]
    print("== Section 8 block identical:", sec8_a == sec8_b)
    formatting_checks(a, "original")
    formatting_checks(b, "edited")
    print("ALL PROTECTED TOKENS IDENTICAL" if all_ok else "DIFFERENCES FOUND")


if __name__ == "__main__":
    main()
