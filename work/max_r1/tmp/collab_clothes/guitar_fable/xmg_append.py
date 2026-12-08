# Append the guitar (6 meshes, one material each) + leather strap to a dressed Max build, every vertex skinned 100 % to ONE bone
# (default Spine2), so the guitar rides the chest rigidly in the game engine. The guitar sits where the pose file places it in the
# guitar pose; its rest-pose vertices are that placement pulled back through the bone's posed transform (identity when the spine is unposed).
# usage: xmg_append.py BUILD.glb POSE.json OUT.glb [bone=Spine2] [strap=STRAP.npz]
#   POSE.json = {"pose": {...viewer pose...}, "place": {"C", "elev", "yaw", "tilt"}} (guitar/xmg_body_guitar_pose.json)
# Existing glb bytes are kept (male/xmc_glbappend2.append only appends accessors/meshes/nodes/materials/images).
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, D + '/male')
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL, xmg_strap as ST
import xmc_glbappend2 as ga
def main(build, posef, out, bone='Spine2', strapf=None, pick=False):
    r = Rig(build); d = json.load(open(posef)); pose = d['pose']; T = PL.T_of(d['place'])
    Ms = r.mats(pose); bi = r.bi[bone]; Minv = np.linalg.inv(Ms[bi])
    def rest(Vw, Nw): return Vw @ Minv[:3, :3].T + Minv[:3, 3], Nw @ Minv[:3, :3].T
    texp = G.textures(); images, texidx = [], {}
    for k in ('GuitarBody', 'GuitarNeck', 'GuitarBoard', 'GuitarStrap'):
        texidx[k] = len(images); images.append((f'xmg_{k}', open(texp[k], 'rb').read()))
    gar = []
    def spec(name, Vw, Nw, F, UV, bone_i=None):
        b = bi if bone_i is None else bone_i; Mi = np.linalg.inv(Ms[b])
        V, N = Vw @ Mi[:3, :3].T + Mi[:3, 3], Nw @ Mi[:3, :3].T; n = len(V); mat = dict(G.MAT[name]); mat['name'] = name
        if mat.pop('tex', False): mat['tex'] = texidx[name]
        J = np.zeros((n, 4), np.uint16); J[:, 0] = b; W = np.zeros((n, 4), np.float32); W[:, 0] = 1.0
        return dict(name=name, V=V, N=N / np.linalg.norm(N, axis=1, keepdims=True), F=F, UV=UV, J=J, W=W, material=mat)
    for p in G.parts():
        gar.append(spec(p['name'], PL.apply(T, p['V']), p['N'] @ T[:3, :3].T, p['F'], p['UV']))
    if strapf: S = np.load(strapf); SV, SF, SUV, SN = S['V'], S['F'], S['UV'], S['N']
    else:
        X, m = ST.centreline(r, pose, T); SV, SF, SUV, SN, _ = ST.ribbon(X, m)
    gar.append(spec('GuitarStrap', SV, SN, SF, SUV))
    if strapf and 'BV' in S.files: gar.append(spec('GuitarBuckle', S['BV'], S['BN'], S['BF'], np.zeros((len(S['BV']), 2))))   # xmgf: slide buckle
    if pick:            # round 3: small dark plectrum in the strum pinch, rigid on the index distal
        import xmg_pick as XP; PV, PF, PN, PUV, info = XP.pick_mesh(r, pose, d['place']); gar.append(spec('GuitarPick', PV, PN, PF, PUV, r.bi['RightHandIndex3'])); print('PICK', info)
    for g in gar: g['material']['doubleSided'] = g['name'] == 'GuitarStrap'
    ga.append(build, out, gar, images=images)
    print('APPEND', out, 'bone', bone, {g['name']: len(g['V']) for g in gar})
if __name__ == '__main__':
    kw = dict(a.split('=', 1) for a in sys.argv[4:] if '=' in a)
    main(sys.argv[1], sys.argv[2], sys.argv[3], kw.get('bone', 'Spine2'), kw.get('strap'), kw.get('pick') == '1')
