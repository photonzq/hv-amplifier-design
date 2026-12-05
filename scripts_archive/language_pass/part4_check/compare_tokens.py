"""Compare a Markdown note part before and after a language pass.

Usage: python compare_tokens.py ORIGINAL.md EDITED.md

Prints, for each category, the items that differ between the two files:
headings, table rows, image lines, display-math blocks (all in order),
and the multisets of inline math, code spans, URLs, cross-references,
numbers, number-unit pairs and non-ASCII characters. Also checks line
endings, hard-wrapped paragraphs and the spacing rules around $...$.
"""
import collections
import re
import sys


def read(path):
    raw = open(path, 'rb').read()
    return raw, raw.decode('utf-8')


def display_blocks(text):
    return re.findall(r'^\$\$\n(.*?)\n\$\$$', text, flags=re.S | re.M)


def strip_display(text):
    return re.sub(r'^\$\$\n.*?\n\$\$$', ' ', text, flags=re.S | re.M)


def inline_math(text):
    return re.findall(r'(?<!\$)\$(?!\$)([^$\n]+?)\$(?!\$)', strip_display(text))


def code_spans(text):
    return re.findall(r'`[^`\n]+`', text)


def plain(text):
    t = strip_display(text)
    t = re.sub(r'(?<!\$)\$(?!\$)[^$\n]+?\$(?!\$)', ' ', t)
    t = re.sub(r'`[^`\n]+`', ' ', t)
    return t


REF = re.compile(
    r'(?:Eqs?\.|Equations?|Tables?|Figures?|Fig\.|Sections?|item)\s*\(?'
    r'\d+(?:\.\d+)?\)?(?:\s*(?:[–-]|and|to)\s*\(?\d+(?:\.\d+)?\)?)?')
NUM = re.compile(r'[−±+-]?\d+(?:[.,]\d+)*')
NUM_UNIT = re.compile(
    r'[−±+-]?\d+(?:[.,]\d+)*(?:[–/]\d+(?:[.,]\d+)*)*'
    r'(?:\s?(?:%|°C?|[kMGmunpµ]?(?:V/µs|Ω|V|A|W|Hz|F|s|K/W|K|dB|mm|nC)\b))?')
URL = re.compile(r'https?://[^\s)>\]]+')


def diff_multiset(name, a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    lost = ca - cb
    gained = cb - ca
    status = 'same' if not lost and not gained else 'DIFFERENT'
    print(f'{name}: {sum(ca.values())} before, {sum(cb.values())} after, {status}')
    for k, v in sorted(lost.items()):
        print(f'    only before (x{v}): {k!r}')
    for k, v in sorted(gained.items()):
        print(f'    only after  (x{v}): {k!r}')


def diff_ordered(name, a, b):
    status = 'same' if a == b else 'DIFFERENT'
    print(f'{name}: {len(a)} before, {len(b)} after, {status}')
    if a != b:
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                print(f'    first difference at item {i}:')
                print(f'      before: {x!r}')
                print(f'      after : {y!r}')
                break


def main():
    raw_a, a = read(sys.argv[1])
    raw_b, b = read(sys.argv[2])
    print('line endings after:', 'CRLF present' if b'\r' in raw_b else 'LF only')
    print('ends with newline:', raw_b.endswith(b'\n'))

    lines_a, lines_b = a.split('\n'), b.split('\n')
    diff_ordered('headings', [l for l in lines_a if l.startswith('#')],
                 [l for l in lines_b if l.startswith('#')])
    diff_ordered('table rows', [l for l in lines_a if l.startswith('|')],
                 [l for l in lines_b if l.startswith('|')])
    diff_ordered('image lines', [l for l in lines_a if l.startswith('![')],
                 [l for l in lines_b if l.startswith('![')])
    cap = re.compile(r'^\*(Table|Figure) (\d+)\.')
    diff_ordered('caption labels',
                 [cap.match(l).group(0) for l in lines_a if cap.match(l)],
                 [cap.match(l).group(0) for l in lines_b if cap.match(l)])
    diff_ordered('display math', display_blocks(a), display_blocks(b))
    diff_multiset('inline math', inline_math(a), inline_math(b))
    diff_multiset('code spans', code_spans(a), code_spans(b))
    diff_multiset('URLs', URL.findall(a), URL.findall(b))
    diff_multiset('cross-references', REF.findall(plain(a)), REF.findall(plain(b)))
    diff_multiset('numbers (outside math and code)', NUM.findall(plain(a)),
                  NUM.findall(plain(b)))
    diff_multiset('number-unit tokens', [m.strip() for m in NUM_UNIT.findall(plain(a))],
                  [m.strip() for m in NUM_UNIT.findall(plain(b))])
    diff_multiset('non-ASCII characters',
                  [f'U+{ord(c):04X} {c}' for c in a if ord(c) > 127],
                  [f'U+{ord(c):04X} {c}' for c in b if ord(c) > 127])

    # Hard wraps: two consecutive non-blank lines that are not table, list,
    # heading or display-math lines.
    def special(l):
        return (l.startswith(('|', '#', '- ', '$$', '![')) or re.match(r'^\d+\. ', l)
                or l == '')
    in_math = False
    wraps = []
    for i in range(len(lines_b) - 1):
        l, m = lines_b[i], lines_b[i + 1]
        if l == '$$':
            in_math = not in_math
            continue
        if in_math:
            continue
        if l and m and not special(l) and not special(m):
            wraps.append(i + 1)
        if l and m and not special(l) and (m.startswith(('- ', '|')) or re.match(r'^\d+\. ', m)):
            wraps.append(f'{i + 1} (block starts without blank line)')
    print('possible hard wraps / missing blank lines at lines:', wraps or 'none')

    # Math spacing rules.
    t = strip_display(b)
    bad = []
    for m in re.finditer(r'(?<!\$)\$(?!\$)([^$\n]+?)\$(?!\$)', t):
        body = m.group(1)
        if body != body.strip():
            bad.append(('space inside $', m.group(0)))
        start = m.start()
        if start > 0 and re.match(r'[A-Za-z0-9]', t[start - 1]):
            bad.append(('glued before $', t[max(0, start - 10):m.end()]))
    if '\\(' in b or '\\[' in b:
        bad.append(('\\( or \\[ found', ''))
    print('math spacing problems:', bad or 'none')

    # Trailing spaces.
    trail = [i + 1 for i, l in enumerate(lines_b) if l != l.rstrip(' \t')]
    print('lines with trailing spaces:', trail or 'none')


if __name__ == '__main__':
    main()
