"""Cut a set-in sleeve, shape the armscye and build elbow ease in the existing CC0 shirt."""

import copy, json, sys
from pathlib import Path
import cv2, numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from shirtparts import load, texels, BODY, SLEEVE
from ab_build import GLB, primitive, ramp
from ab_fabric import read, write, image_ref
from sleeve_cut import replace
from xmg_rig import Rig

STAND = "../astra_max5/build/om42a.glb"
PLANE = json.loads(Path("../fable_max6/build/fm60.json").read_text())["planes"]
POSE = json.loads(Path("../astra_body/audit/ab2/body_cam.json").read_text())[0]["pose"]


def distance(p):
    out = np.empty(len(p))
    for side in (1, -1):
        sel = side * p[:, 0] >= 0
        plane = PLANE[str(side)]
        out[sel] = (p[sel] - plane["U"]) @ plane["n"]
    return out


def drape(p, sl):
    x, y, z = p.T
    ax = np.abs(x)
    side = np.sign(x)
    gate = ramp((ax - 0.08) / 0.045) * ramp((1.36 - y) / 0.05)
    # Lower and widen the bottom of the armhole. The cloth falls away from the
    # armpit into the upper sleeve, with the outside shoulder span held.
    pit = (
        np.exp(
            -(((ax - 0.129) / 0.043) ** 2)
            - ((y - 1.143) / 0.069) ** 2
            - ((z + 0.018) / 0.094) ** 4
        )
        * gate
    )
    dx = side * 0.025 * pit
    dy = -0.027 * pit
    dz = np.zeros(len(p))
    roof = np.exp(-(((z + 0.052) / 0.051) ** 2)) * ramp((y - 1.235) / 0.05) * gate
    dy += roof * (
        -0.0045 * np.exp(-(((ax - 0.150) / 0.031) ** 2))
        + 0.003 * np.exp(-(((ax - 0.181) / 0.013) ** 2))
    )
    # Improve the sleeve fall between the fixed shoulder and cuff. Two offset
    # compression folds wrap only part way around the sleeve above the roll.
    cx = 0.18 - 0.24 * (y - 1.16)
    cz = np.where(x > 0, -0.022, -0.052)
    lateral = ax - cx
    front = z - cz
    theta = np.arctan2(lateral, front)
    tube = np.maximum(np.hypot(lateral, front), 0.02)
    hang = 0.011 * np.exp(-(((y - 1.066) / 0.073) ** 2)) * sl
    dx += side * hang
    coord = y - 0.014 * np.sin(theta + 0.25) - 0.007 * np.cos(2 * theta)
    rad = (
        0.007 * np.exp(-(((coord - 1.008) / 0.012) ** 2))
        - 0.0025 * np.exp(-(((coord - 1.025) / 0.010) ** 2))
        + 0.0055 * np.exp(-(((coord - 0.979) / 0.009) ** 2))
    )
    rad *= (
        sl * ramp((y - 0.951) / 0.025) * (0.38 + 0.62 * (0.5 + 0.5 * np.cos(theta - 1)))
    )
    dx += side * rad * lateral / tube
    dz += rad * front / tube
    return np.c_[dx, dy, dz]


def shirt_texture(g, img):
    """Detach the shared shirt/jeans image and texture before writing the shirt."""
    m = g.J["materials"][primitive(g, "MaxShirt")["material"]]
    ref = m["pbrMetallicRoughness"]["baseColorTexture"]
    tx = copy.deepcopy(g.J["textures"][ref["index"]])
    im = copy.deepcopy(g.J["images"][tx["source"]])
    tx["source"] = len(g.J["images"])
    ref["index"] = len(g.J["textures"])
    g.J["images"].append(im)
    g.J["textures"].append(tx)
    write(g, im, img)


def fabric():
    g, p, f, l = load(STAND)
    p = Rig(STAND, meshes=["MaxShirt"]).skin("MaxShirt", POSE)
    base = GLB("../fable_max6/build/fm60.glb")
    img = read(base, image_ref(base, "MaxShirt"))
    xp, mask = texels(g, f, l, SLEEVE, points=p)
    yy, xx = np.where(mask)
    v = xp[mask]
    sd = distance(v)
    x, y, z = v.T
    ax = np.abs(x)
    side = np.sign(x)
    U = np.where(side > 0, PLANE["1"]["U"][1], PLANE["-1"]["U"][1])
    sleeve = (sd >= 0) | (y < U + 0.004)
    # Warp and weft on the sleeve hang with its long axis. An extruded oval
    # supplies one continuous grain around both front and rear sleeve pieces.
    cx = 0.180 - 0.255 * (y - 1.16)
    cz = np.where(x > 0, -0.028, -0.045) + 0.035 * (1.17 - y)
    q = (ax - cx) / 0.066
    vdepth = (z - cz) / 0.071
    theta = np.arctan2(q, vdepth)
    sector = (theta / (np.pi / 2)) % 4
    phase_options = [2 * q, 2 - 2 * vdepth, 4 - 2 * q, 6 + 2 * vdepth]
    # Nearly planar fronts give straight grain from the shoulder to the elbow.
    # The outer/inner sleeve quadrants take the fabric around the arm.
    lo = np.floor(sector).astype(int)
    t = ramp((sector - lo - 0.20) / 0.60)
    rows = np.arange(len(lo))
    fields = np.array(phase_options)
    phase = (
        fields[lo, rows] * (1 - t)
        + (fields[(lo + 1) % 4, rows] + 8 * (lo == 3)) * t
        + 0.12
    )
    blue = np.array([181, 157, 142])
    ivory = np.array([188, 193, 204])
    w = ramp(0.5 + np.cos(2 * np.pi * phase) * 2.3)
    seam = np.exp(-((sd / 0.00135) ** 2)) * ramp((y - U - 0.003) / 0.016)
    weave = 0.003 * np.sin(xx * 1.47) * np.sin(yy * 1.23)
    c = (w[:, None] * blue + (1 - w[:, None]) * ivory) * (1 - 0.22 * seam + weave)[
        :, None
    ]
    img[yy[sleeve], xx[sleeve]] = np.clip(c[sleeve], 0, 255).astype("uint8")
    # On the two front pieces, carry the bodice grain directly into the
    # shoulder point. In particular the little crescent below the old seam
    # must carry the same stripes as the chest above and below it.
    old = read(g, image_ref(g, "MaxShirt"))
    for sign, k in [(1, 1), (-1, 2)]:
        field, bodymask = texels(g, f, l, [k], points=p)
        by, bx = np.where(bodymask)
        xyz = field[bodymask]
        near = (
            (sign * xyz[:, 0] > 0.045)
            & (sign * xyz[:, 0] < 0.11)
            & (xyz[:, 1] > 1.11)
            & (xyz[:, 1] < 1.25)
            & (xyz[:, 2] > 0.032)
        )
        chroma = old[by[near], bx[near], 0].astype(float) - old[by[near], bx[near], 2]
        chroma -= chroma.mean()
        # Calibrate the new outer fabric against the unchanged inner stripes.
        pitch = np.linspace(28, 39, 111)
        x0 = xyz[near, 0]
        waves = np.array(
            [np.mean(chroma * np.exp(-2j * np.pi * q_ * x0)) for q_ in pitch]
        )
        i = abs(waves).argmax()
        freq = pitch[i]
        offset = np.angle(waves[i]) / (2 * np.pi)

        def paint_bank(ys, xs, pos, sleeve_bank, front_weight):
            dpos = pos + drape(pos, np.full(len(pos), sleeve_bank))
            lx, hy, zf = dpos.T
            phase = freq * (lx + 0.035 * sign * (hy - 1.13)) + offset
            weight = ramp(0.5 + 2 * np.cos(2 * np.pi * phase))
            col = weight[:, None] * blue + (1 - weight[:, None]) * ivory
            sw = (
                ramp((sign * lx - 0.086) / 0.035)
                * ramp((hy - 1.004) / 0.076)
                * front_weight
            )
            sew = np.exp(-((distance(pos) / 0.0015) ** 2)) * sleeve_bank
            col *= (1 - 0.21 * sew)[:, None]
            img[ys, xs] = np.clip(
                col * sw[:, None] + img[ys, xs] * (1 - sw[:, None]), 0, 255
            ).astype("uint8")

        paint_bank(by, bx, xyz, 0, ramp((xyz[:, 2] + 0.058) / 0.033))
        choose = (~sleeve) & (side == sign)
        paint_bank(
            yy[choose], xx[choose], v[choose], 1, ramp((v[choose, 2] + 0.045) / 0.022)
        )
    # Extend the changed island into its atlas gutter for mipmapping.
    _, ind = distance_transform_edt(~mask, return_indices=True)
    _, body = texels(g, f, l, tuple(set(l) - set(SLEEVE)))
    pad = cv2.dilate(mask.astype("uint8"), np.ones((11, 11), "uint8")).astype(bool) & ~(
        mask | body
    )
    img[pad] = img[ind[0][pad], ind[1][pad]]
    cv2.imwrite("tmp/fabric.png", img)


def build(src, dst):
    g = GLB(src)
    pr = primitive(g, "MaxShirt")
    at = pr["attributes"]
    data = {k: list(g.get(v)) for k, v in at.items()}
    base, p0, _, label = load(STAND)
    ref = Rig(STAND, meshes=["MaxShirt"])
    posed = ref.skin("MaxShirt", POSE)
    P = list(posed)
    rig = Rig(src, meshes=["MaxShirt", "GuitarStrap"])
    mats = rig.mats(POSE)
    rawfaces = g.get(pr["indices"]).reshape(-1, 3)
    normals = list(data["NORMAL"])
    orig_count = len(P)
    sl = list(np.isin(label, SLEEVE).astype(float))
    editable = list(np.isin(label, (*SLEEVE, *BODY)))
    # Keep standing/guitar cuff and strap seat exactly as fitted.
    protection = np.ones(len(P))
    if "GuitarStrap" in rig.M:
        pose = json.loads(Path("../astra_max5/build/am60_pose.json").read_text())[
            "pose"
        ]
        near = cKDTree(rig.skin("GuitarStrap", pose)).query(rig.skin("MaxShirt", pose))[
            0
        ]
        protection = ramp((near - 0.028) / 0.035)
    protection = list(protection)

    def newvert(i, j, t):
        idx = len(P)
        P.append((1 - t) * P[i] + t * P[j])
        sl.append((1 - t) * sl[i] + t * sl[j])
        editable.append(editable[i] or editable[j])
        protection.append((1 - t) * protection[i] + t * protection[j])
        for k in ("POSITION", "TEXCOORD_0", "NORMAL"):
            data[k].append((1 - t) * data[k][i] + t * data[k][j])
        normals.append(data["NORMAL"][-1])
        js = np.r_[data["JOINTS_0"][i], data["JOINTS_0"][j]]
        ws = np.r_[(1 - t) * data["WEIGHTS_0"][i], t * data["WEIGHTS_0"][j]]
        w = np.bincount(js, weights=ws, minlength=len(mats))
        js = np.argsort(-w, kind="stable")[:4]
        ws = w[js] / w[js].sum()
        data["JOINTS_0"].append(js)
        data["WEIGHTS_0"].append(ws)
        return idx

    # Cut physical edges into the old sleeve where the new fabric pieces meet.
    # The original vertices keep their indices, including the measured cuff rims.
    signed = distance(posed)
    faces = []
    panels = []
    groups = []
    cache = {}
    cut = []
    for tri in rawfaces.tolist():
        sleeve = all(label[t] in SLEEVE for t in tri)
        g0 = (
            1
            if sleeve
            else (
                0
                if label[tri[0]] in BODY
                else 2
                if np.isin(label[tri], [13, 14]).any()
                else 3
            )
        )
        y = posed[tri, 1]
        if (
            not sleeve
            or y.max() < 1.144
            or min(signed[tri]) >= 0
            or max(signed[tri]) <= 0
        ):
            faces.append(tri)
            groups.append(g0)
            panels.append(
                int(sleeve and (np.mean(signed[tri]) >= 0 or y.mean() < 1.144))
            )
            continue
        line = []
        for s in (1, -1):
            poly = []
            for i, j in zip(tri, tri[1:] + tri[:1]):
                a, b = signed[[i, j]]
                if s * a >= 0:
                    poly.append(i)
                if a * b < 0:
                    k = tuple(sorted((i, j)))
                    if k not in cache:
                        cache[k] = newvert(i, j, a / (a - b))
                    idx = cache[k]
                    poly.append(idx)
                    line.append(idx)
            for j in range(1, len(poly) - 1):
                faces.append([poly[0], poly[j], poly[j + 1]])
                groups.append(g0)
                panels.append(int(s == 1))
        line = list(dict.fromkeys(line))
        if len(line) == 2:
            cut.append(line)
    # Refine the elbow zone with conforming edge splits, including either bank
    # of a UV seam. Keep each parent triangle's material domain.
    for _ in range(2):
        p = np.array(P)
        uniq, inv = np.unique(np.round(p, 6), axis=0, return_inverse=True)
        edges = set()
        for tri, k in zip(faces, panels):
            if k != 1 or not 0.952 < p[tri, 1].mean() < 1.107:
                continue
            for a, b in zip(tri, tri[1:] + tri[:1]):
                if np.linalg.norm(p[a] - p[b]) > 0.011:
                    edges.add(tuple(sorted((inv[a], inv[b]))))
        nxt = []
        npan = []
        ngrp = []
        cache = {}
        for tri, k, g0 in zip(faces, panels, groups):
            poly = []
            cnt = 0
            for a, b in zip(tri, tri[1:] + tri[:1]):
                poly.append(a)
                ab = tuple(sorted((a, b)))
                if tuple(sorted((inv[a], inv[b]))) in edges:
                    if ab not in cache:
                        cache[ab] = newvert(a, b, 0.5)
                    poly.append(cache[ab])
                    cnt += 1
            if cnt == 0:
                chunk = [tri]
            elif cnt == 3:
                a, i, b, j, c, h = poly
                chunk = [[a, i, h], [i, b, j], [j, c, h], [i, j, h]]
            else:
                # Fan from a corner opposite a split edge. With two splits, the
                # common corner forms a small triangle and the rest a quad.
                if cnt == 1:
                    n = next(i for i, v in enumerate(poly) if v >= len(p))
                    chunk = [
                        [poly[(n + 2) % 4], poly[(n + 3) % 4], poly[n]],
                        [poly[(n + 2) % 4], poly[n], poly[(n + 1) % 4]],
                    ]
                else:
                    n = next(
                        i
                        for i, v in enumerate(poly)
                        if v < len(p)
                        and poly[i - 1] >= len(p)
                        and poly[(i + 1) % 5] >= len(p)
                    )
                    a, i, b, c, h = poly[n:] + poly[:n]
                    chunk = [[a, i, h], [i, b, c], [i, c, h]]
            nxt.extend(chunk)
            npan.extend([k] * len(chunk))
            ngrp.extend([g0] * len(chunk))
        faces, panels, groups = nxt, npan, ngrp
    f = np.array(faces)
    p = np.array(P)
    s = np.array(sl)
    j = np.array(data["JOINTS_0"])
    w = np.array(data["WEIGHTS_0"])
    M = (mats[j] * w[..., None, None]).sum(axis=1)
    # Map standing-space shaping back to bind coordinates. Deform the same
    # garment in the guitar rig's own bind frame.
    d = drape(p, s) * np.array(editable)[:, None] * np.array(protection)[:, None]
    d *= ramp((p[:, 1] - 0.953) / 0.019)[:, None]
    raw = np.array(data["POSITION"])
    off = np.linalg.solve(M[:, :3, :3], d[..., None])[:, :, 0]
    new = raw + off
    # Transport original normals by the local surface rotation. This keeps the
    # authored collar normals and accounts for surface relief on folded fabric.
    import trimesh

    def geo(q):
        v = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]])
        ix = np.unique(np.round(raw, 6), axis=0, return_inverse=True)[1]
        n = np.zeros((len(raw), 3))
        for u in f.T:
            np.add.at(n, ix[u], v)
        n = n[ix]
        return n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-10)

    n0 = geo(raw)
    n1 = geo(new)
    normal = np.array(normals, dtype=float)
    active = np.linalg.norm(d, axis=1) > 1e-7
    normal[active] += n1[active] - n0[active]
    norm = np.linalg.norm(normal, axis=1)
    normal[active] /= np.maximum(norm[active, None], 1e-8)
    data["NORMAL"] = normal
    data["POSITION"] = new
    for k, a in at.items():
        replace(g, a, np.asarray(data[k]))
    replace(g, pr["indices"], f)
    shirt_texture(g, cv2.imread("tmp/fabric.png"))
    g.save(dst)
    tag = Path(dst).stem
    np.savez(
        "tmp/" + tag + "_pattern.npz",
        faces=f,
        panels=panels,
        groups=groups,
        cut=cut,
        points=p,
        original_count=orig_count,
    )
    print(
        tag,
        len(f),
        "faces",
        len(cut),
        "seam segments",
        len(new),
        "vertices",
        round(np.linalg.norm(d, axis=1).max() * 1000, 1),
        "mm maximum shaping",
    )


if __name__ == "__main__":
    if sys.argv[1] == "fabric":
        fabric()
    else:
        build(*sys.argv[1:])
