# free_mocap: CMU ASF/AMC -> playthru-skel-v1 (one character "cmu"), then playthru motion/skel2take.py with specs/cmu_smplmap.json -> take.
#   .venv/bin/python -I bakeoff/free_mocap/tools/amc2skel.py SUBJ.asf CLIP.amc OUT.skel.json [--from s --to s] [--fps 60] [--t0 s]
# Skel joints = one per ASF bone, named after the bone: position = the bone's START (its parent's end; the root = the root position),
# rotation = the bone's accumulated world rotation (identity at the ASF rest = CMU's T-pose, as skel2take expects: Y up, facing +Z,
# subject's left = +X). Metres (ASF length unit -> inches x 0.0254). Soles: ankle (= 'lfoot' start) + toe tip points measured at rest.
# Same Euler / axis maths as playthru motion/amc2npz.py. Reads downloaded data only (run with python -I).
import sys, json, argparse, numpy as np


def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(x, y, z): return rz(z) @ ry(y) @ rx(x)


def parse_asf(p):
    L = [l.strip() for l in open(p)]; bones = {}; hier = {}; i = 0; scale = 1.0; sec = None
    while i < len(L):
        l = L[i]
        if l.startswith(':'): sec = l.split()[0]
        if sec == ':units' and l.split()[:1] == ['length']: scale = float(l.split()[1])
        if sec == ':bonedata' and l == 'begin':
            b = {'dof': []}; i += 1
            while L[i] != 'end':
                t = L[i].split()
                if t[0] == 'name': b['name'] = t[1]
                elif t[0] == 'direction': b['dir'] = np.array(list(map(float, t[1:4])))
                elif t[0] == 'length': b['len'] = float(t[1])
                elif t[0] == 'axis': b['axis'] = np.deg2rad(list(map(float, t[1:4])))
                elif t[0] == 'dof': b['dof'] = t[1:]
                i += 1
            bones[b['name']] = b
        if l == ':hierarchy':
            i += 2
            while L[i] != 'end':
                t = L[i].split(); hier[t[0]] = t[1:]; i += 1
        i += 1
    return bones, hier, scale


def parse_amc(p):
    fr = []; cur = None
    for l in open(p):
        l = l.strip()
        if not l or l[0] in '#:': continue
        if l.isdigit(): cur = {}; fr.append(cur); continue
        t = l.split(); cur[t[0]] = list(map(float, t[1:]))
    return fr


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('asf'); ap.add_argument('amc'); ap.add_argument('out')
    ap.add_argument('--from', dest='a', type=float, default=None); ap.add_argument('--to', dest='b', type=float, default=None)
    ap.add_argument('--fps', type=float, default=60.0); ap.add_argument('--t0', type=float, default=0.0)
    A = ap.parse_args()
    bones, hier, lscale = parse_asf(A.asf); frames = parse_amc(A.amc); U = (1.0 / lscale) * 0.0254
    for b in bones.values(): b['C'] = eul(*b['axis']); b['Ci'] = b['C'].T
    step = max(1, int(round(120.0 / A.fps))); idx = list(range(0, len(frames), step))
    if A.a is not None: idx = [i for i in idx if i / 120.0 >= A.a]
    if A.b is not None: idx = [i for i in idx if i / 120.0 <= A.b]
    order = ['root']; st = ['root']
    while st:
        p = st.pop()
        for c in hier.get(p, []): order.append(c); st.append(c)
    parent = {c: p for p, cs in hier.items() for c in cs}

    def pose(f):
        rv = f['root']; end = {'root': np.array(rv[:3]) * U}; mat = {'root': eul(*np.deg2rad(rv[3:6]))}
        for c in order[1:]:
            b = bones[c]; p = parent[c]; v = f.get(c, []); a = [0, 0, 0]
            for k, d in enumerate(b["dof"][:len(v)]): a["xyz".index(d[1])] = np.deg2rad(v[k])
            mat[c] = mat[p] @ (b['C'] @ eul(*a) @ b['Ci']); end[c] = end[p] + b['len'] * U * (mat[c] @ b['dir'])
        start = {c: (end[parent[c]] if c != 'root' else end['root']) for c in order}
        return start, mat, end

    # rest (all dofs 0, root at origin, no root rotation)
    rest_f = {'root': [0, 0, 0, 0, 0, 0]}; rs, _, re_ = pose(rest_f)
    gy = min(re_[n][1] for n in re_)
    soles = {}
    for s in 'lr':
        ank = rs[s + 'foot']; toe = re_[s + 'toes'] if s + 'toes' in re_ else re_[s + 'foot']
        h = ank[1] - gy; fwd = toe - ank
        soles[s.upper()] = {'joint': s + 'foot', 'points': [[0, -h, -0.04], [0, -h, 0.0], [float(fwd[0]), -h, float(fwd[2])]]}
    out_frames = []
    for i in idx:
        start, mat, _ = pose(frames[i]); row = []
        for c in order:
            M = np.eye(4); M[:3, :3] = mat[c]; M[:3, 3] = start[c]; row += M.T.reshape(-1).round(6).tolist()   # column-major
        out_frames.append(row)
    S = {'format': 'playthru-skel-v1', 'fps': 120.0 / step, 't0': A.t0, 'units_per_m': 1.0,
         '_source': {'kind': 'cmu-amc', 'asf': A.asf.split('/')[-1], 'amc': A.amc.split('/')[-1], 'from_s': idx[0] / 120.0, 'licence': 'CMU-mocap-terms',
                     'credit': 'Motion capture data from mocap.cs.cmu.edu (CMU Graphics Lab Motion Capture Database), created with funding from NSF EIA-0196217.'},
         'characters': {'cmu': {'joints': order, 'rest': {c: rs[c].round(6).tolist() for c in order}, 'soles': soles, 'frames': out_frames}}}
    json.dump(S, open(A.out, 'w'))
    print('AMC2SKEL', A.amc.split('/')[-1], 'frames', len(out_frames), 'fps', 120.0 / step, 'dur', round(len(frames) / 120.0, 2), 's')


if __name__ == '__main__':
    main()
