import re, sys
from pathlib import Path
# usage: list_hv_bjts.py <standard.bjt> <min Vceo>
p = Path(sys.argv[1]); vmin = float(sys.argv[2])
raw = p.read_bytes()
try:
    text = raw.decode('utf-16-le')
    if '.model' not in text.lower():
        raise ValueError
except Exception:
    text = raw.decode('latin-1')
# join continuation lines
text = re.sub(r'\n\+', ' ', text.replace('\r', ''))
rows = []
for m in re.finditer(r'(?im)^\.model\s+(\S+)\s+(npn|pnp)\s*\((.*?)\)\s*$', text):
    name, pol, body = m.group(1), m.group(2).upper(), m.group(3)
    params = dict((k.lower(), v) for k, v in re.findall(r'(\w+)\s*=\s*([^\s]+)', body))
    def num(s):
        if s is None: return None
        s = s.strip()
        mult = {'f':1e-15,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'meg':1e6,'g':1e9}
        mm = re.match(r'([-+0-9.eE]+)([a-zA-Z]*)', s)
        if not mm: return None
        v = float(mm.group(1)); suf = mm.group(2).lower()
        for k in ('meg','f','p','n','u','m','k','g'):
            if suf.startswith(k):
                return v*mult[k]
        return v
    vceo = num(params.get('vceo'))
    if vceo is not None and vceo >= vmin:
        rows.append((name, pol, vceo, num(params.get('icrating')), num(params.get('cjc')), num(params.get('cje')), num(params.get('tf')), num(params.get('bf')), params.get('mfg','')))
rows.sort(key=lambda r: (r[1], r[2]))
print(f"{'name':14s} pol  Vceo   Icrat     Cjc(pF)  Cje(pF)  Tf(ps)   Bf    mfg")
for r in rows:
    name,pol,vceo,ic,cjc,cje,tf,bf,mfg = r
    f = lambda x, s=1: ('%8.2f' % (x*s)) if x is not None else '    -   '
    print(f"{name:14s} {pol}  {vceo:5.0f}  {f(ic)}  {f(cjc,1e12)} {f(cje,1e12)} {f(tf,1e12)} {f(bf)}  {mfg}")
print(len(rows), 'models')
