"""Compare protected tokens between an original and an edited Markdown part.

Usage: python check_tokens.py ORIGINAL EDITED

Prints, for each token class, the tokens whose counts differ, and a few
formatting checks on the edited file. Nothing is written.
"""
import collections
import re
import sys


def read(path):
    raw = open(path, 'rb').read()
    return raw, raw.decode('utf-8')


DISPLAY = re.compile(r'\$\$(.*?)\$\$', re.S)
INLINE = re.compile(r'\$([^$\n]+?)\$')
CODE = re.compile(r'`[^`\n]+`')
URL = re.compile(r'https?://[^\s)>\]]+')
XREF = re.compile(
    r'\b(?:Eqs?\.|Tables?|Figures?|Sections?)\s*'
    r'\(?[0-9A-G]+(?:\.[0-9]+)*\)?'
    r'(?:\s*(?:,|–|and|or|in)\s*(?:Section\s*)?\(?[0-9A-G]+(?:\.[0-9]+)*\)?)*')
NUMBER = re.compile(r'(?<![\w.])[−±-]?\d+(?:[.,]\d+)?(?:\s*(?:%|[A-Za-zµΩ°]+(?:/[A-Za-z√µ]+)*))?')
CAPS = re.compile(r'\b(?:[A-Z][A-Z0-9]+|\d[A-Z]\d+|[A-Z]{2,}-\d+)\b')
NODES = re.compile(r'\b(?:bp|bn|outi|d1|d2)\b')
BOLD = re.compile(r'\*\*[^*\n]+\*\*')
ITALIC_LEAD = re.compile(r'^(?:- )?\*[^*\n]+?\*', re.M)


def strip_math_code(text):
    text = DISPLAY.sub(' ', text)
    text = CODE.sub(' ', text)
    text = INLINE.sub(' ', text)
    return text


def tokens(text):
    out = {}
    out['display'] = [m.group(0) for m in DISPLAY.finditer(text)]
    no_disp = DISPLAY.sub(' ', text)
    out['code'] = CODE.findall(no_disp)
    no_code = CODE.sub(' ', no_disp)
    out['inline'] = ['$' + m.group(1) + '$' for m in INLINE.finditer(no_code)]
    plain = strip_math_code(text)
    out['url'] = URL.findall(text)
    out['xref'] = [re.sub(r'\s+', ' ', m.group(0)) for m in XREF.finditer(plain)]
    # numbers outside headings/table rows (those are compared whole)
    body = '\n'.join(l for l in plain.split('\n')
                     if not l.startswith('|') and not l.startswith('#'))
    out['number'] = [re.sub(r'\s+', ' ', m.group(0)) for m in NUMBER.finditer(body)]
    out['xref_simple'] = [re.sub(r'\s+', ' ', x) for x in re.findall(
        r'(?:Eqs?\.|Tables?|Figures?|Sections?)\s*\(?[0-9A-G]+(?:\.\d+)?', plain)]
    out['bare_number'] = re.findall(r'(?<![\w.])[−±+-]?\d+(?:[.,]\d+)?', body)
    out['words_and_units'] = re.findall(
        r'(?<![\w.])\d+(?:\.\d+)?\s?(?:%|[µkMmnpG]?(?:V|A|W|Ω|F|Hz|S|s|K|H|C)\b(?:/[A-Za-zµ√]+)*)', body)
    out['caps'] = CAPS.findall(body)
    out['nodes'] = NODES.findall(body)
    lines = text.split('\n')
    out['heading'] = [l for l in lines if l.startswith('#')]
    out['table_row'] = [l for l in lines if l.startswith('|')]
    out['bold'] = BOLD.findall(text)
    out['italic_lead'] = [m.group(0) for m in ITALIC_LEAD.finditer(text)]
    out['caption_label'] = re.findall(r'^\*(?:Figure|Table) [0-9A-Z]+\.', text, re.M)
    out['image'] = re.findall(r'!\[[^\]]*\]\([^)]*\)', text)
    out['nonascii'] = [ch for ch in text if ord(ch) > 127]
    return out


def compare(a, b, ordered=False):
    if ordered:
        return a == b, None
    ca, cb = collections.Counter(a), collections.Counter(b)
    diff = {}
    for k in set(ca) | set(cb):
        if ca[k] != cb[k]:
            diff[k] = (ca[k], cb[k])
    return not diff, diff


def format_checks(raw, text):
    print('--- format checks on edited file')
    print('CR bytes:', raw.count(b'\r'))
    print('ends with:', repr(raw[-12:]))
    bad_paren = re.findall(r'\\\(|\\\)|\\\[|\\\]', text)
    print('\\( \\) \\[ \\] occurrences:', len(bad_paren))
    no_disp = DISPLAY.sub(lambda m: ' ' * len(m.group(0)), text)
    no_code = CODE.sub(lambda m: ' ' * len(m.group(0)), no_disp)
    for m in INLINE.finditer(no_code):
        inner = m.group(1)
        if inner != inner.strip():
            print('space inside $..$:', repr(m.group(0)))
        start = m.start()
        if start > 0 and re.match(r'[A-Za-z0-9]', no_code[start - 1]):
            print('glued before $:', repr(no_code[max(0, start - 15):m.end()]))
    # hard wraps: two consecutive non-blank lines outside $$ blocks,
    # tables and lists
    lines = text.split('\n')
    in_disp = False
    prev_prose = False
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if s == '$$':
            in_disp = not in_disp
            prev_prose = False
            continue
        if in_disp or not s or l.startswith('|') or l.startswith('- ') \
                or l.startswith('#') or l.startswith('!['):
            prev_prose = False
            continue
        if prev_prose:
            print('possible hard wrap at line', i, ':', l[:60])
        prev_prose = True
    # blank line between blocks
    for i in range(1, len(lines)):
        a, b = lines[i - 1], lines[i]
        if a.strip() and b.strip():
            pair_ok = (a.startswith('|') and b.startswith('|')) or \
                      (a.startswith('- ') and b.startswith('- ')) or \
                      a.strip() == '$$' or b.strip() == '$$' or in_display_block(lines, i)
            if not pair_ok:
                print('no blank line between lines', i, 'and', i + 1, ':', a[:40], '|', b[:40])


def in_display_block(lines, i):
    count = sum(1 for l in lines[:i] if l.strip() == '$$')
    return count % 2 == 1


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    raw_a, a = read(sys.argv[1])
    raw_b, b = read(sys.argv[2])
    ta, tb = tokens(a), tokens(b)
    all_ok = True
    for key in ta:
        ordered = key in ('display', 'heading', 'table_row', 'image')
        ok, diff = compare(ta[key], tb[key], ordered)
        if ok:
            print(f'{key:14s} same ({len(ta[key])} tokens)')
        else:
            all_ok = False
            print(f'{key:14s} DIFFERS')
            if diff is None:
                for x, y in zip(ta[key], tb[key]):
                    if x != y:
                        print('   orig:', x[:120])
                        print('   new :', y[:120])
                if len(ta[key]) != len(tb[key]):
                    print('   lengths', len(ta[key]), len(tb[key]))
            else:
                for k, (na, nb) in sorted(diff.items(), key=lambda x: str(x[0])):
                    print(f'   {k!r}: orig {na}, new {nb}')
    format_checks(raw_b, b)
    print('ALL TOKEN CLASSES MATCH' if all_ok else 'SOME TOKEN CLASSES DIFFER')


if __name__ == '__main__':
    main()
