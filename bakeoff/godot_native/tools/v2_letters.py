# (v2) canonical pixel masks of the because-gate letters (prebattle_props.js letterMesh: raster({text, font 'fp12'}) cells): the engine's
# canvas font raster is not reproducible in Godot, so the masks are read back from the verse-2 export's merged letter boxes (each pixel =
# one BoxGeometry(CW, CH, DEPTH); the bitten b = 4 x 8 sub-boxes per pixel) -> data/room2/letters.json {CW, CH, DEPTH, hs, masks {b, e, cause}}
# (rows top -> bottom as in the raster, '#' = on). room2_w.gd rebuilds the geometry with the letterMesh algorithm.
#   .venv/bin/python tools/v2_letters.py ../drop_oracle/world_v2a data/room2/letters.json
import json, sys, numpy as np
W, OUT = sys.argv[1:3]; m = json.load(open(W + '/manifest.json'))
def boxes(k):
    o = m['objs'][k]; b = np.fromfile(W + '/' + o['bin'], dtype=np.uint8); a = o['attrs']['position']
    P = np.frombuffer(b[a['off']:a['off'] + 4 * a['n'] * o['nv']].tobytes(), dtype=np.float32).reshape(-1, a['n'])[:, :3].astype(np.float64)
    assert len(P) % 24 == 0; B = P.reshape(-1, 24, 3); return np.stack([B.min(1), B.max(1)], 1)
idx = {}
for k, o in enumerate(m['objs']):
    if o['path'] == 'prebattle/Group/Mesh': idx.setdefault(tuple(round(x, 1) for x in o['matrix'][12:15]), []).append(k)
groups = sorted(idx.values(), key=len, reverse=True)   # the b (2 meshes: stone + smudge), then e / cause by width
bk = [g for g in groups if len(g) == 2][0]; rest = [g[0] for g in groups if len(g) == 1]
wid = lambda k: (lambda B: B[:, 1, 0].max() - B[:, 0, 0].min())(boxes(k)); rest.sort(key=wid); ek, ck = rest
E = boxes(ek); sz = E[:, 1] - E[:, 0]; CW, CH, D = float(np.median(sz[:, 0])), float(np.median(sz[:, 1])), float(np.median(sz[:, 2]))
def mask(Bs, w):
    c = (Bs[:, 0] + Bs[:, 1]) / 2; px = np.floor((c[:, 0] + w / 2) / CW + 1e-6).astype(int); py = np.floor(c[:, 1] / CH + 1e-6).astype(int)
    nx, ny = px.max() + 1, py.max() + 1; on = np.zeros((ny, nx), bool); on[py, px] = True
    return [''.join('#' if on[ny - 1 - r, x] else '.' for x in range(nx)) for r in range(ny)]
res = {'CW': CW, 'CH': CH, 'DEPTH': D, 'hs': CW * 1.3 / 5.8, 'masks': {}}
for name, ks in [('b', bk), ('e', [ek]), ('cause', [ck])]:
    Bs = np.concatenate([boxes(k) for k in ks]); w = Bs[:, 1, 0].max() - Bs[:, 0, 0].min(); res['masks'][name] = mask(Bs, w); res.setdefault('w', {})[name] = float(w)
    print(name, ks, len(Bs), 'boxes, w', w); print('\n'.join(res['masks'][name]))
json.dump(res, open(OUT, 'w'), indent=1); print('CW', CW, 'CH', CH, 'D', D, 'hs', res['hs'])
