"""Distinguish strictly interior leaf crossings from shared vertices and seam-edge contacts."""

import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from contacts import Rig, poses, overlaps
from check_fit import compact_tree

result = {}
for tag in ["am90", "am90g"]:
    r = Rig("build/" + tag + ".glb", meshes=["MaxShirt"])
    f = r.M["MaxShirt"]["F"]
    d = json.loads(Path("audit/" + tag + "_pieces.json").read_text())
    for pose in ["standing", "D_hold"]:
        v = r.skin("MaxShirt", poses()[pose])
        row = {}
        for side in [-1, 1]:
            stand = f[slice(*d["stand" + str(side)])]
            leaf = f[slice(*d["leaf" + str(side)])]
            T = compact_tree(v, leaf)
            row["stand_leaf_" + str(side)] = len(overlaps(compact_tree(v, stand), T))
            h = overlaps(T, T)
            h = h[h[:, 0] < h[:, 1]]
            close = np.linalg.norm(
                v[leaf[h[:, 0]]][:, :, None] - v[leaf[h[:, 1]]][:, None, :], axis=-1
            ).min((1, 2))
            interior = []
            for i, j in h[close > 0.0001]:
                p, q = v[leaf[[i, j]]] * 1000
                A = np.zeros((5, 7))
                A[:3, :3] = p.T
                A[:3, 3:6] = -q.T
                A[3, :3] = 1
                A[4, 3:6] = 1
                B = np.c_[-np.eye(6), np.ones(6)]
                sol = linprog(
                    [0] * 6 + [-1],
                    A_ub=B,
                    b_ub=np.zeros(6),
                    A_eq=A,
                    b_eq=[0, 0, 0, 1, 1],
                    bounds=(0, None),
                )
                if sol.success and sol.x[-1] > 0.0001:
                    interior.append([int(i), int(j)])
            row["leaf_self_" + str(side)] = interior
        result[tag + " " + pose] = row
Path("audit/internal_leaf.json").write_text(json.dumps(result, indent=1))
for k, v in result.items():
    print(k, {a: len(b) if isinstance(b, list) else b for a, b in v.items()})
