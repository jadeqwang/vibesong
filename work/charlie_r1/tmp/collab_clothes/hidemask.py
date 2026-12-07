"""Bake the proxy hide masks (xcc). usage: hidemask.py GARMENTS.npz SPEC.json OUTDIR [RES]
For the Body's Charlie_Charcoal_Proxy and Charlie_Denim_Proxy surfaces: rasterise their TEXCOORD_0 islands, map each texel to its
rest 3D point, and mark it HIDDEN only if, in EVERY rom.py pose, a ray along the posed body normal hits a garment within 6 cm.
The hidden region is then eroded by MARGIN texels so a band of proxy stays visible under every garment opening (no hole can show).
Writes OUTDIR/hide_<material>.png (white = hide) for the masked shader (look key "xcc_hide")."""
import sys, os, json, numpy as np, cv2, trimesh
import glbpose as g, rom
G = np.load(sys.argv[1]); spec = json.load(open(sys.argv[2])); od = sys.argv[3]; RES = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
os.makedirs(od, exist_ok=True)
D = g.load('../../build/p29x1.glb', meshes=['Body'])
import struct
f = open('../../build/p29x1.glb', 'rb'); f.read(12); l, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(l))
l2, _ = struct.unpack('<II', f.read(8)); binb = f.read(l2)
body_mesh = j['meshes'][j['nodes'][[n.get('name') for n in j['nodes']].index('Body')]['mesh']]


def acc(i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
    n = {'VEC2': 2, 'VEC3': 3}[a['type']]
    return np.frombuffer(binb, np.float32, a['count']*n, bv.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, n)


Vg = rom.pushed(G, spec, D)
names = [l[0] for l in spec['layers']]
MARGIN = {'Charlie_Charcoal_Proxy': 22, 'Charlie_Denim_Proxy': 10}
prims = {p['mat']: k for k, p in enumerate(D['meshes']['Body'])}
for mat in ('Charlie_Charcoal_Proxy', 'Charlie_Denim_Proxy'):
    k = prims[mat]; P = D['meshes']['Body'][k]
    UV = acc(body_mesh['primitives'][k]['attributes']['TEXCOORD_0'])
    F = P['F']; uvp = np.c_[UV[:, 0]*RES, UV[:, 1]*RES]   # glTF uv: v down already in image space
    tid = -np.ones((RES, RES), np.int32); bary = np.zeros((RES, RES, 3), np.float32)
    for t in range(len(F)):
        Q = uvp[F[t]]
        x0, y0 = np.floor(Q.min(0)).astype(int); x1, y1 = np.ceil(Q.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, RES-1), min(y1, RES-1)
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
        T = np.array([[Q[0, 0]-Q[2, 0], Q[1, 0]-Q[2, 0]], [Q[0, 1]-Q[2, 1], Q[1, 1]-Q[2, 1]]])
        if abs(np.linalg.det(T)) < 1e-12: continue
        l_ = np.einsum('ij,jhw->ihw', np.linalg.inv(T), np.stack([xs-Q[2, 0], ys-Q[2, 1]]))
        b = np.stack([l_[0], l_[1], 1-l_[0]-l_[1]], -1); m = (b >= -1e-3).all(-1)
        yy, xx = np.nonzero(m); tid[yy+y0, xx+x0] = t; bary[yy+y0, xx+x0] = b[yy, xx]
    ty, tx = np.nonzero(tid >= 0); bb = bary[ty, tx]; Fi = F[tid[ty, tx]]
    hide = np.ones(len(ty), bool)
    R3 = np.einsum('nk,nkj->nj', bb, P['V'][Fi])
    hide &= np.abs(R3[:, 0]) < 0.15   # never hide inside the sleeves: the arm shows through the opening
    for pn, pose in rom.POSES.items():
        S = g.bone_mats(D, pose)
        Mv = np.einsum('nj,jab->nab', np.zeros((len(P['V']), S.shape[0])), S) if False else None
        # posed proxy verts + normals
        Wd = np.zeros((len(P['V']), S.shape[0])); np.add.at(Wd, (np.repeat(np.arange(len(P['V'])), 4), P['J'].ravel()), P['W'].ravel())
        M = np.einsum('nj,jab->nab', Wd, S)
        Vp = np.einsum('nab,nb->na', M, np.c_[P['V'], np.ones(len(P['V']))])[:, :3]
        Np = rom.vnormals(Vp, F)
        O = np.einsum('nk,nkj->nj', bb, Vp[Fi]); Dn = np.einsum('nk,nkj->nj', bb, Np[Fi]); Dn /= np.linalg.norm(Dn, axis=1, keepdims=True)
        hit = np.zeros(len(O), bool)
        for n in names:
            Wn = G[n+'/Wdense']; Wn = Wn/np.maximum(Wn.sum(1, keepdims=True), 1e-9)
            Mg = np.einsum('nj,jab->nab', Wn, S)
            Vgp = np.einsum('nab,nb->na', Mg, np.c_[Vg[n], np.ones(len(Vg[n]))])[:, :3]
            tm = trimesh.Trimesh(Vgp, G[n+'/F'], process=False)
            loc, ri, ti = tm.ray.intersects_location(O - Dn*0.001, Dn, multiple_hits=False)
            if len(ri):
                ok = np.linalg.norm(loc-O[ri], axis=1) < 0.06; hit[ri[ok]] = True
        hide &= hit
        print(mat, pn, 'covered', round(float(hit.mean()), 3), flush=True)
    img = np.zeros((RES, RES), np.uint8); img[ty, tx] = hide*255
    isl = (tid >= 0).astype(np.uint8)*255
    # erode the hidden region inside the island (texels outside islands count as 'not hidden' only at island borders)
    keep = cv2.erode(np.where(isl > 0, img, 255).astype(np.uint8), np.ones((2*MARGIN[mat]+1,)*2, np.uint8))
    keep = np.where(isl > 0, keep, 0).astype(np.uint8)
    cv2.imwrite(f'{od}/hide_{mat}.png', keep)
    print(mat, 'texels', len(ty), 'hidden after margin', round(float((keep[ty, tx] > 0).mean()), 3), flush=True)
