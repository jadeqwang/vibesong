"""Separate the exposed sleeve, bodice, roll and narrow binding for triangle tests."""

import sys, json
from pathlib import Path
import numpy as np
from contacts import tree, overlaps, Rig
from sweep import transitions


def check(tag, pat, steps):
    r = Rig(
        "build/" + tag + ".glb",
        meshes=["MaxShirt", "MaxBody", "MaxNeckTop", "Body", "GuitarStrap"],
    )
    f = r.M["MaxShirt"]["F"]
    z = np.load(pat)
    gr = z["groups"]
    pan = z["panels"]
    S = f[(gr == 1) & (pan == 1)]
    B = f[(gr == 0) | ((gr == 1) & (pan == 0))]
    C = f[gr == 2]
    H = f[gr == 4]
    out = {}
    for name, pose in transitions(steps).items():
        M = r.mats(pose)
        v = r.skin("MaxShirt", pose, M)

        def mesh(m):
            return tree(r.skin(m, pose, M), r.M[m]["F"])

        shirt = tree(v, f)
        row = {
            m: len(overlaps(shirt, mesh(m))) for m in ["MaxBody", "MaxNeckTop", "Body"]
        }
        if name == "D_hold" and "GuitarStrap" in r.M:
            row["strap"] = len(overlaps(shirt, mesh("GuitarStrap")))
        for group, a, b in [
            ("bodice_sleeve", S, B),
            ("bodice_roll", B, C),
            ("bodice_binding", B, H),
            ("sleeve_roll", S, C),
            ("sleeve_binding", S, H),
            ("roll_binding", C, H),
        ]:
            h = overlaps(tree(v, a), tree(v, b))
            if len(h):
                near = np.linalg.norm(
                    v[a[h[:, 0]]][:, :, None] - v[b[h[:, 1]]][:, None, :], axis=-1
                ).min((1, 2))
                h = h[near > 0.0001]
            row[group] = len(h)
        out[name] = row
    Path("audit/" + tag + "_allcontacts.json").write_text(json.dumps(out, indent=1))
    print(
        tag,
        len(out),
        {
            k: (
                sum(v.get(k, 0) > 0 for v in out.values()),
                max(v.get(k, 0) for v in out.values()),
            )
            for k in set().union(*out.values())
        },
        flush=True,
    )
    assert len(out) == 1 + 9 * steps, (tag, len(out))
    failed = [
        (pose, part, count)
        for pose, row in out.items()
        for part, count in row.items()
        if count
    ]
    if failed:
        raise ValueError(f"{tag}: {len(failed)} nonzero checks, first {failed[:3]}")


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2], int(sys.argv[3]))
