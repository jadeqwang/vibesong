# tools/fc_prof.py TAG OUT.npz [k=v ...] : r5 fc (FACET5). Profile nose-base / philtrum / upper-lip silhouette fit to BOTH profile drawings.
# Front-edge offset per image row (model hairless skin vs drawn 'face' mask) over rows tip+r0 .. tip+r1 (tapered ends), Gaussian-smoothed along rows,
# mapped to each vertex by its projected row in each profile (mean of the two views), moved along world forward (glTF +z) only, lateral falloff
# (full at |x| < xin, 0 at xout), only verts in front of zmin; Laplacian-smoothed over the mesh, capped at dmax; 'it' iterations (re-render each).
# Writes OUT.npz: idx (old vertex indices, < 13380), d (glTF coords, m). Applied in Blender after jawsub by tools/fc_fair.py prof=OUT.npz (all keys).
import sys, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from r15lib import *
from scipy.ndimage import gaussian_filter1d
TAG, OUT = sys.argv[1], sys.argv[2]
Q = dict(r0=12, r1=112, taper=6, sig=3.0, xin=0.007, xout=0.022, zmin=0.075, hmin=1.395, hmax=1.445, it=4, step=0.8, dmax=0.004, lsm=3, only_in=1)
Q.update({k: float(v) for k, v in (x.split('=') for x in sys.argv[3:] if '=' in x)})
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
D = load(f'{W15}/build/{TAG}_base.npz'); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
p = f'{W15}/tmp/_fcprof.npz'; np.savez(p, **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); M = Model(p)
shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}
Vb = D['Body']['V'].astype(np.float64); nb = len(Vb); N0 = 13380
x = np.abs(Vb[:, 0]); wl = np.clip((Q['xout'] - x) / (Q['xout'] - Q['xin']), 0, 1) * (Vb[:, 2] > Q['zmin']) * (Vb[:, 1] > Q['hmin']) * (Vb[:, 1] < Q['hmax'])
wl[N0:] = 0; sel = np.nonzero(wl > 0)[0]
tri = D['Body']['tri']; e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); deg = np.zeros(nb); np.add.at(deg, e[:, 0], 1)
def lap_s(f):
    acc = np.zeros_like(f); np.add.at(acc, e[:, 0], f[e[:, 1]]); return acc / np.maximum(deg, 1)[:, None] - f
d = np.zeros((nb, 3)); VIEWS = ['head_profile_l', 'head_profile_r']; mr = {v: np.load(f'{W15}/metric/ref/{v}_masks.npz')['face'] for v in VIEWS}
def edge(m, sgn):
    out = np.full(1024, np.nan)
    for y in range(1024):
        r = np.nonzero(m[y])[0]
        if len(r): out[y] = r.min() if sgn > 0 else -r.max()
    return out
tiles = []
for it in range(int(Q['it']) + 1):
    Vall = M.V.clone(); Vall[:nb] = T((Vb + d).astype(np.float32)); corr = np.zeros(nb); cnt = np.zeros(nb); stat = []
    for v in VIEWS:
        cam = shot_to_cam(shots[v]); sgn = 1 if v.endswith('_l') else -1
        idn, _, _ = M.ids(cam, 1024, nohair=True, V=Vall); B_ = np.isin(idn, [1, 2, 6]); A_ = mr[v]
        ea, eb = edge(A_, sgn), edge(B_, sgn); yt = int(np.nanargmin(ea[200:800])) + 200
        rows = np.arange(1024); w = np.clip(np.minimum(rows - (yt + Q['r0']), (yt + Q['r1']) - rows) / Q['taper'], 0, 1)
        off = np.nan_to_num(ea - eb) * w   # + = model sticks out in front of the drawing (px)
        stat.append('%s mean|off| %.2f px max %.1f rough %.3f' % (v[5:], np.abs(off[w > 0]).mean(), np.abs(off[w > 0]).max(), np.nanmean(np.abs(np.diff(eb[yt + int(Q['r0']):yt + int(Q['r1'])], 2)))))
        offs = gaussian_filter1d(off, Q['sig'])
        if it == Q['it'] or it == 0:
            ref = cv2.imread(f'{R2}/{v}.png'); im = (ref * 0.6).astype(np.uint8)
            for m_, col in ((A_, (255, 255, 0)), (B_, (255, 0, 255))):
                cs, _ = cv2.findContours(m_.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, cs, -1, col, 1)
            xc = int(abs(ea[yt])); y0 = max(0, yt - 40); x0 = max(0, min(1024 - 200, xc - (40 if sgn > 0 else 160)))
            tiles.append(cv2.resize(im[y0:y0 + 200, x0:x0 + 200], (600, 600), interpolation=cv2.INTER_NEAREST))
        _, pix, _ = project(Vall[:nb], cam, 1024); pr = pix[:, 1].cpu().numpy()
        Bc = cam_basis(cam['yaw'], cam['pitch'], cam['roll']).cpu().numpy(); fx = abs(Bc[0, 2])   # image-x component of world +z
        ps = float(cam['size']) / 1024; corr += np.interp(pr, rows, offs) * ps / max(fx, 0.3); cnt += 1
    print('FCPROF it', it, ' | '.join(stat), 'max |d| mm %.2f' % (np.abs(d[:, 2]).max() * 1000), flush=True)
    if it == Q['it']: break
    dz = -(corr / cnt) * wl * Q['step']; dd = np.zeros((nb, 3)); dd[:, 2] = dz
    for _ in range(int(Q['lsm'])): dd = dd + 0.5 * lap_s(dd) * (wl > 0)[:, None]
    d = d + dd; d[:, 2] = np.clip(d[:, 2], -Q['dmax'], Q['dmax']); d[N0:] = 0
cv2.imwrite(OUT.replace('.npz', '.jpg'), np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:4])]))
idx = np.nonzero(np.abs(d[:, 2]) > 1e-6)[0]; np.savez(OUT, idx=idx, d=d[idx], args=json.dumps(Q))
print('FCPROF saved', OUT, 'verts', len(idx), 'd mm p50 %.2f p95 %.2f max %.2f' % tuple(np.percentile(np.abs(d[idx, 2]) * 1000, [50, 95, 100])))
