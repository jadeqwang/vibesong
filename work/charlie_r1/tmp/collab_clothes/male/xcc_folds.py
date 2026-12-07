"""Folded triangles at rest + coordinator body measures (xcc). Folds: welded Body + CharlieBody below y 1.33, a triangle is folded when its face
normal opposes the area-weighted normal of its own vertices (dot < 0). Measures in the drawing A-pose (front panel shot):
bideltoid = x extent of Body+CharlieBody between 9 cm below and 3 cm above the shoulder joints (Max agent's definition) in head
heights (Charlie hh 0.238); neck = min width over y 1.30-1.355 / cranium width (skull at y 1.52); trapezius = slope from the
neck side (x 6.5 cm) to above the shoulder joint. usage: xcc_folds.py GLB SHOTS.json"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import glbpose as gp
D = gp.load(sys.argv[1]); shot = next(s for s in json.load(open(sys.argv[2])) if s['name'] == 'xcc_body_p0')
def merged(pose):
    Vs, Fs, o = [], [], 0
    for (n, m, V, F) in gp.posed(D, pose, names=['Body', 'CharlieBody']):
        Vs.append(V); Fs.append(F+o); o += len(V)
    return np.vstack(Vs), np.vstack(Fs)
def folds(V, F):
    key = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); Fk = key[F]
    Fk = Fk[(Fk[:, 0] != Fk[:, 1]) & (Fk[:, 1] != Fk[:, 2]) & (Fk[:, 0] != Fk[:, 2])]
    Vk = np.zeros((key.max()+1, 3)); Vk[key] = V
    fn = np.cross(Vk[Fk[:, 1]]-Vk[Fk[:, 0]], Vk[Fk[:, 2]]-Vk[Fk[:, 0]]); vn = np.zeros_like(Vk)
    for c in range(3): np.add.at(vn, Fk[:, c], fn)
    a = np.linalg.norm(fn, axis=1) > 1e-10
    low = (Vk[Fk][:, :, 1] < 1.33).all(1)   # body region only (the head has legit inner folds: mouth, ears, lids)
    return int(((np.einsum('ij,ij->i', fn, vn[Fk].sum(1)) < 0) & a & low).sum())
V0, F0 = merged({}); Vp, Fp = merged(shot['pose'])
J = gp.joint_pos(D, shot['pose']); HH = 0.238
X = Vp[np.unique(Fp)]; ya = J['LeftArm'][1]; xa = abs(J['LeftArm'][0])
m = (X[:, 1] > ya-0.09) & (X[:, 1] < ya+0.03); bid = np.ptp(X[m, 0])
Xh = np.vstack([V for (n, mm, V, F) in gp.posed(D, {}, names=['Body'])]); CRW = np.ptp(Xh[np.abs(Xh[:, 1]-1.52) < 0.004, 0])
nw = min(np.ptp(X[(np.abs(X[:, 1]-y) < 0.004) & (np.abs(X[:, 0]) < 0.09), 0]) for y in np.arange(1.30, 1.355, 0.01))
top = lambda x: X[(np.abs(X[:, 0]-x) < 0.006) & (X[:, 1] > 1.1) & (X[:, 1] < 1.36), 1].max()
tr = np.degrees(np.arctan2(top(0.065)-top(xa), xa-0.065))
print(sys.argv[1].split('/')[-1], 'folds rest %d posed %d | bideltoid %.3f m = %.2f hh | neck %.3f = %.2f cranium (CRW %.3f) | trapezius %.0f deg | arm joints %.3f apart' % (
    folds(V0, F0), folds(Vp, Fp), bid, bid/HH, nw, nw/CRW, CRW, tr, 2*xa))
