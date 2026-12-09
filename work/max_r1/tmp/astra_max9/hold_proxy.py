"""Store the approved skinned physics surface by referencing the original GLB buffer views."""

import copy, json, sys
from pathlib import Path
from ab_build import GLB, primitive


def embed(source, result):
    start = GLB(source)
    g = GLB(result)
    before = primitive(start, "MaxShirt")

    def original(ai):
        ac = copy.deepcopy(start.J["accessors"][ai])
        i = len(g.J["accessors"])
        g.J["accessors"].append(ac)
        assert (
            start.J["bufferViews"][ac["bufferView"]]
            == g.J["bufferViews"][ac["bufferView"]]
        )
        assert (start.get(ai) == g.get(i)).all()
        return i

    proxy = {
        "attributes": {
            k: original(v)
            for k, v in before["attributes"].items()
            if k in ["POSITION", "JOINTS_0", "WEIGHTS_0"]
        },
        "indices": original(before["indices"]),
    }
    mesh = next(m for m in g.J["meshes"] if m["name"] == "MaxShirt")
    mesh.setdefault("extras", {})["vibesongHoldSurface"] = proxy
    g.save(result)


def extract(source, result):
    g = GLB(source)
    mesh = next(m for m in g.J["meshes"] if m["name"] == "MaxShirt")
    pr = mesh["primitives"][0]
    proxy = mesh["extras"]["vibesongHoldSurface"]
    # The solver uses an untextured, skinned triangle surface. The original
    # position, joint and weight buffers are all embedded in the guitar GLB.
    pr.clear()
    pr.update(copy.deepcopy(proxy))
    g.save(result)


if __name__ == "__main__":
    {"embed": embed, "extract": extract}[sys.argv[1]](*sys.argv[2:])
