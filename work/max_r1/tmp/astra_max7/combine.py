"""Apply the round-seven shirt to an om42a- or am60-compatible GLB, including a new-eye build."""

import argparse, copy, hashlib, json, os, sys, tempfile
from pathlib import Path
import numpy as np
from ab_build import GLB, primitive
from ab_fabric import image_ref
from sleeve_cut import replace


def blend(target, dest):
    target, dest = map(Path, (target, dest))
    if target.resolve() == dest.resolve():
        raise ValueError("Choose a separate output GLB.")
    T = GLB(target)
    guitar = any(m["name"] == "GuitarStrap" for m in T.J["meshes"])
    root = Path(__file__).resolve().parent
    B = GLB(root.parent / "astra_max5/build" / ("am60.glb" if guitar else "om42a.glb"))
    N = GLB(root / "build" / ("am70g.glb" if guitar else "am70.glb"))

    def bones(g):
        skin = g.J["skins"][0]
        return [g.J["nodes"][j]["name"] for j in skin["joints"]], g.get(
            skin["inverseBindMatrices"]
        )

    names, ib = bones(T)
    bn, bi = bones(B)
    if names != bn or not np.array_equal(ib, bi):
        raise ValueError("The input has a different bind skeleton.")
    bp, tp, np_ = [primitive(g, "MaxShirt") for g in (B, T, N)]
    for k in [*bp["attributes"], "indices"]:

        def accessor(pr):
            return pr["indices"] if k == "indices" else pr["attributes"][k]

        if not np.array_equal(T.get(accessor(tp)), B.get(accessor(bp))):
            raise ValueError(f"The input shirt has a conflicting {k} edit.")
        replace(T, accessor(tp), N.get(accessor(np_)))

    def body_pos(g):
        return primitive(g, "MaxBody")["attributes"]["POSITION"]

    b, n, t = [g.get(body_pos(g)) for g in (B, N, T)]
    changed = (b != n).any(1)
    if t.shape != b.shape or not np.array_equal(t[changed], b[changed]):
        raise ValueError("The covered skin has a conflicting position edit.")
    t[changed] = n[changed]
    T.put(body_pos(T), t)
    # Preserve every old texture reference, including the shared jeans texture.
    # Give only the target shirt material the new garment atlas.
    ref = T.J["materials"][tp["material"]]["pbrMetallicRoughness"]["baseColorTexture"]
    tx = copy.deepcopy(T.J["textures"][ref["index"]])
    im = copy.deepcopy(image_ref(N, "MaxShirt"))
    v = N.J["bufferViews"][im["bufferView"]]
    a = v.get("byteOffset", 0)
    buf = N.bin[a : a + v["byteLength"]]
    T.bin.extend(b"\x00" * (-len(T.bin) % 4))
    start = len(T.bin)
    T.bin.extend(buf)
    T.bin.extend(b"\x00" * (-len(T.bin) % 4))
    im["bufferView"] = len(T.J["bufferViews"])
    T.J["bufferViews"].append(dict(buffer=0, byteOffset=start, byteLength=len(buf)))
    tx["source"] = len(T.J["images"])
    T.J["images"].append(im)
    ref["index"] = len(T.J["textures"])
    T.J["textures"].append(tx)
    T.J["buffers"][0]["byteLength"] = len(T.bin)
    with tempfile.NamedTemporaryFile(
        dir=dest.parent, suffix=".glb", delete=False
    ) as out:
        tmp = Path(out.name)
    try:
        T.save(tmp)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eyes_or_start")
    parser.add_argument("output")
    args = parser.parse_args()
    blend(args.eyes_or_start, args.output)
