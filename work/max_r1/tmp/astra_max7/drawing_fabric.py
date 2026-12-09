"""Register the approved drawn textile onto the fitted panels, including separate elbow and cuff stations."""

import json, sys, shutil
from pathlib import Path
import cv2, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from ab_build import GLB, primitive, ramp
from ab_fabric import read, write, image_ref, raster
from am_standing import art
from am_review import artg
from contacts import Rig, poses
from proj import basis, project
from sleeve_cut import replace

# Coordinates on the approved standing drawing, from shoulder crown to cuff top.
rails = {
    "front": [
        [257, 134, 136],
        [266, 130, 136],
        [280, 125, 141],
        [300, 118, 147],
        [322, 113, 151],
        [346, 106, 153],
        [366, 101, 151],
        [384, 95, 143],
        [398, 93, 141],
        [410, 91, 139],
        [420, 88, 136],
    ],
    "back": [
        [252, 1178, 1180],
        [264, 1172, 1185],
        [280, 1166, 1190],
        [300, 1161, 1195],
        [322, 1155, 1199],
        [345, 1149, 1200],
        [365, 1144, 1195],
        [385, 1138, 1189],
        [404, 1133, 1185],
        [420, 1131, 1180],
        [434, 1127, 1176],
    ],
    "side": [
        [241, 922, 925],
        [245, 908, 937],
        [254, 899, 945],
        [267, 894, 952],
        [285, 891, 956],
        [305, 892, 958],
        [330, 893, 958],
        [355, 895, 957],
        [375, 896, 955],
        [390, 897, 953],
        [405, 892, 951],
        [418, 892, 948],
    ],
    "playing": [
        [77, 81, 83],
        [87, 73, 82],
        [101, 66, 85],
        [116, 59, 88],
        [131, 53, 93],
        [145, 47, 96],
        [160, 42, 95],
        [176, 35, 91],
        [188, 30, 85],
        [193, 29, 81],
    ],
}


def rug(F, xy):
    # Per-scanline bounds of this actual posed pattern.
    q = xy[F]
    bottom = int(np.floor(q[:, :, 1].min()))
    top = int(np.ceil(q[:, :, 1].max()))
    ys = np.arange(bottom, top + 1)
    lo = []
    hi = []
    for y in ys:
        T = q[(q[:, :, 1].max(1) >= y) & (q[:, :, 1].min(1) <= y)]
        vals = []
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            use = (T[:, i, 1] > y) != (T[:, j, 1] > y)
            t = T[use]
            vals.extend(
                t[:, i, 0]
                + (y - t[:, i, 1])
                / (t[:, j, 1] - t[:, i, 1])
                * (t[:, j, 0] - t[:, i, 0])
            )
        lo.append(min(vals) if vals else np.nan)
        hi.append(max(vals) if vals else np.nan)
    ok = np.isfinite(lo)
    return ys, *[
        gaussian_filter1d(np.interp(ys, ys[ok], np.asarray(seq)[ok]), 2)
        for seq in [lo, hi]
    ]


def pick(im, x, y):
    # map_coordinates on a flat vector avoids OpenCV's 32k row limit.
    x = np.clip(x, 0, im.shape[1] - 2)
    y = np.clip(y, 0, im.shape[0] - 2)
    i = x.astype(int)
    j = y.astype(int)
    u = (x - i)[:, None]
    v = (y - j)[:, None]
    return (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (
        im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u
    ) * v


def ink(col):
    # Remove large painted shadows while keeping the reference weave, colour and elbow creases.
    chroma = col[:, 0] - col[:, 2]
    c = np.clip((chroma + 16) / 58, 0, 1)[:, None]
    std = c * np.array([208, 186, 170]) + (1 - c) * np.array([218, 223, 233])
    target = c * np.array([175, 150, 134]) + (1 - c) * np.array([180, 185, 196])
    return np.clip(
        target
        * (1 + 0.63 * np.clip((col.mean(1) / std.mean(1) - 1), -0.50, 0.15))[:, None],
        0,
        255,
    )


def draw_sleeve(P, R, dirs, V, ref, f, s, active, G, gpoints):
    draws = {
        "playing": cv2.cvtColor(
            np.asarray(artg.crop((265, 150, 765, 620))), cv2.COLOR_RGB2BGR
        )
    }
    cam = json.load(open("../astra_max5/audit/am60_match.json"))[0]

    def guitar(P):
        return np.c_[
            250 + (P[:, 0] - cam["target"][0]) * 470 / cam["ortho"],
            235 - (P[:, 1] - cam["target"][1]) * 470 / cam["ortho"],
        ]

    colors = np.zeros((len(P), 3))
    mass = np.zeros(len(P))
    for sign in [-1, 1]:
        faces = f[s & (np.sign(ref[f[:, 0], 0]) == sign)]
        sel = np.flatnonzero(np.sign(R[:, 0]) == sign)
        for view, axis in [
            ("front", [0, 0, 1]),
            ("side", [sign, 0, 0]),
            ("back", [0, 0, -1]),
        ]:
            wp = P[sel].copy()
            wpv = V.copy()
            if view == "side" and sign < 0:
                wp[:, 0] *= -1
                wpv[:, 0] *= -1
            xy = project(wp, view)
            vert = project(wpv, view)
            mY, mL, mH = rug(faces, vert)
            rd = np.asarray(rails[view], float)
            # The front and back templates are image-left sleeves. Reverse the lateral coordinate for the other side.
            x, y = xy.T
            mins = np.interp(y, mY, mL)
            maxs = np.interp(y, mY, mH)
            u = np.clip((x - mins) / np.maximum(1, maxs - mins), 0.025, 0.975)
            if (view == "front" and sign > 0) or (view == "back" and sign < 0):
                u = 1 - u
            # Lower cuff rim is excluded; the upper hem is slanted in both images.
            t = np.clip((y - mY[0]) / (mY[-1] - mY[0] - 4), 0, 1)
            sy = rd[0, 0] + (rd[-1, 0] - rd[0, 0]) * t
            left = np.interp(sy, rd[:, 0], rd[:, 1])
            right = np.interp(sy, rd[:, 0], rd[:, 2])
            # Continue a straight cutting line through the crown. Fit the axis
            # on the hanging upper sleeve and use its width for the yarn pitch.
            ids = (mY > mY[0] + 0.32 * np.ptp(mY)) & (mY < mY[0] + 0.80 * np.ptp(mY))
            mc = np.polyfit(mY[ids], ((mL + mH) * 0.5)[ids], 1)
            mw = np.median((mH - mL)[ids])
            yy = np.maximum(sy, rd[0, 0] + 0.35 * np.ptp(rd[:, 0]))
            ll = np.interp(yy, rd[:, 0], rd[:, 1])
            rr = np.interp(yy, rd[:, 0], rd[:, 2])
            direction = (
                -1
                if (view == "front" and sign > 0) or (view == "back" and sign < 0)
                else 1
            )
            relative = direction * (x - np.polyval(mc, y)) / mw
            # Reflect the short hidden margin around the cut edge.
            uu = 1 - abs((relative + 0.5) % 2 - 1)
            sx = ll + (rr - ll) * np.clip(uu, 0.035, 0.965)
            C = ink(pick(art, sx, yy))
            w = np.maximum(0, dirs[sel] @ axis) ** 10
            if view == "front" and active and sign < 0:
                xg, yg = guitar(gpoints[sel]).T
                vy, vl, vh = rug(faces, guitar(G))
                uu = np.clip(
                    (xg - np.interp(yg, vy, vl))
                    / np.maximum(1, np.interp(yg, vy, vh) - np.interp(yg, vy, vl)),
                    0.025,
                    0.975,
                )
                rd = np.array(rails["playing"])
                yy = rd[0, 0] + (rd[-1, 0] - rd[0, 0]) * np.clip(
                    (yg - vy[0]) / (vy[-1] - vy[0] - 5), 0, 1
                )
                ll = np.interp(yy, rd[:, 0], rd[:, 1])
                rr = np.interp(yy, rd[:, 0], rd[:, 2])
                C = ink(pick(draws["playing"], ll + (rr - ll) * uu, yy))
            if view == "side":
                w += 0.00035
            colors[sel] += C * w[:, None]
            mass[sel] += w
    return colors / np.maximum(mass[:, None], 0.00001)


def process(physical, final, out):
    r = Rig(physical, meshes=["MaxShirt"])
    g = r.g
    m = r.M["MaxShirt"]
    f = m["F"]
    pr = primitive(g, "MaxShirt")
    a = pr["attributes"]
    outg = GLB(final)
    outpr = primitive(outg, "MaxShirt")
    oa = outpr["attributes"]
    tag = Path(final).stem
    z = np.load("tmp/" + tag + "_pattern.npz")
    gr = z["groups"]
    pan = z["panels"]
    ref = z["points"][: len(m["P"])]
    s = (gr == 1) & (pan == 1)
    body = (gr == 0) | ((gr == 1) & (pan == 0))
    sg = r
    V = sg.skin("MaxShirt", poses()["standing"])
    active = physical.endswith("g.glb")
    pose = poses()["D_hold" if active else "standing"]
    G = r.skin("MaxShirt", pose)
    img = read(outg, image_ref(outg, "MaxShirt"))
    tile = img[:, :2048].copy()
    fm = GLB("../fable_max6/build/fm60.glb")
    base = read(fm, image_ref(fm, "MaxShirt"))
    W, mask = raster(g, "MaxShirt", 2048, np.flatnonzero(s), V)
    refmap, _ = raster(g, "MaxShirt", 2048, np.flatnonzero(s), ref)
    ys, xs = np.where(mask)
    P = W[mask]
    R = refmap[mask]
    # A smooth directional weight avoids dart-shaped camera boundaries at folds.
    # Use the garment's undeformed skinning normal for chart selection only.
    uv = g.get(a["TEXCOORD_0"])
    normal = g.get(a["NORMAL"])
    M = np.einsum(
        "nj,njab->nab",
        sg.M["MaxShirt"]["W"],
        sg.mats(poses()["standing"])[sg.M["MaxShirt"]["J"]],
    )
    N = (M[:, :3, :3] @ normal[..., None])[:, :, 0]
    nm, _ = raster(g, "MaxShirt", 2048, np.flatnonzero(s), N)
    dirs = nm[mask]
    gm, _ = (
        raster(g, "MaxShirt", 2048, np.flatnonzero(s), G) if active else (None, None)
    )
    sampled = draw_sleeve(
        P, R, dirs, V, ref, f, s, active, G, gm[mask] if active else None
    )
    cut = z["cut"]
    t = np.linspace(0, 1, 14)[:, None, None]
    seam = cKDTree((V[cut[:, 0]] * (1 - t) + V[cut[:, 1]] * t).reshape(-1, 3))
    d = seam.query(P)[0]
    stitch = (
        1
        - 0.36 * np.exp(-((d / 0.0017) ** 2))
        - 0.10 * np.exp(-(((d - 0.0033) / 0.0007) ** 2))
    )
    tile[ys, xs] = sampled * stitch[:, None]
    # Paint the bodice on continuous drawn vertical grain. The opening, pocket and back yoke use the source.
    X, mb = raster(g, "MaxShirt", 2048, np.flatnonzero(body), G)
    Y, _ = raster(g, "MaxShirt", 2048, np.flatnonzero(body), ref)
    by, bx = np.where(mb)
    rp = Y[mb]
    wp = X[mb]
    if active:
        q, js = r.fk(pose)
        q0, j0 = r.fk(poses()["standing"])
        wp = (q0["Spine2"] * q["Spine2"].inv()).apply(wp - js["Spine2"]) + j0["Spine2"]
    x, y = project(wp, "front").T
    # The stripe swatch spans the full flat chest. Repeat it at the flanks, preserving a constant pitch.
    sx = 174 + (x - 174) % 54
    sy = np.clip(305 + 0.18 * (y - 305), 295, 375)
    C = ink(pick(art, sx, sy))
    amp = (
        ramp((abs(rp[:, 0]) - 0.012) / 0.015)
        * ramp((rp[:, 2] + 0.082) / 0.020)
        * ramp((1.326 - rp[:, 1]) / 0.020)
    )
    pocket = (
        (rp[:, 0] > 0.023)
        & (rp[:, 0] < 0.135)
        & (rp[:, 1] > 1.086)
        & (rp[:, 1] < 1.219)
        & (rp[:, 2] > 0.036)
    )
    C[pocket] *= np.clip(
        base[by[pocket], bx[pocket], 0].astype(float) / 180.0, 0.74, 1.0
    )[:, None]
    tile[by, bx] = (1 - amp[:, None]) * base[by, bx] + amp[:, None] * C
    use = mask | mb
    _, other = raster(g, "MaxShirt", 2048, np.flatnonzero(gr == 3), ref)
    pad = cv2.dilate(use.astype("uint8"), np.ones((7, 7), "uint8")).astype(bool) & ~(
        use | other
    )
    _, idx = distance_transform_edt(~use, return_indices=True)
    tile[pad] = tile[idx[0][pad], idx[1][pad]]
    img[:, :2048] = tile
    # The turned cuff has two pressed edges and a narrow needle line.
    atlas = img[:, 2048:].astype(np.float32)
    h, w = atlas.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    vv = yy / h
    shadow = (
        1
        - 0.23 * np.exp(-(((vv - 0.205) / 0.028) ** 2))
        - 0.16 * np.exp(-(((vv - 0.802) / 0.018) ** 2))
    )
    shadow -= (
        0.090
        * np.exp(-(((vv - 0.237) / 0.004) ** 2))
        * (0.62 + 0.38 * np.cos(xx * 0.42))
    )
    shadow -= (
        0.075
        * np.exp(-(((vv - 0.772) / 0.004) ** 2))
        * (0.62 + 0.38 * np.cos(xx * 0.42))
    )
    atlas *= shadow[..., None]
    img[:, 2048:] = np.clip(atlas, 0, 255)
    # Restore the actual sleeve sewing charts; the cuff retains its separate right-hand tile.
    F = outg.get(outpr["indices"]).reshape(-1, 3)
    outuv = outg.get(oa["TEXCOORD_0"])
    org = uv[f[s]].copy()
    org[:, :, 0] *= 0.5
    outuv[F[s]] = org
    replace(outg, oa["TEXCOORD_0"], outuv)
    write(outg, image_ref(outg, "MaxShirt"), img)
    outg.save(out)
    dst = Path("tmp") / (Path(out).stem + "_pattern.npz")
    src = Path("tmp") / (tag + "_pattern.npz")
    if dst != src:
        shutil.copyfile(src, dst)


if __name__ == "__main__":
    process(*sys.argv[1:])
