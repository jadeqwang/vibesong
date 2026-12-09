"""Lay straight warp grain on the finished, posed pattern and isolate the cuff atlas."""

import sys, json
from pathlib import Path
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from ab_fabric import read, write, image_ref, raster
from ab_build import GLB, primitive, ramp
from sleeve_cut import replace
from contacts import Rig, poses


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-10)


def finish(src, dst, patfile):
    r = Rig(src, meshes=["MaxShirt"])
    g = r.g
    m = r.M["MaxShirt"]
    f = m["F"]
    a = primitive(g, "MaxShirt")["attributes"]
    guitar = "g.glb" in src
    pose = poses()["D_hold" if guitar else "standing"]
    defpose = poses()["standing"]
    v = r.skin("MaxShirt", pose)
    q, js = r.fk(pose)
    # Register the body axes to the relaxed chest. Thus the transverse grain on
    # the guitar shoulder follows its actual pose while the chest stays plumb.
    q0, j0 = r.fk(defpose)
    undo = q0["Spine2"] * q["Spine2"].inv()

    def chest(P):
        return undo.apply(P - js["Spine2"]) + j0["Spine2"]

    V = chest(v)
    pat = np.load(patfile)
    gr = pat["groups"]
    pan = pat["panels"]
    ref = pat["points"]
    img = read(g, image_ref(g, "MaxShirt"))
    old = img.copy()
    blue = np.array([181.0, 157, 142])
    cream = np.array([188.0, 193, 204])
    rng = np.random.default_rng(7024)
    grain = rng.normal(0, 0.006, img.shape[:2]).astype(np.float32)

    # Low-contrast textured ink and soft-edged stripes sampled at atlas resolution.
    def fabric(phase, yy, xx, shade):
        w = ramp(0.5 + np.cos(2 * np.pi * phase) * 2.25)
        return np.clip(
            (w[:, None] * blue + (1 - w[:, None]) * cream)
            * (shade + grain[yy, xx])[:, None],
            0,
            255,
        )

    def shell(x, faces):
        return raster(g, "MaxShirt", 2048, np.flatnonzero(faces), x)

    mask_s = (gr == 1) & (pan == 1)
    mask_b = (gr == 0) | ((gr == 1) & (pan == 0))
    X, mb = shell(V, mask_b)
    Y, _ = shell(ref, mask_b)
    yy, xx = np.where(mb)
    vtx = X[mb]
    rp = Y[mb]
    x, y, z = vtx.T
    bodyamp = ramp((abs(rp[:, 0]) - 0.017) / 0.019)
    # Fit the phase at the unchanged central front, then extend it to the seam.
    ch = old[yy, xx, 0].astype(float) - old[yy, xx, 2]
    bodyphase = np.zeros(len(x))
    back = rp[:, 2] < -0.049
    for sg in [1, -1]:
        for rear in [False, True]:
            sel = (np.sign(x) == sg) & (back == rear)
            near = (
                sel
                & (abs(rp[:, 0]) > 0.054)
                & (abs(rp[:, 0]) < 0.103)
                & (rp[:, 1] > 1.03)
                & (rp[:, 1] < 1.22)
            )
            signal = ch[near] - np.mean(ch[near])
            freq = np.arange(27, 38.1, 0.2)
            spec = np.array(
                [np.mean(signal * np.exp(-2j * np.pi * k * x[near])) for k in freq]
            )
            k = abs(spec).argmax()
            bodyphase[sel] = freq[k] * x[sel] + np.angle(spec[k]) / (2 * np.pi)
    # Lay out both front halves together. A continuous lateral coordinate
    # avoids a second stripe where a displaced waist meets the central front.
    front = ~back
    bodyphase[front] = (
        x[front] - 0.003 + 0.025 * np.sign(x[front]) * (y[front] - 1.15)
    ) / 0.0315
    wr = fabric(bodyphase, yy, xx, np.ones(len(yy)))
    # Keep the pressed chest pocket and placket stitching from the approved
    # shirt. Use the source's dark details as a multiplicative shade layer.
    dark = np.minimum(1.0, old[yy, xx, 0].astype(float) / 180.0)
    pocket = (
        (rp[:, 0] > 0.023)
        & (rp[:, 0] < 0.135)
        & (rp[:, 1] > 1.086)
        & (rp[:, 1] < 1.219)
        & (rp[:, 2] > 0.036)
    )
    wr[pocket] *= np.clip(dark[pocket], 0.70, 1.0)[:, None]
    # Above the shoulder blade, preserve the horizontal back yoke.
    # Preserve the shoulder yoke, including its narrow horizontal stitch.
    bodyamp *= 1 - ramp((rp[:, 1] - 1.228) / 0.029) * ramp((-0.026 - rp[:, 2]) / 0.04)
    # Use the original pocket opening and the central button stand.
    img[yy, xx] = (wr * bodyamp[:, None] + old[yy, xx] * (1 - bodyamp[:, None])).astype(
        "uint8"
    )
    # The new armhole is sewn on the physical boundary of the two patterns.
    # Measure the distance to its piecewise linear curve, in cloth metres.
    e = pat["cut"]
    samples = np.linspace(0, 1, 12)[:, None, None]
    seam = cKDTree((V[e[:, 0]] * (1 - samples) + V[e[:, 1]] * samples).reshape(-1, 3))
    dd = seam.query(vtx)[0]
    sd = 1 - 0.22 * np.exp(-((dd / 0.0017) ** 2))
    img[yy, xx] = (img[yy, xx] * sd[:, None]).astype("uint8")
    X, ms = shell(V, mask_s)
    Y, _ = shell(ref, mask_s)
    ys, xs = np.where(ms)
    pp = X[ms]
    ss = Y[ms]
    # Parallel-transport a transverse frame down the sleeve. The outer edge
    # and elbow define the grain, with free phase on each side of the armhole.
    phase = np.zeros(len(pp))
    tube_norm = np.zeros_like(V)
    vertex_phase = np.zeros(len(V))
    for side, sg in [("Left", 1), ("Right", -1)]:
        arm = chest(js[side + "Arm"][None])[0]
        elbow = chest(js[side + "ForeArm"][None])[0]
        ids = np.unique(f[(gr == 2) & (sg * ref[f[:, 0], 0] > 0)])
        cuff = V[ids].mean(0)
        arm += np.array([sg * 0.001, 0.047, 0])
        # Sample a continuous centre line; estimated tangents are smoothed
        # across the elbow so a fabric stripe never reverses at a bone joint.
        u = np.linspace(0, 1, 200)
        ctrl = np.stack([arm, elbow, cuff])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1))]
        d /= d[-1]
        curve = PchipInterpolator(d, ctrl, axis=0)(u)
        from scipy.ndimage import gaussian_filter1d

        tan = unit(gaussian_filter1d(np.gradient(curve, axis=0), 5, axis=0))
        fw = np.array([0.0, 0, 1.0])
        e1 = unit(np.cross(fw, tan)) * sg
        # Prevent a 180-degree frame flip where the playing forearm points
        # toward camera. Transport using the preceding transverse direction.
        for i in range(1, len(u)):
            e1[i] = unit(e1[i - 1] - tan[i] * (tan[i] @ e1[i - 1]))
        e2 = unit(np.cross(tan, e1)) * sg
        if e2[0, 2] < 0:
            e2 *= -1
        # Centre the grain on actual cloth cross-sections. Joint centres alone
        # bias the warp on the picking arm and make one stripe fill the whole cap.
        tris = V[f[(gr == 1) & (sg * ref[f[:, 0], 0] > 0)]]
        off1 = np.zeros(len(u))
        off2 = off1.copy()
        for t in range(15, 195, 3):
            signed = (tris - curve[t]) @ tan[t]
            crossings = []
            for i, j in [(0, 1), (1, 2), (2, 0)]:
                hit = (signed[:, i] >= 0) != (signed[:, j] >= 0)
                if hit.any():
                    w = signed[hit, i] / (signed[hit, i] - signed[hit, j])
                    crossings.extend(
                        tris[hit, i] + w[:, None] * (tris[hit, j] - tris[hit, i])
                    )
            if len(crossings) < 3:
                continue
            pts = np.array(crossings) - curve[t]
            pts = pts[np.linalg.norm(pts, axis=1) < 0.115]
            if len(pts) < 3:
                continue
            for offset, axis in [(off1, e1), (off2, e2)]:
                projected = pts @ axis[t]
                offset[t] = (projected.min() + projected.max()) / 2
        for offset, axis in [(off1, e1), (off2, e2)]:
            ids = np.flatnonzero(offset)
            mid = gaussian_filter1d(np.interp(np.arange(len(u)), ids, offset[ids]), 8)
            curve += np.clip(mid, -0.032, 0.032)[:, None] * axis
        tree = cKDTree(curve)

        def coords(P):
            idx = tree.query(P)[1]
            off = P - curve[idx]
            # Keep the section frame where the nearest station clamps at an end.
            lat = (off * e1[idx]).sum(1)
            front = (off * e2[idx]).sum(1)
            return lat, front, idx

        sel = ss[:, 0] * sg > 0
        lat, fr, ix = coords(pp[sel])
        # Cut each sleeve on straight grain. At the cap an angular coordinate
        # has a pole; a planar warp stays finite all the way to the shoulder.
        # In the hold, carry this plane around the elbow before laying the ink.
        from scipy.spatial.transform import Rotation

        shaft = unit(elbow - arm) if guitar else unit(cuff - arm)
        transverse = unit(np.cross([0.0, 0, 1.0], shaft)) * sg
        face = unit(np.cross(shaft, transverse)) * sg
        if face[2] < 0:
            face *= -1
        pts = pp[sel].copy()
        if guitar:
            lower = unit(cuff - elbow)
            rot, _ = Rotation.align_vectors(shaft[None], lower[None])
            mixing = ramp((1.063 - ss[sel, 1]) / 0.085)
            straight = rot.apply(pts - elbow) + elbow
            pts += (straight - pts) * mixing[:, None]
        # Keep the front grain independent of depth on the cap. A tilted
        # slicing plane cuts a closed oval there and prints a cream blotch.
        # Turn the warp only on the far (back-facing) bank.
        screen = unit(np.array([-shaft[1], shaft[0], 0.0])) * sg
        warp = (pts - arm) @ screen
        rear = ramp((-fr - 0.020) / 0.040)
        warp += rear * np.clip(-fr - 0.020, 0, 0.08) * 0.52
        phase[sel] = warp / 0.0308 + 0.18
        vertices = ref[:, 0] * sg > 0
        l0, f0, ix = coords(V[vertices])
        tube_norm[vertices] = unit(l0[:, None] * e1[ix] + f0[:, None] * e2[ix])
        vertex_pts = V[vertices].copy()
        if guitar:
            ublend = ramp((1.063 - ref[vertices, 1]) / 0.085)
            vertex_pts += (
                (rot.apply(vertex_pts - elbow) + elbow) - vertex_pts
            ) * ublend[:, None]
        vertex_phase[vertices] = (
            (vertex_pts - arm) @ screen
            + ramp((-f0 - 0.020) / 0.040) * np.clip(-f0 - 0.020, 0, 0.08) * 0.52
        ) / 0.0308 + 0.18

    ds = seam.query(pp)[0]
    img[ys, xs] = fabric(
        phase, ys, xs, 1 - 0.23 * np.exp(-((ds / 0.00155) ** 2))
    ).astype("uint8")
    # Fill a narrow gutter outside these islands, preserving all collar texels.
    _, rest = shell(ref, (gr == 3))
    sel = ms | mb
    pad = cv2.dilate(sel.astype("uint8"), np.ones((7, 7), "uint8")).astype(bool) & ~(
        sel | rest
    )
    _, idx = distance_transform_edt(~sel, return_indices=True)
    img[pad] = img[idx[0][pad], idx[1][pad]]
    # Separate, unfolded cuff chart. One turn carries ten broad stripes.
    # Per-triangle UV vertices let the chart wrap without a line across the back.
    uv = g.get(a["TEXCOORD_0"])
    uv[:, 0] *= 0.5
    P = m["P"]
    N = g.get(a["NORMAL"]).astype(float)
    # Fair the cloth shading normal on the two flanks and at the folded elbow.
    # Keep the neckline, free collar leaves and button placket at their source normals.
    verts_b = np.unique(f[mask_b])
    verts_s = np.unique(f[mask_s])
    Nb = unit(
        np.c_[V[:, 0] / 0.15**2, np.full(len(V), 0.15), (V[:, 2] + 0.038) / 0.115**2]
    )
    tf = np.einsum("nj,njab->nab", m["W"], r.mats(pose)[m["J"]])[:, :3, :3]
    for ids, desired, amp in [(verts_b, Nb, 0.74), (verts_s, tube_norm, 0.69)]:
        B = (
            ramp((1.24 - ref[ids, 1]) / 0.11)
            * ramp((abs(ref[ids, 0]) - 0.095) / 0.04)
            * amp
        )
        wanted = unit(
            np.linalg.solve(tf[ids], undo.inv().apply(desired[ids])[..., None])[:, :, 0]
        )
        N[ids] = unit(N[ids] * (1 - B[:, None]) + wanted * B[:, None])
    # A fresh UV tile for both turned cuffs; the right-hand half of the atlas
    # repeats blue/cream stripes across the roll and contains a solid binding.
    n = 2048
    xx = np.arange(n)
    w = ramp(0.5 + 2.15 * np.cos(2 * np.pi * (xx / n * 12 + 0.13)))
    stripe = w[:, None] * blue + (1 - w[:, None]) * cream
    atlas = np.empty((n, n, 3), np.uint8)
    atlas[:] = np.clip(stripe[None, :, :] * (1 + grain[..., None]), 0, 255)
    atlas[:24, :] = [166, 164, 166]
    groups = []
    newuv = []
    faces = f.copy()
    start = len(P)
    # Give the set-in sleeve its own coordinates on the unfolded strip. This
    # avoids baking opposite sides of a folded texel back onto the old UV seam.
    sf = np.flatnonzero(mask_s)
    # Fit warp on each native flat sewing pattern so it wraps over the profile.
    from shirtparts import load, posed, SLEEVE

    base = "../astra_max5/build/om42a.glb"
    tg, tp, _, lab = load(base)
    old_uv = tg.get(primitive(tg, "MaxShirt")["attributes"]["TEXCOORD_0"])
    native = uv.copy()
    native[:, 0] *= 2
    which = lab[cKDTree(old_uv).query(native[f[sf]].mean(1))[1]]
    neutral = posed(base, tp)
    ph = vertex_phase[f[sf]].copy()
    for k in SLEEVE:
        z = old_uv[lab == k]
        x = neutral[lab == k]
        y = x[:, 1]
        take = (y > 1.01) & (y < 1.23)
        target = (abs(x[:, 0]) + 0.25 * (y - 1.2)) / 0.031
        coeff = np.linalg.lstsq(
            np.c_[z[take], np.ones(take.sum())], target[take], rcond=None
        )[0]
        hits = which == k
        ph[hits] = native[f[sf[hits]]] @ coeff[:2] + coeff[2] + 0.2
    ph -= 0.13
    u = (ph - np.floor(ph.min(1))[:, None] + 1) / 12
    assert u.max() < 1 and u.min() > 0
    length = np.clip(0.19 + (1.32 - ref[f[sf], 1]) * 1.20, 0.12, 0.90)
    groups.extend(f[sf].ravel())
    newuv.extend(np.stack([0.5 + 0.5 * u, length], axis=-1).reshape(-1, 2))
    faces[sf] = np.arange(start, start + 3 * len(sf)).reshape(-1, 3)
    start += 3 * len(sf)
    for side, sg in [("Left", 1), ("Right", -1)]:
        cf = np.flatnonzero((gr == 2) & (ref[f[:, 0], 0] * sg > 0))
        ids = np.unique(f[cf])
        fore = chest(js[side + "ForeArm"][None])[0]
        ax = unit(chest(js[side + "Hand"][None])[0] - fore)
        cross = unit(np.cross([0, 0, 1], ax))
        up = np.cross(ax, cross)
        pt = V[f[cf]]
        mid = V[ids].mean(0)
        d = pt - mid
        t = d @ ax
        th = np.arctan2(d @ up, d @ cross) / (2 * np.pi)
        th -= np.round(th - th[:, :1])
        val = 0.19 + th * (8 / 12)
        val -= np.floor(val.min(1)[:, None] * 12) / 12
        val += 0.10
        vv = 0.5 + 0.33 * t / max(abs(t).max(), 0.01)
        co = np.stack([0.5 + 0.5 * val, vv], axis=-1)
        groups.extend(f[cf].ravel())
        newuv.extend(co.reshape(-1, 2))
        faces[cf] = np.arange(start, start + 3 * len(cf)).reshape(-1, 3)
        start += 3 * len(cf)
    uv[np.unique(f[gr == 4])] = [0.62, 0.004]
    rep = np.array(groups)
    for key, data in [
        ("POSITION", P),
        ("NORMAL", N),
        ("JOINTS_0", m["J"]),
        ("WEIGHTS_0", m["W"]),
    ]:
        replace(g, a[key], np.r_[data, data[rep]])
    replace(g, a["TEXCOORD_0"], np.r_[uv, newuv])
    replace(g, primitive(g, "MaxShirt")["indices"], faces)
    write(g, image_ref(g, "MaxShirt"), np.hstack([img, atlas]))
    g.save(dst)
    np.savez(
        "tmp/" + Path(dst).stem + "_pattern.npz",
        faces=faces,
        groups=gr,
        panels=pan,
        cut=e,
        points=np.r_[ref, ref[rep]],
    )


if __name__ == "__main__":
    finish(*sys.argv[1:])
