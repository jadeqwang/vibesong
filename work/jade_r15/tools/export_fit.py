# export_fit.py TAG : fit state -> build/TAG_apply.npz for Blender (tools/apply_fit.py) + look json for Godot (SH light) + final textures (unseen texels filled)
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz')
b = S.D['Body']; e = S.D['Eyes']
Vb = T(st['Vb']); nrm = vnormals(Vb, S.ntri, True).cpu().numpy()
Ve = S.eyes(T(st['ec']), T(st['es']), T([0.0, 0.0])).cpu().numpy()
# loop-indexed uvs
buv = np.zeros((len(b['loop_v']), 2), np.float32); buv[b['tri_loop'].reshape(-1)] = S.buv.cpu().numpy()
euv = np.zeros((len(e['loop_v']), 2), np.float32); euv[e['tri_loop'].reshape(-1)] = S.euv.cpu().numpy()
skinv = np.zeros(len(b['V']), bool); skinv[b['tri'][S.tri_inner.cpu().numpy() < 0.5].reshape(-1)] = True
np.savez(f'{W15}/build/{TAG}_apply.npz', Vb=st['Vb'], nrm=nrm, Ve=Ve, buv=buv, euv=euv, ec=st['ec'], es=st['es'], skinv=skinv, V0=b['V'])
# ---- textures: fill texels no reference pixel constrained
tex = cv2.imread(f'{W15}/build/{TAG}_tex.png').astype(np.float32); vis = np.load(f'{W15}/build/{TAG}_vis.npz')
H, W = tex.shape[:2]
face = cv2.resize(vis['face'], (W, H)); hair = cv2.resize(vis['hair'], (W, H))
known = face > np.percentile(face[face > 0], 50) * 0.25
known = cv2.erode(known.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
ishair = (hair > 0) & ~known
# push-pull fill of unknown texels from known ones
def fill(img, m):
    img = img * m[..., None]; w = m.astype(np.float32); pyr = [(img, w)]
    while min(pyr[-1][0].shape[:2]) > 2:
        i, w_ = pyr[-1]; i2 = cv2.resize(i, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); w2 = cv2.resize(w_, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); pyr.append((i2, w2))
    out = pyr[-1][0] / np.maximum(pyr[-1][1], 1e-6)[..., None]
    for i, w_ in reversed(pyr[:-1]):
        up = cv2.resize(out, (i.shape[1], i.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = np.clip(w_, 0, 1)[..., None]; out = np.where(a > 0, i / np.maximum(w_, 1e-6)[..., None] * a + up * (1 - a), up)
    return out
filled = fill(tex, known)
# confidence-weighted smoothing: texels that few reference pixels constrain take a low-passed version of the texture (kills blotches at lip/eye corners, neck, ears)
conf = cv2.GaussianBlur(face, (0, 0), 3); c_hi = np.percentile(face[face > 0], 50)
a = np.clip((conf / c_hi - 0.15) / 0.45, 0, 1)[..., None]; a = a * a * (3 - 2 * a)
smooth = cv2.GaussianBlur(fill(tex, known), (0, 0), 10)
filled = np.where(known[..., None], tex * a + smooth * (1 - a), cv2.GaussianBlur(filled, (0, 0), 6))
# scalp / skin under the reference hair: soft black, so gaps in the hair mesh read as hair, not skin
hm = cv2.GaussianBlur(ishair.astype(np.float32), (0, 0), 5)[..., None]; hm = np.clip((hm - 0.15) / 0.3, 0, 1)
sw_rows = int(H * (1 - 0.15))
hm[sw_rows:] = 0     # never darken the ear islands / swatches strip
filled = filled * (1 - hm) + np.array([24, 22, 24], np.float32) * hm
# swatches: body skin = median known skin colour of the neck rows; eyebag = sclera-ish; inner = dark mouth
def sw(c, col):
    x, y = int(c[0] * W), int((1 - c[1]) * H); filled[y - 40:y + 40, x - 40:x + 40] = col
neck = tex[int(H * (1 - 0.30)):int(H * (1 - 0.24)), int(W * 0.47):int(W * 0.53)].reshape(-1, 3); neck_col = np.median(neck, 0)
sw(SW['body'], neck_col); sw(SW['eyebag'], (208, 208, 224) if 'eye_sph' not in st and not (st['es'] < 0).any() else (72, 82, 122))   # r19 sphere eyes: the bag is only the lid thickness -> lid-shadow colour, not sclera white
if os.environ.get('INNERDARK'): sw(SW['inner'], (30, 38, 74))   # r18: dark warm brown (was a saturated red that read as a hole in the nostrils). r19 left this call behind a '#' by accident (tan mouth bag in j7); r20 merge: back on with INNERDARK=1 (build20.sh sets it; unset = j7 recipe for baselines)
# r16 hand retouch in UV space (image coords, v from the top): lid-fold blotch on the left lid, sclera-white baked into the skin at the right outer corner, smear above it
RETOUCH = [(.4127, .2911, .0152, .0173), (.6168, .3216, .0091, .0264), (.5914, .2911, .0091, .0152)]
f8 = filled.clip(0, 255).astype(np.uint8); rm = np.zeros((H, W), np.uint8)
for (u_, v_, ru, rv) in RETOUCH: cv2.ellipse(rm, (int(u_ * W), int(v_ * H)), (int(ru * W), int(rv * H)), 0, 0, 360, 255, -1)
if 'noretouch' not in sys.argv: f8 = cv2.inpaint(f8, rm, 6, cv2.INPAINT_TELEA)
filled = f8.astype(np.float32)
cv2.imwrite(f'{W15}/build/{TAG}_tex_final.png', f8)
et = cv2.imread(f'{W15}/build/{TAG}_etex.png'); cv2.imwrite(f'{W15}/build/{TAG}_etex_final.png', et)
cv2.imwrite(f'{W15}/build/{TAG}_tex_known.jpg', cv2.resize((known * 255).astype(np.uint8), (1024, 512)))
look = {"_env": {"paint": True, "tonemap": "linear", "exposure": 1.0, "white": 1.0, "ssao": False, "eye_tex": ""}, "paint": {"sh": st['sh'].tolist()},
        "hair": json.load(open(os.environ.get('HAIRLOOK') or f'{W15}/godot/look_d.json'))['hair']}   # HAIRLOOK=hair3/look.json for the hair3 asset
json.dump(look, open(f'{W15}/build/{TAG}_look.json', 'w'), indent=1)
# cameras + gaze per reference view, as Godot shots
shots = []
for k in st:
    if not k.startswith('cam_'): continue
    v = k[4:]; p = T(st[k]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
    g = np.degrees(st['gaze_' + v]); shots.append(cam_to_shot(cam, v, shapes={'u_eye-left-closure': 0.92, 'u_eye-right-closure': 0.92} if 'blink' in v else None, extra=dict(gaze=[float(g[0]), float(g[1])])))
json.dump(shots, open(f'{W15}/build/{TAG}_shots.json', 'w'), indent=1)
print('EXPORT', TAG, 'known texels', known.mean())
