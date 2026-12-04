#!/usr/bin/env python3
"""jade_turn_r1: one fal image-edit call, logged in assets/concepts/jade_turn_r1/ledger.json.
  gen.py <endpoint> <name> <price_usd> <prompt_file> <ref1,ref2,...> ['<extra json>']
FAL_KEY from env (never printed). Only drawings/renders are sent. Output -> raw/<name>.png"""
import json, os, sys, time, urllib.request, fcntl
from pathlib import Path
import fal_client
D = Path('/home/jade/Documents/vibesong/assets/concepts') / os.environ.get('TURN_DIR', 'jade_turn_r1')
ep, name, price, pf, refs = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5].split(',')
extra = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
out = D / 'raw' / f'{name}.png'
if out.exists(): sys.exit(f'{out} exists')
prompt = Path(pf).read_text().strip()
cache = D / 'raw' / '_uploads.json'
def led(fn):
    p = D / 'ledger.json'
    with open(D / '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        L = json.loads(p.read_text()) if p.exists() else {'runs': []}
        fn(L); L['total_usd'] = round(sum(r['price_usd'] for r in L['runs']), 3)
        p.write_text(json.dumps(L, indent=1)); return L
def up(path):
    with open(D / '.lock2', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        c = json.loads(cache.read_text()) if cache.exists() else {}
        if path not in c: c[path] = fal_client.upload_file(path); cache.write_text(json.dumps(c, indent=1))
        return c[path]
urls = [up(str((D / r).resolve())) for r in refs]
args = {'prompt': prompt, 'image_urls': urls, **extra}
e = {'name': name, 'endpoint': ep, 'price_usd': price, 'status': 'submitted', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'refs': refs, 'prompt_file': os.path.basename(pf), 'extra': extra}
led(lambda L: L['runs'].append(e))
def upd(**kw):
    def f(L):
        for r in reversed(L['runs']):
            if r['name'] == name and r['status'] == 'submitted': r.update(**kw); break
    return led(f)
t0 = time.time()
try:
    res = fal_client.subscribe(ep, arguments=args)
except Exception as ex:
    upd(status=f'error {str(ex)[:300]}', price_usd=0.0); raise
(D / 'raw' / f'{name}.json').write_text(json.dumps({'request': {'endpoint': ep, 'prompt': prompt, 'refs': refs, 'extra': extra}, 'result': res}, indent=1))
url = res['images'][0]['url']
with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-client'})) as r: data = r.read()
tmp = D / 'raw' / f'{name}.dl'; tmp.write_bytes(data)
os.system(f'magick "{tmp}" "{out}" && rm "{tmp}"')
L = upd(status='done', seconds=round(time.time() - t0, 1))
print(f'done {name} {time.time()-t0:.0f}s ${price} total ${L["total_usd"]}')
