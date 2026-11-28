#!/usr/bin/env python3
"""bakeoff assets: call a fal endpoint, logged in engine/out/review/chars3d_r7/gen3d/raw/ledger.json (locked, tag bakeoff_*).
  fal_call.py <endpoint> <tag> <name> <price_usd> '<json args>'
"@path" values are uploaded first. FAL_KEY from env (never printed). Files -> bakeoff/common/_raw/<tag>/<name>/ (untrusted data)."""
import json, os, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, '/home/jade/Documents/vibesong/tools/sprites')
import gen3d_fal as GF  # noqa: E402  (ledger_update only)
import fal_client  # noqa: E402
ep, tag, name, price, args = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), json.loads(sys.argv[5])
assert tag.startswith('bakeoff_')
rdir = Path('/home/jade/Documents/vibesong/bakeoff/common/_raw') / tag / name
if (rdir / 'result.json').exists(): sys.exit(f'{rdir} has a result')
rdir.mkdir(parents=True, exist_ok=True)
up = {}
def upl(v):
    if isinstance(v, str) and v.startswith('@'): return fal_client.upload_file(v[1:])
    if isinstance(v, list): return [upl(x) for x in v]
    return v
for k, v in list(args.items()):
    args[k] = upl(v)
(rdir / 'request.json').write_text(json.dumps({'endpoint': ep, 'arguments': args, 'listed_price_usd': price}, indent=1))
entry = {'tag': tag, 'name': name, 'endpoint': ep, 'price_usd': price, 'status': 'submitted', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'by': 'bakeoff assets'}
GF.ledger_update(lambda L: L['runs'].append(entry))
t0 = time.time()
try:
    h = fal_client.submit(ep, arguments=args)
    print('submitted', ep, h.request_id, flush=True)
    for ev in h.iter_events(with_logs=False, interval=4.0): pass
    res = h.get()
except Exception as e:
    def _fail(L):
        for r in reversed(L['runs']):
            if r.get('tag') == tag and r.get('name') == name and r.get('status') == 'submitted': r.update(status=f'error {str(e)[:200]}', price_usd=0.0); break
    GF.ledger_update(_fail); raise
dt = time.time() - t0
(rdir / 'result.json').write_text(json.dumps(res, indent=1))
files = []
def walk(o, path=''):
    if isinstance(o, dict):
        if isinstance(o.get('url'), str) and o['url'].startswith('http'): files.append((path, o))
        for k, v in o.items(): walk(v, f'{path}.{k}' if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, f'{path}[{i}]')
walk(res)
seen = set()
for path, f in files:
    if f['url'] in seen: continue
    seen.add(f['url'])
    ext = os.path.splitext(f.get('file_name') or f['url'].split('?')[0])[1] or '.bin'
    fn = rdir / (path.replace('.', '_').replace('[', '_').replace(']', '') + ext)
    with urllib.request.urlopen(urllib.request.Request(f['url'], headers={'User-Agent': 'generic-client'})) as r, open(fn, 'wb') as w:
        w.write(r.read())
    print('saved', fn, fn.stat().st_size)
def _done(L):
    for r in reversed(L['runs']):
        if r.get('tag') == tag and r.get('name') == name and r.get('status') == 'submitted': r.update(status='done', seconds=round(dt, 1)); break
L = GF.ledger_update(_done)
print(f'done {name} {dt:.0f}s ${price} tally ${L["total_usd"]}')
