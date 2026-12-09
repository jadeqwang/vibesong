"""Seat each rigid button on the local direction of the finished placket."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from ab_build import primitive
from contacts import Rig, poses, overlaps
from check_fit import compact_tree
from tailoring import unit


def seat(tag, pattern=None):
    path = "build/" + tag + ".glb"
    r = Rig(path, meshes=["MaxShirt"])
    m = r.M["MaxShirt"]
    pr = primitive(r.g, "MaxShirt")
    A = pr["attributes"]
    normal = r.g.get(A["NORMAL"])
    f = m["F"]
    pose = poses()["standing"]
    M = r.mats(pose)
    v = r.skin("MaxShirt", pose)
    p = m["P"]
    j = m["J"]
    w = m["W"]
    piece = json.load(open("audit/" + (pattern or tag) + "_pieces.json"))
    cut = np.vstack([f[slice(*piece[k])] for k in ["facing1", "facing-1"]])
    xyz = v[cut]
    history = []
    for i in range(6):
        F = f[slice(*piece["button" + str(i)])]
        ids = np.unique(F)
        q = v[ids]
        center = (q.min(0) + q.max(0)) * 0.5
        near = (abs(xyz[:, :, :2] - center[:2]).min(1) < 0.009).all(1)
        faces = xyz[near]
        rays = []
        for y in np.linspace(-0.0056, 0.0056, 23):
            for x in np.linspace(-0.0056, 0.0056, 23):
                if x * x + y * y > 0.0056**2:
                    continue
                xy = center[:2] + [x, y]
                e = faces[:, 1, :2] - faces[:, 0, :2]
                h = faces[:, 2, :2] - faces[:, 0, :2]
                d = xy - faces[:, 0, :2]
                cross = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
                den = cross(e, h)
                ok = abs(den) > 1e-12
                den[~ok] = 1
                u = cross(d, h) / den
                t = cross(e, d) / den
                within = ok & (u >= 0) & (t >= 0) & (u + t <= 1)
                if within.any():
                    z = (
                        faces[:, 0, 2]
                        + u * (faces[:, 1, 2] - faces[:, 0, 2])
                        + t * (faces[:, 2, 2] - faces[:, 0, 2])
                    )
                    rays.append([x, y, max(z[within])])
        D = np.array(rays)
        xy1 = np.c_[D[:, :2], np.ones(len(D))]
        slope = np.linalg.lstsq(xy1, D[:, 2], rcond=None)[0]
        n = unit(np.r_[-slope[:2], 1])
        ax = np.cross([0, 0, 1], n)
        rot = Rotation.from_rotvec(unit(ax) * np.arccos(np.clip(n[2], -1, 1)))
        oldbase = np.r_[center[:2], q[:, 2].min()]
        pos = rot.apply(q - oldbase) + [
            center[0],
            center[1],
            slope[2] + max(D[:, 2] - xy1 @ slope) + 0.00025,
        ]
        # Common skin weights keep the disc, bores and crossed thread rigid.
        nearest = ids[np.linalg.norm(q - center, axis=1).argmin()]
        origmat = np.einsum("nj,njab->nab", w[ids], M[j[ids]])
        joint = j[nearest].copy()
        weight = w[nearest].copy()
        mat = np.einsum("j,jab->ab", weight, M[joint])
        inv = np.linalg.inv(mat[:3, :3])
        checks = []
        for trial in range(42):
            p[ids] = (pos - mat[:3, 3]) @ inv.T
            j[ids] = joint
            w[ids] = weight
            maxhits = 0
            for case in poses().values():
                P = r.skin("MaxShirt", case)
                maxhits = max(
                    maxhits, len(overlaps(compact_tree(P, F), compact_tree(P, cut)))
                )
            checks.append(maxhits)
            if not maxhits:
                break
            pos += n * 0.00022
        normal[ids] = unit(
            rot.apply(unit(np.einsum("nij,nj->ni", origmat[:, :3, :3], normal[ids])))
            @ inv.T
        )
        history.append(
            dict(button=i, tilt_deg=float(np.degrees(np.arccos(n[2]))), pairs=checks)
        )
        assert checks[-1] == 0, history
    for k, value in [
        ("POSITION", p),
        ("NORMAL", normal),
        ("JOINTS_0", j),
        ("WEIGHTS_0", w),
    ]:
        r.g.put(A[k], value)
    r.g.save(path)
    Path("audit/" + tag + "_button_fit.json").write_text(json.dumps(history, indent=1))


if __name__ == "__main__":
    seat(*sys.argv[1:])
