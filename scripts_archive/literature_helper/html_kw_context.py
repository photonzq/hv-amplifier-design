import re, html, sys, io
# usage: html_kw_context.py <html file> <out txt> kw1 kw2 ...
src, out = sys.argv[1], sys.argv[2]
kws = sys.argv[3:]
s = open(src, encoding='utf-8', errors='ignore').read()
seen = set()
with io.open(out, 'w', encoding='utf-8') as f:
    for kw in kws:
        for m in re.finditer(re.escape(kw), s, flags=re.I):
            a = max(0, m.start() - 700)
            b = min(len(s), m.end() + 1200)
            seg = s[a:b]
            txt = re.sub(r'<[^>]+>', ' ', seg)
            txt = html.unescape(re.sub(r'\s+', ' ', txt))
            key = txt[:200]
            if key in seen:
                continue
            seen.add(key)
            links = re.findall(r'href="([^"]+)"', seg)
            f.write('== %s @ %d\n' % (kw, m.start()))
            f.write(txt[:1500] + '\n')
            f.write('LINKS ' + repr([l for l in links if ('pdf' in l.lower() or 'doi' in l.lower())]) + '\n\n')
print('done')
