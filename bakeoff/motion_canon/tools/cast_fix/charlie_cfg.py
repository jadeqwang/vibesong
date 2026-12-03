# cast_fix mc2 (Charlie): post-process a bench cast json (tools/make_cfg.py output, NOT edited) to add real hands-in-pockets:
# two playthru "reach" layers whose target space is "skin": the palm centre rides a point just INSIDE the front jeans pocket
# (pocket mouth found on charlie.glb, inset under the denim so the fingers / back of the hand are hidden by the jeans), with the
# skin weights of the jeans vertices there (follows the thigh through the walk), fingers pointing down-and-in along the thigh,
# palm facing the thigh, elbows out-and-back. Hands leave the pockets for the run (blend out) and slide back in (press along the
# finger direction).
#   .venv/bin/python charlie_cfg.py <cand> --pocket_beats 224-236,244-253 [--inset 0.02] [--print]
import sys, os, json, argparse, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import charlie_posture as cp
rt = cp.rt
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = f'{R}/../common/characters/charlie.glb'
# pocket palm spot on the rest mesh (glTF, left side = +x): ~4-5 cm below the middle of the pocket mouth (mouth ~ x 0.095..0.145,
# y 0.795..0.77 on the front of the jeans, found on closeup renders out/cf_mc2/charlie/pocket_front.png)
SPOT = {'x': 0.13, 'y': 0.78}
G_ = {'MED': 0.2, 'DIVE': 0.3}

def skin_data(path):
    js, bin_ = rt.read_glb(path); nodes = js['nodes']
    ni = next(i for i, n in enumerate(nodes) if n.get('name') == 'body')
    sk = js['skins'][nodes[ni]['skin']]; jn = [nodes[j]['name'] for j in sk['joints']]
    V, Jt, Wt = [], [], []
    for pr in js['meshes'][nodes[ni]['mesh']]['primitives']:
        V.append(_acc_any(js, bin_, pr["attributes"]["POSITION"]))
        Jt.append(_acc_any(js, bin_, pr['attributes']['JOINTS_0'])); Wt.append(_acc_any(js, bin_, pr['attributes']['WEIGHTS_0']))
    return np.concatenate(V), np.concatenate(Jt).astype(int), np.concatenate(Wt), jn
def _acc_any(js, bin_, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0); isz = np.dtype(dt).itemsize * n
    if st and st != isz:
        raw = np.frombuffer(bin_, np.uint8, count=st * (a['count'] - 1) + isz, offset=o)
        x = np.lib.stride_tricks.as_strided(raw, (a['count'], isz), (st, 1)).copy().view(dt).reshape(-1, n)
    else: x = np.frombuffer(bin_, dt, count=a['count'] * n, offset=o).reshape(-1, n)
    x = x.astype(float)
    if a.get('normalized') and dt != np.float32: x /= np.iinfo(dt).max
    return x

def pocket(V, J, W, jn, sg, inset):
    x0, y0 = sg * SPOT['x'], SPOT['y']
    m = (np.abs(V[:, 0] - x0) < 0.012) & (np.abs(V[:, 1] - y0) < 0.012) & (V[:, 2] > 0)
    S = V[m][np.argmax(V[m, 2])]                               # front surface point
    nb = np.linalg.norm(V - S, axis=1) < 0.03; P = V[nb] - V[nb].mean(0)
    N = np.linalg.svd(P, full_matrices=False)[2][2]; N = N if N[2] > 0 else -N   # surface normal (out of the jeans, mostly +z)
    near = np.linalg.norm(V - S, axis=1) < 0.02; acc = {}
    for j, w in zip(J[near].ravel(), W[near].ravel()):
        if w > 0: acc[jn[j]] = acc.get(jn[j], 0) + w
    tot = sum(acc.values()); acc = {k: round(v / tot, 3) for k, v in sorted(acc.items(), key=lambda kv: -kv[1]) if v / tot > 0.02}
    d0 = np.array([-sg * G_['MED'], -1.0, 0.0]); d = d0 - N * N.dot(d0); d /= np.linalg.norm(d)   # fingers: down and toward the fly,
    d = d - G_['DIVE'] * N; d /= np.linalg.norm(d)                                                  # tipped into the thigh (tips stay under the denim)
    return {'surface': S.round(4).tolist(), 'normal': N.round(4).tolist(), 'palm': (S - inset * N).round(4).tolist(), 'd': d.round(4).tolist(),
            'n': (-N).round(4).tolist(), 'weights': acc}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('--pocket_beats', default='224-236,244-253')
    ap.add_argument('--inset', type=float, default=0.025); ap.add_argument('--blend', type=float, default=0.35)
    ap.add_argument('--curl', type=float, default=35); ap.add_argument('--spot_y', type=float, default=SPOT['y']); ap.add_argument('--spot_x', type=float, default=SPOT['x']); ap.add_argument('--med', type=float, default=G_['MED']); ap.add_argument('--dive', type=float, default=G_['DIVE']); ap.add_argument('--print', action='store_true'); a = ap.parse_args()
    V, J, W, jn = skin_data(GLB); SPOT['x'], SPOT['y'] = a.spot_x, a.spot_y; G_['MED'], G_['DIVE'] = a.med, a.dive
    B = [x['t'] for x in json.load(open(f'{R}/../../analysis/timing.json'))['beat_grid']['beats']]
    pk = {S: pocket(V, J, W, jn, sg, a.inset) for S, sg in (('Left', 1), ('Right', -1))}
    if a.print: print(json.dumps(pk, indent=1)); return
    cf = f'{R}/cast/{a.cand}.json'; cfg = json.load(open(cf)); t0, t1 = cfg['active_range']
    spans = []
    for sp in a.pocket_beats.split(','):
        b0, b1 = [int(v) for v in sp.split('-')]; spans.append((max(B[b0], t0) if b0 > 224 else t0 - 1.0, min(B[b1], t1 + 1.0) if b1 < len(B) else t1 + 1.0, b0 > 224))
    layers = [l for l in cfg.get('layers', []) if not (l.get('type') == 'reach' and l.get('_pocket'))]
    for S, sg in (('Left', 1), ('Right', -1)):
        p = pk[S]; wins = []
        for (wa, wb, enter) in spans:
            w = {'window': [round(wa, 3), round(wb, 3)], 'blend_in_s': a.blend if enter else 0.001, 'blend_out_s': a.blend,
                 'target': {'space': 'skin', 'weights': p['weights'], 'point': p['palm'], 'd': p['d'], 'n': p['n']},
                 'pole': [sg * 0.35, -0.25, -0.18], 'pole_space': 'torso', 'curl': a.curl, 'thumb': [25, 15], 'max_wrist_deg': 45}
            if enter: w['press'] = {'t': round(wa + a.blend, 3), 'dir': p['d'], 'depth_m': 0.05, 'dur_s': 0.3}
            wins.append(w)
        layers.append({'type': 'reach', 'hand': S, '_pocket': True, '_doc': 'cast_fix mc2 charlie_cfg.py: hand in the front jeans pocket '
                       '(skin-space target %s, inset %.3f m under the denim)' % (p['surface'], a.inset), 'windows': wins})
    cfg['layers'] = layers; cfg['_doc'] += ' + pockets (tools/cast_fix/charlie_cfg.py)'
    json.dump(cfg, open(cf, 'w'), indent=1); print('pockets ->', cf, [w['window'] for w in layers[-1]['windows']])
if __name__ == '__main__': main()
