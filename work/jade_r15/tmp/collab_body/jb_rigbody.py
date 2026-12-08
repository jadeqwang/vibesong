# Jade's fixed head (pin r38x1 = build/jade_r15.glb) on an MPFB FEMALE body with that body's OWN skeleton (jb_rig.py npz).
# Method = Max/Fable xmn (neck_fable/xmn_rigbody.py bridge=1 + xmn_neck.build, copied as tools/jb_neck.py):
#  - Body primitive: POSITION/NORMAL/UV/JOINTS/WEIGHTS/morph accessors untouched (same AABB -> Godot quantisation unchanged), only the
#    index buffer is replaced by the head + upper-neck triangles (min z > zc + keep_dz)
#  - JadeNeckTop: Jade's own neck triangles straddling z = zc, clipped (head texture); JadeBody: placed MPFB body, cut at zm, + strip
#  - skeleton: body joints moved to the rig joints (translation only, rotations kept); Neck/Head/eyes/HeadTop_End/Spring_Hair* keep
#    their global rest; old garments (JadeJacket/JadePants/JadeShoes/Body.baked.001) removed from the scene (bare build)
# usage: jb_rigbody.py RIG.npz OUT.glb [k=v ...]   (s=0 -> auto scale from chin + floor)
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
from jbglb import *
import jb_neck
RIG, OUT = sys.argv[1:3]
P = dict(zc=1.35, zm=1.325, keep_dz=0.015, s=0.0, floor=-0.04, chinJ=1.37, chinM=0.0, dx=0.0, dy=0.0, dz=0.0, pitch=0.0,
         fh0=1.53, fh1=1.57, ck0=1.42, ck1=1.46, thsig=0.02, inp=PIN, keepold=0.0)
for kv in sys.argv[3:]:
    k, v = kv.split('=', 1); P[k] = v if k in ('inp',) else float(v)
g = GLB(P['inp']); J = g.J
bi = next(i for i, m in enumerate(J['meshes']) if m['name'] == 'Body'); pr = J['meshes'][bi]['primitives'][0]; A = pr['attributes']
Pg = g.get(A['POSITION']).astype(float); Ng = g.get(A['NORMAL']).astype(float); F = g.get(pr['indices']).reshape(-1, 3).astype(int)
Jg = g.get(A['JOINTS_0']).astype(int); Wg = g.get(A['WEIGHTS_0']).astype(float); UV = g.get(A['TEXCOORD_0']).astype(float)
V = bl(Pg); N = bl(Ng)
sk = J['skins'][0]; jn = [J['nodes'][j]['name'] for j in sk['joints']]; NJ = len(jn)
def dense(J4, W4):
    Wd = np.zeros((len(J4), NJ))
    for k in range(4): np.add.at(Wd, (np.arange(len(J4)), J4[:, k]), W4[:, k])
    return Wd
Wold = dense(Jg, Wg)
# ---- rig
R = np.load(RIG); M = R['V'].astype(float); BF = R['F'].astype(int); rn = list(R['names']); RH = R['heads'].astype(float); RW = R['W'].astype(float)
if not P['chinM']:
    # MPFB chin underside: lowest z at which the midline section front jumps forward by > 3 cm over the throat below it
    zs = np.arange(1.10, 1.50, 0.002); fy = []
    for z_ in zs:
        m_ = (np.abs(M[:, 2] - z_) < 0.002) & (np.abs(M[:, 0]) < 0.015); fy.append(M[m_, 1].min() if m_.any() else np.nan)
    fy = np.array(fy); throat = np.nanmax(fy[(zs > 1.15) & (zs < 1.22)])   # most-back front point below = throat-ish reference
    jump = np.flatnonzero((zs > 1.2) & (fy < np.nanmin(fy[(zs > 1.2) & (zs < 1.25)]) - 0.03)); P['chinM'] = float(zs[jump[0]])
    print('CHIN_M', P['chinM'])
s = P['s'] or (P['chinJ'] - P['floor']) / P['chinM']
Ms = M * s; RHs = RH * s
# horizontal: MPFB neck centre (section 4 mm below its chin, scaled) under Jade's neck ring centre at zc
def centre(X, z, r=0.06):
    m = (np.abs(X[:, 2] - z) < 0.004) & (np.abs(X[:, 0]) < r)
    return np.array([0.5 * (X[m, 0].min() + X[m, 0].max()), 0.5 * (X[m, 1].min() + X[m, 1].max())])
cJ = centre(V[np.unique(F)], P['zc'], 0.06)
zMn = (P['chinM'] - 0.012) * s
cM = centre(Ms, zMn, 0.05)
sh = np.array([cJ[0] - cM[0] + P['dx'], cJ[1] - cM[1] + P['dy'], P['floor'] + P['dz']])
Ms = Ms + sh; RHs = RHs + sh
TILT = None
if P['pitch']:
    piv = np.array([0.0, cJ[1], P['zc']]); a_ = np.radians(P['pitch'])
    Rx = np.array([[1, 0, 0], [0, np.cos(a_), -np.sin(a_)], [0, np.sin(a_), np.cos(a_)]])
    Ms = (Ms - piv) @ Rx.T + piv; RHs = (RHs - piv) @ Rx.T + piv; TILT = dict(pitch_deg=P['pitch'], pivot_blender=piv.tolist())
# ---- weights of the rig on the glb joints
col = np.array([jn.index(n) if n in jn else -1 for n in rn]); miss = [n for n, c in zip(rn, col) if c < 0]
assert not miss, f'rig bones missing in glb: {miss}'
Wb = np.zeros((len(M), NJ)); np.add.at(Wb.T, col, RW.T)
# ---- head atlas (Body material texture)
mat = J['materials'][pr['material']]; ti = mat['pbrMetallicRoughness']['baseColorTexture']['index']; im = J['textures'][ti]['source']
bv = J['bufferViews'][J['images'][im]['bufferView']]; o_ = bv.get('byteOffset', 0)
atlas = cv2.imdecode(np.frombuffer(bytes(g.bin[o_:o_ + bv['byteLength']]), np.uint8), cv2.IMREAD_UNCHANGED)
keep = V[F][:, :, 2].min(1) > P['zc'] + P['keep_dz']
mb, nt, img, info = jb_neck.build(V, F, N, UV, Wold, keep, Ms, BF, Wb, atlas, P)
print('NECK', json.dumps(info))
TEXPNG = OUT.replace('.glb', '_skin.png'); cv2.imwrite(TEXPNG, img)
# ---- Body primitive: new index accessor with the kept triangles only (everything else of the primitive untouched)
Fk = F[keep]
ia = pr['indices']; ct = J['accessors'][ia]['componentType']
dt = {5125: '<u4', 5123: '<u2'}[ct]
b = bytes(Fk.reshape(-1).astype(dt))
g.bin += b'\0' * ((-len(g.bin)) % 4); off = len(g.bin); g.bin += b
J['bufferViews'].append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=34963))
J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=int(Fk.size), type='SCALAR'))
pr['indices'] = len(J['accessors']) - 1
J['buffers'][0]['byteLength'] = len(g.bin)
# ---- skeleton
KEEP = {'Neck', 'Head', 'LeftEye', 'RightEye', 'HeadTop_End'}
Gm = xs.node_globals(J); Nd = J['nodes']; par = {c: i for i, n in enumerate(Nd) for c in n.get('children', [])}
newG = {i: Gm[i].copy() for i in Gm}
for k, j in enumerate(sk['joints']):
    n = jn[k]
    if n in KEEP or n not in rn: continue
    newG[j][:3, 3] = gl(RHs[rn.index(n)][None])[0]
for j in sk['joints']:
    if np.array_equal(newG[j], Gm[j]) and (j not in par or np.array_equal(newG[par[j]], Gm[par[j]])): continue
    L = np.linalg.inv(newG[par[j]]) @ newG[j] if j in par else newG[j]
    Nd[j]['translation'] = [float(x) for x in L[:3, 3]]
ibm_a = sk['inverseBindMatrices']; IB = g.get(ibm_a).reshape(-1, 4, 4)
IBn = np.array([np.linalg.inv(newG[j]).T for j in sk['joints']])
same = [k for k, j in enumerate(sk['joints']) if np.array_equal(newG[j], Gm[j])]; IBn[same] = IB[same]
g.put(ibm_a, IBn.reshape(-1, 16).astype('<f4'))
# ---- remove old garments from the scene (bare build)
DROP = {'JadeJacket', 'JadePants', 'JadeShoes', 'Body.baked.001'} if not P['keepold'] else set()
dropn = [i for i, n in enumerate(Nd) if n.get('name') in DROP or (n.get('mesh') is not None and J['meshes'][n['mesh']]['name'] in DROP)]
for i in dropn:     # keep the node (hierarchy / indices unchanged), drop its mesh + skin -> nothing rendered
    Nd[i].pop('mesh', None); Nd[i].pop('skin', None)
g.save(OUT)
import xmc_glbappend2 as ga
headtex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
BODY = dict(name='JadeBody', V=gl(mb['V']), N=gl(mb['N']), F=mb['F'], UV=mb['UV'], J=mb['J'], W=mb['W'],
            material=dict(tex=0, name='JadeSkinPaintBody', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.6)))
NT = dict(name='JadeNeckTop', V=gl(nt['V']), N=gl(nt['N']), F=nt['F'], UV=nt['UV'], J=nt['J'], W=nt['W'],
          material=dict(name='JadeSkinPaintNeckTop', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=headtex), metallicFactor=0.0, roughnessFactor=0.6)))
ga.append(OUT, OUT, [BODY, NT], images=[('jade_body_skin', open(TEXPNG, 'rb').read())])
np.savez(OUT.replace('.glb', '_body.npz'), V=mb['V'], F=mb['F'], UV=mb['UV'], base_idx=mb['base_idx'], J=mb['J'], W=mb['W'], NT_V=nt['V'], NT_F=nt['F'], Ms=Ms, RHs=RHs, rn=np.array(rn))
JBn = {jn[k]: bl(newG[j][None, :3, 3])[0] for k, j in enumerate(sk['joints'])}
rep = dict(params=P, scale=float(s), shift=sh.round(4).tolist(), feet_z=float(Ms[:, 2].min()), tilt=TILT, dropped_nodes=len(dropn), body_tris_kept=int(len(Fk)),
           joints={n: np.round(JBn[n], 4).tolist() for n in ('Hips', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot')})
json.dump(rep, open(OUT.replace('.glb', '_rigbody.json'), 'w'), indent=1); print('RIGBODY', json.dumps(rep)[:1500])
