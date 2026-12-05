import json, sys, io, urllib.request, urllib.parse, time
# usage: oa_author_works.py <seed doi> <author surname> <title regex>
# Finds the OpenAlex author id of <surname> on the seed DOI, then lists that author's works whose title matches regex.
# Generic User-Agent; no email anywhere.
import re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0'}
def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    raise RuntimeError('rate limited')
seed, surname, rx = sys.argv[1], sys.argv[2], re.compile(sys.argv[3], re.I)
w = get('https://api.openalex.org/works/https://doi.org/' + seed)
aid = None
for a in w.get('authorships', []):
    if surname.lower() in a['author']['display_name'].lower():
        aid = a['author']['id'].split('/')[-1]
        print('author', a['author']['display_name'], aid)
if not aid:
    sys.exit('author not found')
cursor = '*'
n = 0
while cursor:
    d = get('https://api.openalex.org/works?filter=authorships.author.id:%s&per_page=200&cursor=%s&select=display_name,doi,publication_year,primary_location,authorships' % (aid, urllib.parse.quote(cursor)))
    for x in d.get('results', []):
        t = x.get('display_name') or ''
        if rx.search(t):
            n += 1
            src = ((x.get('primary_location') or {}).get('source') or {}).get('display_name')
            au = ', '.join(a['author']['display_name'] for a in x.get('authorships', [])[:6])
            print('%s | %s | %s | %s | %s' % (x.get('publication_year'), t, au, src, x.get('doi')))
    cursor = d.get('meta', {}).get('next_cursor')
    if not d.get('results'):
        break
    time.sleep(0.5)
print('matches', n)
