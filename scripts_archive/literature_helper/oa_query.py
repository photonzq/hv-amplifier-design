import json, sys, io, urllib.request, urllib.parse
# usage: oa_query.py search "<query>" [n]   |   oa_query.py doi <doi>
# Generic User-Agent only; no email anywhere.
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
mode = sys.argv[1]
UA = {'User-Agent': 'Mozilla/5.0'}
def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode('utf-8'))
def show(w):
    print('TITLE:', w.get('display_name'))
    au = ', '.join(a['author']['display_name'] for a in w.get('authorships', [])[:8])
    print('  AUTH:', au)
    hv = w.get('primary_location') or {}
    src = (hv.get('source') or {}).get('display_name')
    bib = w.get('biblio') or {}
    print('  VENUE:', src, bib.get('volume'), bib.get('issue'), bib.get('first_page'), '-', bib.get('last_page'), ' YEAR:', w.get('publication_year'))
    print('  DOI:', w.get('doi'), ' cited_by:', w.get('cited_by_count'))
    oa = w.get('open_access') or {}
    print('  OA:', oa.get('is_oa'), oa.get('oa_status'), oa.get('oa_url'))
    for l in w.get('locations', []):
        if l.get('pdf_url') or l.get('is_oa'):
            print('    loc:', l.get('landing_page_url'), '| pdf:', l.get('pdf_url'), '| ver:', l.get('version'))
if mode == 'search':
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    q = urllib.parse.quote(sys.argv[2])
    d = get('https://api.openalex.org/works?search=%s&per_page=%d' % (q, n))
    for w in d.get('results', []):
        show(w)
elif mode == 'doi':
    d = get('https://api.openalex.org/works/https://doi.org/' + sys.argv[2])
    show(d)
elif mode == 'title':
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    q = urllib.parse.quote(sys.argv[2])
    d = get('https://api.openalex.org/works?filter=title.search:%s&per_page=%d' % (q, n))
    for w in d.get('results', []):
        show(w)
