"""Exact triangle contacts for the released garment, including head turns in the D hold."""

import sys, json
from pathlib import Path
import numpy as np
from contacts import overlaps, tree, Rig, poses
from sweep import transitions
from scipy.spatial import cKDTree
import trimesh


def compact_tree(p, f):
    ids, inv = np.unique(f, return_inverse=True)
    return tree(p[ids], inv.reshape(f.shape))


def check(tag, steps):
    r = Rig(
        "build/" + tag + ".glb",
        meshes=["MaxShirt", "MaxBody", "Body", "MaxNeckTop", "GuitarStrap"],
    )
    faces = r.M["MaxShirt"]["F"]
    ranges = json.loads(Path("audit/" + tag + "_pieces.json").read_text())
    start = min(b[0] for b in ranges.values())
    new = faces[start:]
    table = transitions(steps)
    for base in ["standing", "D_hold"]:
        for yaw in [-45, 0, 45]:
            for pitch in [-24, 0, 24]:
                for roll in [-12, 12]:
                    # Add local rotations to the actual playing/standing pose.
                    state = poses()[base].copy()
                    state["Head"] = (
                        np.array(state.get("Head", [0, 0, 0])) + [pitch, yaw, roll]
                    ).tolist()
                    table[f"{base}_head_{pitch}_{yaw}_{roll}"] = state
    out = {}
    details = {}
    coords = {}
    for name, pose in table.items():
        M = r.mats(pose)
        v = r.skin("MaxShirt", pose, M)
        cloth = compact_tree(v, new)
        row = {}
        for part in ["MaxBody", "Body", "MaxNeckTop", "GuitarStrap"]:
            if part not in r.M or part == "GuitarStrap" and name != "D_hold":
                continue
            pp = r.skin(part, pose, M)
            f = r.M[part]["F"]
            if part != "GuitarStrap":
                q = pp[f]
                b = (q.max(1) >= v[new].min((0, 1)) - 0.0001).all(1) & (
                    q.min(1) <= v[new].max((0, 1)) + 0.0001
                ).all(1)
                f = f[b]
            if not len(f):
                row[part] = 0
                continue
            h = overlaps(
                cloth if part != "GuitarStrap" else compact_tree(v, faces),
                compact_tree(pp, f),
            )
            row[part] = len(h)
            if len(h):
                ids = np.unique(h[:, 0] + (start if part != "GuitarStrap" else 0))
                details[name + " " + part] = {
                    key: int(np.sum((ids >= a) & (ids < b)))
                    for key, (a, b) in ranges.items()
                    if np.any((ids >= a) & (ids < b))
                }
                for key, (a, b) in ranges.items():
                    subset = ids[(ids >= a) & (ids < b)]
                    if len(subset):
                        coords.setdefault(key, set()).update(
                            np.unique(faces[subset]).tolist()
                        )
            if part == "GuitarStrap":
                ids = np.concatenate(
                    [
                        np.arange(a, b)
                        for key, (a, b) in ranges.items()
                        if key.startswith(("stand", "leaf"))
                    ]
                )
                collar = trimesh.Trimesh(v, faces[ids], process=False)
                pts, _ = trimesh.sample.sample_surface(collar, 25000, seed=4)
                _, dist, _ = trimesh.proximity.closest_point(
                    trimesh.Trimesh(pp, f, process=False),
                    np.vstack([pts, v[np.unique(faces[ids])]]),
                )
                row["collar_sample_mm"] = float(1000 * min(dist))
        out[name] = row
    result = dict(
        steps=steps,
        poses=out,
        contacts=details,
        vertices={k: sorted(v) for k, v in coords.items()},
    )
    Path("audit/" + tag + "_fit.json").write_text(
        json.dumps(result, separators=(",", ":"))
    )
    print(
        tag,
        len(table),
        "nonzero",
        len(details),
        list(details.items())[:8],
        "affected vertices",
        {k: len(v) for k, v in coords.items()},
        out.get("D_hold"),
        flush=True,
    )

    assert not details, f"{tag}: contacts in {len(details)} pose/mesh checks"


if __name__ == "__main__":
    check(sys.argv[1], int(sys.argv[2]))
