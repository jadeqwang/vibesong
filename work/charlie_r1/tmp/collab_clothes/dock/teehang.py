"""Tee hangs straight from chest to hem (xcc_mb*): Max's body pinches in at the waist and the draped tee followed it (hourglass in
front/back). Per angle around the torso axis, the tee radius below the chest is raised to the upper concave hull of r(y) between the
hem and YC (a cloth hanging from the chest cannot follow a concave waist); outward only, sleeves untouched.
usage: teehang.py IN.npz OUT.npz [YC=1.06] [ALPHA=1.0] [NB=48] [GLB SHOTS shot CLR=0.012]
With GLB/SHOTS/shot: arms posed as in that shot (CharlieBody JadeSkinPaint_XccArm verts); the widened tee stays CLR inside the
hanging arms/hands per (height, angle) bin, so the wrists do not end up inside the tee (xcc25)."""
import sys, numpy as np
src, dst = sys.argv[1:3]
YC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.06; AL = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
NB = int(sys.argv[5]) if len(sys.argv) > 5 else 48; DY = 0.01
Z = dict(np.load(src)); V = Z['suit04_tee/V'].copy(); F = Z['suit04_tee/F']
tor = V[:, 1] < YC + 0.04
cz = np.median(V[tor & (V[:, 1] < YC), 2])          # torso axis (x=0, z=cz)
dx, dz = V[:, 0], V[:, 2] - cz; r = np.hypot(dx, dz); th = np.arctan2(dz, dx)
ylo = V[tor, 1].min(); yb = np.arange(ylo, YC + 1e-9, DY); ny = len(yb)
iy = np.clip(np.round((V[:, 1] - ylo)/DY).astype(int), 0, ny-1); it = ((th + np.pi)/(2*np.pi)*NB).astype(int) % NB
env = np.full((ny, NB), np.nan); m = tor & (V[:, 1] <= YC + DY/2)
_x = lambda a, b: a[0]*b[1] - a[1]*b[0]
for a, b, c in zip(iy[m], it[m], r[m]):
    if not (env[a, b] >= c): env[a, b] = c
hull = env.copy()
for b in range(NB):
    ys, rs = yb, env[:, b]; ok = ~np.isnan(rs)
    if ok.sum() < 3: continue
    P = np.c_[ys[ok], rs[ok]]; H = []
    for p in P:                                      # upper hull (monotone chain), y ascending
        while len(H) >= 2 and _x(H[-1]-H[-2], p-H[-2]) >= 0: H.pop()
        H.append(p)
    H = np.array(H); hull[ok, b] = np.maximum(rs[ok], np.interp(ys[ok], H[:, 0], H[:, 1]))
f = np.where(np.isnan(env), 1.0, hull/np.where(np.isnan(env), 1, env))
if len(sys.argv) > 8:
    sys.path.insert(0, '.'); import json, glbpose as g
    D = g.load(sys.argv[6]); pose = [x for x in json.load(open(sys.argv[7])) if x['name'] == sys.argv[8]][0]['pose']
    CLR = float(sys.argv[9]) if len(sys.argv) > 9 else 0.012
    A = np.vstack([V_[np.unique(F_)] for n_, m_, V_, F_ in g.posed(D, pose) if n_ == 'CharlieBody' and m_ == 'JadeSkinPaint_XccArm'])
    A = A[A[:, 1] <= YC + DY]
    ra = np.hypot(A[:, 0], A[:, 2]-cz); ia = np.clip(np.round((A[:, 1]-ylo)/DY).astype(int), 0, ny-1); ta = ((np.arctan2(A[:, 2]-cz, A[:, 0])+np.pi)/(2*np.pi)*NB).astype(int) % NB
    amin = np.full((ny, NB), np.inf)
    for a, b, c in zip(ia, ta, ra):
        for db in (-1, 0, 1):
            for dy in (-1, 0, 1):
                aa, bb = a+dy, (b+db) % NB
                if 0 <= aa < ny and c < amin[aa, bb]: amin[aa, bb] = c
    cap = np.where(np.isnan(env) | ~np.isfinite(amin), np.inf, (amin-CLR)/np.where(np.isnan(env), 1, env))
    ncap = int((f > np.maximum(cap, 1.0)).sum()); f = np.minimum(f, np.maximum(cap, 1.0)); print('TEEHANG arm cap bins', ncap)
f = (f + np.roll(f, 1, 1) + np.roll(f, -1, 1))/3          # smooth over angle
fv = np.ones(len(V)); fv[m] = f[iy[m], it[m]]
w = np.clip((YC - V[:, 1])/0.04, 0, 1) * m               # ramp in below the chest
fv = 1 + AL*w*(fv - 1)
nb = [[] for _ in V]                                     # Laplacian-smooth the scale field (no bin seams)
for a, b, c in F: nb[a] += [b, c]; nb[b] += [a, c]; nb[c] += [a, b]
import scipy.sparse as sp
rows = np.repeat(np.arange(len(V)), [len(n) for n in nb]); cols = np.concatenate([np.array(n, int) for n in nb])
A = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(V),)*2); deg = np.asarray(A.sum(1)).ravel()
for _ in range(30): fv = np.where(m, 0.5*fv + 0.5*(A @ fv)/np.maximum(deg, 1), 1.0)
fv = np.maximum(fv, 1.0)
V[:, 0] = dx*fv; V[:, 2] = cz + dz*fv
Z['suit04_tee/V'] = V.astype(Z['suit04_tee/V'].dtype); np.savez(dst, **Z)
d = r*(fv-1)
print('TEEHANG cz %.3f verts moved %d max %.1f mm mean(moved) %.1f mm -> %s' % (cz, int((d > 1e-4).sum()), d.max()*1000, d[d > 1e-4].mean()*1000 if (d > 1e-4).any() else 0, dst))
