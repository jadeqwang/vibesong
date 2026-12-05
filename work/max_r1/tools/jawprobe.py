# jawprobe.py TAG [views] : r4 jaw/chin probe. Per view: reference face outline (cyan) vs model hairless skin outline (magenta) on the
# reference, zoomed to the lower face; per-row front-edge offsets (profiles) -> metric/out/TAG/jaw/probe_VIEW.png + probe.json
import sys, os, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
TAG = sys.argv[1]; out = f'{W15}/metric/out/{TAG}/jaw'; os.makedirs(out, exist_ok=True)
VIEWS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['head_profile_l', 'head_profile_r', 'head_q34_l', 'head_q34_r', 'head_q34_high', 'head_q34_low', 'head_high_front', 'head_front']
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
D = load(f'{W15}/build/{TAG}_base.npz'); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
p = f'{W15}/tmp/_jp.npz'; np.savez(p, **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); M = Model(p)
shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}
res = {}
for v in VIEWS:
    c = shot_to_cam(shots[v]); ref = cv2.imread(f'{R2}/{v}.png'); mr = np.load(f'{W15}/metric/ref/{v}_masks.npz')
    idn, _, _ = M.ids(c, 1024, nohair=True); A = mr['face']; B = np.isin(idn, [1, 2, 6])
    im = (ref * 0.6).astype(np.uint8)
    for m, col in ((A, (255, 255, 0)), (B, (255, 0, 255))):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, cs, -1, col, 1)
    r = {}
    if 'profile' in v:   # front edge per row (profile_l faces image-left): + = model sticks out further than the drawing (px)
        sgn = 1 if v.endswith('_l') else -1
        for y in range(440, 720, 10):
            ra = np.nonzero(A[y])[0]; rb = np.nonzero(B[y])[0]
            if len(ra) and len(rb): r[y] = int((ra.min() - rb.min()) if sgn > 0 else (rb.max() - ra.max()))
    res[v] = r
    ys, xs = np.nonzero(A); cy = int(np.percentile(ys, 70)); cx = int(xs.mean()); y0 = max(0, cy - 200); x0 = max(0, min(1024 - 400, cx - 200))
    z = cv2.resize(im[y0:y0 + 400, x0:x0 + 400], (800, 800), interpolation=cv2.INTER_NEAREST)
    cv2.putText(z, f'{v} cyan=drawing magenta=model', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.imwrite(f'{out}/probe_{v}.png', z); cv2.imwrite(f'{out}/full_{v}.png', im)
    print('JAWPROBE', v, 'xor px', int((A ^ B).sum()), 'front-edge offsets', r)
json.dump(res, open(f'{out}/probe.json', 'w'), indent=1)
