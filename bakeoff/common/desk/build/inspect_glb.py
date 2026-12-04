"""Print node/mesh/material/morph/skin/alpha summary of a glb. Usage: python -I inspect_glb.py file.glb"""
import json, struct, sys
for path in sys.argv[1:]:
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n])
    print("==", path, f"{len(b)/1e6:.1f} MB")
    print(" nodes:", [x.get("name") for x in g["nodes"]])
    for m in g["meshes"]:
        tn = m.get("extras", {}).get("targetNames")
        print(" mesh", m["name"], "prims", len(m["primitives"]), "morphs", tn)
    for m in g["materials"]:
        print(" mat", m["name"], m.get("alphaMode", "OPAQUE"), "double" if m.get("doubleSided") else "")
    for s in g.get("skins", []):
        print(" skin joints:", [g["nodes"][j]["name"] for j in s["joints"]])
    print(" images:", [(i.get("name"), i.get("mimeType")) for i in g.get("images", [])])
