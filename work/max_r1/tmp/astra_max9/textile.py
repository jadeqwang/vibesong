"""Match the weave on the patch, take out the obsolete printed details, shade the sewn joins."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from ab_fabric import raster
from ab_build import ramp
from drawing_fabric import art, ink, pick
from proj import project


def yoke_height(x):
    return 1.302 - 0.024 * (abs(x) / 0.153) ** 2


def chest_color(p):
    x, y = project(p, "front").T
    return ink(
        pick(art, 174 + (x - 174) % 54, np.clip(305 + 0.18 * (y - 305), 295, 375))
    )


def fabric(pat, img):
    # Rasterize the original pattern at native texel density; all edited bodice
    # charts live in the left half of the 4096 x 2048 atelier atlas.
    g = pat.g
    uv = g.get(pat.a["TEXCOORD_0"])
    work = uv.copy()
    work[:, 0] *= 2
    g.put(pat.a["TEXCOORD_0"], work)
    points = np.vstack([pat.v, pat.pts])
    body = np.flatnonzero(pat.pattern["groups"] != 3)
    body = np.flatnonzero(
        (pat.pattern["groups"][body] == 0)
        | ((pat.pattern["groups"][body] == 1) & (pat.pattern["panels"][body] == 0))
    )
    P, mask = raster(g, "MaxShirt", 2048, body, points)
    g.put(pat.a["TEXCOORD_0"], uv)
    yy, xx = np.where(mask)
    p = P[mask]
    x, y, z = p.T
    tile = img[:, :2048].copy()
    c = tile[yy, xx].astype(float)
    front = z > 0.002
    # Remove the former pocket outline and printed closure where the new
    # raised parts now lie. Keep the R7 grain on both flanks.
    change = front * ramp((0.149 - abs(x)) / 0.013) * ramp((y - 0.72) / 0.03)
    color = chest_color(p)
    c += (color - c) * change[:, None]
    # Back yoke cut on the cross grain, sewn over a vertically striped back.
    back = (z < -0.055) * ramp((0.166 - abs(x)) / 0.012) * ramp((y - 1.218) / 0.028)
    seam_y = yoke_height(x)
    hor = ramp(0.5 + 2.9 * np.cos(2 * np.pi * ((y - seam_y) / 0.029 + 0.19)))
    vert = ramp(0.5 + 2.9 * np.cos(2 * np.pi * (x / 0.032)))
    weight = np.where(y >= seam_y, hor, vert)[:, None]
    ground = (1 - weight) * [185, 189, 202] + weight * [175, 151, 134]
    shade = 1 - 0.12 * np.exp(-(((y - seam_y) / 0.0022) ** 2))
    c += (ground * shade[:, None] - c) * back[:, None]
    # Short-range occlusion under the actual turned leaves. The distance is
    # measured in metres on this same fitted mesh, in either camera orbit.
    cloth = np.array(pat.pts)
    fs = np.array(pat.tris)
    idx = np.concatenate([v for k, v in pat.pieces.items() if k.startswith("leaf")])
    t = cloth[fs[idx]]
    sample = np.vstack([t.reshape(-1, 3), t.mean(1)])
    d = cKDTree(sample).query(p)[0]
    c *= (1 - 0.38 * np.exp(-((d / 0.0095) ** 2)))[:, None]
    tile[yy, xx] = np.clip(c, 0, 255)
    # Preserve the established guard band at adjacent UV charts.
    dist, ij = distance_transform_edt(~mask, return_indices=True)
    near = (dist > 0) & (dist <= 2.5)
    tile[near] = tile[ij[0, near], ij[1, near]]
    img[:, :2048] = tile
