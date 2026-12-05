# earpaint27.py apply TAG [k=v] : r24 ear. Clean ear albedo (frozen patch R27_EARPAINT = rgb + soft mask + org, e.g. build/ear26_paint_tex5.npz from tools/earpaint26.py: one clean tone x mesh
# cavity term, profile-led) with the FRONT / 3/4 look kept: at apply time the per-texel luminance log ratio old / new goes into the view-gated neck_* shadow mask (texture alpha = 1 - mask;
# paint_skin neck_* term: full below neck_yaw0, off above neck_yaw1), at texel resolution, no drawing transfer. So below yaw 26 the ear renders as before the patch (primary cells keep) and past
# yaw 50 it is the clean albedo. Texels the old paint has LIGHTER than the clean tone: a blurred share `env` of that goes into the albedo (the mask cannot lighten).
# The ratio is taken in LINEAR light (ub1 / ub2 used texture values: half the effect). deep=1: what the capped mask cannot reach stays in the albedo.
# ecol=r,g,b: ear islands use their own shadow colour (shader ear_*, gated uniform ear_amount; look keys paint.ear_* written here AND to be merged again late in the build by look24: R27_LOOK).
#   texture step right BEFORE neckalpha21 (after earpaint22 / tragus23 / neckpaint23 / neckalb24 / nfill25). k=v: env=0.8 esig=4 cap=0.98 sig=0.0 (blur of the mask, uv px)
import sys, os, json, numpy as np, cv2
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; MODE, TAG = sys.argv[1], sys.argv[2]; A_ = dict(a.split('=') for a in sys.argv[3:] if '=' in a); fa = lambda k, d: float(A_.get(k, d))
GP = os.environ['R27_EARPAINT']; pt = f'{W15}/build/{TAG}_tex_final.png'; pm = f'{W15}/build/{TAG}_neckmask.png'; assert MODE == 'apply'
g = np.load(GP); tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED).astype(np.float32); m = g['mask'].astype(np.float32); y0, x0 = g['org']; h, w = m.shape; bk = pt.replace('.png', '_preear27.png')
if not os.path.exists(bk): cv2.imwrite(bk, tex.astype(np.uint8))
lw = np.array([0.11, 0.59, 0.30], np.float32); lk = json.load(open(f'{W15}/build/{TAG}_look.json'))['paint']; n = np.array([lk['neck_b'], lk['neck_g'], lk['neck_r']], np.float32) * lk.get('neck_amount', 1.0); kL = float(n @ lw)
old = tex[y0:y0 + h, x0:x0 + w, :3].copy(); new = old * (1 - m[..., None]) + g['rgb'].astype(np.float32) * m[..., None]
lin = lambda x: np.where(x <= 10.31, x / 3294.6, ((x / 255.0 + 0.055) / 1.055) ** 2.4)   # the shader term acts on LINEAR colour (albedo_tex is source_color)
Lr = lambda a, b: np.log((lin(a) @ lw + 2e-4) / (lin(b) @ lw + 2e-4)); r = Lr(old, new); z = m > 0.004
if fa('env', 0.8) > 0:   # env=0 with ebias: the mask lightens instead
    pos = np.clip(r, 0, 0.9) * z; es = fa('esig', 4.0); lt = fa('env', 0.8) * cv2.GaussianBlur(pos, (0, 0), es) / np.maximum(cv2.GaussianBlur(z.astype(np.float32), (0, 0), es), 1e-3) * np.clip(m / 0.5, 0, 1)
    if 'ecol' in A_ and fa('ebias', 0.0) > 0: lt = lt * ((np.arange(h) + y0)[:, None] < int(np.ceil(fa('ear_v', 0.83) * tex.shape[0])))   # with ebias the ear islands lighten by the mask; only the rim strips on the face island (neck colour, cannot lighten) take the lighter envelope into the albedo
    new = new * np.exp(lt / 2.2)[..., None]; r = Lr(old, new)
nm = np.clip(-r / kL, 0, fa('cap', 0.98)) * z
if 'ecol' in A_:   # ear islands (image rows > ear_v): own shadow colour (paint_skin ear_*; look keys written below): per-channel least squares along that colour, in linear light
    ec = np.array([float(v) for v in A_['ecol'].split(',')], np.float32)[::-1]; ev = fa('ear_v', 0.83); isl = ((np.arange(h) + y0)[:, None] / tex.shape[0] > ev) & z
    eb = fa('ebias', 0.0); tl = np.log((lin(old) + 2e-4) / (lin(new) + 2e-4)); need = -(tl @ ec) / float(ec @ ec); ts = fa('tsig', 0.0)
    if ts > 0:   # texture filtering averages the mask, the shader then takes exp(): a sharp mask renders DARKER than its texels (Jensen; ub8 / ub9: -5 levels on the front ear). Blur in the transmission domain so the filtered mask gives the mean
        kk = float(ec.mean()); zf = isl.astype(np.float32); tr = cv2.GaussianBlur(np.exp(-need * kk) * zf, (0, 0), ts) / np.maximum(cv2.GaussianBlur(zf, (0, 0), ts), 1e-4); need = np.where(isl, -np.log(np.maximum(tr, 1e-4)) / kk, need)
    nme = np.clip(eb + need, 0, fa('cap', 0.98)); nm = np.where(isl, nme, nm)
    lj = json.load(open(f'{W15}/build/{TAG}_look.json')); lj['paint'].update(**(dict(ear_u0=float(A_['eu'].split(',')[0]), ear_u1=float(A_['eu'].split(',')[1])) if 'eu' in A_ else {})); lj['paint'].update(ear_amount=1.0, ear_bias=eb, ear_v=ev, ear_r=float(ec[2]), ear_g=float(ec[1]), ear_b=float(ec[0])); json.dump(lj, open(f'{W15}/build/{TAG}_look.json', 'w'), indent=1)
over = np.clip(-r - kL * fa('cap', 0.98), 0, None) * z * fa('deep', 0.0)   # darker than the mask can reach (deep concha): the rest stays in the albedo
new = new * np.exp(-over / 2.2)[..., None]
if fa('sig', 0.0) > 0: nm = cv2.GaussianBlur(nm, (0, 0), fa('sig', 0.0))
# the shader mask already in the zone (neckpaint23) stays and adds
al_file = None
EB = fa('ebias', 0.0) if 'ecol' in A_ else 0.0; R0 = int(np.ceil(fa('ear_v', 0.83) * tex.shape[0]))   # ebias: rows below ear_v (ear islands, swatches) rest at the neutral mask value; the zone is written on top
# r24 eyes ADDENDUM: eu=u0,u1 = uv COLUMN range of the ear islands. The neutral-bias rows (uv.y > ear_v) were written across the whole texture width, but the row ear_v cuts the two alar disc islands, the mouth swatch and the muzzle island: across that row the bilinear alpha (255 -> 255 * (1 - ebias)) meets the shader's hard UV.y test = a thin pale dash on the cheek beside the nose in 3/4 (u3A q34_r). With eu the bias and the shader's ear law (ear_u0 / ear_u1) stay inside the ear columns; unset = whole width (u3)
EU = [float(v) for v in A_['eu'].split(',')] if 'eu' in A_ else [0.0, 1.0]; C0 = int(np.floor(EU[0] * tex.shape[1])); C1 = int(np.ceil(EU[1] * tex.shape[1]))
if os.path.exists(pm):
    nmk = cv2.imread(pm, 0).astype(np.float32); sub = nmk[y0:y0 + h, x0:x0 + w]; conv = A_.get('maskconv', 'auto')
    # neckmask.png convention = whatever neckalpha21 expects; earpaint26 wrote 255 * (1 - shadow) there
    if EB > 0: nmk[R0:, C0:C1] = 255.0 * (1 - EB)
    sub = nmk[y0:y0 + h, x0:x0 + w]; sub0 = np.where((np.arange(h) + y0)[:, None] >= R0, 255.0, sub) if EB > 0 else sub
    nmk[y0:y0 + h, x0:x0 + w] = np.where(z, np.clip(sub0 - 255.0 * nm, 0, 255), sub); cv2.imwrite(pm, nmk.clip(0, 255).astype(np.uint8)); al_file = True
if tex.shape[2] == 4:
    if EB > 0: tex[R0:, C0:C1, 3] = 255.0 * (1 - EB)
    a = tex[y0:y0 + h, x0:x0 + w, 3]; a0 = np.where((np.arange(h) + y0)[:, None] >= R0, 255.0, a) if EB > 0 else a; tex[y0:y0 + h, x0:x0 + w, 3] = np.where(z, np.clip(a0 - 255.0 * nm, 0, 255), a)
tex[y0:y0 + h, x0:x0 + w, :3] = new; cv2.imwrite(pt, tex.clip(0, 255).astype(np.uint8)); zz = m > 0.5
print('EARPAINT27 apply', TAG, 'texels', int(zz.sum()), 'mask p50/p90/max', np.percentile(nm[zz], [50, 90, 100]).round(2), 'lighter-than-patch share left', float((r[zz] > 0.03).mean().__round__(3)), 'neckmask file', bool(al_file), 'alpha', tex.shape[2] == 4, os.path.basename(GP), flush=True)
