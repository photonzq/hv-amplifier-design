import json, sys, io, urllib.request, urllib.parse, time
# usage: oa_abstract.py doi1 doi2 ...  | oa_abstract.py --search "<query>" [n]
# Prints title, venue, DOI, OA locations and the abstract reconstructed from OpenAlex's inverted index.
# Generic User-Agent; no email anywhere.
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0'}
def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode('utf-8'))
def abstract(w):
    inv = w.get('abstract_inverted_index')
    if not inv:
        return None
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    return ' '.join(wd for i, wd in sorted(pos))
def show(w):
    hv = w.get('primary_location') or {}
    src = (hv.get('source') or {}).get('display_name')
    bib = w.get('biblio') or {}
    au = ', '.join(a['author']['display_name'] for a in w.get('authorships', [])[:8])
    print('TITLE:', w.get('display_name'))
    print('  AUTH:', au)
    print('  VENUE:', src, 'vol', bib.get('volume'), 'iss', bib.get('issue'), 'pp', bib.get('first_page'), '-', bib.get('last_page'), 'YEAR', w.get('publication_year'))
    print('  DOI:', w.get('doi'))
    oa = w.get('open_access') or {}
    print('  OA:', oa.get('is_oa'), oa.get('oa_status'), oa.get('oa_url'))
    for l in w.get('locations', []):
        if l.get('pdf_url'):
            print('    pdf:', l.get('pdf_url'), '| ver:', l.get('version'))
    print('  ABSTRACT:', abstract(w))
    print()
args = sys.argv[1:]
if args and args[0] == '--search':
    n = int(args[2]) if len(args) > 2 else 5
    d = get('https://api.openalex.org/works?search=%s&per_page=%d' % (urllib.parse.quote(args[1]), n))
    for w in d.get('results', []):
        show(w)
else:
    for doi in args:
        try:
            show(get('https://api.openalex.org/works/https://doi.org/' + doi))
        except Exception as e:
            print('ERR', doi, e)
            print()
        time.sleep(0.3)
