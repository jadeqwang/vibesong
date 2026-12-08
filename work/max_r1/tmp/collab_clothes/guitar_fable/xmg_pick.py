# Small dark plectrum (Jazz-III-like teardrop, 22 x 26 mm, 0.9 mm) pinched between the right thumb pad and the index side, tip toward
# the strings; mostly hidden by the fingers. Returns world-space mesh for the posed rig; skinned 100 % to RightHandIndex3 by xmg_append.
import numpy as np, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xmg_hand as XH, xmg_place as PL
def side_point(r, side):
    P = r.M['MaxBody']['P']; vi = r.bone_verts('MaxBody', f'{side}HandIndex3', 0.6); X = P[vi]
    k = r.pos[f'{side}HandIndex1'] - r.pos[f'{side}HandPinky1']; k /= np.linalg.norm(k)
    b2, b3 = r.pos[f'{side}HandIndex2'], r.pos[f'{side}HandIndex3']; dd = (b3 - b2) / np.linalg.norm(b3 - b2)
    t = (X - b3) @ dd; sel = (t > 0) & (t < 0.6 * t.max()); Y = X[sel]; return Y[np.argsort(-(Y @ k))[:5]].mean(0)
def pick_mesh(r, pose, place, W=0.022, L=0.026, TH=0.0009, n=40):
    Ms = r.mats(pose); H = XH.analyse(r, 'Right'); T = PL.T_of(place); T = T.copy(); GS = place.get('scale', 1.0); T[:3, :3] = PL.R_of(place)
    def posed(bone, p): M = Ms[r.bi[bone]]; return M[:3, :3] @ p + M[:3, 3]
    tp = posed(H['Thumb']['bones'][2], H['Thumb']['pad']); sp = posed('RightHandIndex3', side_point(r, 'Right'))
    c = 0.5 * (tp + sp); nrm = (tp - sp) / np.linalg.norm(tp - sp)
    down = -T[:3, 2]; tdir = down - (down @ nrm) * nrm; tdir /= np.linalg.norm(tdir); side = np.cross(nrm, tdir)
    # teardrop outline in (s along tdir, w across): round top of radius W/2, pointed tip at s = +L - W/2 ... centred so the tip sticks out ~7 mm
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); R0 = W / 2
    s = np.where(np.cos(a) > 0, -R0 * 0 + (L - R0) * np.abs(np.cos(a)) ** 1.6, R0 * np.cos(a)); w = R0 * np.sin(a) * np.where(np.cos(a) > 0, (1 - 0.55 * np.cos(a) ** 2), 1)
    h = (c - T[:3, 3]) @ T[:3, 2] - 0.0476 * GS                          # pinch centre height over the strings
    ext = float(np.clip((h - 0.0015) / max(tdir @ -T[:3, 2], 0.3), 0.007, 0.012))   # tip reaches ~1.5 mm over the strings, 7-12 mm exposed
    s = s - (L - R0) + ext                         # tip 'ext' past the pinch centre, the rest under thumb and index
    ring = c + s[:, None] * tdir + w[:, None] * side
    top, bot = ring + nrm * TH / 2, ring - nrm * TH / 2; ct, cb = c + nrm * TH / 2 + (s.mean()) * tdir, c - nrm * TH / 2 + (s.mean()) * tdir
    V = np.r_[top, bot, [ct, cb]]; F = []
    for i in range(n):
        j = (i + 1) % n; F += [(2 * n, i, j), (2 * n + 1, n + j, n + i), (i, n + i, j), (j, n + i, n + j)]
    F = np.array(F)
    Nv = np.r_[np.tile(nrm, (n, 1)), np.tile(-nrm, (n, 1)), [nrm, -nrm]]
    UV = np.zeros((len(V), 2))
    return V, F, Nv, UV, dict(tip=(c + ext * tdir).tolist(), exposed_mm=ext * 1000, tip_above_strings_mm=float(((c + ext * tdir - T[:3, 3]) @ T[:3, 2] - 0.0476 * GS) * 1000))
if __name__ == '__main__':
    from xmg_rig import Rig
    d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD'))
    V, F, N, UV, info = pick_mesh(r, d['pose'], d['place']); print('PICK verts', len(V), info)
