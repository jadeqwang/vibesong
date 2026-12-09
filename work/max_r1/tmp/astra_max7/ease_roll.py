"""Fit the inside of the elbow and the waist to the rigid cuff throughout the bend."""

import sys, json
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
from contacts import Rig, tree, overlaps
from sweep import transitions
from ab_build import primitive


def fit(src, out, steps):
    r = Rig(src, meshes=["MaxBody", "MaxShirt"])
    g = r.g
    m = r.M["MaxShirt"]
    f = m["F"]
    start = m["P"]
    p = start.copy()
    pattern = np.load("tmp/" + Path(src).stem + "_pattern.npz")
    gr = pattern["groups"]
    pan = pattern["panels"]
    ref = pattern["points"]
    S = f[(gr == 1) & (pan == 1)]
    B = f[(gr == 0) | ((gr == 1) & (pan == 0))]
    R = f[(gr == 2) | (gr == 4)]
    clothgroups = [("sleeve", S), ("bodice", B)]
    # Only high sleeve/waist fabric can collide with the roll in an elbow bend.
    # Keep both ends of the rolled-and-sewn assembly fixed.
    move_ok = ref[:, 1] > 1.0
    if src.endswith("g.glb"):
        move_ok[np.unique(B)] = True
    pairs = cKDTree(p).sparse_distance_matrix(
        cKDTree(p), 0.030, output_type="coo_matrix"
    )
    kernel = sparse.csr_matrix(
        (np.exp(-((pairs.data / 0.014) ** 2)), (pairs.row, pairs.col)),
        shape=pairs.shape,
    )
    states = []
    states_to_fit = transitions(steps)
    # Near maximum elbow flexion the cuff moves past the waist between keys.
    states_to_fit.update(
        {
            k: p
            for k, p in transitions(32).items()
            if k.startswith("rom_guitar_") and int(k.split("_")[-1].split("/")[0]) >= 26
        }
    )
    for name, pose in states_to_fit.items():
        mats = r.mats(pose)
        M = np.einsum("nj,njab->nab", m["W"], mats[m["J"]])
        bs = r.skin("MaxBody", pose, mats)
        bt = bs[r.M["MaxBody"]["F"]]
        n = np.cross(bt[:, 1] - bt[:, 0], bt[:, 2] - bt[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-10)
        v0 = r.skin("MaxShirt", pose, mats)
        _, j = r.fk(pose)
        cuffs = []
        for side, sg in [("Left", 1), ("Right", -1)]:
            rr = R[(sg * ref[R[:, 0], 0]) > 0]
            C = v0[rr]
            axis = j[side + "Hand"] - j[side + "ForeArm"]
            axis /= np.linalg.norm(axis)
            origin = j[side + "ForeArm"]
            t = (C - origin) @ axis
            cuffs.append((rr, tree(v0, rr), origin, axis, t.min(), t.max()))
        states.append((name, M, v0, tree(bs, r.M["MaxBody"]["F"]), bt, n, cuffs))
    history = []
    best = np.inf
    for it in range(50):
        weights = np.zeros(len(p))
        moves = np.zeros_like(p)
        order = {}
        for name, M, v0, body, bt, n, cuffs in states:
            A = M[:, :3, :3]
            v = (A @ p[:, :, None])[:, :, 0] + M[:, :3, 3]

            def push(ids, direction, dist):
                delta = np.linalg.solve(A[ids], (direction * dist[:, None])[..., None])[
                    :, :, 0
                ]
                np.add.at(moves, ids, delta)
                np.add.at(weights, ids, 1)

            h = overlaps(tree(v, f), body)
            order[name + " skin"] = len(h)
            if len(h):
                si, bi = h.T
                ff = f[si]
                norm = n[bi]
                depth = np.clip(
                    0.0018 - ((v[ff] - bt[bi, :1]) * norm[:, None]).sum(2), 0.001, 0.007
                )
                for k, i in enumerate(ff.T):
                    push(i, norm, depth[:, k])
            for label, F in clothgroups:
                frozen = tree(v, F)
                for side, (rr, tr, origin, axis, lo, hi) in enumerate(cuffs):
                    hit = overlaps(frozen, tr)
                    if not len(hit):
                        continue
                    ff = F[hit[:, 0]]
                    cf = rr[hit[:, 1]]
                    keep = (
                        np.linalg.norm(
                            v[ff][:, :, None] - v[cf][:, None, :], axis=-1
                        ).min((1, 2))
                        > 0.0001
                    )
                    ff = ff[keep]
                    cf = cf[keep]
                    order[name + label + str(side)] = len(ff)
                    if not len(ff):
                        continue
                    t = v[ff].mean(1) - origin
                    along = t @ axis
                    rad = t - along[:, None] * axis
                    radii = np.linalg.norm(rad, axis=1)
                    # Distance to the end caps and wall of a conservative cylinder.
                    wall = 0.061 - radii
                    top = along - lo + 0.004
                    bottom = hi - along + 0.004
                    option = np.argmin(np.c_[wall, top, bottom], axis=1)
                    direction = rad / np.maximum(radii[:, None], 0.001)
                    direction[option == 1] = -axis
                    direction[option == 2] = axis
                    gap = np.maximum(
                        0.003, np.minimum.reduce([wall, top, bottom]) + 0.003
                    )
                    for i in ff.T:
                        push(i, direction, np.minimum(gap, 0.009))
            h = overlaps(tree(v, S), tree(v, B))
            if len(h):
                a = S[h[:, 0]]
                b = B[h[:, 1]]
                keep = (
                    np.linalg.norm(v[a][:, :, None] - v[b][:, None, :], axis=-1).min(
                        (1, 2)
                    )
                    > 0.0001
                )
                a, b = a[keep], b[keep]
                order[name + " underarm"] = len(a)
                if len(a):
                    normal = v[b].mean(1) - [0, 0, -0.025]
                    normal[:, 1] = 0
                    normal /= np.maximum(np.linalg.norm(normal, axis=1)[:, None], 0.001)
                    for i, jj in zip(a.T, b.T):
                        push(i, normal, np.full(len(i), 0.0025))
                        push(jj, -normal, np.full(len(i), 0.0025))
        total = sum(order.values())
        history.append(total)
        print(it, total, flush=True)
        if total < best:
            bp = p.copy()
            best = total
        if not total:
            break
        hit = weights > 0
        moves[hit] /= weights[hit, None]
        extent = kernel @ hit.astype(float)
        d = (
            (kernel @ moves)
            / np.maximum(extent, 0.001)[:, None]
            * np.minimum(extent, 1.25)[:, None]
        )
        p[move_ok] += d[move_ok]
    a = primitive(g, "MaxShirt")["attributes"]
    g.put(a["POSITION"], bp)

    def nor(q):
        t = q[f]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        out = np.zeros_like(q)
        for ids in f.T:
            np.add.at(out, ids, n)
        return out / np.maximum(np.linalg.norm(out, axis=1)[:, None], 1e-10)

    nn = g.get(a["NORMAL"]).astype(float)
    use = np.linalg.norm(bp - start, axis=1) > 0.000001
    nn[use] += (nor(bp) - nor(start))[use]
    nn[use] /= np.maximum(np.linalg.norm(nn[use], axis=1)[:, None], 1e-9)
    g.put(a["NORMAL"], nn)
    g.save(out)
    Path("audit/" + Path(out).stem + "_roll_fit.json").write_text(json.dumps(history))


if __name__ == "__main__":
    fit(*sys.argv[1:3], int(sys.argv[3]))
