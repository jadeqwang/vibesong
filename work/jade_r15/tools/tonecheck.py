# tonecheck.py TAG [BASE_TAG] [dir=metric/out/TAG] : r19 skin tone + grain check, render vs DE-FRECKLED drawing, primary views (front, 3/4 L, 3/4 R).
# Per skin sub-region (landmark-anchored discs on the reference, plain skin only: features / hair / strands excluded in BOTH images): mean Lab of both,
# CIEDE2000 of the means, dL/da/db (render - drawing). Grain: std of band-passed L (difference-of-Gaussians bands, px at the 1024 reference scale) on plain skin.
# Writes metric/out/TAG/tone/tone.jpg (per view: drawing | render | low-pass dE false colour 0..6 | signed dL | signed da | signed db) and tone.json.
# If BASE_TAG is given, prints its dE next to TAG's (before -> after).
# Region names use IMAGE sides (iL = image left). CPU only, no GPU lock needed.
import sys, os, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/metric')
import numpy as np, cv2
from refprep import masks as cmasks, R2
from skimage.color import rgb2lab, deltaE_ciede2000
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; FH0 = 408.34
VIEWS = ['head_front', 'head_q34_l', 'head_q34_r']
BANDS = [(0.0, 0.7), (0.7, 1.5), (1.5, 3.0), (3.0, 6.0), (6.0, 12.0)]   # DoG sigma pairs (px); (0, .7) = finest: pixel - blur .7

def defreckle(bgr, m):   # same as fitlib.defreckle (copied so this tool needs no torch)
    med = cv2.medianBlur(bgr, 11); g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16); gm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.int16)
    feat = cv2.dilate((m['dark'] | m['sclera'] | m['lips'] | ~m['face']).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
    spot = ((gm - g) > 5) & ~feat
    spot = cv2.dilate(spot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    out = bgr.copy(); out[spot] = med[spot]
    return out, spot

def ref_clean(view):
    im = cv2.imread(f'{R2}/{view}.png'); return defreckle(im, cmasks(im))[0]

def plain(bgr, grow=11):
    """plain-skin mask of one image: face region minus (dark features, sclera, lips, hair/outfit) grown by `grow` px"""
    m = cmasks(bgr); bad = cv2.dilate((m['dark'] | m['sclera'] | m['lips'] | m['other'] | m['bg']).astype(np.uint8), np.ones((grow, grow), np.uint8)).astype(bool)
    return m['face'] & ~bad

def regions(view, lm):
    """name -> (cx, cy, rx, ry) in px at the 1024 reference; lm = mediapipe landmarks of the REFERENCE view"""
    P = lambda i: lm[i, :2].astype(np.float64); F = FH0; mid = lambda a, b, t=0.5: P(a) * (1 - t) + P(b) * t
    up = (P(10) - P(152)); up /= np.linalg.norm(up)   # face 'up' in the image
    R = {
        'forehead':    (*(mid(151, 9, 0.2) + up * 0.02 * F), 0.11 * F, 0.05 * F),
        'nose_bridge': (*mid(6, 197), 0.022 * F, 0.045 * F),
        'nose_tip':    (*P(4), 0.035 * F, 0.03 * F),
        'cheek_iL':    (*P(205), 0.07 * F, 0.07 * F),
        'cheek_iR':    (*P(425), 0.07 * F, 0.07 * F),
        'undereye_iL': (*(mid(145, 205, 0.42)), 0.06 * F, 0.025 * F),
        'undereye_iR': (*(mid(374, 425, 0.42)), 0.06 * F, 0.025 * F),
        'philtrum':    (*mid(164, 2, 0.15), 0.04 * F, 0.02 * F),
        'chin':        (*P(199), 0.06 * F, 0.04 * F),
        'jaw_iL':      (*mid(215, 135, 0.3), 0.04 * F, 0.06 * F),
        'jaw_iR':      (*mid(435, 364, 0.3), 0.04 * F, 0.06 * F),
        'neck':        (*(P(152) - up * 0.15 * F), 0.09 * F, 0.045 * F),
    }
    return R

def disc(shape, r):
    m = np.zeros(shape, np.uint8); cv2.ellipse(m, (int(round(r[0])), int(round(r[1]))), (max(2, int(round(r[2]))), max(2, int(round(r[3])))), 0, 0, 360, 1, -1); return m.astype(bool)

def mblur(x, m, s):
    """masked (normalised) Gaussian blur"""
    mf = m.astype(np.float32); d = cv2.GaussianBlur(mf, (0, 0), s)
    n = cv2.GaussianBlur(x * (mf[..., None] if x.ndim == 3 else mf), (0, 0), s)
    return n / np.maximum(d[..., None] if x.ndim == 3 else d, 1e-4)

def grain(L, m):
    """std of DoG bands of L (0..100) on mask m (bands computed with masked blurs so feature edges do not leak in). returns list per BANDS"""
    me = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    if me.sum() < 200: return [float('nan')] * len(BANDS)
    out = []; cache = {0.0: L}
    for a, b in BANDS:
        for s in (a, b):
            if s not in cache: cache[s] = mblur(L, m, s)
        out.append(float((cache[a] - cache[b])[me].std()))
    return out

def analyse(ref, ren, view):
    H, W = ref.shape[:2]
    if 'profile' in view:   # secondary views: no landmarks -> whole plain skin + low-pass map only
        valid = cv2.erode((plain(ref) & plain(ren)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool); la = rgb2lab(ref[..., ::-1] / 255.0).astype(np.float32); lb = rgb2lab(ren[..., ::-1] / 255.0).astype(np.float32)
        a = la[valid].mean(0); b = lb[valid].mean(0); fa = mblur(la, valid, 7.0); fb = mblur(lb, valid, 7.0); de = deltaE_ciede2000(fa, fb)[valid]
        return dict(all=dict(dE=float(deltaE_ciede2000(a, b)), d=[float(x) for x in (b - a)]), lp_dE_mean=float(de.mean()), lp_dE_p90=float(np.percentile(de, 90))), None
    lm = np.load(f'{W15}/metric/ref/{view}_mp.npy')
    valid = plain(ref) & plain(ren); valid = cv2.erode(valid.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    la = rgb2lab(ref[..., ::-1] / 255.0).astype(np.float32); lb = rgb2lab(ren[..., ::-1] / 255.0).astype(np.float32)
    res = {'regions': {}}
    for k, r in regions(view, lm).items():
        m = disc((H, W), r) & valid
        if m.sum() < 60: res['regions'][k] = None; continue
        a = la[m].mean(0); b = lb[m].mean(0)
        res['regions'][k] = dict(n=int(m.sum()), ref=[float(x) for x in a], ren=[float(x) for x in b], dE=float(deltaE_ciede2000(a, b)), d=[float(x) for x in (b - a)], box=[float(x) for x in r])
    a = la[valid].mean(0); b = lb[valid].mean(0); res['all'] = dict(dE=float(deltaE_ciede2000(a, b)), d=[float(x) for x in (b - a)], ref=[float(x) for x in a], ren=[float(x) for x in b])
    # low-pass residual maps
    s = 7.0; fa = mblur(la, valid, s); fb = mblur(lb, valid, s); de = deltaE_ciede2000(fa, fb).astype(np.float32); de[~valid] = 0
    res['lp_dE_mean'] = float(de[valid].mean()); res['lp_dE_p90'] = float(np.percentile(de[valid], 90))
    # grain: plain skin of forehead + cheeks + chin (the big flat areas), each image with its own values on the common mask
    R = regions(view, lm); gm = np.zeros((H, W), bool)
    for k in ('forehead', 'cheek_iL', 'cheek_iR', 'chin'): gm |= disc((H, W), R[k])
    gm &= valid
    res['grain_ref'] = grain(la[..., 0], gm); res['grain_ren'] = grain(lb[..., 0], gm)
    # chroma grain (a, b) finest three bands summed: hue mottling
    res['grain_ref_ab'] = [float(np.hypot(x, y)) for x, y in zip(grain(la[..., 1], gm)[:4], grain(la[..., 2], gm)[:4])]
    res['grain_ren_ab'] = [float(np.hypot(x, y)) for x, y in zip(grain(lb[..., 1], gm)[:4], grain(lb[..., 2], gm)[:4])]
    # anisotropy of the fine grain (horizontal streaks = texture stretch artefact): std of d/dx vs d/dy of L band-passed .7-3 px
    for nm, L in (('ref', la[..., 0]), ('ren', lb[..., 0])):
        bp = mblur(L, gm, 0.7) - mblur(L, gm, 3.0); me = cv2.erode(gm.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        gx = np.diff(bp, axis=1)[:, :][me[:, 1:]].std(); gy = np.diff(bp, axis=0)[me[1:, :]].std(); res[f'aniso_{nm}'] = float(gy / max(gx, 1e-6))
    # picture
    def sgn(d, sc):
        t = np.clip(d / sc, -1, 1); im = np.full((H, W, 3), 255, np.float32); im[..., 1] -= np.abs(t) * 255; im[..., 0] -= np.clip(t, 0, 1) * 255; im[..., 2] -= np.clip(-t, 0, 1) * 255   # + = red, - = blue
        im[~valid] = 60; return im.astype(np.uint8)
    dd = fb - fa; jet = cv2.applyColorMap(np.clip(de / 6 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET); jet[~valid] = 60
    a_ = ref.copy(); b_ = ren.copy()
    for k, r in R.items():
        for im in (a_, b_): cv2.ellipse(im, (int(r[0]), int(r[1])), (int(r[2]), int(r[3])), 0, 0, 360, (255, 255, 0), 1)
    tiles = [a_, b_, jet, sgn(dd[..., 0], 6), sgn(dd[..., 1], 6), sgn(dd[..., 2], 6)]
    for t, lab in zip(tiles, ['drawing (de-freckled)', 'render', 'low-pass dE00 0..6', 'dL +-6 (red = render lighter)', 'da +-6 (red = render redder)', 'db +-6 (red = render yellower)']):
        cv2.putText(t, lab, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4); cv2.putText(t, lab, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1)
    y0, y1 = 150, 900
    return res, np.hstack([t[y0:y1] for t in tiles])

def run(tag, d=None, quiet=False):
    d = d or f'{W15}/metric/out/{tag}'; out = {}; rows = []; prof = {}
    for v in VIEWS + ['head_profile_l', 'head_profile_r']:
        ren = cv2.imread(f'{d}/{v}.png')
        if ren is None: continue
        o, row = analyse(ref_clean(v), ren, v)
        if row is None: prof[v] = o
        else: out[v] = o; rows.append(row)
    out['_profiles'] = prof
    os.makedirs(f'{d}/tone', exist_ok=True); json.dump(out, open(f'{d}/tone/tone.json', 'w'), indent=1)
    cv2.imwrite(f'{d}/tone/tone.jpg', cv2.resize(np.vstack(rows), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return out

def table(out, base=None):
    prof = out.get('_profiles', {}); bprof = (base or {}).get('_profiles', {}); out = {k: v for k, v in out.items() if k != '_profiles'}
    _table(out, base)
    for v, o in prof.items(): print(f'  {v[5:]:10s} (secondary) all-plain dE {o["all"]["dE"]:.2f} dL {o["all"]["d"][0]:+.1f} da {o["all"]["d"][1]:+.1f} db {o["all"]["d"][2]:+.1f} | lowpass dE mean {o["lp_dE_mean"]:.2f} p90 {o["lp_dE_p90"]:.2f}' + (f'  (base {bprof[v]["all"]["dE"]:.2f}; {bprof[v]["lp_dE_mean"]:.2f}/{bprof[v]["lp_dE_p90"]:.2f})' if v in bprof else ''))
def _table(out, base=None):
    names = list(next(iter(out.values()))['regions'].keys())
    print(f'{"region":12s} ' + ' | '.join(f'{v[5:]:^31s}' for v in out)); print(f'{"":12s} ' + ' | '.join(f'{"dE00":>5s}{"(base)":>7s} {"dL":>5s} {"da":>5s} {"db":>5s}' for v in out))
    def cell(r, rb):
        if r is None: return f'{"-":>31s}'
        return f'{r["dE"]:5.2f}' + (f'({rb["dE"]:5.2f})' if rb else '       ') + f' {r["d"][0]:+5.1f} {r["d"][1]:+5.1f} {r["d"][2]:+5.1f}'
    for k in names: print(f'{k:12s} ' + ' | '.join(cell(out[v]['regions'][k], base[v]['regions'][k] if base and v in base else None) for v in out))
    print(f'{"ALL plain":12s} ' + ' | '.join(cell(out[v]['all'], base[v]['all'] if base and v in base else None) for v in out))
    print(f'{"lowpass dE":12s} ' + ' | '.join(f'mean {out[v]["lp_dE_mean"]:.2f} p90 {out[v]["lp_dE_p90"]:.2f}' + (f' (base {base[v]["lp_dE_mean"]:.2f}/{base[v]["lp_dE_p90"]:.2f})' if base and v in base else '') for v in out))
    print('grain = std of L in DoG bands (px sigma): ' + ' '.join(f'{a}-{b}' for a, b in BANDS) + '   | chroma(ab) first 4 bands | aniso = vertical/horizontal gradient energy (1 = isotropic)')
    for v in out:
        o = out[v]; f = lambda x: ' '.join(f'{y:.3f}' for y in x)
        print(f'  {v[5:]:6s} drawing L {f(o["grain_ref"])} | ab {f(o["grain_ref_ab"])} | aniso {o["aniso_ref"]:.2f}')
        print(f'  {"":6s} render  L {f(o["grain_ren"])} | ab {f(o["grain_ren_ab"])} | aniso {o["aniso_ren"]:.2f}' + (f'   (base L {f(base[v]["grain_ren"])})' if base and v in base else ''))

if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    out = run(A[0], K.get('dir')); base = None
    if len(A) > 1:
        p = f'{W15}/metric/out/{A[1]}/tone/tone.json'; base = json.load(open(p)) if os.path.exists(p) else run(A[1])
    print('TONECHECK', A[0], ('vs base ' + A[1]) if base else ''); table(out, base)
