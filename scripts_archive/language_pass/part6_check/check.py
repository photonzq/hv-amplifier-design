"""Compare protected tokens between an original and a revised Markdown part.

Usage: python check.py ORIGINAL REVISED

Runs one check at a time and prints, for each, whether the two versions agree
and, if not, which items were lost or gained.
"""
import collections
import io
import re
import sys

a_path, b_path = sys.argv[1:3]
A = io.open(a_path, encoding='utf-8', newline='').read()
B = io.open(b_path, encoding='utf-8', newline='').read()


def report(name, xa, xb):
    ca, cb = collections.Counter(xa), collections.Counter(xb)
    lost = ca - cb
    gained = cb - ca
    status = 'same' if not lost and not gained else 'DIFFERENT'
    print('%-34s %-9s (original %d, revised %d)' % (name, status, len(xa), len(xb)))
    for item, k in sorted(lost.items(), key=str):
        print('      lost   x%d  %s' % (k, item))
    for item, k in sorted(gained.items(), key=str):
        print('      gained x%d  %s' % (k, item))


def display_math(t):
    return re.findall(r'^\$\$\n(.*?)\n\$\$$', t, flags=re.S | re.M)


def without_display(t):
    return re.sub(r'^\$\$\n.*?\n\$\$$', ' ', t, flags=re.S | re.M)


def inline_math(t):
    return re.findall(r'\$([^$\n]+?)\$', without_display(t))


def code_spans(t):
    return re.findall(r'`([^`\n]+)`', t)


def plain_text(t):
    t = without_display(t)
    t = re.sub(r'\$[^$\n]+?\$', ' ', t)
    t = re.sub(r'`[^`\n]+`', ' ', t)
    return t


def numbers(t):
    return re.findall(r'\d+(?:[.,]\d+)*', plain_text(t))


UNITS = (r'V/µs|mV/K|K/W|°C/W|°C|dBc|dB|GHz|MHz|kHz|Hz|µF|nF|pF|kΩ|Ω|mA|µA|nA|'
         r'mV|kV|mW|mJ|nC|ns|µs|ms|nH|kV|V|A|W|K|S|s|%|°')


def number_units(t):
    pat = r'(?<![\w.])([−±+≈≤≥]?\d+(?:\.\d+)?(?:[–/]\d+(?:\.\d+)?)?)\s?(%s)(?![A-Za-z])' % UNITS
    return ['%s %s' % m for m in re.findall(pat, plain_text(t))]


def cross_refs(t):
    pat = (r'(?:Eqs?\.|Tables?|Figures?|Figs?\.|Sections?|pp?\.)\s?\(?'
           r'(?:\d+[A-Za-z]?(?:[.–]\d+)*|[A-Z]\b)\)?')
    return re.findall(pat, t)


def identifiers(t):
    toks = re.findall(r'\b[A-Za-z]*\d[\w/–-]*|\b[A-Z]{2,}[A-Za-z]*\b', plain_text(t))
    return toks


def names(t):
    return re.findall(r'\b(?:outi|bp|bn|d1|d2|design [A-C]\d?|onsemi|Toshiba|Fairchild|IXYS|Nexperia)\b', plain_text(t))


def headings(t):
    return [l for l in t.split('\n') if l.startswith('#')]


def table_rows(t):
    return [l for l in t.split('\n') if l.startswith('|')]


def lead_ins(t):
    return re.findall(r'^\*\*[^*]+\*\*', t, flags=re.M)


def nonascii(t):
    return ['U+%04X %s' % (ord(c), c) for c in t if ord(c) > 127]


def quotes(t):
    return re.findall(r'"[^"\n]*"', t)


print('Checks of', b_path, 'against', a_path)
print('CR characters in revised: %d' % B.count('\r'))
print('display equations identical, in order: %s' % (display_math(A) == display_math(B)))
print('headings identical, in order: %s' % (headings(A) == headings(B)))
print('table rows identical, in order: %s' % (table_rows(A) == table_rows(B)))
report('inline math spans', inline_math(A), inline_math(B))
report('inline code spans', code_spans(A), code_spans(B))
report('numbers outside math/code', numbers(A), numbers(B))
report('number-unit pairs', number_units(A), number_units(B))
report('cross-references and pages', cross_refs(A), cross_refs(B))
report('identifiers with digits / caps', identifiers(A), identifiers(B))
report('node, design and maker names', names(A), names(B))
report('bold lead-ins', lead_ins(A), lead_ins(B))
report('non-ASCII characters', nonascii(A), nonascii(B))
report('quoted strings', quotes(A), quotes(B))

# formatting rules
bad = []
for i, l in enumerate(B.split('\n'), 1):
    if l.endswith(' '):
        bad.append((i, 'trailing space'))
    if '\\(' in l or '\\[' in l:
        bad.append((i, 'LaTeX paren delimiter'))
    if l.startswith('$$') or l.startswith('|'):
        continue
    for m in re.finditer(r'(?<!\$)\$(?!\$)([^$\n]+?)\$(?!\$)', l):
        s, e = m.span()
        inner = m.group(1)
        if inner != inner.strip():
            bad.append((i, 'space inside $: ' + m.group(0)))
        if s > 0 and re.match(r'[A-Za-z]', l[s - 1]):
            bad.append((i, 'letter glued before $: ' + l[max(0, s - 10):e]))
print('formatting problems in revised: %d' % len(bad))
for b in bad:
    print('      line %d: %s' % b)

# paragraph structure: non-blank lines directly following another non-blank line
def joined(t):
    ls = t.split('\n')
    out = []
    for i in range(1, len(ls)):
        if ls[i].strip() and ls[i - 1].strip():
            kind = lambda s: ('table' if s.startswith('|') else 'math' if s.startswith('$$') or s.startswith('\\tag') else
                              'list' if re.match(r'^(- |\d+\. )', s) else 'text')
            k = (kind(ls[i - 1]), kind(ls[i]))
            if k not in {('table', 'table'), ('list', 'list')} and 'math' not in k:
                out.append('%s->%s' % k)
    return out
report('adjacent non-blank lines', joined(A), joined(B))

wa = len(re.findall(r"[A-Za-z']+", plain_text(A)))
wb = len(re.findall(r"[A-Za-z']+", plain_text(B)))
print('words outside math/code: original %d, revised %d' % (wa, wb))
