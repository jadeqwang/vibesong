"""Proxy-sleeve paint below the tee sleeves -> arm skin (xcc_mb*). Max's body has fuller upper arms: Charlie's old proxy shirt sleeve
(Charlie_Charcoal_Proxy, flat charcoal) shows as a dark wedge under the real tee sleeve. CharlieBody triangles of that material lying
beyond (sleeve hem plane - INSET m) on each arm move to JadeSkinPaint_XccArm (run armtone.py first; primitives share one vertex set).
Also (LOOP.npz given): proxy triangles above the drawn neckline loop - NINSET (|x| < .16) -> skin (Max's trapezius is fuller: the
proxy's charcoal shoulder tops showed beside the tee neckline).
usage: armproxy.py IN.glb GARMENTS.npz OUT.glb [inset=0.012] [LOOP.npz] [ninset=0.01]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); import glbpose as gp
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
IN, GA, OUT = sys.argv[1:4]; INSET = float(sys.argv[4]) if len(sys.argv) > 4 else 0.012
G = np.load(GA); Vt = G['suit04_tee/V']; Ft = G['suit04_tee/F']
E = np.sort(np.r_[Ft[:, [0, 1]], Ft[:, [1, 2]], Ft[:, [2, 0]]], 1); u, c = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[c == 1])
JP = gp.joint_pos(gp.load(IN), {}); JP = {k: np.asarray(v, float) for k, v in JP.items()}
g = GLB(IN); J = g.J; me = [m for m in J['meshes'] if m['name'] == 'CharlieBody'][0]
mat = {J['materials'][p['material']]['name']: p for p in me['primitives']}
pc, pa = mat['Charlie_Charcoal_Proxy'], mat['JadeSkinPaint_XccArm']
V = g.get(pc['attributes']['POSITION']).astype(float); Fc = g.get(pc['indices']).reshape(-1, 3); Fa = g.get(pa['indices']).reshape(-1, 3)
cen = V[Fc].mean(1); mv = np.zeros(len(Fc), bool); info = {}
for sd in (-1, 1):
    L = Vt[bv[(Vt[bv, 1] >= 1.0) & (sd*Vt[bv, 0] > 0.15)]]; cs = L.mean(0)
    a, b = ('LeftArm', 'LeftForeArm') if sd > 0 else ('RightArm', 'RightForeArm'); n = JP[b]-JP[a]; n /= np.linalg.norm(n)   # arm axis (rest)
    m = (sd*cen[:, 0] > 0.12) & ((cen-cs) @ n > -INSET); mv |= m
    info['L' if sd > 0 else 'R'] = dict(hem_centre=np.round(cs, 3).tolist(), normal=np.round(n, 3).tolist(), tris=int(m.sum()))
def newidx(F):
    b = F.astype('<u4').ravel().tobytes(); pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o = len(g.bin); g.bin += b
    J['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': len(b), 'target': 34963}); J['buffers'][0]['byteLength'] = len(g.bin)
    J['accessors'].append({'bufferView': len(J['bufferViews'])-1, 'componentType': 5125, 'count': int(F.size), 'type': 'SCALAR'}); return len(J['accessors'])-1
if len(sys.argv) > 5:
    Z = np.load(sys.argv[5]); NI = float(sys.argv[6]) if len(sys.argv) > 6 else 0.01; L = Z['L']; TH = Z['TH']; yl = Z['yl']; cz = (L[:, 2].max()+L[:, 2].min())/2
    th = np.arctan2(cen[:, 0], cen[:, 2]-cz); ylim = np.interp(th, np.r_[TH[-1]-2*np.pi, TH, TH[0]+2*np.pi], np.r_[yl[-1], yl, yl[0]])
    mn = (np.abs(cen[:, 0]) < 0.16) & (cen[:, 1] > ylim-NI) & ~mv; info['neck_tris'] = int(mn.sum()); mv |= mn
pc['indices'] = newidx(Fc[~mv]); pa['indices'] = newidx(np.r_[Fa, Fc[mv]])
g.save(OUT); print('ARMPROXY moved', int(mv.sum()), 'of', len(Fc), json.dumps(info), '->', OUT)
