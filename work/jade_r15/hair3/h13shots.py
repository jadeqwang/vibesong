# h13shots.py BASE OUT.json [NAME:k=v;k=v ...] : r13 hair shot list = 5 full views + hair zooms (crown, side mass, lower lengths, temple, profile ear/eye) for every view where the region shows.
# Each NAME gets its own copy of every shot with a per-shot hair look override (one Godot launch). Also writes reference crops at the same framing to out/h13ref/REG_VIEW.png (once).
import sys, os, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/metric')
from r15lib import *
B = sys.argv[1]; H3 = f'{W15}/hair3'; st = np.load(f'{W15}/build/{B}_fit.npz'); ec = st['ec']
F3 = ['head_front', 'head_q34_l', 'head_q34_r']; P2 = ['head_profile_l', 'head_profile_r']
REG = {'crown': (np.array([0, 1.585, 0.0]), 3, F3 + P2), 'sideR': (np.array([-0.095, 1.45, 0.0]), 3, F3 + ['head_profile_r']), 'sideL': (np.array([0.095, 1.45, 0.0]), 3, F3 + ['head_profile_l']),
       'lowR': (np.array([-0.12, 1.27, 0.0]), 3, F3), 'lowL': (np.array([0.12, 1.27, 0.0]), 3, F3), 'plow': (np.array([0, 1.30, -0.06]), 3, P2),
       'temple': (ec[1] + np.array([-0.030, 0.006, -0.012]), 6, F3), 'temple2': (ec[0] + np.array([0.030, 0.006, -0.012]), 6, F3), 'pear': (np.array([0.0, 1.47, 0.02]), 4, P2)}
shots = {s['name']: s for s in json.load(open(f'{W15}/build/{B}_shots.json'))}; base = [dict(shots[v]) for v in F3 + P2]; os.makedirs(f'{H3}/out/h13ref', exist_ok=True)
for r, (ctr, Z, views) in REG.items():
    for v in views:
        sh = shots[v]; cam = shot_to_cam(sh); _, pix, _ = project(T(ctr[None].astype(np.float32)), cam, 1024); px, py = [float(x) for x in pix[0]]
        base.append(dict(sh, name=f'{r}__{v}', target=[float(x) for x in ctr], ortho=sh['ortho'] / Z)); rp = f'{H3}/out/h13ref/{r}__{v}.png'
        if not os.path.exists(rp):
            h = 1024 // Z // 2; raw = cv2.imread(f'{R2}/{v}.png'); M = np.float32([[1, 0, h - px], [0, 1, h - py]]); crop = cv2.warpAffine(raw, M, (2 * h, 2 * h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            cv2.imwrite(rp, cv2.resize(crop, (1024, 1024), interpolation=cv2.INTER_LANCZOS4))
for v in F3 + P2:
    if not os.path.exists(f'{H3}/out/h13ref/{v}.png'): cv2.imwrite(f'{H3}/out/h13ref/{v}.png', cv2.imread(f'{R2}/{v}.png'))
o = [dict(base[0], name='zz_settle')]
for a in sys.argv[3:] or ['x:']:
    n, kv = a.split(':', 1); h = {}
    for x in kv.split(';'):
        if x: k, v = x.split('=', 1); h[k] = json.loads(v)
    only = os.environ.get('ONLY', '').split()
    for s in base:
        if only and not any(s['name'].startswith(q) for q in only): continue
        o.append(dict(s, name=f'{n}@{s["name"]}', **({'look': dict(hair=h)} if h else {})))
json.dump(o, open(sys.argv[2], 'w')); print('SHOTS', len(o))
