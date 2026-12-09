"""Preserve the judged upper shirt atlas and bake the unfolded elbow into its own charts."""

import sys
from pathlib import Path
import cv2, numpy as np
from scipy.ndimage import distance_transform_edt
from contacts import Rig, poses
from ab_build import primitive
from ab_fabric import image_ref, read, write
from sleeve_cut import replace
from drawing_fabric import draw_sleeve
from roll import unit


def finish(source, loom, destination, basepattern):
    r = Rig(source, meshes=["MaxShirt"])
    o = Rig(loom, meshes=["MaxShirt"])
    m = r.M["MaxShirt"]
    a = primitive(o.g, "MaxShirt")["attributes"]
    J = m["J"]
    W = m["W"]
    g = o.g
    outpr = primitive(g, "MaxShirt")
    z = np.load("tmp/" + Path(source).stem + "_pattern.npz")
    old = np.load(basepattern)
    of = old["faces"]
    srcf = z["faces"]
    ref = z["points"]
    orig = old["points"]
    active = source.endswith("g.glb")
    keep = ~((old["groups"] == 1) & (old["panels"] == 1) & (orig[of, 1].mean(1) < 1.12))
    assert np.array_equal(srcf[: sum(keep)], of[keep])
    ff = srcf[sum(keep) :]
    R = r.skin("MaxShirt", poses()["standing"])
    G = r.skin("MaxShirt", poses()["D_hold" if active else "standing"])
    # Show the original upper sleeve and use the new mesh positions and weights,
    # including the front placket and smoothed underarm. UV-split copies map
    # back to their physical vertices through the two parallel triangle arrays.
    oldfaces = o.M["MaxShirt"]["F"]
    count = len(o.M["MaxShirt"]["P"])
    idx = np.zeros(count, dtype=int)
    idx[: len(orig)] = np.arange(len(orig))
    idx[oldfaces.ravel()] = of.ravel()
    face_attr = r.g.get(primitive(r.g, "MaxShirt")["attributes"]["NORMAL"])
    normals = g.get(a["NORMAL"]).copy()
    # Accumulate surface normals on the sewn tube. Angle the cuffs independently.
    all_s = srcf[(z["groups"] == 1) & (z["panels"] == 1)]

    def mesh_norm(vertices):
        ss = vertices[all_s]
        cr = np.cross(ss[:, 1] - ss[:, 0], ss[:, 2] - ss[:, 0])
        arr = np.zeros_like(vertices)
        for q in all_s.T:
            np.add.at(arr, q, cr)
        return unit(arr)

    shade = mesh_norm(R)
    normal_b = mesh_norm(m["P"])
    # Each long triangle gets a small distortion-free patch in the unused strip
    # below the cuff charts. Two-texel gutters protect the texture at distance.
    orig_uv = g.get(a["TEXCOORD_0"])
    img = read(g, image_ref(g, "MaxShirt"))
    atlas = img[1748:, 2048:]
    canvas = np.zeros(atlas.shape[:2], bool)
    pieces = []
    pixels = []
    phases = []
    standing = []
    playing = []
    directions = []
    reference = []
    for tri in ff:
        v = R[tri]
        length = np.linalg.norm(np.roll(v, -1, axis=0) - v, axis=1)
        k = int(np.argmax(length))
        A = v[k]
        B = v[(k + 1) % 3]
        C = v[(k + 2) % 3]
        e = unit(B - A)
        x = (C - A) @ e
        y = np.linalg.norm(C - A - e * x)
        xy = np.roll(np.array([[0.0, 0.0], [length[k], 0.0], [x, y]]) * 770, k, axis=0)
        xy -= xy.min(0)
        pieces.append(xy)
    positions = {}
    shelf = 0
    left = 0
    height = 0
    for i, xy in sorted(enumerate(pieces), key=lambda item: -np.ptp(item[1][:, 1])):
        w, h = np.ceil(np.ptp(xy, axis=0)).astype(int) + 7
        if left + w >= 2048:
            left = 0
            shelf += height
            height = 0
        assert shelf + h <= 300, (shelf, h)
        positions[i] = [left + 3, shelf + 3]
        left += w
        height = max(height, h)
    coords = []
    for i, tri in enumerate(ff):
        xy = pieces[i] + positions[i]
        coords.append((xy + [2048.5, 1748.5]) / [4096, 2048])
        low = np.floor(xy.min(0)).astype(int)
        hi = np.ceil(xy.max(0)).astype(int) + 1
        q = np.zeros((hi[1] - low[1], hi[0] - low[0]), np.uint8)
        cv2.fillConvexPoly(q, np.round((xy - low) * 16).astype("int32"), 1, shift=4)
        yy, xx = np.nonzero(q)
        xx += low[0]
        yy += low[1]
        v = np.column_stack([xx, yy])
        b = (v - xy[0]) @ np.linalg.pinv(xy[1:] - xy[0])
        bc = np.c_[1 - b.sum(1), b]
        pixels.append(v)
        standing.append(bc @ R[tri])
        playing.append(bc @ G[tri])
        reference.append(bc @ ref[tri])
        directions.append(unit(bc @ shade[tri]))
    pp = np.vstack(pixels)
    x, y = pp.T
    color = draw_sleeve(
        np.vstack(standing),
        np.vstack(reference),
        np.vstack(directions),
        R,
        ref,
        srcf,
        (z["groups"] == 1) & (z["panels"] == 1),
        active,
        G,
        np.vstack(playing),
    )
    atlas[y, x] = np.clip(color, 0, 255)
    canvas[y, x] = True
    _, close = distance_transform_edt(~canvas, return_indices=True)
    atlas[:] = atlas[close[0], close[1]]
    rep = ff.ravel()
    newf = np.vstack(
        [oldfaces[keep], np.arange(count, count + len(rep)).reshape(-1, 3)]
    )
    for att, data, addition in [
        ("POSITION", m["P"][idx], m["P"][rep]),
        ("JOINTS_0", J[idx], J[rep]),
        ("WEIGHTS_0", W[idx], W[rep]),
        ("NORMAL", normals, normal_b[rep]),
        ("TEXCOORD_0", orig_uv, np.vstack(coords)),
    ]:
        replace(g, a[att], np.vstack([data, addition]))
    replace(g, outpr["indices"], newf)
    write(g, image_ref(g, "MaxShirt"), img)
    g.save(destination)
    np.savez(
        "tmp/" + Path(destination).stem + "_pattern.npz",
        faces=newf,
        groups=z["groups"],
        panels=z["panels"],
        cut=z["cut"],
        points=np.vstack([ref[idx], ref[rep]]),
    )


if __name__ == "__main__":
    finish(*sys.argv[1:])
