# metric/judge_pairs.py TAG [SEED] : blind-judge material for the primary views. Writes metric/out/TAG/judge/pair_NN.png (A left, B right, random order,
# everything outside the common face mask grey) and key.json (which side is the render). 8 crops x 3 views = 24 pairs.
import sys, os, json, random
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/metric')
from r15lib import *
from run15 import M, ref_img, out, shots
from refprep import masks as cmasks
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 15; rnd = random.Random(seed)
jd = f'{out}/judge'; os.makedirs(jd, exist_ok=True); key = []; items = []
for sh in shots:
    v = sh['name']
    if v not in ('head_front', 'head_q34_l', 'head_q34_r'): continue
    ref = ref_img(v); ren = cv2.imread(f'{out}/{v}.png'); lm = np.load(f'{W15}/metric/ref/{v}_mp.npy')
    idv, _, _ = M.ids(shot_to_cam(sh), 1024); mr = cmasks(ref)
    Mk = cv2.erode((mr['face'] & np.isin(idv, [1, 2, 5, 6])).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    a = ref.copy(); a[~Mk] = 128; b = ren.copy(); b[~Mk] = 128
    P = lambda i: lm[i, :2]
    def box(c, w, h): return [int(c[0] - w / 2), int(c[1] - h / 2), int(c[0] + w / 2), int(c[1] + h / 2)]
    eL = P([33, 133]).mean(0); eR = P([362, 263]).mean(0); nose = P([1])[0]; mouth = P([13, 14]).mean(0); chin = P([152])[0]
    ys, xs = np.nonzero(Mk)
    crops = {'face': [xs.min(), int(lm[[105, 334], 1].min() - 50), xs.max(), int(chin[1] + 20)], 'eyes': box((eL + eR) / 2, 400, 170), 'eye_a': box(eL, 190, 170), 'eye_b': box(eR, 190, 170),
             'nose': box(nose - [0, 20], 200, 170), 'mouth': box(mouth, 230, 150), 'jaw': box((mouth + chin) / 2 + [0, 10], 380, 200), 'cheek': box((eL + mouth) / 2 + [-60 if eL[0] < mouth[0] else 60, 20], 220, 220)}
    for cn, (x0, y0, x1, y1) in crops.items():
        x0, y0 = max(0, x0), max(0, y0); ca, cb = a[y0:y1, x0:x1], b[y0:y1, x0:x1]
        if (Mk[y0:y1, x0:x1].mean() < 0.5): continue
        s = 384 / ca.shape[0]; ca = cv2.resize(ca, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); cb = cv2.resize(cb, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        items.append((v, cn, ca, cb))
rnd.shuffle(items)
for i, (v, cn, ca, cb) in enumerate(items):
    render_left = rnd.random() < 0.5; L, R = (cb, ca) if render_left else (ca, cb)
    gap = np.full((L.shape[0], 24, 3), 255, np.uint8); im = np.hstack([L, gap, R])
    cv2.imwrite(f'{jd}/pair_{i + 1:02d}.png', im); key.append(dict(pair=i + 1, view=v, crop=cn, render='A' if render_left else 'B'))
json.dump(key, open(f'{jd}/key.json', 'w'), indent=1)
os.makedirs(f'{jd}/_secret', exist_ok=True); os.replace(f'{jd}/key.json', f'{jd}/_secret/key.json')
print('pairs', len(key), jd)
