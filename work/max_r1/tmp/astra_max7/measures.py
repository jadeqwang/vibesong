"""Registered silhouette and panel intersections at the drawing stations used in rounds 3–6."""

from pathlib import Path
import json
import numpy as np
from am_standing import registered, art
from ab2_measure import roof
from am_review import guitar
from am_posed_caps import measure as guitar_outline
from contacts import Rig, poses
from proj import project, basis
from shirtparts import load


def scan(xy, depth, faces, panel, row):
    # Intersect each triangle with the horizontal pixel-centre line and retain
    # the nearest interpolated surface at each x. This measures a physical cut.
    vv = xy[faces]
    hit = (vv[:, :, 1].min(1) <= row) & (vv[:, :, 1].max(1) >= row)
    kept = {}
    buf = {}
    for t, q, k in zip(faces[hit], vv[hit], panel[hit]):
        points = []
        zs = depth[t]
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            if (q[i, 1] > row) == (q[j, 1] > row):
                continue
            w = (row - q[i, 1]) / (q[j, 1] - q[i, 1])
            points.append(
                (q[i, 0] + w * (q[j, 0] - q[i, 0]), zs[i] + w * (zs[j] - zs[i]))
            )
        if len(points) != 2:
            continue
        (x, z), (x2, z2) = sorted(points)
        for px in range(int(np.ceil(x)), int(np.floor(x2)) + 1):
            d = z + (z2 - z) * (px - x) / max(x2 - x, 1e-9)
            if d > buf.get(px, -np.inf):
                buf[px] = d
                kept[px] = k
    return kept


def widths(row, v):
    if v == "side":
        return [sum(k == 1 for k in row.values())]
    xs = sorted(row)
    body = [x for x in xs if row[x] == 0]
    return [min(body) - min(xs), max(xs) - max(body)]


def model(tag):
    r = Rig("build/" + tag + ".glb", meshes=["MaxShirt"])
    f = r.M["MaxShirt"]["F"]
    if tag in ["am70", "am70g"]:
        pat = np.load("tmp/" + tag + "_pattern.npz")
        flag = pat["panels"]
        group = pat["groups"]
        return r, f, np.where(group >= 2, 2, flag)
    _, _, _, label = load("../astra_max5/build/om42a.glb")
    return (
        r,
        f,
        np.where(
            np.isin(label[f[:, 0]], [3, 4, 5, 6]),
            1,
            np.where(np.isin(label[f[:, 0]], [0, 1, 2]), 0, 2),
        ),
    )


def standing():
    out = {}
    for tag in ["om42a", "am70"]:
        r, f, pan = model(tag)
        world = r.skin("MaxShirt", poses()["standing"])
        for v, d, im, m, reg in registered(Path("audit") / tag / "basebody"):
            xy = project(world, v, reg)
            _, _, _, forward = basis(v)
            line = scan(xy, -world @ forward, f, pan, 290)
            drow = out.setdefault(v, {})
            if "drawing" not in drow:
                drow["drawing"] = {
                    "caps": {
                        "front": [26, 26],
                        "q34": [13, 48],
                        "side": [74],
                        "back": [31, 32],
                    }[v],
                    **roof(d, v, d),
                    "roof_rms": 0,
                }
            o = roof(m, v, d)
            de = np.flatnonzero(d[282])
            me = np.flatnonzero(m[282])
            dc = round((de[0] + de[-1]) / 2)
            mc = round((me[0] + me[-1]) / 2)

            def upper(msk, x):
                return np.flatnonzero(msk[202:, x])[0] + 202

            off = [
                sign * round(np.ptp(de) * rr / 2)
                for rr in (0.47, 0.55, 0.63, 0.7, 0.76, 0.82, 0.88, 0.92, 0.95)
                for sign in (-1, 1)
            ]
            err = [
                upper(d, dc + x) - upper(m, mc + x)
                for x in off
                if upper(m, mc + x) > 218
            ]
            drow[tag] = dict(
                caps=widths(line, v),
                roof_rms=round(float(np.sqrt(np.mean(np.square(err)))), 2),
                **o,
            )
            if v == "front":
                # Armhole crown and bottom on each side of the front camera.
                if tag == "om42a":
                    _, pp, ff, ll = load("../astra_max5/build/om42a.glb")
                    from scipy.spatial import cKDTree

                    near = cKDTree(pp[np.isin(ll, [0, 1, 2])]).query(pp)[0]
                    ids = np.flatnonzero(np.isin(ll, [3, 4, 5, 6]) & (near < 0.00001))
                else:
                    ids = np.unique(np.load("tmp/am70_pattern.npz")["cut"])
                coords = []
                for sign in (-1, 1):
                    ii = ids[sign * world[ids, 0] > 0]
                    q = xy[ii]
                    coords.append(
                        dict(
                            crown_xy=q[q[:, 1].argmin()].round(1).tolist(),
                            bottom_xy=q[q[:, 1].argmax()].round(1).tolist(),
                        )
                    )
                drow[tag]["armhole"] = coords
                body_x = [x for x, k in line.items() if k == 0]
                drow[tag]["front_armhole_x_at_y290"] = [min(body_x), max(body_x)]
    return out


def playing():
    out = {}
    for tag in ["am60", "am70g"]:
        r, f, pan = model(tag)
        world = r.skin("MaxShirt", poses()["D_hold"])
        for i, (v, (ref, im)) in enumerate(
            guitar(Path("audit") / tag / "match", "torso").items()
        ):
            cam = json.loads(Path("audit/am70g_match.json").read_text())[i]
            p = world - cam["target"]
            a = np.radians(cam["yaw"])
            xy = np.c_[
                250 + p @ [np.cos(a), 0, -np.sin(a)] * 470 / cam["ortho"],
                235 - p[:, 1] * 470 / cam["ortho"],
            ]
            z = p @ [np.sin(a), 0, np.cos(a)]
            o = guitar_outline(im, v, False)
            line = scan(xy, z, f, pan, o["rows"][1])
            cols = [x for x, k in line.items() if x < 170 and k == 1]
            out.setdefault(
                v,
                dict(
                    drawing=dict(
                        cap=34 if i == 0 else 41, **guitar_outline(ref, v, True)
                    )
                ),
            )[tag] = dict(cap=max(cols) - min(cols) + 1, **o)
    return out


if __name__ == "__main__":
    Path("audit/measurements.json").write_text(
        json.dumps(
            dict(standing=standing(), guitar=playing()),
            indent=1,
            default=lambda x: x.item(),
        )
    )
