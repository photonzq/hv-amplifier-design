import re, html, sys, io
# usage: teachpress_bib.py <html file> <out txt> [filter regex on title]
src, out = sys.argv[1], sys.argv[2]
flt = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
s = open(src, encoding='utf-8', errors='ignore').read()
s2 = html.unescape(re.sub(r'<br\s*/?>', '\n', s))
entries = re.findall(r'@(article|inproceedings|book|incollection|patent|phdthesis|misc|techreport|inbook)\{(.*?)tppubtype\s*=\s*\{[^}]*\}', s2, flags=re.S | re.I)
def field(e, name):
    m = re.search(r'\b' + name + r'\s*=\s*\{(.*?)\},', e, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
seen = set()
n = 0
with io.open(out, 'w', encoding='utf-8') as f:
    for typ, e in entries:
        t = field(e, 'title')
        if t in seen:
            continue
        seen.add(t)
        if flt and not flt.search(t + ' ' + field(e, 'abstract')[:0]):
            continue
        n += 1
        f.write('TITLE: %s\nAUTH: %s\nYEAR: %s\nVENUE: %s %s %s\nURL: %s\nDOI: %s\n\n' % (
            t, field(e, 'author'), field(e, 'year'), field(e, 'journal'), field(e, 'booktitle'), field(e, 'volume'),
            field(e, 'url'), field(e, 'doi')))
print('entries', len(entries), 'unique', len(seen), 'written', n)
