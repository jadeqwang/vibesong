# region.py TAG REGION [norender] : r17 region tool. Zoomed Godot cameras (ZOOM x the pixels of the full-face shot) on one face region in front + both 3/4 views,
# reference crops at the same framing, a region-only score (LPIPS-alex / L1 at reference scale, de-freckled reference) and blind-judge pairs
# (both sides at reference scale, enlarged identically, so sharpness is not a tell).
# -> metric/out/TAG/region/REGION_{view}.png (zoom render), _ref.png (reference crop x ZOOM), REGION_sbs.jpg, REGION_scores.json, judge_REGION/pair_NN.png + _secret/key.json
import sys, os, json, subprocess, random
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
from fitlib import defreckle
from refprep import masks as _cm
from score import lpips_d
TAG, REG = sys.argv[1], sys.argv[2]; ZOOM = int(os.environ.get('RZOOM', 4)); out = f'{W15}/metric/out/{TAG}/region'; os.makedirs(out, exist_ok=True)
st = np.load(f'{W15}/build/{TAG}_fit.npz'); ec = st['ec']
REGIONS = {   # centre (Godot coords, m), views. Frame = full-face ortho size / ZOOM (about 10.8 cm)
    'eye':  (ec[1] + np.array([0.0, 0.004, 0.0]), ['head_front', 'head_q34_l', 'head_q34_r']),       # character's right eye (image left in the front view)
    'eye2': (ec[0] + np.array([0.0, 0.004, 0.0]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'ear':  (np.array([-0.078, 1.455, 0.0]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'ear2': (np.array([0.078, 1.455, 0.0]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'hairline': (np.array([-0.045, 1.545, 0.07]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'hairline2': (np.array([0.045, 1.545, 0.07]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'chin': (np.array([0.0, 1.375, 0.08]), ['head_front', 'head_q34_l', 'head_q34_r']),
    'nose': (np.array([0.0, 1.435, 0.11]), ['head_front', 'head_q34_l', 'head_q34_r']),
    # profile regions (r17): profile_l shows the character's left side (x > 0), profile_r the right side
    'pface': (np.array([0.0, 1.425, 0.085]), ['head_profile_l', 'head_profile_r']),        # nose / lips / chin line
    'peye':  (np.array([0.0, 1.490, 0.070]), ['head_profile_l', 'head_profile_r']),        # the side-on eye and brow
    'pear':  (np.array([0.0, 1.455, -0.010]), ['head_profile_l', 'head_profile_r']),       # ear, jaw-to-ear line, temple hair edge
    # r3 blink regions: expression shots (TAG_expr_shots.json); env SHAPES='k=v,..' overrides shape weights, LOOKX='{json}' merges into the look (debug: {"_env":{"hide_lash":true}})
    'beye':  (ec[1] + np.array([0.0, 0.002, 0.0]), ['head_front_blink']),
    'beye2': (ec[0] + np.array([0.0, 0.002, 0.0]), ['head_front_blink']),
    'mouth': (np.array([0.0, 1.405, 0.10]), ['head_front', 'head_q34_l', 'head_q34_r']),
    # r4 jaw/chin: profile jaw (chin, under-jaw, jaw angle under the ear, chin-neck angle) and the views sharing that edge (use RZOOM=3 for 'jaw')
    'pjaw': (np.array([0.0, 1.390, 0.035]), ['head_profile_l', 'head_profile_r']),
    'nzprof': (np.array([0.0, 1.430, 0.110]), ['head_profile_l', 'head_profile_r']),   # r5 nz: profile nose (tip, columella, nose base / upper lip line)
    'nosehl': (np.array([0.0, 1.435, 0.11]), ['head_q34_high', 'head_q34_low', 'head_high_front']),   # r5 nz: nose in the high / low 3/4 and high front views
    'jaw':  (np.array([0.0, 1.385, 0.05]), ['head_q34_l', 'head_q34_r', 'head_q34_high', 'head_q34_low', 'head_high_front', 'head_front']),
    # r5 mo: open-mouth / smile zooms on the expression shots (TAG_expr_shots.json)
    'omouth': (np.array([0.0, 1.405, 0.10]), ['head_front_sing', 'head_q34_sing', 'head_front_smile', 'head_q34_smile']),
}
CORE = {'eye': (64, 64, 128)}   # scored / judged box inside the 256 px reference-scale frame (x0, y0, w); default = whole frame
ctr, views = REGIONS[REG]; shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}; zs = []; info = {}
if os.path.exists(f'{W15}/build/{TAG}_expr_shots.json'): shots.update({s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_expr_shots.json'))})
if os.environ.get('SHAPES'):
    for v_ in views: shots[v_] = dict(shots[v_], shapes=dict(shots[v_].get('shapes', {}), **{k: float(x) for k, x in (kv.split('=') for kv in os.environ['SHAPES'].split(','))}))
SFX = os.environ.get('RSFX', ''); REGO = REG + SFX
for v in views:
    sh = shots[v]; cam = shot_to_cam(sh); _, pix, _ = project(T(ctr[None].astype(np.float32)), cam, 1024); px, py = [float(x) for x in pix[0]]
    z = dict(sh, name=f'{REGO}_{v}', target=[float(x) for x in ctr], ortho=sh['ortho'] / ZOOM); zs.append(z); info[v] = (px, py)
json.dump([dict(zs[0], name='zz_settle')] + zs, open(f'{out}/{REGO}_shots.json', 'w'), indent=1)
LOOK = f'{W15}/build/{TAG}_look.json'
if os.environ.get('LOOKX'):
    lk = json.load(open(LOOK))
    for k_, v_ in json.loads(os.environ['LOOKX']).items(): lk[k_] = dict(lk.get(k_, {}), **v_)
    LOOK = f'{out}/_look_{REGO}.json'; json.dump(lk, open(LOOK, 'w'))
if 'norender' not in sys.argv:
    subprocess.run([f'{W15}/godot/render.sh', f'{W15}/build/{TAG}.glb', f'{out}/{REGO}_shots.json', out, LOOK], check=True)
res = {}; rows = []; jd = f'{out}/judge_{REG}'; os.makedirs(jd + '/_secret', exist_ok=True); key = []; rnd = random.Random(hash((TAG, REG)) & 0xffff); n = 0
h = 1024 // ZOOM // 2
for v in views:
    px, py = info[v]; raw = cv2.imread(f'{R2}/{v}.png'); clean = defreckle(raw, _cm(raw))[0]
    M = np.float32([[1, 0, h - px], [0, 1, h - py]]); crop = cv2.warpAffine(clean, M, (2 * h, 2 * h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    big = cv2.resize(crop, (1024, 1024), interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(f'{out}/{REG}_{v}_ref.png', big)
    ren = cv2.imread(f'{out}/{REGO}_{v}.png'); rs = cv2.resize(ren, (2 * h, 2 * h), interpolation=cv2.INTER_AREA)
    # placement is the full-face landmark metric's job: the region score allows a rigid shift of up to 4 px (1 % of face height) before comparing detail
    best = (1e9, 0, 0); g0 = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32); g1 = cv2.cvtColor(rs, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            e_ = np.abs(g0[48:-48, 48:-48] - np.roll(g1, (dy, dx), (0, 1))[48:-48, 48:-48]).mean()
            if e_ < best[0]: best = (e_, dx, dy)
    rs = cv2.warpAffine(rs, np.float32([[1, 0, best[1]], [0, 1, best[2]]]), (2 * h, 2 * h), borderMode=cv2.BORDER_REPLICATE)
    ren = cv2.warpAffine(ren, np.float32([[1, 0, best[1] * ZOOM], [0, 1, best[2] * ZOOM]]), (1024, 1024), borderMode=cv2.BORDER_REPLICATE)
    cx0, cy0, cw = CORE.get(REG.rstrip('2'), (0, 0, 2 * h)); up = lambda im: cv2.resize(im[cy0:cy0 + cw, cx0:cx0 + cw], (256, 256), interpolation=cv2.INTER_CUBIC)
    res[v] = dict(lpips=float(lpips_d(up(crop), up(rs), 'alex')), lpips_vgg=float(lpips_d(up(crop), up(rs), 'vgg')), l1=float(np.abs(crop.astype(np.float32) - rs)[cy0:cy0 + cw, cx0:cx0 + cw].mean()),
                  lpips_frame=float(lpips_d(crop, rs, 'alex')), ref_px=[px, py], shift=[best[1], best[2]])
    print(f'{REG:9s} {v:12s} core lpips {res[v]["lpips"]:.3f} vgg {res[v]["lpips_vgg"]:.3f} L1 {res[v]["l1"]:.1f} | whole frame lpips {res[v]["lpips_frame"]:.3f} shift {best[1]},{best[2]}', flush=True)
    rows.append(np.hstack([big, ren]))
    # judge material: whole crop + 4 quadrant-ish sub-crops, both sides at reference scale enlarged x3 with the same filter
    q_ = cw // 5
    for (x0, y0, w) in [(cx0, cy0, cw), (cx0, cy0, cw - q_), (cx0 + q_, cy0, cw - q_), (cx0, cy0 + q_, cw - q_), (cx0 + q_, cy0 + q_, cw - q_), (cx0 + q_ // 2, cy0 + q_ // 2, cw - q_)]:
        a = cv2.resize(crop[y0:y0 + w, x0:x0 + w], (384, 384), interpolation=cv2.INTER_CUBIC); b = cv2.resize(rs[y0:y0 + w, x0:x0 + w], (384, 384), interpolation=cv2.INTER_CUBIC)
        left = rnd.random() < 0.5; L, R = (b, a) if left else (a, b); n += 1
        im = np.full((384 + 40, 384 * 2 + 30, 3), 255, np.uint8); im[40:, :384] = L; im[40:, 414:] = R
        cv2.putText(im, 'A', (180, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2); cv2.putText(im, 'B', (594, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        cv2.imwrite(f'{jd}/pair_{n:02d}.png', im); key.append(dict(pair=n, view=v, box=[x0, y0, w], render='A' if left else 'B'))
json.dump(key, open(f'{jd}/_secret/key.json', 'w'), indent=1); json.dump(res, open(f'{out}/{REGO}_scores.json', 'w'), indent=1)
cv2.imwrite(f'{out}/{REGO}_sbs.jpg', cv2.resize(np.vstack(rows), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
