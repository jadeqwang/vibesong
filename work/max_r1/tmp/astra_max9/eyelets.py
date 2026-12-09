"""Clip each stitched buttonhole through both facing plies and finish the exposed cut."""

import numpy as np


def halfplane(poly, p, edge):
    out = [[], []]
    if not len(poly):
        return out

    def distance(v):
        return edge[0] * (v[1] - p[1]) - edge[1] * (v[0] - p[0])

    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = distance(a), distance(b)
        out[int(da < 0)].append(a)
        if (da < 0) != (db < 0):
            pt = a + (b - a) * da / (da - db)
            out[0].append(pt)
            out[1].append(pt)
    return out


def eyelets(pat):
    tag = "facing1"
    source = pat.pieces[tag]
    tris = np.array(pat.tris)
    points = np.array(pat.pts)
    uv = np.array(pat.tex)
    a, b = min(source), max(source) + 1
    assert source == list(range(a, b))
    xyz = points[tris[a:b]]
    lo = xyz[:, :, :2].min(1)
    hi = xyz[:, :, :2].max(1)
    cuts = {}
    for idx, y in enumerate([1.243, 1.176, 1.094, 1.012, 0.930, 0.848]):
        p = pat.frontpoint(1, y, 0.41 if idx == 0 else 0.44)
        t = np.linspace(0, 2 * np.pi, 25)[:-1]
        dx = 0.00072 * np.cos(t) + (0.0026 * np.sin(t) if idx == 0 else 0)
        dy = (0.0051 if idx == 0 else 0.0063) * np.sin(t)
        hole = p[:2] + np.c_[dx, dy]
        cand = np.flatnonzero((lo <= hole.max(0)).all(1) & (hi >= hole.min(0)).all(1))
        for n in cand:
            tri = tris[a + n]
            poly = list(np.c_[points[tri], uv[tri]])
            rem = poly
            outside = []
            for start, stop in zip(hole, np.roll(hole, -1, axis=0)):
                rem, ex = halfplane(rem, start, stop - start)
                if len(ex) >= 3:
                    outside.append(ex)
                if len(rem) < 3:
                    break
            if len(rem) < 3:
                continue
            made = []

            def vertex(row):
                i = len(pat.pts)
                pat.pts.append(row[:3])
                pat.tex.append(row[3:])
                return i

            for face in outside:
                ids = [vertex(row) for row in face]
                for j in range(1, len(ids) - 1):
                    if (
                        np.linalg.norm(
                            np.cross(
                                face[j][:3] - face[0][:3], face[j + 1][:3] - face[0][:3]
                            )
                        )
                        > 1e-14
                    ):
                        made.append((ids[0], ids[j], ids[j + 1]))
            # Only the top ply supplies the walls. Each edge of the hole is
            # split at the original surface triangles so it follows the cloth.
            first = tris[a:b].min()
            top = np.all((tri - first) % 24 < 12)
            if top:
                for u, v in zip(rem, rem[1:] + rem[:1]):
                    mid = (u[:2] + v[:2]) * 0.5
                    edge = np.roll(hole, -1, axis=0) - hole
                    dist = np.abs(
                        edge[:, 0] * (mid - hole)[:, 1]
                        - edge[:, 1] * (mid - hole)[:, 0]
                    ) / np.linalg.norm(edge, axis=1)
                    if dist.min() > 1e-8 or np.linalg.norm(u[:2] - v[:2]) < 1e-8:
                        continue
                    w, z = u.copy(), v.copy()
                    w[2] -= 0.0021
                    z[2] -= 0.0021
                    w[4] = z[4] = (60 + 850 * (0.55 - 0.35)) / 2048
                    ids = [vertex(x) for x in [u, v, z, w]]
                    made.extend([(ids[0], ids[1], ids[2]), (ids[0], ids[2], ids[3])])
            cuts[n + a] = made
    new = []
    groups = {}
    for key, ids in pat.pieces.items():
        start = len(new)
        for i in ids:
            new.extend(cuts.get(i, [pat.tris[i]]))
        groups[key] = list(range(start, len(new)))
    pat.tris = new
    pat.pieces = groups
