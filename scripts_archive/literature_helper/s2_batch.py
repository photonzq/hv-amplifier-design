import json, sys, io, urllib.request
# usage: s2_batch.py <out json> id1 id2 ...   (ids like DOI:10.xxx or a search title via 'TITLE:...')
# Generic User-Agent; no email or key anywhere.
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
out = sys.argv[1]
ids = sys.argv[2:]
fields = 'title,year,venue,externalIds,abstract,openAccessPdf,authors'
req = urllib.request.Request('https://api.semanticscholar.org/graph/v1/paper/batch?fields=' + fields,
                             data=json.dumps({'ids': ids}).encode('utf-8'),
                             headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=60) as r:
    res = json.loads(r.read().decode('utf-8'))
json.dump(res, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for i, p in zip(ids, res):
    print('=====', i)
    if not p:
        print('  not found')
        continue
    au = ', '.join(a['name'] for a in (p.get('authors') or [])[:6])
    print('  TITLE:', p.get('title'), '|', p.get('year'), '|', p.get('venue'))
    print('  AUTH:', au)
    print('  OA:', (p.get('openAccessPdf') or {}).get('url'))
    print('  ABSTRACT:', p.get('abstract'))
