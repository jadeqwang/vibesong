# bake drawing colours onto the fitted garments (new smart-UVs): jb_bake.py BODY.npz PANTS TOP JACKET OUTDIR
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import cam, seg, bake
from jbglb import gl
BODY, PANTS, TOP, JACKET, OD = sys.argv[1:6]; SHOES = sys.argv[6] if len(sys.argv) > 6 else None; os.makedirs(OD, exist_ok=True)
B = np.load(BODY); G = {k: np.load(p) for k, p in (('pants', PANTS), ('top', TOP), ('jacket', JACKET)) + ((('shoes', SHOES),) if SHOES else ())}
KS = [k for k in ('pants', 'top', 'jacket', 'shoes') if k in G]
hid = B['V'][B['F']][:, :, 2].max(1) < 0.045 if SHOES else np.zeros(len(B['F']), bool)   # feet hidden in the shoes (as jb_dress)
parts = [(gl(B['V']), B['F'][~hid])] + [(gl(G[k]['V']), G[k]['F']) for k in KS]
S = seg.seg(); rows = np.arange(S['fg'].shape[0])[:, None]
import json
Dd = cam.drawing().astype(int); blue = ((Dd[..., 0] - Dd[..., 2]) > 40) & (Dd[..., 0] > 150)
blue = cv2.dilate(blue.astype(np.uint8), np.ones((7, 7))) > 0                       # drawn decal dots: excluded, canonical ones go on top
neardark = cv2.dilate((Dd.max(2) < 90).astype(np.uint8), np.ones((7, 7))) > 0      # ring / lettering / hair edges: antialiased greys
letter = np.zeros_like(blue); letter[328:358, 1230:1325] = True                       # drawn RARE EARTH (canonical one goes on top)
masks = dict(shoes=S['fill'] & ~S['navy'] & (rows > 890) & ~S['pants'], pants=S['pants'], top=S['black'] & (rows < 380), jacket=S['jacket'] & ~blue & ~neardark & ~letter)
DEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'decals.json'))); DEC.pop('_note')
zb = None
WHITE = np.array([227, 230, 236.0]); ORANGE = np.array([55, 128, 239.0])                # BGR, sampled from the drawing's lit jacket / band
RBJ = json.load(open(BODY.replace('_body.npz', '_rigbody.json')))['joints']
SLEEVE = G['jacket']['sleeve'] if 'sleeve' in G['jacket'].files else None
def bands(P, tri):
    # orange bands, procedural (measured on the drawing): front torso z 1.137-1.180 (front half only, none across the back - the dot
    # is there); sleeves: a ring perpendicular to the upper-arm axis, t = 0.092-0.147 m from the shoulder joint (front 1.08-1.14 at
    # x .18, back 1.065-1.12)
    Fj = G['jacket']['F']; sl = SLEEVE[Fj[tri]].mean(1) > 0.5
    out = np.zeros(len(P), bool)
    tor = ~sl & (P[:, 2] > 1.137) & (P[:, 2] < 1.180) & (P[:, 1] < 0.0); out |= tor
    for side, nm in ((1, 'Left'), (-1, 'Right')):
        a = np.array(RBJ[nm + 'Arm']) if nm == 'Left' else np.array(RBJ['LeftArm']) * [-1, 1, 1]
        f = np.array(RBJ[nm + 'ForeArm']) if nm == 'Left' else np.array(RBJ['LeftForeArm']) * [-1, 1, 1]
        d = (f - a) / np.linalg.norm(f - a); t = (P - a) @ d
        out |= sl & (np.sign(P[:, 0]) == side) & (t > 0.092) & (t < 0.147)
    return out
def pants_post(t, k=0.65, sig=20):
    # flatten the drawing's large-scale light/shadow (it doubles with the engine's lighting): divide the low-frequency luminance
    # toward the median by power k; seams, pockets, straps (high frequency) stay
    L = t.mean(2) + 1; lo = cv2.GaussianBlur(L, (0, 0), sig); med = np.median(lo)
    return np.clip(t * ((med / lo) ** k)[..., None], 0, 255)
def jacket_post(t, ora):
    # palette cleanup: every texel is jacket white or band orange (procedural bands); keep only the drawing's low-frequency
    # shading (folds), clipped
    lum = cv2.GaussianBlur(t.mean(2), (0, 0), 6); base = np.where(ora[..., None], ORANGE, WHITE)
    ref = np.where(ora, ORANGE.mean(), WHITE.mean()); sh = np.clip(lum / ref, 0.82, 1.0)
    return base * sh[..., None]
for gi, k in enumerate(KS, 1):
    g = G[k]; tex, wt, cov, zb = bake.bake(g['V'], g['F'], g['UV'], gi, parts, {v: masks[k] for v in bake.VIEWS}, zb=zb, N={'pants': 2048, 'top': 1024, 'jacket': 4096, 'shoes': 2048}[k], sharp=20, post={'jacket': jacket_post, 'pants': pants_post}.get(k), paint3d=bands if k == 'jacket' else None, decals=list(DEC.values()) if k == 'jacket' else ())
    cv2.imwrite(f'{OD}/{k}.png', tex); print('BAKE', k, 'texels covered', int(cov.sum()), 'with paint', int((wt > 0).sum()))
