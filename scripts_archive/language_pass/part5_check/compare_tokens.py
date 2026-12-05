"""Compare the protected tokens of two versions of a Markdown part, section by section.

Usage: python compare_tokens.py ORIGINAL.md EDITED.md
"""
import collections
import re
import sys

A = open(sys.argv[1], encoding='utf-8', newline='').read()
B = open(sys.argv[2], encoding='utf-8', newline='').read()
print('CR in edited file:', '\r' in B, '| ends with newline:', B.endswith('\n'))

DISPLAY = re.compile(r'\$\$.*?\$\$', re.S)
CODE = re.compile(r'`[^`]+`')
INLINE = re.compile(r'(?<!\$)\$(?!\$).+?(?<!\$)\$(?!\$)')
UNIT = (r'(%|°|dBc|dB|V/µs|nV/√Hz|kΩ|Ω|MHz|kHz|GHz|Hz|pF|nF|µF|µs|ns|ms|'
        r'mV|mA|mS|V|A|W|K|S)(?![A-Za-z])')


def sections(t):
    return [p for p in re.split(r'(?m)^(?=### )', t) if p.strip()]


def plain_text(t):
    t = DISPLAY.sub(' ', t)
    t = CODE.sub(' ', t)
    return INLINE.sub(' ', t)


def extract(t):
    d = {}
    d['display'] = DISPLAY.findall(t)
    t2 = DISPLAY.sub(' ', t)
    d['code'] = CODE.findall(t2)
    t3 = CODE.sub(' ', t2)
    d['inline'] = INLINE.findall(t3)
    p = plain_text(t)
    d['numbers'] = re.findall(r'[−+±]?\d+(?:\.\d+)?', p)
    d['num_unit'] = [a + ' ' + b for a, b in re.findall(r'(\d+(?:\.\d+)?)\s?' + UNIT, p)]
    d['xref'] = [x.rstrip('.)') for x in re.findall(
        r'\b(?:Eqs?\.|Tables?|Figures?|Fig\.|Sections?)\s*\(?[0-9A-Z][0-9A-Za-z.–\-]*\)?', p)]
    d['pages'] = re.findall(r'\bpp?\.\s*\d[\d–\-]*', p)
    d['bold'] = re.findall(r'\*\*[^*]+\*\*', t)
    d['images'] = re.findall(r'!\[[^\]]*\]\([^)]*\)', t)
    d['urls'] = re.findall(r'https?://\S+', t)
    d['headings'] = re.findall(r'(?m)^#.*$', t)
    d['tablerows'] = re.findall(r'(?m)^\|.*$', t)
    d['captions'] = re.findall(r'(?m)^\*(Table|Figure) (\d+)\.', t)
    d['quoted'] = re.findall(r'"[^"]+"', p)
    return d


ORDERED = ('display', 'headings', 'tablerows', 'images', 'captions')
ok = True
SA, SB = sections(A), sections(B)
print('sections:', len(SA), len(SB))
for a, b in zip(SA, SB):
    ea, eb = extract(a), extract(b)
    name = a.splitlines()[0][:50]
    for k in ea:
        if k in ORDERED:
            if ea[k] != eb[k]:
                ok = False
                print(f'[{name}] {k}: ordered list differs')
        else:
            ca, cb = collections.Counter(ea[k]), collections.Counter(eb[k])
            if ca != cb:
                ok = False
                print(f'[{name}] {k}: multiset differs')
                print('   only in original:', list((ca - cb).elements()))
                print('   only in edited:  ', list((cb - ca).elements()))
    print(f'[{name}] token counts:', {k: len(v) for k, v in eb.items()})
print('ALL PROTECTED TOKENS MATCH' if ok else 'DIFFERENCES FOUND')

NW = (r'\b(one|two|three|four|five|six|seven|eight|nine|ten|twice|half|third|quarter|'
      r'tenfold|double|doubles|doubled|single)\b')
ca = collections.Counter(w.lower() for w in re.findall(NW, A, flags=re.I))
cb = collections.Counter(w.lower() for w in re.findall(NW, B, flags=re.I))
print('number words only in original:', dict(ca - cb), '| only in edited:', dict(cb - ca))

sa = collections.Counter(ch for ch in A if ord(ch) > 127)
sb = collections.Counter(ch for ch in B if ord(ch) > 127)
print('non-ASCII only in original:', {hex(ord(k)): v for k, v in (sa - sb).items()},
      '| only in edited:', {hex(ord(k)): v for k, v in (sb - sa).items()})

print('LaTeX paren/bracket delimiters present:', bool(re.search(r'\\\(|\\\[', B)))
t3 = CODE.sub(' ', DISPLAY.sub(' ', B))
inl = re.findall(r'(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)', t3)
print('inline math with a space just inside a dollar:', [m for m in inl if m != m.strip()])
glued = []
for m in INLINE.finditer(t3):
    before = t3[max(0, m.start() - 12):m.start()]
    if before and before[-1].isalnum():
        glued.append(before + m.group(0)[:15])
print('letter or digit glued before an opening dollar:', glued)

lines = B.split('\n')
in_display = False
for j, line in enumerate(lines):
    if line.strip() == '$$':
        in_display = not in_display
        continue
    if in_display or j == 0:
        continue
    prev = lines[j - 1]
    if line.startswith('- ') and prev.strip() and not prev.startswith('- '):
        print('list starts without a blank line before it, line', j + 1)
    if (line.strip() and prev.strip() and prev.strip() != '$$'
            and not line.startswith(('- ', '|')) and not prev.startswith(('- ', '|'))):
        print('consecutive text lines (possible hard wrap), lines', j, j + 1)
print('line count:', len(A.split('\n')), '->', len(lines))
