"""Fail if any original non-shirt bytes, skinning, sleeve panels or guitar tracks changed."""

import json, sys
from pathlib import Path
import numpy as np
from ab_build import primitive, GLB
from ab_fabric import image_ref
from proof_assets import image


def check(s):
    before = GLB("build/eyes_am70" + s + ".glb")
    after = GLB("build/am90" + s + ".glb")
    pr = primitive(before, "MaxShirt")
    skip = {pr["indices"], *pr["attributes"].values()}
    assert before.bin == after.bin[: len(before.bin)]
    assert (
        before.J["bufferViews"]
        == after.J["bufferViews"][: len(before.J["bufferViews"])]
    )
    for k in ["materials", "textures", "skins", "nodes", "scenes", "animations"]:
        assert before.J.get(k) == after.J.get(k)
    import copy

    meshes = copy.deepcopy(after.J["meshes"])
    if s:
        shirt = next(m for m in meshes if m["name"] == "MaxShirt")
        proxy = shirt["extras"].pop("vibesongHoldSurface")
        if not shirt["extras"]:
            del shirt["extras"]
        assert np.array_equal(after.get(proxy["indices"]), before.get(pr["indices"]))
        for k, i in proxy["attributes"].items():
            assert np.array_equal(after.get(i), before.get(pr["attributes"][k]))
    assert meshes == before.J["meshes"]
    for n, a in enumerate(before.J["accessors"]):
        if n not in skip:
            assert a == after.J["accessors"][n]
    for n, im in enumerate(before.J["images"]):
        if im != image_ref(before, "MaxShirt"):
            assert im == after.J["images"][n] and image(before, im) == image(after, im)
    for k, i in pr["attributes"].items():
        x = before.get(i)
        assert np.array_equal(x, after.get(i)[: len(x)]), k
    group = np.load("../astra_max7/tmp/am70" + s + "_pattern.npz")["groups"]
    f = before.get(pr["indices"]).reshape(-1, 3)
    kept = f[group != 3]
    new = after.get(pr["indices"]).reshape(-1, 3)
    assert np.array_equal(new[: len(kept)], kept)
    return dict(
        unmodified_original_vertices=len(x),
        retained_shirt_triangles=len(kept),
        new_shirt_triangles=len(new) - len(kept),
        total_triangles=len(new),
        nonshirt_accessors=len(before.J["accessors"]) - len(skip),
        unchanged_animation_channels=sum(
            len(a["channels"]) for a in before.J.get("animations", [])
        ),
        original_payload_bytes_verified=len(before.bin),
    )


for s in ["", "g"]:
    dest = Path("audit/am90" + s + "_proof.json")
    dest.write_text(json.dumps(check(s), indent=1))
