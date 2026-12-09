"""Separate the overlapping button stand and smooth the binding weights of the front armholes."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
from contacts import Rig, tree, overlaps, poses
from ab_build import primitive, ramp
from shirtparts import load
from roll import edges


def pairs(v, F):
    o = tree(v, F)
    h = overlaps(o, o)
    h = h[h[:, 0] < h[:, 1]]
    d = np.linalg.norm(
        v[F[h[:, 0]]][:, :, None] - v[F[h[:, 1]]][:, None, :], axis=-1
    ).min((1, 2))
    return F[h[d > 0.0001]]


def fit(src, out):
    r = Rig(src, meshes=["MaxShirt"])
    g = r.g
    m = r.M["MaxShirt"]
    pr = primitive(g, "MaxShirt")
    a = pr["attributes"]
    z = np.load("tmp/" + Path(src).stem + "_pattern.npz")
    f = m["F"]
    p = m["P"].copy()
    j = m["J"].copy()
    w = m["W"].copy()
    ref = z["points"]
    gr = z["groups"]
    pan = z["panels"]
    F = f[(gr == 0) | ((gr == 1) & (pan == 0))]
    _, _, _, L = load("../astra_max5/build/om42a.glb")
    states = [(n, r.mats(V)) for n, V in poses().items()]

    def mat(M):
        return np.einsum("nj,njab->nab", w, M[j])

    def world(M):
        A = mat(M)
        return (A[:, :3, :3] @ p[..., None])[:, :, 0] + A[:, :3, 3]

    ss = r.mats(poses()["standing"])
    A = mat(ss)
    v = world(ss)
    # Keep the button-bearing face close to the original exterior. Set the
    # underlap six millimetres back and the facing two millimetres forward.
    use = np.flatnonzero(
        np.isin(L, [1, 2])
        & (np.abs(ref[: len(L), 0]) < 0.043)
        & (ref[: len(L), 1] < 1.275)
    )
    gain = ramp((0.043 - np.abs(ref[use, 0])) / 0.024) * ramp(
        (1.275 - ref[use, 1]) / 0.034
    )
    off = np.zeros((len(use), 3))
    off[:, 2] = gain * np.where(L[use] == 1, 0.002, -0.006)
    p[use] += np.linalg.solve(A[use, :3, :3], off[..., None])[:, :, 0]
    # Blend skin weights around the old sleeve seam that now lies inside the
    # front panel, keeping the neutral position and seam copies together.
    u, first, inv = np.unique(
        ref.round(5), axis=0, return_index=True, return_inverse=True
    )
    e, _ = edges(inv[f])
    e = e[e[:, 0] != e[:, 1]]
    dist = np.linalg.norm(u[e[:, 0]] - u[e[:, 1]], axis=1)
    G = sparse.coo_matrix(
        (1 / np.maximum(dist, 0.003), e.T), shape=(len(u), len(u))
    ).tocsr()
    G = G + G.T
    G = sparse.diags(1 / np.maximum(G.sum(1).A1, 0.001)) @ G
    flat = np.zeros((len(u), len(r.names)))
    for k in range(4):
        flat[np.arange(len(u)), j[first, k]] += w[first, k]
    for it in range(10):
        pts = []
        count = 0
        for name, M in states:
            h = pairs(world(M), F)
            choose = np.abs(ref[h].mean(2)[:, :, 0]).max(1) > 0.036
            if choose.any():
                pts.extend(np.unique(h[choose]))
                count += choose.sum()
        print(it, count, flush=True)
        if not pts:
            break
        near = cKDTree(ref[np.unique(pts)]).query(u)[0]
        b = (
            ramp((0.041 - near) / 0.026)
            * ramp((u[:, 1] - 1.08) / 0.04)
            * ramp((1.29 - u[:, 1]) / 0.045)
        )
        inds = np.flatnonzero(b[inv] > 0)
        v = world(ss)
        p0 = p.copy()
        j0 = j.copy()
        w0 = w.copy()
        for _ in range(4):
            flat += (G @ flat - flat) * (0.68 * b[:, None])
        slots = np.argsort(-flat[inv[inds]], axis=1, kind="stable")[:, :4]
        ww = np.take_along_axis(flat[inv[inds]], slots, axis=1)
        j[inds] = slots
        w[inds] = ww / ww.sum(1)[:, None]
        # Smooth the folded upper-bodice fan in neutral pose as well as at flexion.
        q = v[first].copy()
        for _ in range(2):
            q += (G @ q - q) * (0.26 * b[:, None])
        A = mat(ss)
        p[inds] = np.linalg.solve(
            A[inds, :3, :3], (q[inv[inds]] - A[inds, :3, 3])[..., None]
        )[:, :, 0]
    # A tiny clearance adjustment at full elbow flexion accounts for the
    # smoothed armhole above the new gusset.
    sleeve = f[(gr == 1) & (pan == 1)]
    ee = r.mats(poses()["rom_elbows"])
    h = pairs(world(ee), sleeve)
    if len(h):
        verts = np.unique(h)
        verts = verts[verts >= len(p) - 52]
        start = p[verts].copy()
        tf = mat(ee)[verts, :3, :3]
        done = False
        for mm in [0.25, 0.5, 0.9, 1.5, 2.5, 4, 6]:
            for direction in np.r_[np.eye(3), -np.eye(3)]:
                p[verts] = (
                    start
                    + np.linalg.solve(
                        tf, np.tile(direction * mm * 0.001, (len(verts), 1))[..., None]
                    )[:, :, 0]
                )
                if not len(pairs(world(ee), sleeve)):
                    done = True
                    break
            if done:
                break
        print("full-flex correction", done, mm, direction.tolist(), flush=True)
    for k, d in [("POSITION", p), ("JOINTS_0", j), ("WEIGHTS_0", w)]:
        g.put(a[k], d)
    g.save(out)
    np.savez("tmp/" + Path(out).stem + "_pattern.npz", **{k: z[k] for k in z.files})


if __name__ == "__main__":
    fit(*sys.argv[1:])
