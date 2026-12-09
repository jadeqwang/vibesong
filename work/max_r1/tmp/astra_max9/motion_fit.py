"""Fit the collar to the swept neck and jaw, with smooth corrections shared by both plies."""

import sys
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
import trimesh
from contacts import poses, tree, overlaps, Rig
from check_fit import compact_tree
from ab_build import primitive
from tailoring import unit


def fit(tag):
    fn = "build/" + tag + ".glb"
    r = Rig(fn, meshes=["Body", "MaxBody", "MaxShirt", "MaxNeckTop"])
    m = r.M["MaxShirt"]
    rv = m["P"]
    f = m["F"]
    groups = json.loads(Path("audit/" + tag + "_pieces.json").read_text())
    sel = np.concatenate(
        [
            np.arange(a, b)
            for k, (a, b) in groups.items()
            if k.startswith(("leaf", "stand"))
        ]
    )
    ids, local = np.unique(f[sel], return_inverse=True)
    F = local.reshape(-1, 3)
    P = rv[ids].copy()
    orig = P.copy()
    j = m["J"][ids]
    w = m["W"][ids]
    cases = poses()
    for base in ["standing", "D_hold"]:
        for yaw in [-45, 0, 45]:
            for pitch in [-24, 0, 24]:
                for roll in [-12, 12]:
                    d = cases[base].copy()
                    d["Head"] = (
                        np.array(d.get("Head", [0, 0, 0])) + [pitch, yaw, roll]
                    ).tolist()
                    cases[f"{base}_{pitch}_{yaw}_{roll}"] = d
    cache = []
    for name, pose in cases.items():
        M = r.mats(pose)
        B = np.einsum("nj,njab->nab", w, M[j])
        A = B[:, :3, :3]
        T = B[:, :3, 3]
        q = (A @ P[..., None])[:, :, 0] + T
        meshes = []
        for part in ["Body", "MaxBody", "MaxNeckTop"]:
            v = r.skin(part, pose, M)
            tri = r.M[part]["F"]
            t = v[tri]
            valid = (
                (t.max(1) >= q.min(0) - 0.040) & (t.min(1) <= q.max(0) + 0.040)
            ).all(1)
            tri = tri[valid]
            if not len(tri):
                continue
            mesh = trimesh.Trimesh(v, tri, process=False)
            meshes.append((mesh, compact_tree(v, tri)))
        cache.append((A, T, meshes))
    # Nearby collar vertices (including folded copies) share the same offset.
    D = cKDTree(orig).sparse_distance_matrix(
        cKDTree(orig), 0.021, output_type="coo_matrix"
    )
    G = coo_matrix(
        (np.exp(-((D.data / 0.010) ** 2)), (D.row, D.col)), shape=D.shape
    ).tocsr()
    history = []
    for it in range(56):
        total = 0
        field = np.zeros_like(P)
        mass = np.zeros(len(P))
        for A, T, meshes in cache:
            q = (A @ P[..., None])[:, :, 0] + T
            t = tree(q, F)
            for mesh, obj in meshes:
                h = overlaps(t, obj)
                if not len(h):
                    continue
                total += len(h)
                hit = np.unique(F[h[:, 0]])
                cp, dd, k = trimesh.proximity.closest_point(mesh, q[hit])
                normals = mesh.face_normals[k]
                signed = ((q[hit] - cp) * normals).sum(1)
                delta = normals * np.clip(0.0015 - signed, 0.00015, 0.0045)[:, None]
                step = np.linalg.solve(A[hit], delta[:, :, None])[:, :, 0]
                field[hit] += step
                mass[hit] += 1
        history.append(total)
        if not total:
            break
        delta = (G @ field) / np.maximum((G @ mass)[:, None], 1e-8)
        influence = np.clip((G @ (mass > 0).astype(float)) / 0.75, 0, 1)
        P += 0.86 * delta * influence[:, None]
    print(
        tag,
        "swept contacts",
        history,
        "largest adjustment mm",
        np.linalg.norm(P - orig, axis=1).max() * 1000,
        flush=True,
    )
    a = primitive(r.g, "MaxShirt")["attributes"]

    # Carry the local geometric normal around with the fitted surface.
    def normals(v):
        t = v[F]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        o = np.zeros_like(v)
        for i in range(3):
            np.add.at(o, F[:, i], n)
        return unit(o)

    n = r.g.get(a["NORMAL"])
    n[ids] = normals(P)
    bad = np.linalg.norm(n[ids], axis=1) < 0.3
    n[ids[bad]] = r.g.get(a["NORMAL"])[ids[bad]]
    rv[ids] = P
    r.g.put(a["POSITION"], rv)
    r.g.put(a["NORMAL"], n)
    r.g.save(fn)
    Path("audit/" + tag + "_motion_fit.json").write_text(
        json.dumps(
            dict(
                contact_pairs_by_iteration=history,
                max_delta_mm=float(np.linalg.norm(P - orig, axis=1).max() * 1000),
            ),
            indent=1,
        )
    )


if __name__ == "__main__":
    fit(sys.argv[1])
