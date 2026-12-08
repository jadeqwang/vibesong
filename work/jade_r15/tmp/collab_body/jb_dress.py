# dress the bare body build: append fitted garments (skinned on the glb skin, textures baked from the drawing) + shoes, and hide
# the body's feet inside the shoes (degenerate triangles in the JadeBody index buffer; vertex data untouched).
# usage: jb_dress.py BASE.glb RIG.npz BODY.npz OUT.glb pants=NPZ:PNG top=NPZ:PNG jacket=NPZ:PNG shoes=NPZ:PNG headphones=NPZ:PNG [hidefoot=0.045]
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import garm
from jbglb import GLB, gl, bl
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_glbappend2 as ga
BASE, RIG, BODY, OUT = sys.argv[1:5]; KW = dict(a.split('=', 1) for a in sys.argv[5:])
g = GLB(BASE); J = g.J; sk = J['skins'][0]; jn = [J['nodes'][j]['name'] for j in sk['joints']]; NJ = len(jn)
R = np.load(RIG); rn = [str(n) for n in R['names']]; col = np.array([jn.index(n) for n in rn])
def top4(Wd):
    o = np.argsort(-Wd, 1)[:, :4]; w = np.take_along_axis(Wd, o, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
    return o.astype(np.uint16), w.astype(np.float32)
def corner_split(V, F, UV):
    """per-corner UV -> per-vertex (unique (vertex, uv) pairs)"""
    key = np.c_[F.reshape(-1), np.round(UV.reshape(-1, 2) * 1e6).astype(np.int64)]
    u, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    vid = F.reshape(-1)[idx]; return vid, UV.reshape(-1, 2)[idx], inv.reshape(-1, 3)
def garment(name, npz, png, rigid=None, rough=0.85):
    G = np.load(npz, allow_pickle=True); V = G['V'].astype(float); F = G['F'].astype(int); UV = G['UV'].astype(float)
    N = garm.vnormals(V, F)
    if rigid is None:
        Wd = np.zeros((len(V), NJ)); np.add.at(Wd.T, col, G['W'].T.astype(float)); Jt, Wt = top4(Wd)
    else:
        Jt = np.zeros((len(V), 4), np.uint16); Wt = np.zeros((len(V), 4), np.float32); Wt[:, 0] = 1
        Jt[:, 0] = np.where(V[:, 0] > 0, jn.index(rigid[0]), jn.index(rigid[-1]))
    vid, uv, Fn = corner_split(V, F, UV); uvg = uv.copy(); uvg[:, 1] = 1 - uvg[:, 1]          # glTF v down
    return dict(name=name, V=gl(V[vid]), N=gl(N[vid]), F=Fn, UV=uvg, J=Jt[vid], W=Wt[vid],
                material=dict(tex=len(IMG), name=name + 'Mat', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=rough))), png
IMG = []; GM = []
for k, nm in (('pants', 'JadePants2'), ('top', 'JadeTop2'), ('jacket', 'JadeJacket2'), ('shoes', 'JadeShoes2'), ('headphones', 'JadeHeadphones'), ('trims', 'JadeJacketTrim'), ('sole', 'JadeShoeSole')):
    if k not in KW: continue
    npz, png = KW[k].split(':')
    gm, png = garment(nm, npz, png, rigid=('LeftFoot', 'RightFoot') if k in ('shoes', 'sole') else ('Spine2',) if k == 'headphones' else None, rough={'shoes': 0.6, 'headphones': 0.45, 'top': 1.0, 'trims': 0.6, 'sole': 0.7}.get(k, 0.85))
    GM.append(gm); IMG.append((nm + '_tex', open(png, 'rb').read()))
# hide feet inside the shoes: JadeBody triangles with every vertex below hidefoot -> degenerate
hz = float(KW.get('hidefoot', 0.045)); nh = 0
mi = next(i for i, m in enumerate(J['meshes']) if m['name'] == 'JadeBody'); pr = J['meshes'][mi]['primitives'][0]
P = bl(g.get(pr['attributes']['POSITION']).astype(float)); Fi = g.get(pr['indices']); F3 = Fi.reshape(-1, 3).copy()
hide = P[F3][:, :, 2].max(1) < hz; nh = int(hide.sum())
if int(KW.get('hidecover', 1)):                  # skin fully under pants / top / jacket (eroded 2 rings) -> hidden: no poke-through in ROM
    import cover
    gs = [(np.load(KW[k].split(':')[0])['V'], np.load(KW[k].split(':')[0])['F'].astype(int)) for k in ('pants', 'top', 'jacket') if k in KW]
    hc = cover.covered_faces(P, F3, gs); hide |= hc; print('hidden covered body tris', int(hc.sum()), 'of', len(F3))
F3[hide] = F3[hide][:, :1]
g.put(pr['indices'], F3.reshape(Fi.shape).astype(Fi.dtype)); g.save(OUT)
ga.append(OUT, OUT, GM, images=IMG)
print('DRESS', OUT, [m['name'] for m in GM], 'verts', [len(m['V']) for m in GM], 'hidden foot tris', nh)
