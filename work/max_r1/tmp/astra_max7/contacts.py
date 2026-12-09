"""Exact triangle crossings of the exported skin and shirt at the project ROM poses."""

import json, sys
from pathlib import Path
import numpy as np
from xmg_rig import Rig

sys.path.insert(0, str(Path("tmp/lib").resolve()))
import fcl


def tree(v, f):
    mesh = fcl.BVHModel()
    mesh.beginModel(len(v), len(f))
    mesh.addSubModel(np.ascontiguousarray(v, float), np.ascontiguousarray(f, np.int32))
    mesh.endModel()
    return fcl.CollisionObject(mesh)


def overlaps(a, b):
    result = fcl.CollisionResult()
    fcl.collide(
        a, b, fcl.CollisionRequest(num_max_contacts=100000, enable_contact=True), result
    )
    return np.array([(c.b1, c.b2) for c in result.contacts], int).reshape(-1, 2)


def poses():
    shots = json.loads(Path("../collab_clothes/audit/rom_x63.json").read_text())
    result = {s["name"].split("_y")[0]: s.get("pose", {}) for s in shots}
    result["standing"] = json.loads(
        Path("../astra_body/audit/ab2/body_cam.json").read_text()
    )[0]["pose"]
    result["D_hold"] = json.loads(
        Path("../astra_max5/build/am60_pose.json").read_text()
    )["pose"]
    return result


def check(tag):
    rig = Rig(
        "build/" + tag + ".glb",
        meshes=["MaxBody", "MaxNeckTop", "Body", "MaxShirt", "GuitarStrap"],
    )
    out = {}
    hits = {}
    for name, pose in poses().items():
        v = rig.skin("MaxShirt", pose)
        f = rig.M["MaxShirt"]["F"]
        shirt = tree(v, f)
        row = {}
        for part in ["MaxBody", "MaxNeckTop", "Body", "GuitarStrap"]:
            if part not in rig.M or part == "GuitarStrap" and name != "D_hold":
                continue
            w = rig.skin(part, pose)
            t = rig.M[part]["F"]
            h = overlaps(shirt, tree(w, t))
            row[part] = len(h)
            hits[name + "_" + part] = h
        out[name] = row
    print(json.dumps(out, indent=1))
    Path("audit/" + tag + "_rom.json").write_text(json.dumps(out, indent=1))
    np.savez("tmp/" + tag + "_hits.npz", **hits)


if __name__ == "__main__":
    check(sys.argv[1])
