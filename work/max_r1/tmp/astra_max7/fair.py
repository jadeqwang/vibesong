"""Relax the small folded triangle fans at the bottom of the armscye as a welded patch."""

import json, sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
from contacts import tree, overlaps, Rig
from sweep import transitions
from ab_build import primitive, ramp


def fit(src, dst):
    r = Rig(src, meshes=["MaxShirt", "MaxBody"])
    g = r.g
    m = r.M["MaxShirt"]
    f = m["F"]
    p = m["P"].copy()
    j = m["J"].copy()
    w = m["W"].copy()
    pat = np.load("tmp/" + ("guitar" if "guitar" in src else "stand") + "_pattern.npz")
    gr = pat["groups"]
    pan = pat["panels"]
    ref = pat["points"]
    S = f[((gr == 1) & (pan == 1)) | (gr == 2)]
    T = f[(gr == 0) | ((gr == 1) & (pan == 0))]
    u, inds, ix = np.unique(
        ref.round(5), axis=0, return_index=True, return_inverse=True
    )
    e = np.unique(np.sort(ix[f][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
    e = e[e[:, 0] != e[:, 1]]
    lens = np.linalg.norm(u[e[:, 0]] - u[e[:, 1]], axis=1)
    A = sparse.coo_matrix(
        (1 / np.maximum(lens, 0.002), e.T), shape=(len(u), len(u))
    ).tocsr()
    A = A + A.T
    A = sparse.diags(1 / np.maximum(A.sum(axis=1).A.ravel(), 1e-10)) @ A
    # Work on the physical fan, across its texture splits. The collar and cuff
    # are outside this local patch and retain their full incoming rig weights.
    flat = np.zeros((len(u), len(r.names)))
    np.add.at(flat, (np.repeat(np.arange(len(u)), 4), j[inds].ravel()), w[inds].ravel())
    q = p[inds].copy()
    ns = g.get(primitive(g, "MaxShirt")["attributes"]["NORMAL"]).astype(float)
    states = []
    for name, pose in transitions(5).items():
        mats = r.mats(pose)
        bt = tree(r.skin("MaxBody", pose, mats), r.M["MaxBody"]["F"])
        states.append((mats, bt, name))
    best = 1e9
    hist = []
    for n in range(20):
        hits = []
        body_count = 0
        ncloth = 0
        for mats, bt, name in states:
            tf = np.einsum("nj,njab->nab", w, mats[j])
            v = (tf[:, :3, :3] @ p[:, :, None])[:, :, 0] + tf[:, :3, 3]
            h = overlaps(tree(v, S), tree(v, T))
            if len(h):
                sv = S[h[:, 0]]
                tv = T[h[:, 1]]
                sel = (
                    np.linalg.norm(v[sv][:, :, None] - v[tv][:, None, :], axis=-1).min(
                        (1, 2)
                    )
                    > 0.0001
                )
                ncloth += int(sel.sum())
                hits.extend(sv[sel].ravel())
                hits.extend(tv[sel].ravel())
            h = overlaps(tree(v, f), bt)
            body_count += len(h)
        print(n, ncloth, body_count, flush=True)
        hist.append([ncloth, body_count])
        if ncloth + body_count < best:
            best = ncloth + body_count
            bp = p.copy()
            bj = j.copy()
            bw = w.copy()
        if ncloth == 0:
            break
        pts = ref[np.unique(hits)]
        dist = cKDTree(pts).query(u)[0]
        zone = ramp((0.033 - dist) / 0.022)
        # The active patch is beneath the arm; do not smooth the hem or collar.
        zone *= ramp((1.22 - u[:, 1]) / 0.045) * ramp((u[:, 1] - 1.066) / 0.042)
        blend = (0.54 * zone)[:, None]
        for _ in range(3):
            q += (A @ q - q) * blend
            flat += (A @ flat - flat) * blend
        idx = np.flatnonzero(zone[ix] > 0)
        p[idx] = q[ix[idx]]
        bestj = np.argsort(-flat[ix[idx]], axis=1, kind="stable")[:, :4]
        ww = np.take_along_axis(flat[ix[idx]], bestj, axis=1)
        j[idx] = bestj
        w[idx] = ww / ww.sum(1)[:, None]
    a = primitive(g, "MaxShirt")["attributes"]

    def normals(x):
        tri = x[f]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        v = np.zeros_like(u)
        for kk in ix[f].T:
            np.add.at(v, kk, n)
        v = v[ix]
        return v / np.maximum(np.linalg.norm(v, axis=1)[:, None], 1e-10)

    active = np.linalg.norm(bp - m["P"], axis=1) > 1e-7
    ns[active] += (normals(bp) - normals(m["P"]))[active]
    ns[active] /= np.maximum(np.linalg.norm(ns[active], axis=1)[:, None], 1e-10)
    for key, arr in [
        ("POSITION", bp),
        ("NORMAL", ns),
        ("JOINTS_0", bj),
        ("WEIGHTS_0", bw),
    ]:
        g.put(a[key], arr)
    g.save(dst)
    Path("audit/" + Path(dst).stem + "_fair.json").write_text(json.dumps(hist))


if __name__ == "__main__":
    fit(*sys.argv[1:])
