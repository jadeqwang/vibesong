"""Evaluate skinned triangle contacts at the project poses and along their transitions."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from contacts import Rig, overlaps, tree, poses
from ab_build import primitive
from xmg_rig import eul2q


def transitions(steps):
    table = poses()
    # Interpolate local bone rotations along their short quaternion arcs, as
    # the game does. Each motion starts from the registered standing pose.
    start = table["standing"]
    ordered = {"standing": start}
    for name, end in table.items():
        if name == "standing":
            continue
        for t in range(1, steps + 1):
            if t == steps:
                ordered[name] = end
                continue
            pose = {}
            for k in set(start) | set(end):
                a = eul2q(start.get(k, [0, 0, 0]))
                b = eul2q(end.get(k, [0, 0, 0]))
                pose[k] = a * Rotation.from_rotvec(
                    (a.inv() * b).as_rotvec() * t / steps
                )
            ordered[f"{name}_{t}/{steps}"] = pose
    return ordered


def fit(src, dst, steps=4):
    rig = Rig(src, meshes=["MaxShirt", "MaxBody", "GuitarStrap"])
    g = rig.g
    m = rig.M["MaxShirt"]
    b = rig.M["MaxBody"]
    p = m["P"].copy()
    start = p.copy()
    f = m["F"]
    s = b["F"]
    targets = []
    for name, pose in transitions(steps).items():
        mats = rig.mats(pose)
        M = np.einsum("nj,njab->nab", m["W"], mats[m["J"]])
        body = rig.skin("MaxBody", pose, mats)
        tris = body[s]
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-12)
        targets.append((name, M, tree(body, s), tris.mean(1), n))
    # Spread corrective ease on the surrounding cloth, including duplicate UV
    # vertices, with compact metric support. Normalise against active samples.
    pairs = cKDTree(p).sparse_distance_matrix(
        cKDTree(p), 0.032, output_type="coo_matrix"
    )
    kernel = csr_matrix(
        (np.exp(-((pairs.data / 0.016) ** 2)), (pairs.row, pairs.col)),
        shape=pairs.shape,
    )
    pattern = np.load(
        "tmp/" + ("guitar" if "guitar" in src else "stand") + "_pattern.npz"
    )
    gr = pattern["groups"]
    pan = pattern["panels"]
    sleeve = f[(gr == 1) & (pan == 1) | (gr == 2)]
    bodice = f[(gr == 0) | ((gr == 1) & (pan == 0))]

    def add(ids, world, M):
        dr = np.linalg.solve(M[ids, :3, :3], world[..., None])[:, :, 0]
        np.add.at(moves, ids, dr)
        np.add.at(weights, ids, 1)

    report = []
    for it in range(9):
        moves = np.zeros_like(p)
        weights = np.zeros(len(p))
        per = {}
        for name, M, body, center, n in targets:
            v = (M[:, :3, :3] @ p[:, :, None])[:, :, 0] + M[:, :3, 3]
            cross = overlaps(tree(v, sleeve), tree(v, bodice))
            if len(cross):
                sv = sleeve[cross[:, 0]]
                tv = bodice[cross[:, 1]]
                gap = np.linalg.norm(
                    v[sv][:, :, None, :] - v[tv][:, None, :, :], axis=-1
                ).min((1, 2))
                sv = sv[gap > 0.0001]
                tv = tv[gap > 0.0001]
                delta = v[tv].mean(1) - [0, 0, -0.025]
                delta[:, 1] = 0
                delta /= np.maximum(np.linalg.norm(delta, axis=1)[:, None], 1e-9)
                # Cloth at the side of the ribs compresses on both facing
                # surfaces. Use their lateral order to separate the pair.
                sproj = (v[sv] * delta[:, None]).sum(2)
                tproj = (v[tv] * delta[:, None]).sum(2)
                depth = np.minimum(
                    0.006, np.maximum(0.001, tproj.max(1) - sproj.min(1) + 0.0015)
                )
                # Keep the visible cuff rim while letting the hidden waist yield.
                cuffs = np.abs(start[sv].mean(1)[:, 0]) > 0.26
                for k in range(3):
                    add(
                        sv[:, k],
                        delta * (depth * np.where(cuffs, 0.12, 0.53))[:, None],
                        M,
                    )
                    add(
                        tv[:, k],
                        -delta * (depth * np.where(cuffs, 0.88, 0.47))[:, None],
                        M,
                    )
            per[name + "_cloth"] = len(sv) if len(cross) else 0
            h = overlaps(tree(v, f), body)
            per[name] = len(h)
            if not len(h):
                continue
            a, t = h.T
            fi = f[a]
            dir = n[t]
            signed = ((v[fi] - center[t, None]) * dir[:, None]).sum(2)
            amount = np.clip(0.0015 - signed, 0.001, 0.007)
            for k, ids in enumerate(fi.T):
                delta = dir * amount[:, k, None]
                dr = np.linalg.solve(M[ids, :3, :3], delta[..., None])[:, :, 0]
                np.add.at(moves, ids, dr)
                np.add.at(weights, ids, 1)
        report.append(per)
        total = sum(per.values())
        print(it, total, max(per.values()), flush=True)
        if not total:
            break
        hit = weights > 0
        moves[hit] /= weights[hit, None]
        avg = kernel @ moves
        extent = kernel @ hit.astype(float)
        delta = (
            avg / np.maximum(extent, 0.001)[:, None] * np.minimum(extent, 1.2)[:, None]
        )
        p += delta
    a = primitive(g, "MaxShirt")["attributes"]

    # Rotate the existing shading normals through the surface deformation.
    def normals(points):
        q = points[f]
        n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        ix = np.unique(np.round(start, 6), axis=0, return_inverse=True)[1]
        V = np.zeros_like(points)
        for ids in f.T:
            np.add.at(V, ix[ids], n)
        V = V[ix]
        return V / np.maximum(np.linalg.norm(V, axis=1)[:, None], 1e-10)

    ns = g.get(a["NORMAL"]).astype(float)
    active = np.linalg.norm(p - start, axis=1) > 1e-6
    ns[active] += (normals(p) - normals(start))[active]
    ns[active] /= np.maximum(np.linalg.norm(ns[active], axis=1)[:, None], 1e-10)
    g.put(a["NORMAL"], ns)
    g.put(a["POSITION"], p)
    g.save(dst)
    Path("audit/" + Path(dst).stem + "_sweep.json").write_text(
        json.dumps(
            dict(
                steps=steps,
                iterations=report,
                max_mm=round(float(np.linalg.norm(p - start, axis=1).max() * 1000), 2),
            ),
            indent=1,
        )
    )


if __name__ == "__main__":
    fit(*sys.argv[1:3], int(sys.argv[3]))
