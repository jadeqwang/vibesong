"""Prove all non-garment mesh and animation payloads survive both shirt export and eye merge."""

import hashlib, json, sys
from pathlib import Path
import numpy as np
from ab_build import GLB, primitive
from ab_fabric import image_ref


def image(g, i):
    v = g.J["bufferViews"][i["bufferView"]]
    start = v.get("byteOffset", 0)
    return bytes(g.bin[start : start + v["byteLength"]])


def prove(src, result, release=None):
    b = GLB(src)
    n = GLB(result)
    names = lambda g: [m["name"] for m in g.J["meshes"]]
    assert names(b) == names(n)
    aa = {}
    cloth = primitive(b, "MaxShirt")
    body = primitive(b, "MaxBody")["attributes"]["POSITION"]
    skip = set(cloth["attributes"].values()) | {cloth["indices"], body}
    for k, a in enumerate(b.J["accessors"]):
        if k not in skip:
            assert a == n.J["accessors"][k], k
    _, offset = b._loc(body)
    end = offset + b.get(body).nbytes
    assert b.bin[:offset] == n.bin[:offset] and b.bin[end:] == n.bin[end : len(b.bin)]
    assert b.J["bufferViews"] == n.J["bufferViews"][: len(b.J["bufferViews"])]
    assert all(
        b.J.get(k) == n.J.get(k)
        for k in ["skins", "nodes", "meshes", "animations", "scenes"]
    )
    for i, im in enumerate(b.J["images"]):
        assert im == n.J["images"][i] and image(b, im) == image(n, im)
    for i, mat in enumerate(b.J["materials"]):
        if i != cloth["material"]:
            assert mat == n.J["materials"][i]
    dif = b.get(body) != n.get(body)
    n_covered = int(np.any(dif, axis=1).sum())
    verified = {}
    if release:
        canonical = GLB(release)
        cp = primitive(canonical, "MaxShirt")
        merged = primitive(n, "MaxShirt")
        for key in cp["attributes"]:
            assert np.array_equal(
                canonical.get(cp["attributes"][key]), n.get(merged["attributes"][key])
            )
        assert np.array_equal(canonical.get(cp["indices"]), n.get(merged["indices"]))
        assert image(canonical, image_ref(canonical, "MaxShirt")) == image(
            n, image_ref(n, "MaxShirt")
        )
        p = primitive(canonical, "MaxBody")["attributes"]["POSITION"]
        assert np.array_equal(canonical.get(p)[dif.any(1)], n.get(body)[dif.any(1)])
        verified = dict(matches_release_shirt_mesh_atlas_and_skin_delta=True)
    return dict(
        **verified,
        input=str(src),
        output=str(result),
        unmodified_accessors=len(b.J["accessors"]) - len(skip),
        unmodified_original_images=len(b.J["images"]),
        changed_covered_MaxBody_vertices=n_covered,
        identical_animation_tracks=sum(
            len(a["channels"]) for a in n.J.get("animations", [])
        ),
        added_shirt_image=len(n.J["images"]) - len(b.J["images"]),
    )


if __name__ == "__main__":
    print(json.dumps(prove(*sys.argv[1:]), indent=1))
