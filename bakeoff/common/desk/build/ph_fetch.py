"""Fetch Poly Haven assets (CC0) into bakeoff/common/desk/_dl. Usage: python -I ph_fetch.py <outdir>"""
import json, os, sys, urllib.request
out = sys.argv[1]
UA = {"User-Agent": "vibesong-desk-fetch"}
def get(url, path):
    if os.path.exists(path): return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req) as r, open(path, "wb") as f: f.write(r.read())
    print("got", path)
def files(a):
    req = urllib.request.Request(f"https://api.polyhaven.com/files/{a}", headers=UA)
    return json.load(urllib.request.urlopen(req))
# model: gltf 2k with includes
for a in ["book_encyclopedia_set_01"]:
    g = files(a)["gltf"]["2k"]["gltf"]
    d = os.path.join(out, a)
    get(g["url"], os.path.join(d, os.path.basename(g["url"])))
    for rel, inc in g.get("include", {}).items(): get(inc["url"], os.path.join(d, rel))
# textures
for a, maps in [("rough_linen", ["Diffuse", "nor_gl", "Rough"])]:
    f = files(a)
    for m in maps:
        e = f[m]["2k"]; e = e.get("jpg") or e.get("png")
        get(e["url"], os.path.join(out, a, os.path.basename(e["url"])))
