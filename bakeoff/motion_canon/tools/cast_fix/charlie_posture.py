# Charlie upright (cast_fix mc2): posture numbers of a rest skeleton + mesh (glb), and of an SMPL take rest.
#   .venv/bin/python charlie_posture.py <glb> [<glb> ...]
# Frame: +Y up, faces +Z. 'fwd' = +Z offset (m). trunk lean = angle of Hips->Neck from vertical toward +Z (deg).
import sys, os, json, numpy as np
sys.path.insert(0, os.path.expanduser('~/Documents/playthru/motion'))
import retarget as rt
CH = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End']
def lean(v): return float(np.degrees(np.arctan2(v[2], v[1])))
def report(path):
    C = rt.Char(path); p = C.p0; out = {'file': os.path.basename(path)}
    out['chain_lean_deg'] = {f'{a}>{b}': round(lean(p[b] - p[a]), 1) for a, b in zip(CH[:-1], CH[1:]) if a in p and b in p}
    out['trunk_lean_deg (Hips>Neck)'] = round(lean(p['Neck'] - p['Hips']), 1)
    out['neck_head_lean_deg (Neck>HeadTop)'] = round(lean(p['HeadTop_End'] - p['Neck']), 1)
    out['head_fwd_of_hips_cm'] = round(100 * (p['Head'][2] - p['Hips'][2]), 1)
    out['neck_fwd_of_hips_cm'] = round(100 * (p['Neck'][2] - p['Hips'][2]), 1)
    sh = 0.5 * (p['LeftArm'] + p['RightArm']); out['shoulder_joint_fwd_of_spine2_cm'] = round(100 * (sh[2] - p['Spine2'][2]), 1)
    out['shoulder_joint_fwd_of_hips_cm'] = round(100 * (sh[2] - p['Hips'][2]), 1)
    out['height_headtop'] = round(float(p['HeadTop_End'][1]), 3)
    return out
if __name__ == '__main__':
    for f in sys.argv[1:]: print(json.dumps(report(f)))

def mesh_verts(path, node_name=None):
    """positions (world, rest) of the first skinned mesh node (or node_name)"""
    js, bin_ = rt.read_glb(path)
    ni = next(i for i, n in enumerate(js['nodes']) if 'mesh' in n and (n.get('name') == node_name if node_name else 'skin' in n))
    out = []
    for pr in js['meshes'][js['nodes'][ni]['mesh']]['primitives']:
        a = js['accessors'][pr['attributes']['POSITION']]; bv = js['bufferViews'][a['bufferView']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 12)
        raw = np.frombuffer(bin_, np.uint8, count=st * (a['count'] - 1) + 12, offset=o)
        v = np.lib.stride_tricks.as_strided(raw, (a['count'], 12), (st, 1)).copy().view(np.float32).reshape(-1, 3)
        out.append(v)
    return np.concatenate(out).astype(float)
def slices(path, step=0.05):
    V = mesh_verts(path); y0, y1 = V[:, 1].min(), V[:, 1].max(); rows = []
    for y in np.arange(0.5, y1, step):
        m = (V[:, 1] >= y) & (V[:, 1] < y + step) & (np.abs(V[:, 0]) < 0.12)   # central column (exclude arms)
        if m.sum() > 20: rows.append((round(y + step / 2, 3), round(100 * float(np.median(V[m, 2])), 1), round(100 * float(V[m, 2].min()), 1), round(100 * float(V[m, 2].max()), 1)))
    return rows

# ---------------------------------------------------------------- animated posture (numpy FK of a retarget anim glb)
def _acc(js, bin_, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bin_, np.float32, count=a['count'] * n, offset=o).reshape(a['count'], n).astype(float)
def anim_joints(path, names=('Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine2', 'Neck', 'Head', 'HeadTop_End', 'LeftArm', 'RightArm', 'LeftHand', 'RightHand')):
    js, bin_ = rt.read_glb(path); nodes = js['nodes']; par = [-1] * len(nodes)
    for i, n in enumerate(nodes):
        for c in n.get('children', []): par[c] = i
    an = js['animations'][0]; tr = {}; times = None
    for ch in an['channels']:
        s = an['samplers'][ch['sampler']]; t = _acc(js, bin_, s['input'])[:, 0]; v = _acc(js, bin_, s['output'])
        times = t if times is None or len(t) > len(times) else times; tr[(ch['target']['node'], ch['target']['path'])] = (t, v)
    F = len(times); short = lambda nm: (nm or '').split(':')[-1].replace('mixamorig', '')
    idx = {short(n.get('name')): i for i, n in reversed(list(enumerate(nodes)))}
    def local(i):
        n = nodes[i]; T = np.tile(np.array(n.get('translation', [0, 0, 0]), float), (F, 1)); Q = np.tile(np.array(n.get('rotation', [0, 0, 0, 1]), float), (F, 1))
        S = np.array(n.get('scale', [1, 1, 1]), float)
        if (i, 'translation') in tr: t, v = tr[(i, 'translation')]; T = np.stack([np.interp(times, t, v[:, k]) for k in range(3)], 1)
        if (i, 'rotation') in tr: t, v = tr[(i, 'rotation')]; Q = v if len(t) == F else np.stack([np.interp(times, t, v[:, k]) for k in range(4)], 1)
        M = np.zeros((F, 4, 4)); M[:, :3, :3] = rt.q2m(rt.nrm(Q)) * S[None, None, :]; M[:, :3, 3] = T; M[:, 3, 3] = 1; return M
    cache = {}
    def world(i):
        if i not in cache: cache[i] = local(i) if par[i] < 0 else world(par[i]) @ local(i)
        return cache[i]
    return times, {nm: world(idx[nm])[:, :3, 3] for nm in names if nm in idx}, {nm: world(idx[nm])[:, :3, :3] for nm in ('Hips',) if nm in idx}
def posture_series(J, R):
    hm = 0.5 * (J['LeftUpLeg'] + J['RightUpLeg']); left = rt.nrm(J['LeftUpLeg'] - J['RightUpLeg']); left[:, 1] = 0; left = rt.nrm(left)
    fwd = np.cross(left, np.array([0, 1.0, 0]))
    tr = J['Neck'] - hm; lean = np.degrees(np.arctan2(np.sum(tr * fwd, 1), tr[:, 1]))
    hd = J['Head'] - hm; head_fwd = 100 * np.sum(hd * fwd, 1)
    nh = J['HeadTop_End'] - J['Neck']; nlean = np.degrees(np.arctan2(np.sum(nh * fwd, 1), nh[:, 1]))
    return {'trunk_lean_deg': lean, 'head_fwd_cm': head_fwd, 'neckhead_lean_deg': nlean}
def take_series(take):
    T = json.load(open(take)); P = np.array(T['P'], float); nm = T['names']; g = lambda k: P[:, nm.index(k)]
    hm = 0.5 * (g('L_Hip') + g('R_Hip')); left = g('L_Hip') - g('R_Hip'); left[:, 1] = 0; left = rt.nrm(left); fwd = np.cross(left, np.array([0, 1.0, 0]))
    tr = g('Neck') - hm; hd = g('Head') - hm
    sc = 1.0
    return {'trunk_lean_deg': np.degrees(np.arctan2(np.sum(tr * fwd, 1), tr[:, 1])), 'head_fwd_cm': 100 * np.sum(hd * fwd, 1),
            'fps': T['fps']}
