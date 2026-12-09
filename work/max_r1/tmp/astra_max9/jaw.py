"""Check the actual facial blend shapes against the collar in the standing and D holds."""

import json
from pathlib import Path
import numpy as np
from contacts import Rig, poses, overlaps
from check_fit import compact_tree


def test(tag):
    r = Rig("build/" + tag + ".glb", meshes=["Body", "MaxShirt"])
    m = r.M["Body"]
    mesh = next(me for me in r.g.J["meshes"] if me["name"] == "Body")
    pr = mesh["primitives"][0]
    names = mesh["extras"]["targetNames"]
    parts = json.loads(Path("audit/" + tag + "_pieces.json").read_text())
    f = r.M["MaxShirt"]["F"]
    f = np.vstack(
        [f[a:b] for k, (a, b) in parts.items() if k.startswith(("leaf", "stand"))]
    )
    shots = json.load(open("../collab_clothes/neck_fable/audit/scored_xmn20.json"))
    expr = {
        s["name"]: s["shapes"]
        for s in shots
        if any(w in s["name"] for w in ["sing", "smile"])
    }
    expr["full_jaw_open"] = {"u_mouth-open": 1.0}
    neutral = m["P"].copy()
    out = {}
    for exprname, sh in expr.items():
        delta = neutral * 0
        for n, k in sh.items():
            if n in names:
                i = pr["targets"][names.index(n)].get("POSITION")
                if i is None:
                    continue
                ac = r.g.J["accessors"][i]
                sparse = ac.get("sparse")
                if "bufferView" in ac:
                    delta += k * r.g.get(i)
                if sparse:
                    index = sparse["indices"]
                    value = sparse["values"]
                    count = sparse["count"]
                    vi = r.g.J["bufferViews"][index["bufferView"]]
                    vv = r.g.J["bufferViews"][value["bufferView"]]
                    dtype = {5121: "u1", 5123: "<u2", 5125: "<u4"}[
                        index["componentType"]
                    ]
                    ids = np.frombuffer(
                        r.g.bin,
                        dtype,
                        count,
                        vi.get("byteOffset", 0) + index.get("byteOffset", 0),
                    )
                    d = np.frombuffer(
                        r.g.bin,
                        "<f4",
                        count * 3,
                        vv.get("byteOffset", 0) + value.get("byteOffset", 0),
                    ).reshape(-1, 3)
                    delta[ids] += k * d
        for base in ["standing", "D_hold"]:
            pose = poses()[base]
            collar = compact_tree(r.skin("MaxShirt", pose), f)
            counts = []
            for t in np.linspace(0, 1, 9):
                m["P"] = neutral + t * delta
                counts.append(
                    len(overlaps(collar, compact_tree(r.skin("Body", pose), m["F"])))
                )
            out[base + " " + exprname] = counts
    Path("audit/" + tag + "_jaw.json").write_text(json.dumps(out, indent=1))
    assert not any(max(c) for c in out.values()), out


if __name__ == "__main__":
    for tag in ["am90", "am90g"]:
        test(tag)
