"""Range-of-motion poke-through test on the CPU (xcc). usage: rom.py GARMENTS.npz SPEC.json [OUT.json]
Skins Body + garments (garment rest verts AFTER the same clearance push dress.py applies) for a pose set (viewer.gd convention)
and reports, per pose and garment, how many covered Body verts end up OUTSIDE the garment (signed distance to the nearest
garment vertex along its normal > 0) and the worst depth. Covered = Body verts of Charlie_Charcoal_Proxy (tee) /
Charlie_Denim_Proxy (jeans, or boots below 18 cm)."""
import sys, json, numpy as np
from scipy.spatial import cKDTree
import glbpose as g

POSES = {
    'rest_T': {},
    'apose_drawing': {'LeftArm': [0, 0, -68], 'RightArm': [0, 0, 68]},
    'arms_down': {'LeftArm': [0, 0, -84], 'RightArm': [0, 0, 84]},
    'arms_up45': {'LeftArm': [0, 0, 45], 'RightArm': [0, 0, -45]},
    'reach_fwd': {'LeftArm': [0, -90, 0], 'RightArm': [0, 90, 0]},
    'stride': {'LeftArm': [0, 0, -75], 'RightArm': [0, 0, 75], 'LeftUpLeg': [-30, 0, 0], 'LeftLeg': [55, 0, 0], 'RightUpLeg': [20, 0, 0]},
    'sit': {'LeftArm': [0, 0, -75], 'RightArm': [0, 0, 75], 'LeftUpLeg': [-80, 0, 0], 'LeftLeg': [80, 0, 0], 'RightUpLeg': [-80, 0, 0], 'RightLeg': [80, 0, 0]},
    'guitar_approx': {'LeftArm': [0, -45, -40], 'LeftForeArm': [0, -80, 0], 'RightArm': [0, 35, 60], 'RightForeArm': [0, 70, 0]},
}

import os
if os.environ.get('XCC_ROMPOSES'):   # B1: the same poses converted to the new rest (xcc_posefix)
    POSES = {k['name']: k['pose'] for k in json.load(open(os.environ['XCC_ROMPOSES']))}


def vnormals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def pushed(G, spec, D):
    """replicate dress.py clearance push; returns {name: V}"""
    BV = np.vstack([p['V'] for p in D['meshes']['Body']]); BF = []; o = 0
    for p in D['meshes']['Body']: BF.append(p['F']+o); o += len(p['V'])
    BF = np.vstack(BF)
    _, inv = np.unique(np.round(BV, 6), axis=0, return_inverse=True); inv = inv.ravel()
    Vu = np.zeros((inv.max()+1, 3)); Vu[inv] = BV
    BN = vnormals(Vu, inv[BF])[inv]
    under = [(BV, BN, cKDTree(BV))]; out = {}
    for name, mat, clear in spec['layers']:
        V = G[name+'/V'].copy(); F = G[name+'/F']
        for it in range(6):
            for (UV_, UN, UT) in under:
                d, i = UT.query(V, k=1); s = np.einsum('ij,ij->i', V-UV_[i], UN[i]); need = clear - s
                m = (need > 0) & (d < 0.03); V[m] += need[m, None]*UN[i[m]]
        out[name] = V; under.append((V, vnormals(V, F), cKDTree(V)))
    return out


if __name__ == '__main__':
    G = np.load(sys.argv[1]); spec = json.load(open(sys.argv[2]))
    D = g.load('../../build/p29x1.glb', meshes=['Body'])
    Vg = pushed(G, spec, D)
    names = [l[0] for l in spec['layers']]
    tee = next(n for n in names if 'tee' in n); jeans = next(n for n in names if 'jeans' in n); boots = next(n for n in names if 'boot' in n)
    res = {}
    for pn, pose in POSES.items():
        S = g.bone_mats(D, pose)
        body = {m: V for (n, m, V, F) in g.posed(D, pose, names=['Body'])}
        Bt = np.vstack([V for (n, m, V, F) in g.posed(D, pose, names=['Body']) if m == 'Charlie_Charcoal_Proxy'])
        Bd = np.vstack([V for (n, m, V, F) in g.posed(D, pose, names=['Body']) if m == 'Charlie_Denim_Proxy'])
        restD = np.vstack([p['V'] for p in D['meshes']['Body'] if p['mat'] == 'Charlie_Denim_Proxy'])
        PG = {}
        for n in names:
            W = G[n+'/Wdense']; W = W/np.maximum(W.sum(1, keepdims=True), 1e-9)
            M = np.einsum('nj,jab->nab', W, S)
            PG[n] = np.einsum('nab,nb->na', M, np.c_[Vg[n], np.ones(len(Vg[n]))])[:, :3]
        out = {}

        import trimesh
        # posed body normals (welded)
        allp = g.posed(D, pose, names=['Body'])
        BVp = np.vstack([V for (_, _, V, _) in allp]); BFp = []; o = 0
        for (_, _, V, F) in allp: BFp.append(F+o); o += len(V)
        BFp = np.vstack(BFp); _, inv = np.unique(np.round(np.vstack([p['V'] for p in D['meshes']['Body']]), 6), axis=0, return_inverse=True); inv = inv.ravel()
        Vu = np.zeros((inv.max()+1, 3)); Vu[inv] = BVp; BNp = vnormals(Vu, inv[BFp])[inv]
        mats = np.concatenate([[m]*len(V) for (_, m, V, _) in allp])

        def covered(sel, gnames):
            O = BVp[sel]; Dn = BNp[sel]
            hit = np.zeros(len(O), bool)
            for n in gnames:
                tm = trimesh.Trimesh(PG[n], G[n+'/F'], process=False)
                loc, ri, ti = tm.ray.intersects_location(O - Dn*0.001, Dn, multiple_hits=False)
                if len(ri):
                    dist = np.linalg.norm(loc - O[ri], axis=1); ok = dist < 0.06
                    hit[ri[ok]] = True
            return hit
        st = mats == 'Charlie_Charcoal_Proxy'; sd = mats == 'Charlie_Denim_Proxy'
        ht = covered(st, [tee, jeans]); hd = covered(sd, [jeans, boots, tee])
        yd = BVp[sd][:, 1]
        out[tee] = dict(covered=int(st.sum()), exposed=int((~ht).sum()))
        out['legs'] = dict(covered=int(sd.sum()), exposed=int((~hd).sum()), exposed_below_18cm=int(((~hd) & (yd < 0.18)).sum()))
        res[pn] = out
        print(pn, json.dumps(out), flush=True)
    if len(sys.argv) > 3: json.dump(res, open(sys.argv[3], 'w'), indent=1)
