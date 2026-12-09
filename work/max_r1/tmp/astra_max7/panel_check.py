"""Count intersections within each visible cloth panel; skip shared sewn vertices."""

import json, sys
from pathlib import Path
import numpy as np
from contacts import Rig, tree, overlaps
from sweep import transitions


def check(tag, steps):
    rig = Rig("build/" + tag + ".glb", meshes=["MaxShirt"])
    faces = rig.M["MaxShirt"]["F"]
    if tag in ["am60", "om42a"]:
        from shirtparts import load

        _, _, _, labels = load("../astra_max5/build/om42a.glb")
        ref = rig.skin("MaxShirt", transitions(steps)["standing"])
        k = labels[faces[:, 0]]
        groups = {
            "body": np.isin(k, [0, 1, 2]),
            "sleeve": np.isin(k, [3, 4, 5, 6]),
            "roll": np.isin(k, [13, 14]),
        }
    else:
        pattern = np.load("tmp/" + tag + "_pattern.npz")
        g = pattern["groups"]
        p = pattern["panels"]
        ref = pattern["points"]
        groups = {
            "body": (g == 0) | ((g == 1) & (p == 0)),
            "sleeve": (g == 1) & (p == 1),
            "roll": g == 2,
            "binding": g == 4,
        }
    out = {}
    for name, pose in transitions(steps).items():
        v = rig.skin("MaxShirt", pose)
        row = {}
        for part, mask in groups.items():
            clusters = [mask]
            count = 0
            for c in clusters:
                f = faces[c]
                obj = tree(v, f)
                h = overlaps(obj, obj)
                assert len(h) < 100000
                h = h[h[:, 0] < h[:, 1]]
                near = np.linalg.norm(
                    v[f[h[:, 0]]][:, :, None] - v[f[h[:, 1]]][:, None, :], axis=-1
                ).min((1, 2))
                count += int(np.sum(near > 0.0001))
            row[part] = count
        out[name] = row
    Path("audit/" + tag + "_panel_contacts.json").write_text(json.dumps(out, indent=1))
    print(tag, {k: max(r[k] for r in out.values()) for k in groups})
    if tag in ["am70", "am70g"]:
        assert all(not any(row.values()) for row in out.values()), tag


if __name__ == "__main__":
    check(sys.argv[1], int(sys.argv[2]))
