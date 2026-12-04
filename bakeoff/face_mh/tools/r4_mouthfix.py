"""r4_mouthfix.py DUMP_DIR OUT_delta.npy [json]: close the slightly parted lips (dark corner gaps) and tidy the nostril specks
of the fitted head's BASIS. Front raster finds the gap: inside the mouth box, pixels whose visible surface sits > rec m
behind the local lip surface (mouth bag / inner lips seen through the gap). Upper-lip verts bordering the gap move down and
lower-lip verts move up to the seam (z) and the inner verts are pushed back; the move diffuses into the lips (graph
smoothing). Nostril specks: verts of tiny folded tris around the nostrils are Laplacian-smoothed. Writes the per-vertex basis
delta (add to EVERY shape key so the expressions keep their motion)."""
import sys, os, json, numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, Cam, load_dump
D, OUTP = sys.argv[1], sys.argv[2]; C = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
h = load_dump(os.path.join(D, 'dump_Head.npz')); B = h['sk_Basis'].copy(); T = h['Tv']; n = len(B)
Jc = json.load(open(C.get('corr', '/home/jade/Documents/vibesong/bakeoff/face_mh/out/jade/fit/corr.json')))['J3']; J = np.array(Jc)
E = set()
for t in T:
    for a, b in ((0, 1), (1, 2), (2, 0)): E.add((min(t[a], t[b]), max(t[a], t[b])))
E = np.array(sorted(E)); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(A.sum(1)).ravel()
lc = J[[61, 291]]; seam_z = float(np.nanmean(J[[13, 14, 78, 308]][:, 2])); mx0, mx1 = lc[:, 0].min() - 0.002, lc[:, 0].max() + 0.002
cam = Cam(0, cx=(mx0 + mx1) / 2, cz=seam_z, half=0.02, S=800)
X, Y, Z = cam.proj(B); zb, tid, bary = raster(X, Y, Z, T, cam.S)
# local lip surface depth: robust front-most depth in a vertical window round each pixel
from scipy import ndimage as ndi
front = ndi.minimum_filter(np.where(np.isfinite(zb), zb, 9), size=(C.get("win", 121), 3))
rec = (zb - front) > C.get('rec', 0.0012)
inbox = np.zeros_like(rec); px0, _, _ = cam.proj(np.array([[mx0, 0, seam_z]])); px1, _, _ = cam.proj(np.array([[mx1, 0, seam_z]]))
yy = np.arange(cam.S)[:, None]; sz = cam.S / 2
inbox[int(sz - 0.006 / cam.half * sz):int(sz + 0.006 / cam.half * sz), int(px0[0]):int(px1[0])] = True
gap = rec & inbox & (tid >= 0)
gv = np.unique(T[tid[gap]]) if gap.any() else np.array([], int)
print('MOUTH gap px', int(gap.sum()), 'gap verts', len(gv), 'seam z', round(seam_z, 4))
delta = np.zeros_like(B)
# close by vertical compression of the band round the seam: z' = seam + (z - seam) * k(|z - seam|), k ~ kmin inside
# +-band0, 1 beyond band1 (smoothstep); feathered in x past the corners; only verts in front of the mouth bag depth limit
dz = B[:, 2] - seam_z; ad = np.abs(dz)
b0, b1, kmin = C.get('band0', 0.0012), C.get('band1', 0.0045), C.get('kmin', 0.15)
t = np.clip((ad - b0) / (b1 - b0), 0, 1); t = t * t * (3 - 2 * t); k = kmin + (1 - kmin) * t
cxm, hw = (mx0 + mx1) / 2, (mx1 - mx0) / 2
fx = np.clip((hw + C.get('xfeather', 0.003) - np.abs(B[:, 0] - cxm)) / C.get('xfeather', 0.003), 0, 1)
ymax = float(np.nanmean(J[[13, 14]][:, 1])) + C.get('depth', 0.012)
fy = np.clip((ymax - B[:, 1]) / 0.003, 0, 1)
newz = seam_z + dz * k
delta[:, 2] = (newz - B[:, 2]) * fx * fy
# relax the compressed band (spikes where inner verts collapsed onto the seam), positions blended with the 1-ring mean
Bc = B + delta; mv = np.abs(delta[:, 2]) > 1e-5
seamband = mv & (np.abs(Bc[:, 2] - seam_z) < C.get('relax_h', 0.0012)) & (B[:, 1] < float(np.nanmean(J[[13, 14]][:, 1])) + C.get('relax_y', 0.0025))
for it in range(C.get('relax_it', 8)):
    avg = (A @ Bc) / np.maximum(deg, 1)[:, None]; Bc = np.where(seamband[:, None], 0.5 * Bc + 0.5 * avg, Bc)
delta = Bc - B
print('MOUTH relaxed', int(seamband.sum()))
print('MOUTH compressed verts', int(((np.abs(delta[:, 2]) > 1e-5)).sum()), 'max move mm', round(float(np.abs(delta).max() * 1000), 2))
# nostril specks: tiny folded tris near the nostrils (normals facing away from the front within the nose box, visible)
nb_c = J[[98, 327, 64, 294, 48, 278, 129, 358]]; nose = np.zeros(n, bool)
for c in nb_c:
    nose |= np.linalg.norm(B - c, axis=1) < C.get('nostril_r', 0.005)
Bn = B + delta
# anime nose: no nostril flaps -> smooth the alar/nostril region hard (tip kept)
tip = J[1]
al = (np.linalg.norm(Bn[:, [0, 2]] - tip[[0, 2]], axis=1) < C.get('alar_r', 0.012)) & (Bn[:, 2] < tip[2] + 0.002) & (Bn[:, 1] < tip[1] + 0.016)
al &= np.linalg.norm(Bn - tip, axis=1) > C.get('tip_keep', 0.0035)
for it in range(C.get('alar_it', 15)):
    avg = (A @ Bn) / np.maximum(deg, 1)[:, None]; Bn = np.where(al[:, None], 0.5 * Bn + 0.5 * avg, Bn)
print('NOSE alar smoothed', int(al.sum()))
for it in range(C.get('nostril_it', 4)):
    avg = (A @ Bn) / np.maximum(deg, 1)[:, None]; Bn = np.where(nose[:, None], 0.5 * Bn + 0.5 * avg, Bn)
# folded nostril bits: visible back-facing tris round the nose -> push their verts back (+y) until none is visible
ncam = Cam(0, cx=float(J[1][0]), cz=float(J[2][2]), half=0.02, S=800); pushed = set()
for it in range(C.get('fold_it', 10)):
    X, Y, Z = ncam.proj(Bn); zb, tid, _ = raster(X, Y, Z, T, ncam.S)
    tv = np.unique(tid[tid >= 0]); fn = np.cross(Bn[T[tv, 1]] - Bn[T[tv, 0]], Bn[T[tv, 2]] - Bn[T[tv, 0]])
    back = tv[(fn[:, 1] > 0)]       # front faces have normal -y
    cen = Bn[T[back]].mean(1); back = back[np.linalg.norm(cen[:, [0, 2]] - J[2][[0, 2]], axis=1) < 0.016]
    if not len(back): break
    vv = np.unique(T[back]); Bn[vv, 1] += 0.0004; pushed |= set(vv.tolist())
print('NOSTRIL folds: pushed verts', len(pushed), 'iterations', it)
# crumples: verts that stick out of their 1-ring by > crumple m within the nose region get smoothed (iteratively)
for it in range(C.get('crumple_it', 30)):
    avg = (A @ Bn) / np.maximum(deg, 1)[:, None]; dev = np.linalg.norm(Bn - avg, axis=1)
    reg = np.linalg.norm(Bn[:, [0, 2]] - J[2][[0, 2]], axis=1) < 0.018
    bad = reg & (dev > C.get('crumple', 0.0006))
    if not bad.any(): break
    grow = (A @ bad.astype(float)) > 0; sel = (bad | grow) & reg
    Bn = np.where(sel[:, None], 0.4 * Bn + 0.6 * avg, Bn)
print('NOSTRIL crumple passes', it, 'last bad', int(bad.sum()))
# eye-socket folds: visible back-facing / grazing head tris round each eye opening (socket faces poking out between lid and
# eyeball) -> pushed back (+y) a little at a time until none is visible from the front or 30 deg either side
EYE = [load_dump(os.path.join(D, f'dump_Eye.{s_}.npz'))['sk_Basis'] for s_ in ('L', 'R')]
ET = [load_dump(os.path.join(D, f'dump_Eye.{s_}.npz'))['Tv'] for s_ in ('L', 'R')]
epushed = set()
for ev_, et_ in zip(EYE, ET):
    ecen = (ev_.max(0) + ev_.min(0)) / 2
    for yaw in C.get('eye_yaws', [0, 30, -30]):
        cam_e = Cam(yaw, cx=float(ecen[0]), cz=float(ecen[2]), half=0.016, S=700)
        for it in range(C.get('eye_it', 12)):
            X, Y, Z = cam_e.proj(Bn); zb, tid, _ = raster(X, Y, Z, T, cam_e.S)
            zb, tid, _ = raster(*cam_e.proj(ev_), et_, cam_e.S, zb, tid, _, len(T))
            tv = np.unique(tid[(tid >= 0) & (tid < len(T))])
            fn = np.cross(Bn[T[tv, 1]] - Bn[T[tv, 0]], Bn[T[tv, 2]] - Bn[T[tv, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20
            back = tv[(fn @ cam_e.viewdir()) < C.get('eye_graze', 0.0)]
            cen = Bn[T[back]].mean(1); back = back[np.linalg.norm(cen - ecen, axis=1) < C.get('eye_r', 0.022)]
            if not len(back): break
            vv = np.unique(T[back]); Bn[vv, 1] += 0.0003; epushed |= set(vv.tolist())
print('EYE folds: pushed verts', len(epushed))
# mouth-corner folds: grazing / back-facing visible tris within the mouth box -> pushed back
mc = np.array([(mx0 + mx1) / 2, float(np.nanmean(J[[13, 14]][:, 1])), seam_z]); mpushed = set()
for yaw in C.get('mouth_yaws', []):
    cam_m = Cam(yaw, cx=float(mc[0]), cz=float(mc[2]), half=0.02, S=700)
    for it in range(C.get('mouth_it', 10)):
        X, Y, Z = cam_m.proj(Bn); zb, tid, _ = raster(X, Y, Z, T, cam_m.S)
        tv = np.unique(tid[tid >= 0]); fn = np.cross(Bn[T[tv, 1]] - Bn[T[tv, 0]], Bn[T[tv, 2]] - Bn[T[tv, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20
        cen = Bn[T[tv]].mean(1)
        bad = tv[((fn @ cam_m.viewdir()) < C.get('mouth_graze', 0.12)) & (np.abs(cen[:, 0] - mc[0]) < (mx1 - mx0) / 2 + 0.003) & (np.abs(cen[:, 2] - seam_z) < 0.003)]
        if not len(bad): break
        vv = np.unique(T[bad]); Bn[vv, 1] += 0.0003; mpushed |= set(vv.tolist())
print('MOUTH folds: pushed verts', len(mpushed))
delta = Bn - B
print('NOSTRIL verts smoothed', int(nose.sum()))
np.save(OUTP, delta); print('SAVED', OUTP)
