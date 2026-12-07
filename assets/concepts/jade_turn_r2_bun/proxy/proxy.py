#!/usr/bin/env python3
"""Jade bun + two pencils: 3D proxy (v3, 2026-12-06/07). Fixes ONE 3D pencil layout and paints guides for every view.
- Head: work/jade_r15/build/r34x1.glb (Body mesh = skull/skin; used for the head silhouette in the guides).
- Cameras: cams.py (solved r2 turnaround cameras of r34x1, padded 1024x1280 frame of the bun images).
- Bun: ellipsoid. Centre and radii fitted to the v2 bun as drawn in profile_l, profile_r (side extent) and back (width).
- Pencils: fitted to the APPROVED v2 front and back views (caps, image angles, back crossing and tips) = the pinned views.
  Depth (which front/back cannot see) is set by Jade's 23:55 note: the pencils go in LOW at the bun BASE, where the bun
  meets the head, crossing inside the lower bun next to the skull; pink tilts slightly forward, blue slightly back.
usage: proxy.py  -> proxy.json, proxy.glb, guides/VIEW_guide.png (+ VIEW_over.jpg overlay on the v2 image)"""
import json, os, sys, numpy as np, trimesh
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, HERE); import cams
V2 = ROOT + "/assets/concepts/jade_turn_r2_bun/v2a"
VIEWS = ["head_front", "head_high_front", "head_q34_l", "head_q34_r", "head_profile_l", "head_profile_r", "head_back"]
C = {v: cams.cam(v) for v in VIEWS}
px = lambda v: C[v].S / C[v].res        # metres per pixel in view v
# ---------------- measured on the v2 images (hand-read gridded crops + work/jade_bun/v2/measure.py), padded frame px
OBS = {
 "bun_c": {"head_profile_l": (848, 512), "head_profile_r": (250, 500), "head_back": (521, 498)},
 "bun_extent_px": {"back_w": 338, "back_h": 295, "profile_h": 278, "profile_l_x": (736, 957), "profile_r_x": (139, 361)},
 "caps": {"head_front": {"pink": (313, 210), "blue": (709, 211)}, "head_back": {"pink": (761, 232), "blue": (276, 232)}},
 "back_cross": (517, 512),
 "back_tips": {"pink": (347, 665), "blue": (702, 677)},
}
def bun():
    def r(p): return np.concatenate([C[v].project(p)[0][0] - np.array(o) for v, o in OBS["bun_c"].items()])
    B = least_squares(r, [0, 1.52, -0.12]).x
    e = OBS["bun_extent_px"]; pl = px("head_profile_l")
    R = np.array([e["back_w"] / 2 * px("head_back"), (e["back_h"] * px("head_back") + e["profile_h"] * pl) / 4,
                  0.5 * (np.diff(e["profile_l_x"])[0] * pl + np.diff(e["profile_r_x"])[0] * px("head_profile_r")) / 2 + 0.01])
    return B, R   # z radius: half the visible side width plus ~1 cm hidden against the skull
B, RB = bun()
def unit(az, el):   # el: angle from vertical; az: direction of the lean (0 = to her left / +x, 90 = forward / +z)
    return np.array([np.sin(el) * np.cos(az), np.cos(el), np.sin(el) * np.sin(az)])
# cross point depth: inside the bun next to the skull (Jade: inserted near the base where the bun meets the head)
XZ = B[2] + 0.55 * RB[2]
PLEN = 0.20   # pencil length: a ~17 cm pencil at the model's ~1.17x head scale (the v2 back drew longer tips; canon: tips down/hidden)
TILT = np.radians(10)   # pink leans 10 deg forward of the pure left-right plane, blue 10 deg back (v2 rule, narrow X in profile)
def pencils(p):
    xx, xy, elp, elb, ap, ab = p; L = PLEN
    X = np.array([xx, xy, XZ])
    dp = unit(np.pi - TILT, elp)       # pink: up and out to HER RIGHT (-x), a little forward
    db = unit(TILT, elb)               # blue: up and out to HER LEFT (+x), a little back  (az>0 is +z: flip sign)
    db[2] = -db[2]
    return X, dp, db, ap, ab, L
def resid(p):
    X, dp, db, ap, ab, L = pencils(p); r = []
    for v, d in OBS["caps"].items():
        r += list(C[v].project(X + dp * ap)[0][0] - d["pink"]); r += list(C[v].project(X + db * ab)[0][0] - d["blue"])
    r += list((C["head_back"].project(X)[0][0] - OBS["back_cross"]) * 0.7)
    r += [(ap - ab) * 3000]     # same pencil length above the crossing for both (one symmetrical X)
    return np.array(r)
sol = least_squares(resid, [0, B[1] - 0.01, 0.7, 0.7, 0.13, 0.13])
X, dp, db, ap, ab, L = pencils(sol.x)
P = {"pink": dict(cap=X + dp * ap, tip=X - dp * (L - ap), dir=dp), "blue": dict(cap=X + db * ab, tip=X - db * (L - ab), dir=db)}
RAD = 0.0042   # pencil radius (7 mm real at the model's ~1.17x head scale ~ 8.4 mm)
# ---------------- head mesh (skull) for depth/occlusion and silhouettes
S = trimesh.load(ROOT + "/work/jade_r15/build/r34x1.glb")
body = S.geometry["Body"]; hair = S.geometry["JadeHair"]
from scipy.spatial import cKDTree
_KT = cKDTree(body.vertices)
def inside_head(p):   # signed distance (m) to the skin/skull: nearest Body vertex, sign from its vertex normal (<0 = inside the head)
    d, i = _KT.query(p); return round(float(np.dot(p - body.vertices[i], body.vertex_normals[i])), 4), round(float(d), 4)
H0 = body.vertices[:, 1]
def head_points():
    hv = body.vertices[body.vertices[:, 1] > 1.30]
    hh = hair.vertices[(hair.vertices[:, 1] > 1.43)]   # only the dome (the r34x1 hair is long; the bun hairstyle sweeps it all up)
    return np.vstack([hv, hh])
HP = head_points()
def ell_pts(n=60):
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, np.pi, n // 2))
    return B + np.stack([np.cos(u) * np.sin(w) * RB[0], np.cos(w) * RB[1], np.sin(u) * np.sin(w) * RB[2]], -1).reshape(-1, 3)
EP = ell_pts(120)
def cyl(a, b, n=40, k=10):
    t = np.linspace(0, 1, n)[:, None]; d = b - a; d = d / np.linalg.norm(d)
    o1 = np.cross(d, [0, 0, 1.0]); o1 /= np.linalg.norm(o1); o2 = np.cross(d, o1)
    ang = np.linspace(0, 2 * np.pi, k, endpoint=False)
    ring = (np.cos(ang)[:, None] * o1 + np.sin(ang)[:, None] * o2) * RAD
    return (a + t * (b - a))[:, None, :] + ring[None]
def zbuf_draw(v, out_png, base=None):
    c = C[v]; W, Hh = 1024, 1280
    Z = np.full((Hh, W), -1e9); lab = np.zeros((Hh, W), np.uint8)   # 1 head 2 bun 3 pink shaft 4 blue shaft 5 pink cap 6 blue cap 7 tips
    def splat(pts, l, r=2):
        uv, z = c.project(pts.reshape(-1, 3))
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                u = np.round(uv[:, 0]).astype(int) + dx; w = np.round(uv[:, 1]).astype(int) + dy
                ok = (u >= 0) & (u < W) & (w >= 0) & (w < Hh)
                u, w, zz = u[ok], w[ok], z[ok]
                o = np.argsort(zz); u, w, zz = u[o], w[o], zz[o]     # later (nearer) wins
                m = zz > Z[w, u]; Z[w[m], u[m]] = zz[m]; lab[w[m], u[m]] = l
    splat(HP, 1, 2); splat(EP, 2, 3)
    for name, l, lc in (("pink", 3, 5), ("blue", 4, 6)):
        p = P[name]; d = p["dir"]
        splat(cyl(p["tip"] + d * 0.018, p["cap"] - d * 0.012), l, 1)
        splat(cyl(p["cap"] - d * 0.012, p["cap"], 12), lc, 1)
        splat(cyl(p["tip"], p["tip"] + d * 0.018, 12), 7, 1)
    col = np.array([[214, 214, 214], [150, 150, 150], [40, 40, 40], [235, 190, 40], [235, 190, 40], [255, 120, 150], [60, 140, 255], [90, 90, 90]], np.uint8)
    img = col[lab]
    # pencil identity stripe: pink-eraser shaft gets a pink centre line, blue-eraser shaft a blue one
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for name, rgb in (("pink", (255, 120, 150)), ("blue", (60, 140, 255))):
        p = P[name]; a = c.project(p["tip"])[0][0]; b = c.project(p["cap"])[0][0]
    # bun outline (projected ellipsoid silhouette) as a red line
    bl = (lab == 2) | (lab >= 3); m = (lab == 2)
    from scipy import ndimage
    full = ndimage.binary_fill_holes(m | (ndimage.binary_dilation(m, iterations=3) & (lab >= 3)))
    edge = m & ~ndimage.binary_erosion(m, iterations=2)
    a = np.asarray(im).copy(); a[edge] = (220, 30, 30); im = Image.fromarray(a)
    im.save(out_png)
    if base:
        b0 = Image.open(base).convert("RGB"); g = Image.fromarray(np.where((lab >= 3)[..., None], img, np.asarray(b0)).astype(np.uint8))
        a = np.asarray(g).copy(); a[edge] = (255, 0, 0); Image.blend(b0, Image.fromarray(a), 0.7).save(out_png.replace("_guide.png", "_over.jpg"), quality=88)
    return lab
SHIFT = {"head_q34_l": [205, -27], "head_q34_r": [-199, -15]}   # painted bun centre - projected 3D bun centre (hand-read gridded crops)
def report():
    out = {"_doc": __doc__, "units": "metres, glTF/Godot frame of r34x1: +x her left, +y up, +z forward (face)",
           "bun": {"centre": B.round(4).tolist(), "radii_xyz": RB.round(4).tolist()},
           "cross_point": X.round(4).tolist(), "pencil_length": round(float(L), 4), "pencil_radius": RAD,
           "pencils": {k: {"cap": v["cap"].round(4).tolist(), "tip": v["tip"].round(4).tolist(), "dir": v["dir"].round(4).tolist(),
                           "deg_from_vertical": round(float(np.degrees(np.arccos(v["dir"][1]))), 1)} for k, v in P.items()},
           "spread_deg": round(float(np.degrees(np.arccos(np.dot(dp, db)))), 1),
           "fit_rms_px": round(float(np.sqrt(np.mean(resid(sol.x)[:-1] ** 2))), 1),
           "skull_clearance_min_m": {k: min(inside_head(v["tip"] + v["dir"] * t)[0] for t in np.linspace(0, L, 40)) for k, v in P.items()},
           "view_shift_px": SHIFT, "_shift_doc": "The v2 3/4 drawings place the bun ~200 px further behind the head than a single 3D bun can be under the solved 3/4 cameras (they draw it as if from ~45-50 deg). Jade asked to keep each drawn bun, so the 3/4 guides move bun+pencils TOGETHER by this 2D shift: the pencils keep the same relation to the bun as in 3D. Not a 3D property; the 3D model follows front/back/profiles.",
           "views": {}}
    for v in VIEWS:
        c = C[v]; j = {}
        for k, p in P.items():
            j[k] = {"cap_px": c.project(p["cap"])[0][0].round(1).tolist(), "tip_px": c.project(p["tip"])[0][0].round(1).tolist()}
        j["cross_px"] = c.project(X)[0][0].round(1).tolist(); j["bun_centre_px"] = c.project(B)[0][0].round(1).tolist()
        sh = np.array(SHIFT.get(v, [0, 0]))
        for kk in ("pink", "blue"):
            for q in ("cap_px", "tip_px"): j[kk][q] = (np.array(j[kk][q]) + sh).round(1).tolist()
        j["cross_px"] = (np.array(j["cross_px"]) + sh).round(1).tolist(); j["bun_centre_px"] = (np.array(j["bun_centre_px"]) + sh).round(1).tolist()
        out["views"][v] = j
    return out
if __name__ == "__main__":
    os.makedirs(HERE + "/guides", exist_ok=True)
    r = report(); json.dump(r, open(HERE + "/proxy.json", "w"), indent=1)
    sc = trimesh.Scene()
    sc.add_geometry(trimesh.creation.icosphere(4).apply_scale(RB).apply_translation(B), geom_name="bun")
    for k, p in P.items():
        cy = trimesh.creation.cylinder(RAD, segment=[p["tip"], p["cap"]]); cy.visual.face_colors = (255, 120, 150, 255) if k == "pink" else (60, 140, 255, 255)
        sc.add_geometry(cy, geom_name="pencil_" + k)
    sc.export(HERE + "/proxy.glb")
    print(json.dumps({k: r[k] for k in ("bun", "cross_point", "pencil_length", "pencils", "spread_deg", "fit_rms_px", "skull_clearance_min_m")}, indent=1))
