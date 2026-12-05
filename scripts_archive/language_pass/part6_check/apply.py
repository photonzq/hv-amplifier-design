"""Build the revised part from the original and a file of replacement blocks.

Usage: python apply.py ORIGINAL REPLACEMENTS OUTPUT

REPLACEMENTS holds blocks introduced by a line '@@@ N' (replace original
line N with the block text) or '@@@ N blank-before' (insert an empty line
before original line N, keeping that line).  Trailing empty lines of a block
are dropped; leading empty lines are kept.  Every other original line is
copied unchanged, so tables, equations and headings pass through untouched.
"""
import io
import re
import sys

orig_path, rep_path, out_path = sys.argv[1:4]
orig = io.open(orig_path, encoding='utf-8', newline='').read()
rep = io.open(rep_path, encoding='utf-8', newline='').read()
if '\r' in orig or '\r' in rep:
    sys.exit('CR characters found; expected LF only')

lines = orig.split('\n')
out = list(lines)
seen = set()
for chunk in re.split(r'^@@@ ', rep, flags=re.M):
    if not chunk.strip():
        continue
    header, _, body = chunk.partition('\n')
    fields = header.split()
    n = int(fields[0])
    mode = fields[1] if len(fields) > 1 else 'replace'
    idx = n - 1
    if idx in seen:
        sys.exit('line %d targeted twice' % n)
    seen.add(idx)
    old = lines[idx]
    if not old.strip():
        sys.exit('line %d is blank in the original' % n)
    body = body.rstrip('\n')
    if mode == 'replace':
        out[idx] = body
        print('%4d replaced: %s ...' % (n, old[:70]))
    elif mode == 'blank-before':
        out[idx] = '\n' + old
        print('%4d blank line inserted before: %s ...' % (n, old[:60]))
    else:
        sys.exit('unknown mode %r' % mode)

new = '\n'.join(out)
io.open(out_path, 'w', encoding='utf-8', newline='').write(new)
print('written', out_path, len(new), 'characters')
