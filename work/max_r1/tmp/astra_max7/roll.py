"""Sew the hanging sleeve to a six-ring rolled cuff; preserve the D-hold's axial gauge."""

import sys, json
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra, connected_components
from contacts import poses, Rig
from shirtparts import load
from ab_build import primitive, ramp
from sleeve_cut import replace


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def edges(f):
    return np.unique(
        np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1),
        axis=0,
        return_counts=True,
    )


def cc(e, n):
    _, lab = connected_components(
        sparse.coo_matrix((np.ones(len(e)), e.T), shape=(n, n)), directed=False
    )
    return [np.unique(e[lab[e[:, 0]] == k]) for k in np.unique(lab[e[:, 0]])]


def fit(src, dst, style):
    guitar = style == "guitar"
    r = Rig(src, meshes=["MaxShirt"])
    g = r.g
    m = r.M["MaxShirt"]
    pr = primitive(g, "MaxShirt")
    pose = poses()["D_hold" if guitar else "standing"]
    _, _, F0, L = load("../astra_max5/build/om42a.glb")
    rig0 = Rig("../astra_max5/build/om42a.glb", meshes=["MaxShirt"])
    P0 = rig0.skin("MaxShirt", poses()["standing"])
    q0, j0 = rig0.fk(poses()["standing"])
    pattern = np.load("tmp/" + style + "_pattern.npz")
    ref = pattern["points"]
    groups = pattern["groups"]
    domain = pattern["panels"]
    is_orig = lambda ii: np.minimum(ii, len(L) - 1)
    f = m["F"]
    p = m["P"].copy()
    j = m["J"].copy()
    w = m["W"].copy()
    world = r.skin("MaxShirt", pose)
    mats = r.mats(pose)
    q, js = r.fk(pose)
    # Drop only the previous connector between cuff and hem. The source cuff
    # itself keeps its vertices, UV chart and original triangulation.
    old_cuff = np.r_[np.isin(L, [13, 14]), np.zeros(len(p) - len(L), bool)]
    keep = (groups != 2) | old_cuff[f].all(1)
    f = f[keep]
    groups = groups[keep]
    domain = domain[keep]
    add_faces = []
    add_v = []
    orig_norm = g.get(pr["attributes"]["NORMAL"]).copy()
    sewn_before = f.copy()
    flags = np.zeros(len(p))
    for name, sg, k in [("Left", 1, 13), ("Right", -1, 14)]:
        fore = name + "ForeArm"
        rot = q[fore] * q0[fore].inv()
        E = js[fore]
        ax = unit(js[name + "Hand"] - E)
        ff = F0[L[F0[:, 0]] == k]
        ce, ct = edges(ff)
        loops = cc(ce[ct == 1], len(L))
        loops.sort(key=lambda ids: P0[ids, 1].mean(), reverse=True)
        proximal, distal = loops
        graph = sparse.coo_matrix((np.ones(len(ce)), ce.T), shape=(len(L), len(L)))
        layer = dijkstra(
            graph, directed=False, indices=proximal, unweighted=True, min_only=True
        )
        center0 = P0[proximal].mean(0)
        axis0 = unit(P0[distal].mean(0) - center0)
        a0 = unit(np.array([1.0, 0, 0]) - axis0 * axis0[0])
        a1 = np.cross(axis0, a0)
        station0 = 0.0597 if sg == 1 else 0.0647
        if guitar:
            center = E + ax * station0
            right = unit(rot.apply(a0) - ax * (rot.apply(a0) @ ax))
            forward = np.cross(ax, right)
            span = 0.06527
        else:
            center = E + ax * ((center0 - E) @ ax)
            right = unit(a0 - ax * (ax @ a0))
            forward = np.cross(ax, right)
            span = np.linalg.norm(P0[distal].mean(0) - center0)

        def angle_dir(points):
            return np.arctan2((points - center) @ forward, (points - center) @ right)

        def radial(theta):
            return np.cos(theta)[:, None] * right + np.sin(theta)[:, None] * forward

        # The outer face of each roll is offset from the turned-in lips.
        axial = np.array([0, 0.0025, 0.007, span - 0.004, span + 0.0018, span])
        rr = np.array([0.051, 0.055, 0.057, 0.055, 0.053, 0.049]) * (
            1 if guitar else 1.11
        )
        near_ids = np.unique(ff)
        lo = np.zeros(len(near_ids))
        ang = np.zeros(len(near_ids))
        for h in range(6):
            rows = layer[near_ids] == h
            ids = near_ids[rows]
            orig = P0[ids] - P0[ids].mean(0)
            th = np.arctan2(orig @ a1, orig @ a0)
            ang[rows] = th
            lo[rows] = axial[h]
            radius = rr[h] * (
                1 + 0.045 * np.cos(2 * th - 0.42) + 0.022 * np.sin(3 * th)
            )
            world[ids] = center + axial[h] * ax + radius[:, None] * radial(th)
        j[near_ids] = 0
        j[near_ids, 0] = r.bi[fore]
        w[near_ids] = 0
        w[near_ids, 0] = 1
        flags[near_ids] = 1
        # Intrinsic distance from the old sleeve opening gives monotonic stations
        # even where the guitar bind had turned the opening back up into the sleeve.
        sf = f[(groups == 1) & (sg * ref[f[:, 0], 0] > 0)]
        u, first, inv = np.unique(
            ref.round(5), axis=0, return_index=True, return_inverse=True
        )
        ue, uc = edges(inv[sf])
        rim = ue[uc == 1]
        rings = cc(rim, len(u))
        hem = min(rings, key=lambda it: u[it, 1].mean())
        metric = sparse.coo_matrix(
            (np.linalg.norm(u[ue[:, 0]] - u[ue[:, 1]], axis=1), ue.T),
            shape=(len(u), len(u)),
        )
        dist = dijkstra(metric, directed=False, indices=hem, min_only=True)[inv]
        ids = np.unique(sf)
        ids = ids[dist[ids] < 0.112]
        D = dist[ids]
        s = ramp((0.109 - D) / 0.061)
        # Use the original angular order in the sleeve opening, with the cuff's
        # coordinate frame. Avoid reintroducing longitudinal twists into the join.
        centerline = center0 + np.outer((ref[ids] - center0) @ axis0, axis0)
        direction = ref[ids] - centerline
        th = np.arctan2(direction @ a1, direction @ a0)
        radial0 = rr[0] * (1 + 0.045 * np.cos(2 * th - 0.42) + 0.022 * np.sin(3 * th))
        target = (
            center
            - (0.002 + D * 0.72)[:, None] * ax
            + (radial0 + 0.003 * np.exp(-(((D - 0.021) / 0.010) ** 2)))[:, None]
            * radial(th)
        )
        world[ids] += (target - world[ids]) * s[:, None]
        flags[ids] = s
        for row, blend in zip(ids, s):
            raw = np.bincount(j[row], weights=w[row], minlength=len(r.names)) * (
                1 - blend
            )
            raw[r.bi[fore]] += blend
            j[row] = np.argsort(-raw, kind="stable")[:4]
            w[row] = raw[j[row]] / raw[j[row]].sum()
        # Connect the 22/24-vertex sleeve opening to the 44/42-vertex cuff.
        rings = [first[hem], proximal]
        copies = []
        angles = []
        for ring in rings:
            a = (angle_dir(world[ring]) + 2 * np.pi) % (2 * np.pi)
            sort = np.argsort(a)
            ring = ring[sort]
            a = a[sort]
            copies.append(np.arange(len(add_v), len(add_v) + len(ring)) + len(p))
            add_v.extend(ring)
            angles.append(np.r_[a, a[0] + 2 * np.pi])
        ia = ib = 0
        A, B = copies
        aa, bb = angles
        while ia < len(A) or ib < len(B):
            i, jj = ia % len(A), ib % len(B)
            if ib == len(B) or ia < len(A) and aa[ia + 1] < bb[ib + 1]:
                tri = [A[i], A[(ia + 1) % len(A)], B[jj]]
                ia += 1
            else:
                tri = [A[i], B[(ib + 1) % len(B)], B[jj]]
                ib += 1
            verts = world[np.array(add_v)[np.array(tri) - len(p)]]
            d = verts.mean(0) - center
            d -= ax * (d @ ax)
            if np.cross(verts[1] - verts[0], verts[2] - verts[0]) @ d < 0:
                tri = tri[::-1]
            add_faces.append(tri)
    ids = np.flatnonzero(flags > 0)
    tf = np.einsum("nj,njab->nab", w[ids], mats[j[ids]])
    p[ids] = np.linalg.solve(tf[:, :3, :3], (world[ids] - tf[:, :3, 3])[..., None])[
        :, :, 0
    ]
    f = np.vstack([f, add_faces])
    extras = np.array(add_v)

    def upd(key, arr):
        replace(g, pr["attributes"][key], np.r_[arr, arr[extras]])

    upd("POSITION", p)
    upd("JOINTS_0", j)
    upd("WEIGHTS_0", w)
    uv = g.get(pr["attributes"]["TEXCOORD_0"])
    uv = np.r_[uv, np.tile([0.152, 0.804], (len(extras), 1))]
    replace(g, pr["attributes"]["TEXCOORD_0"], uv)
    # Compute roll normals from the actual surface, including its round edges.
    tri = p[sewn_before]
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nn = np.zeros_like(p)
    for k in sewn_before.T:
        np.add.at(nn, k, cross)
    active = (flags > 0.001) & (np.linalg.norm(nn, axis=1) > 1e-8)
    nn[active] = unit(nn[active])
    # Preserve the incoming orientation of each chart.
    flip = (nn * orig_norm).sum(1) < 0
    nn[flip] *= -1
    orig_norm[active] = unit(
        (1 - flags[active, None]) * orig_norm[active] + flags[active, None] * nn[active]
    )
    upd("NORMAL", orig_norm)
    replace(g, pr["indices"], f)
    g.save(dst)
    np.savez(
        "tmp/" + Path(dst).stem + "_pattern.npz",
        faces=f,
        groups=np.r_[groups, np.full(len(add_faces), 4)],
        panels=np.r_[domain, np.zeros(len(add_faces), int)],
        cut=pattern["cut"],
        points=np.r_[ref, ref[extras]],
    )


if __name__ == "__main__":
    fit(*sys.argv[1:])
