# navy wide-leg cargo pants: MakeHuman "elvs_gored_elephant_pants" (CC-BY, Elvaerwyn) fitted by MPFB, then scaled per height slab to the
# drawn front / profile silhouettes (each leg separately below the crotch), hem shaped to break over the shoes, pushed outside the body.
# usage: jb_pants.py RIG.npz RIGBODY.json BODY.npz OUT.npz [idx=1]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import cam, seg, silfit as sf, garm
RIG, RB, BODY, OUT = sys.argv[1:5]; P = dict(idx=1, crotch_row=578, row0=403, row1=912, hemf=0.020, hemb=-0.012, sub=1, clear=0.010, pit=3, smooth=3)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
R = np.load(RIG); rb = json.load(open(RB)); V, F, UV, W = garm.placed(R, int(P['idx']), rb)
UV = UV if UV.ndim == 3 else UV[F]
if P['sub']: V, F, UV, W = garm.subdivide(V, F, UV, W); V = garm.laplace(V, F, 6, 0.5, mu=-0.53)
M = seg.seg()['pants']
rows = np.arange(int(P['row0']), int(P['row1']))
zf = np.array([cam.y_of_row(r, 'front') for r in rows]); zp = np.array([cam.y_of_row(r, 'profile') for r in rows])
# --- drawing extents (world)
cxp = 239   # front centre column (between the legs)
xa_lo, xa_hi = sf.row_edges(M, 'front', rows, (30, 380))
xR_lo, xR_hi = sf.row_edges(M, 'front', rows, (30, cxp))        # image left = model right (-x)
xL_lo, xL_hi = sf.row_edges(M, 'front', rows, (cxp, 380))
y_lo, y_hi = sf.row_edges(M, 'profile', rows, (790, 1100))
bad = (y_hi - y_lo) < 0.15                                        # sleeve / hair occlude the drawn profile waist (rows ~403-418)
y_lo[bad] = np.nan; y_hi[bad] = np.nan
cl = lambda a: sf.clean(a, 15, 3)
xa_lo, xa_hi, xR_lo, xR_hi, xL_lo, xL_hi, y_lo, y_hi = map(cl, (xa_lo, xa_hi, xR_lo, xR_hi, xL_lo, xL_hi, y_lo, y_hi))
zc = cam.y_of_row(P['crotch_row'], 'front')
# legs below the crotch: inner edges only where the gap exists (rows >= crotch), else the centre
gap = rows >= P['crotch_row']
xR_hi = np.where(gap, xR_hi, sf.px2world_h(cxp, 'front')); xL_lo = np.where(gap, xL_lo, sf.px2world_h(cxp, 'front'))
o = np.argsort(zf); oz = np.argsort(zp)
# --- model: legs vs hips
z = V[:, 2]; wl = np.clip((zc + 0.04 - z) / 0.08, 0, 1)        # 1 = leg (below crotch), 0 = hips
Vh = sf.scale_region(V, np.ones(len(V), bool), zf[o], xa_lo[o], xa_hi[o], 0)
Vl = V.copy()
for side, lo, hi in ((V[:, 0] > 0, xL_lo, xL_hi), (V[:, 0] <= 0, xR_lo, xR_hi)):
    Vl = sf.scale_region(Vl, side & (z < zc + 0.06), zf[o], lo[o], hi[o], 0)
V2 = V.copy(); V2[:, 0] = wl * Vl[:, 0] + (1 - wl) * Vh[:, 0]
V2 = sf.scale_region(V2, np.ones(len(V), bool), zp[oz], y_lo[oz], y_hi[oz], 1)
# --- hem: below 0.30 m remap z so the lowest point reaches hem(y): front hemf, back hemb (break over the shoe heel)
yc = 0.5 * (y_lo[-1] + y_hi[-1]); t = np.clip((V2[:, 1] - (yc - 0.08)) / 0.16, 0, 1); hem = P['hemf'] + t * (P['hemb'] - P['hemf'])
zmin = V2[:, 2].min(); low = V2[:, 2] < 0.30
V2[low, 2] = 0.30 - (0.30 - V2[low, 2]) * (0.30 - hem[low]) / (0.30 - zmin)
V2 = garm.laplace(V2, F, int(P['smooth']), 0.5, mu=-0.53)
B = np.load(BODY); npush = 0
# waistband sits snug on the body (drawn belt line is flush): above z 0.90 blend toward body surface + snug clearance
import trimesh
tmb = trimesh.Trimesh(B['V'], B['F'], process=False); wsel = np.flatnonzero(V2[:, 2] > 0.88)
cp, d, tid = trimesh.proximity.closest_point(tmb, V2[wsel]); nb = tmb.face_normals[tid]
w = np.clip((V2[wsel, 2] - 0.88) / 0.05, 0, 1)[:, None]; tgt = cp + nb * (P['clear'] + 0.004)
V2[wsel] = (1 - w) * V2[wsel] + w * tgt
for it in range(int(P['pit'])):
    V2, n = garm.push_out(V2, B['V'], B['F'], P['clear'], 0.08); npush += n
    if it < P['pit'] - 1: V2 = garm.laplace(V2, F, 1, 0.3)
# the library UVs mirror the legs onto one another: give each side its own half of the atlas (u -> u/2 + side/2)
side = (V2[F].mean(1)[:, 0] > 0).astype(float); UV = UV.copy(); UV[..., 0] = UV[..., 0] * 0.5 + 0.5 * side[:, None]
np.savez(OUT, V=V2, F=F, UV=UV, W=W, names=R['names'])
print('PANTS', len(V2), len(F), 'pushed', npush, 'z', V2[:, 2].min().round(3), V2[:, 2].max().round(3))
