#!/usr/bin/env python3
"""charlie_r1: multi-view image-to-3D on fal from the approved charlie_turn_r1 turnaround head views (drawings only; never photos).
  gen3d.py <preset> [name]   -> d/gen/<name>/ (request.json, result.json, files); ledger d/ledger.json
FAL_KEY from env (never printed)."""
import json, os, sys, time, urllib.request, fcntl
from pathlib import Path
import fal_client
D = Path(__file__).resolve().parent; T = Path('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1')
SRC = Path(os.environ.get('SRC', T))
V = dict(nocap='head_front_nocap.png', front='head_front.png', back='head_back.png', left='head_profile_l.png', right='head_profile_r.png', left_front='head_q34_l.png', right_front='head_q34_r.png')
HY = dict(front='input_image_url', back='back_image_url', left='left_image_url', right='right_image_url', left_front='left_front_image_url', right_front='right_front_image_url')
PRE = {
 'hy31_mv6': dict(ep='fal-ai/hunyuan-3d/v3.1/pro/image-to-3d', price=0.525, mk=lambda u: {**{HY[k]: u[k] for k in HY}, 'generate_type': 'Normal'}, views=list(HY)),
 'hy31_geo6': dict(ep='fal-ai/hunyuan-3d/v3.1/pro/image-to-3d', price=0.40, mk=lambda u: {**{HY[k]: u[k] for k in HY}, 'generate_type': 'Geometry'}, views=list(HY)),
 'hy31_nocap1': dict(ep='fal-ai/hunyuan-3d/v3.1/pro/image-to-3d', price=0.525, mk=lambda u: {'input_image_url': u['nocap'], 'generate_type': 'Normal'}, views=['nocap']),
 'tripo_mv4': dict(ep='tripo3d/tripo/v2.5/multiview-to-3d', price=0.40, mk=lambda u: dict(front_image_url=u['front'], left_image_url=u['left'], back_image_url=u['back'], right_image_url=u['right'], texture='HD', pbr=False, orientation='align_image'), views=['front', 'left', 'back', 'right']),
 'rodin2_mv5': dict(ep='fal-ai/hyper3d/rodin/v2', price=0.40, mk=lambda u: dict(input_image_urls=[u['front'], u['left_front'], u['right_front'], u['left'], u['back']], geometry_file_format='glb', material='Shaded', quality_mesh_option='150K Triangle'), views=['front', 'left_front', 'right_front', 'left', 'back']),
}
def led(fn):
    p = D / 'ledger.json'
    with open(D / '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        L = json.loads(p.read_text()) if p.exists() else {'runs': []}
        fn(L); L['total_usd'] = round(sum(r['price_usd'] for r in L['runs']), 3)
        if L['total_usd'] > 4.0: sys.exit('cap: ledger would pass $4, stop and report')
        p.write_text(json.dumps(L, indent=1)); return L
def up(path):
    cp = D / 'gen' / '_uploads.json'
    with open(D / '.lock2', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        c = json.loads(cp.read_text()) if cp.exists() else {}
        if path not in c: c[path] = fal_client.upload_file(path); cp.write_text(json.dumps(c, indent=1))
        return c[path]
pre = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else pre; P = PRE[pre]
rd = D / 'gen' / name
if (rd / 'result.json').exists(): sys.exit('exists')
rd.mkdir(parents=True, exist_ok=True)
u = {k: up(str(SRC / V[k])) for k in P['views']}
args = P['mk'](u)
(rd / 'request.json').write_text(json.dumps({'endpoint': P['ep'], 'arguments': args, 'src': str(SRC)}, indent=1))
led(lambda L: L['runs'].append({'name': name, 'endpoint': P['ep'], 'price_usd': P['price'], 'status': 'submitted', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'note': 'price is an estimate from the listed rate'}))
def upd(**kw):
    def f(L):
        for r in reversed(L['runs']):
            if r['name'] == name and r['status'] == 'submitted': r.update(**kw); break
    return led(f)
t0 = time.time()
try: res = fal_client.subscribe(P['ep'], arguments=args)
except Exception as ex:
    upd(status=f'error {str(ex)[:300]}'); raise
(rd / 'result.json').write_text(json.dumps(res, indent=1))
files = []
def walk(o, path=''):
    if isinstance(o, dict):
        if isinstance(o.get('url'), str) and o['url'].startswith('http'): files.append((path, o))
        for k, v in o.items(): walk(v, f'{path}.{k}' if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, f'{path}[{i}]')
walk(res); seen = set()
for path, f in files:
    if f['url'] in seen: continue
    seen.add(f['url']); ext = os.path.splitext(f.get('file_name') or f['url'].split('?')[0])[1] or '.bin'
    fn = rd / (path.replace('.', '_').replace('[', '_').replace(']', '') + ext)
    with urllib.request.urlopen(urllib.request.Request(f['url'], headers={'User-Agent': 'generic-client'})) as r, open(fn, 'wb') as w: w.write(r.read())
    print(' saved', fn.name, fn.stat().st_size)
L = upd(status='done', seconds=round(time.time() - t0, 1)); print(f'done {name} {time.time()-t0:.0f}s total ${L["total_usd"]}')
