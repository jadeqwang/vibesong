#!/usr/bin/env python3
"""Image-to-3D feasibility runs on fal.ai from an 8-direction sprite turnaround.

  prep : build neutral-named model inputs (front.png, back.png, ...) from <src>/{south,...}.png
  run  : upload the views a preset needs, call the endpoint, save the JSON result and every returned file

The key is read by fal_client from the FAL_KEY environment variable (load ~/.config/fal/env in the shell);
it is never printed or written. Only the prepared image files and model parameters are sent.

  .venv/bin/python tools/sprites/gen3d_fal.py prep --src assets/sprites/pixellab/jade_v3_hi/Idle/rotations
  .venv/bin/python tools/sprites/gen3d_fal.py run hy31_mv6
"""
import argparse, json, os, sys, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'engine/out/review/chars3d_r7/gen3d'
CAP_USD = 90.0   # r8 (2026-11-24): Jade lifted the cap ($100 on the account); warn before ~$90

# sprite direction (the way the character FACES; south = towards the viewer) -> neutral view name.
# "left" = the character's left side is visible = she faces image-left = west (Hunyuan3D-2mv example convention).
VIEWS = {
    'south': 'front', 'north': 'back', 'west': 'left', 'east': 'right',
    'south-west': 'left_front', 'south-east': 'right_front',
    'north-west': 'left_back', 'north-east': 'right_back',
}

HY31 = 'fal-ai/hunyuan-3d/v3.1/pro/image-to-3d'
HY_KEYS = {'front': 'input_image_url', 'back': 'back_image_url', 'left': 'left_image_url', 'right': 'right_image_url',
           'left_front': 'left_front_image_url', 'right_front': 'right_front_image_url'}

# preset -> endpoint, views (in order), background variant, extra arguments, listed price (USD, read from the docs)
PRESETS = {
    'hy31_mv6':   dict(ep=HY31, views=['front', 'back', 'left', 'right', 'left_front', 'right_front'], bg='grey',
                       args=dict(generate_type='Normal'), price=0.375 + 0.15),
    'hy31_front': dict(ep=HY31, views=['front'], bg='grey', args=dict(generate_type='Normal'), price=0.375),
    'hy31_mv3s': dict(ep=HY31, views=['front', 'left_front', 'right'], bg='grey', args=dict(generate_type='Normal'), price=0.375 + 0.15),   # r8e: anime sheet front + 3/4 + profile
    'hy31_mv4':   dict(ep=HY31, views=['front', 'back', 'left', 'right'], bg='grey',
                       args=dict(generate_type='Normal'), price=0.375 + 0.15),
    'hy31_mv6_swapLR': dict(ep=HY31, views=['front', 'back', 'left', 'right', 'left_front', 'right_front'], bg='grey',
                       swap_lr=True, args=dict(generate_type='Normal'), price=0.375 + 0.15),
    'hy31_mv4j':  dict(ep=HY31, views=['front', 'left_front', 'left', 'back'], bg='grey', args=dict(generate_type='Normal'), price=0.375 + 0.15),   # r8f Jade anime sheet: front + 3/4 + side + back (her left side shows)
    'hy31_mv3j':  dict(ep=HY31, views=['front', 'left', 'back'], bg='grey', args=dict(generate_type='Normal'), price=0.375 + 0.15),   # r9 Jade paper turnaround: front + side + back (her left side shows)
    'hy31_mv3r':  dict(ep=HY31, views=['front', 'right_front', 'right'], bg='grey', args=dict(generate_type='Normal'), price=0.375 + 0.15),   # r8e Max anime sheet: front + 3/4 + profile
    'trellis2_front': dict(ep='fal-ai/trellis-2', views=['front'], bg='rgba',
                       args=dict(resolution=1024, texture_size=2048), price=0.30),
    'trellis_multi8': dict(ep='fal-ai/trellis/multi',
                       views=['front', 'right_front', 'right', 'right_back', 'back', 'left_back', 'left', 'left_front'],
                       bg='rgba', args=dict(multiimage_algo='stochastic', texture_size=2048), price=0.02),
    'trellis_multi8_md': dict(ep='fal-ai/trellis/multi',
                       views=['front', 'right_front', 'right', 'right_back', 'back', 'left_back', 'left', 'left_front'],
                       bg='rgba', args=dict(multiimage_algo='multidiffusion', texture_size=2048), price=0.02),
    'trellis_multi4': dict(ep='fal-ai/trellis/multi', views=['front', 'right', 'back', 'left'],
                       bg='rgba', args=dict(multiimage_algo='multidiffusion', texture_size=2048), price=0.02),
    'trellis_front': dict(ep='fal-ai/trellis', views=['front'], bg='rgba', args=dict(texture_size=2048), price=0.02),
}


def prep(src: Path, tag: str, scale=4, canvas=1280, grey=(128, 128, 128), crop=None):
    """Nearest-neighbour upscale; the sprite's own canvas placement is kept (same scale, same floor line, same
    rotation axis in every view) and padded evenly to `canvas`."""
    dst = OUT / 'inputs' / tag
    for sub in ('grey', 'rgba'):
        (dst / sub).mkdir(parents=True, exist_ok=True)
    for d, name in VIEWS.items():
        im = Image.open(src / f'{d}.png').convert('RGBA')
        if crop: im = im.crop(crop)   # r8: head-only box (same box in every view: same scale / axis)
        a = np.array(im)
        a[a[..., 3] < 128] = 0
        a[a[..., 3] >= 128, 3] = 255
        im = Image.fromarray(a).resize((im.width * scale, im.height * scale), Image.NEAREST)
        off = ((canvas - im.width) // 2, (canvas - im.height) // 2)
        rgba = Image.new('RGBA', (canvas, canvas), (0, 0, 0, 0))
        rgba.paste(im, off)
        rgba.save(dst / 'rgba' / f'{name}.png')
        g = Image.new('RGBA', (canvas, canvas), grey + (255,))
        g.alpha_composite(rgba)
        g.convert('RGB').save(dst / 'grey' / f'{name}.png')
    print('prepared', dst)


def ledger_path():
    return OUT / 'raw' / 'ledger.json'


def load_ledger():
    p = ledger_path()
    return json.loads(p.read_text()) if p.exists() else {'runs': [], 'total_usd': 0.0}


def ledger_update(fn):
    """r8f: apply fn(led) to the ledger under an exclusive lock (ledger.lock) and write it atomically (tmp + rename);
    returns the updated ledger. Concurrent agents no longer clobber each other's entries."""
    import fcntl
    lp = ledger_path(); lp.parent.mkdir(parents=True, exist_ok=True)
    with open(lp.with_suffix('.lock'), 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        led = load_ledger(); fn(led); led['total_usd'] = round(sum(r['price_usd'] for r in led['runs']), 4)
        tmp = lp.with_suffix('.tmp'); tmp.write_text(json.dumps(led, indent=1)); os.replace(tmp, lp)
        return led


def run(preset: str, tag: str, name: str | None, seed: int | None):
    import fal_client
    if not os.environ.get('FAL_KEY'):
        sys.exit('FAL_KEY not in the environment (load ~/.config/fal/env in the shell)')
    P = PRESETS[preset]
    name = name or preset
    led = load_ledger()
    if led['total_usd'] + P['price'] > CAP_USD:
        sys.exit(f"cap: {led['total_usd']:.3f} + {P['price']:.3f} > {CAP_USD}")
    rdir = OUT / 'raw' / tag / name
    if (rdir / 'result.json').exists():
        sys.exit(f'{rdir} already has a result; pick another --name')
    rdir.mkdir(parents=True, exist_ok=True)

    # uploads (cached per input tag + background so a view is uploaded once)
    cache_p = OUT / 'raw' / tag / 'uploads.json'
    cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    urls = {}
    for v in P['views']:
        k = f"{P['bg']}/{v}"
        if k not in cache:
            cache[k] = fal_client.upload_file(str(OUT / 'inputs' / tag / P['bg'] / f'{v}.png'))
            cache_p.write_text(json.dumps(cache, indent=1))
        urls[v] = cache[k]

    args = dict(P['args'])
    if P['ep'] == HY31:
        for v in P['views']:
            key = HY_KEYS[v]
            if P.get('swap_lr'):
                key = key.replace('left', 'L_').replace('right', 'left').replace('L_', 'right')
            args[key] = urls[v]
    elif P['ep'].endswith('/multi'):
        args['image_urls'] = [urls[v] for v in P['views']]
    else:
        args['image_url'] = urls[P['views'][0]]
    if seed is not None:
        args['seed'] = seed

    (rdir / 'request.json').write_text(json.dumps({'endpoint': P['ep'], 'arguments': args, 'views': P['views'],
                                                   'listed_price_usd': P['price']}, indent=1))
    # count the spend before the call: a failed call may still be billed
    entry = {'tag': tag, 'name': name, 'endpoint': P['ep'], 'price_usd': P['price'], 'status': 'submitted', 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
    led = ledger_update(lambda L: L['runs'].append(entry))

    t0 = time.time()
    h = fal_client.submit(P['ep'], arguments=args)
    (rdir / 'request_id.txt').write_text(h.request_id)
    print('submitted', P['ep'], h.request_id, flush=True)
    last = None
    for ev in h.iter_events(with_logs=False, interval=3.0):
        s = type(ev).__name__
        if s != last:
            print(f'  {time.time() - t0:6.1f}s {s}', flush=True)
            last = s
    res = h.get()
    dt = time.time() - t0
    (rdir / 'result.json').write_text(json.dumps(res, indent=1))

    files = []

    def walk(o, path=''):
        if isinstance(o, dict):
            if isinstance(o.get('url'), str) and o['url'].startswith('http'):
                files.append((path, o))
            for k, v in o.items():
                walk(v, f'{path}.{k}' if path else k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f'{path}[{i}]')
    walk(res)
    seen = set()
    for path, f in files:
        if f['url'] in seen:
            continue
        seen.add(f['url'])
        ext = os.path.splitext(f.get('file_name') or f['url'].split('?')[0])[1] or '.bin'
        fn = rdir / (path.replace('.', '_').replace('[', '_').replace(']', '') + ext)
        req = urllib.request.Request(f['url'], headers={'User-Agent': 'generic-client'})
        with urllib.request.urlopen(req) as r, open(fn, 'wb') as w:
            w.write(r.read())
        print('  saved', fn.relative_to(ROOT), fn.stat().st_size)
    def _done(L):
        for r in reversed(L['runs']):
            if r.get('tag') == tag and r.get('name') == name and r.get('status') == 'submitted': r.update(status='done', seconds=round(dt, 1)); break
    led = ledger_update(_done)
    print(f'done {name} in {dt:.1f}s; listed price ${P["price"]:.3f}; tally ${led["total_usd"]:.3f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('prep')
    p.add_argument('--src', default='assets/sprites/pixellab/jade_v3_hi/Idle/rotations')
    p.add_argument('--tag', default='v3hi')
    p.add_argument('--crop', help='x0,y0,x1,y1 box cut from every view before the upscale (r8 head-only runs)')
    p.add_argument('--scale', type=int, default=4)
    r = sub.add_parser('run')
    r.add_argument('preset', choices=sorted(PRESETS))
    r.add_argument('--tag', default='v3hi')
    r.add_argument('--name')
    r.add_argument('--seed', type=int)
    a = ap.parse_args()
    if a.cmd == 'prep':
        prep((ROOT / a.src) if not os.path.isabs(a.src) else Path(a.src), a.tag, scale=a.scale, crop=tuple(map(int, a.crop.split(','))) if a.crop else None)
    else:
        run(a.preset, a.tag, a.name, a.seed)
