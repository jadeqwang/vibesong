# mouthzoom.py TAG [dbg] [norender] : r20 open-mouth region tool (expression counterpart of region.py). Zoomed Godot cameras (ZOOM x) on the mouth for the
# expression shots (build/TAG_expr_shots.json: smile / sing / surprised, + neutral front as a regression tile, + q34_sing at the neutral q34_l camera with x_sing = 1:
# camera not solved for that drawing, so a larger rigid shift is allowed), reference crops at the same framing, region LPIPS / L1, blind-judge pairs.
# dbg: second render with flat id tints (teeth magenta, tongue green) -> mouth_dbg_sbs.jpg
# -> metric/out/TAG/mouth/{view}.png, {view}_ref.png, mouth_sbs.jpg, mouth_scores.json, judge/pair_NN.png + judge/_secret/key.json
import sys, os, json, subprocess, random
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/metric')
from r15lib import *
from fitlib import defreckle
from refprep import masks as _cm
from score import lpips_d
TAG = sys.argv[1]; ZOOM = 4; out = f'{W15}/metric/out/{TAG}/mouth'; os.makedirs(out, exist_ok=True)
ctr = np.array([0.0, 1.398, 0.11])
xs = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_expr_shots.json'))}; ns = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}
shots = {'head_front': ns['head_front']}
for v in ('head_front_smile', 'head_front_sing', 'head_front_surprised'): shots[v] = xs[v]
shots['head_q34_sing'] = dict(ns['head_q34_l'], shapes={'x_sing': 1.0})
zs = []; info = {}
for v, sh in shots.items():
    cam = shot_to_cam(sh); _, pix, _ = project(T(ctr[None].astype(np.float32)), cam, 1024); px, py = [float(x) for x in pix[0]]
    zs.append(dict(sh, name=v, target=[float(x) for x in ctr], ortho=sh['ortho'] / ZOOM)); info[v] = (px, py)
json.dump([dict(zs[0], name='zz_settle')] + zs, open(f'{out}/shots.json', 'w'), indent=1)
look = f'{W15}/build/{TAG}_look.json'
if 'norender' not in sys.argv:
    subprocess.run([f'{W15}/godot/render.sh', f'{W15}/build/{TAG}.glb', f'{out}/shots.json', out, look], check=True)
if 'dbg' in sys.argv:
    L = json.load(open(look)); L['MH_Teeth'] = dict(L.get('MH_Teeth', {}), tint=[1.0, 0.0, 1.0, 1.0]); L['MH_Tongue'] = dict(L.get('MH_Tongue', {}), tint=[0.0, 1.0, 0.0, 1.0])
    json.dump(L, open(f'{out}/dbg_look.json', 'w')); os.makedirs(out + '/dbg', exist_ok=True)
    subprocess.run([f'{W15}/godot/render.sh', f'{W15}/build/{TAG}.glb', f'{out}/shots.json', out + '/dbg', f'{out}/dbg_look.json'], check=True)
    cv2.imwrite(f'{out}/mouth_dbg_sbs.jpg', cv2.resize(np.hstack([cv2.imread(f'{out}/dbg/{v}.png') for v in shots]), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
res = {}; rows = []; jd = f'{out}/judge'; os.makedirs(jd + '/_secret', exist_ok=True); key = []; rnd = random.Random(hash(TAG) & 0xffff); n = 0
h = 1024 // ZOOM // 2
for v in shots:
    px, py = info[v]; raw = cv2.imread(f'{R2}/{v}.png'); clean = defreckle(raw, _cm(raw))[0]; S_ = 14 if v == 'head_q34_sing' else 5
    M = np.float32([[1, 0, h - px], [0, 1, h - py]]); crop = cv2.warpAffine(clean, M, (2 * h, 2 * h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    big = cv2.resize(crop, (1024, 1024), interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(f'{out}/{v}_ref.png', big)
    ren = cv2.imread(f'{out}/{v}.png'); rs = cv2.resize(ren, (2 * h, 2 * h), interpolation=cv2.INTER_AREA)
    best = (1e9, 0, 0); g0 = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32); g1 = cv2.cvtColor(rs, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for dy in range(-S_, S_ + 1):
        for dx in range(-S_, S_ + 1):
            e_ = np.abs(g0[64:-64, 64:-64] - np.roll(g1, (dy, dx), (0, 1))[64:-64, 64:-64]).mean()
            if e_ < best[0]: best = (e_, dx, dy)
    rs = cv2.warpAffine(rs, np.float32([[1, 0, best[1]], [0, 1, best[2]]]), (2 * h, 2 * h), borderMode=cv2.BORDER_REPLICATE)
    ren = cv2.warpAffine(ren, np.float32([[1, 0, best[1] * ZOOM], [0, 1, best[2] * ZOOM]]), (1024, 1024), borderMode=cv2.BORDER_REPLICATE)
    c0, cw = 64, 128; up = lambda im: cv2.resize(im[c0:c0 + cw, c0:c0 + cw], (256, 256), interpolation=cv2.INTER_CUBIC)   # core = central 5.4 cm: lips + chin top
    res[v] = dict(lpips=float(lpips_d(up(crop), up(rs), 'alex')), lpips_vgg=float(lpips_d(up(crop), up(rs), 'vgg')), l1=float(np.abs(crop.astype(np.float32) - rs)[c0:c0 + cw, c0:c0 + cw].mean()), shift=[best[1], best[2]])
    print(f'MOUTH {v:22s} core lpips {res[v]["lpips"]:.3f} vgg {res[v]["lpips_vgg"]:.3f} L1 {res[v]["l1"]:.1f} shift {best[1]},{best[2]}', flush=True)
    rows.append(np.hstack([big, ren]))
    if v in ('head_front_sing', 'head_front_surprised', 'head_q34_sing', 'head_front_smile'):
        for (x0, y0, w) in [(c0, c0, cw), (c0 - 16, c0 - 16, cw + 32), (c0 + 16, c0 + 8, cw - 32), (c0, c0 + 16, cw - 24)]:
            a = cv2.resize(crop[y0:y0 + w, x0:x0 + w], (384, 384), interpolation=cv2.INTER_CUBIC); b = cv2.resize(rs[y0:y0 + w, x0:x0 + w], (384, 384), interpolation=cv2.INTER_CUBIC)
            left = rnd.random() < 0.5; Lf, Rt = (b, a) if left else (a, b); n += 1
            im = np.full((384 + 40, 384 * 2 + 30, 3), 255, np.uint8); im[40:, :384] = Lf; im[40:, 414:] = Rt
            cv2.putText(im, 'A', (180, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2); cv2.putText(im, 'B', (594, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
            cv2.imwrite(f'{jd}/pair_{n:02d}.png', im); key.append(dict(pair=n, view=v, box=[x0, y0, w], render='A' if left else 'B'))
json.dump(key, open(f'{jd}/_secret/key.json', 'w'), indent=1); json.dump(res, open(f'{out}/mouth_scores.json', 'w'), indent=1)
cv2.imwrite(f'{out}/mouth_sbs.jpg', cv2.resize(np.vstack(rows), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
