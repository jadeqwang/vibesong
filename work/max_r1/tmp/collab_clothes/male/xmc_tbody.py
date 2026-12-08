# T-space body for the (T-pose) garment chain: xmc5x full per-vertex body (Body + MaxBody), posed with its OWN skeleton to the old
# r24x1 rest limb directions (posefix of an empty pose), written as the Body of a COPY of r24x1.glb (full index list, new joints/
# weights). Also saves the per-joint skin matrices (T = S @ A_rest) for un-posing garments later (xmc_redress.py).
# usage: xmc_tbody.py BUILD.glb BUILD_maxbody.npz OUT_T.glb
import sys, json, subprocess, numpy as np
from scipy.spatial.transform import Rotation as Rot
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
sys.path.insert(0, f'{D}/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, f'{D}/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
BUILD, MB, OUT = sys.argv[1:4]; R24 = '/home/jade/Documents/vibesong/work/max_r1/build/r24x1.glb'
tmp = OUT.replace('.glb', '_tpose.json')
json.dump([dict(name='t', pose={})], open(tmp + '.in', 'w'))
subprocess.run([sys.executable, f'{D}/male/xmc_posefix.py', R24, BUILD, tmp + '.in', tmp], check=True, capture_output=True)
pose = json.load(open(tmp))[0]['pose']
g = GLB(BUILD); pr = g.J['meshes'][0]['primitives'][0]; A = pr['attributes']
P = g.get(A['POSITION']).astype(float); J4 = g.get(A['JOINTS_0']).astype(int); W4 = g.get(A['WEIGHTS_0']).astype(float)
M = np.load(MB); bl2gl = lambda X: np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1)
P[M['idx']] = bl2gl(M['V'])                                  # full new rest positions (Body accessor keeps old ones for moved verts)
if 'J' in M.files: J4[M['idx']] = M['J']; W4[M['idx']] = M['W']   # xmn adapter: MaxBody carries its own skin
sk = g.J['skins'][0]; N = g.J['nodes']; names = [N[j]['name'] for j in sk['joints']]
par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; Gm = xs.node_globals(g.J)
pos = {names[k]: Gm[j][:3, 3] for k, j in enumerate(sk['joints'])}
parent = {names[k]: (N[par[j]]['name'] if j in par and N[par[j]]['name'] in names else None) for k, j in enumerate(sk['joints'])}
order = []
def visit(n): order.append(n); [visit(c) for c in names if parent[c] == n]
for r in [n for n in names if parent[n] is None]: visit(r)
def eul2q(e): x, y, z = np.radians(e); return Rot.from_euler('YXZ', [y, x, z])
Q, X, S = {}, {}, {}
for n in order:
    p = parent[n]; q = eul2q(pose[n]) if n in pose else Rot.identity()
    Q[n] = (Q[p] * q) if p else q; X[n] = (X[p] + Q[p].apply(pos[n] - pos[p])) if p else pos[n]
    m = np.eye(4); m[:3, :3] = Q[n].as_matrix(); m[:3, 3] = X[n] - Q[n].apply(pos[n]); S[n] = m
Ms = np.array([S[n] for n in names])
Ph = np.c_[P, np.ones(len(P))]; PT = np.zeros((len(P), 3))
for c in range(4): PT += W4[:, c:c + 1] * np.einsum('nij,nj->ni', Ms[J4[:, c]], Ph)[:, :3]
# write into a copy of r24x1 (full Body index list); bbox accessor min/max updated (this glb is only a fitting proxy)
h = GLB(R24); hp = h.J['meshes'][0]['primitives'][0]; HA = hp['attributes']
h.put(HA['POSITION'], PT.astype('<f4')); h.J['accessors'][HA['POSITION']]['min'] = PT.min(0).tolist(); h.J['accessors'][HA['POSITION']]['max'] = PT.max(0).tolist()
h.put(HA['JOINTS_0'], J4.astype(g.get(A['JOINTS_0']).dtype)); h.put(HA['WEIGHTS_0'], (W4 if g.get(A['WEIGHTS_0']).dtype.kind == 'f' else np.round(W4 * (255 if g.get(A['WEIGHTS_0']).dtype == np.uint8 else 65535))).astype(g.get(A['WEIGHTS_0']).dtype))
F = h.get(hp['indices']).reshape(-1, 3)
fn = np.cross(PT[F[:, 1]] - PT[F[:, 0]], PT[F[:, 2]] - PT[F[:, 0]]); Nv = np.zeros_like(PT)
key = np.unique(np.round(PT, 6), axis=0, return_inverse=True)[1].ravel(); Nk = np.zeros((key.max() + 1, 3))
for k in range(3): np.add.at(Nk, key[F[:, k]], fn)
Nv = Nk[key]; Nv /= np.maximum(np.linalg.norm(Nv, axis=1, keepdims=True), 1e-12); h.put(HA['NORMAL'], Nv.astype('<f4'))
h.save(OUT)
np.savez(OUT.replace('.glb', '_skin.npz'), Ms=Ms, names=np.array(names), PT=PT, P=P)
print('TBODY', OUT, 'pose bones', len(pose), 'arm span T %.3f (A-rest %.3f)' % (np.ptp(PT[:, 0]), np.ptp(P[:, 0])))
# fit body in MH base topology for the garment chain (garm/xmc_transfer.py, xmc_shoes.py read it via env XMC_FB): base index ->
# proxy position (blender frame); base indices with no glb vertex (head-edited) keep the old fit body (head unchanged)
from scipy.spatial import cKDTree
FBo = np.load(f'{D}/torso/base/xmc_fb_clamp.npz'); FBV = FBo['V'].copy()
Bv = np.load(R24.replace('.glb', '_base.npz'))['Body/V'].astype(float); Pr = h.get(HA['POSITION']).astype(float)
P24 = GLB(R24).get(GLB(R24).J['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
dm, im = cKDTree(Bv).query(P24); ok = (im < 13380) & (dm < 5e-4)
PTb = np.stack([PT[:, 0], -PT[:, 2], PT[:, 1]], 1); FBV[im[ok]] = PTb[ok]
np.savez(OUT.replace('.glb', '_fb.npz'), V=FBV, F=FBo['F']); print('FB base verts from proxy', len(np.unique(im[ok])), 'of 13380')
