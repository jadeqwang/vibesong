"""Cut and sew the new pieces in the standing fit. Transfer them to the original bind rig."""

from pathlib import Path
import sys, json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import Delaunay, cKDTree
from ab_build import primitive, ramp
from ab_fabric import read, write, image_ref
from sleeve_cut import replace
from shirtparts import load
from contacts import Rig, poses
from proj import project
from textile import fabric as finish_textile, yoke_height
from eyelets import eyelets
import trimesh


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def edges(f):
    all_edges = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    _, i, n = np.unique(
        np.sort(all_edges, axis=1), axis=0, return_index=True, return_counts=True
    )
    return all_edges[i[n == 1]]


def swatch(phase, shade):
    return [(3330 + 72 * phase) / 4096, (60 + 850 * (shade - 0.35)) / 2048]


class Pattern:
    def __init__(self, src, suffix):
        self.r = Rig(src, meshes=["MaxShirt", "MaxBody"])
        self.g = self.r.g
        self.pr = primitive(self.g, "MaxShirt")
        self.a = self.pr["attributes"]
        self.m = self.r.M["MaxShirt"]
        self.pose = poses()["standing"]
        self.mats = self.r.mats(self.pose)
        self.v = self.r.skin("MaxShirt", self.pose)
        self.f = self.m["F"]
        self.uv = self.g.get(self.a["TEXCOORD_0"])
        pat = np.load("../astra_max7/tmp/am70" + suffix + "_pattern.npz")
        self.groups = pat["groups"]
        self.pattern = pat
        _, _, _, self.labels = load("../astra_max5/build/om42a.glb")
        self.front = self.f[(self.groups == 0) & (self.v[self.f].mean(1)[:, 2] > 0.0)]
        self.back = self.f[(self.groups == 0) & (self.v[self.f].mean(1)[:, 2] < -0.04)]
        self.bodice = trimesh.Trimesh(self.v, self.f[self.groups == 0], process=False)
        self.bodyv = self.r.skin("MaxBody", self.pose)
        self.bodyf = self.r.M["MaxBody"]["F"]
        bc = self.bodyv[self.bodyf].mean(1)
        self.bodyf = self.bodyf[(abs(bc[:, 0]) < 0.18) & (bc[:, 1] > 0.70)]
        self.sources = np.unique(self.f[(self.groups == 0) | (self.groups == 3)])
        self.kd = cKDTree(self.v[self.sources])
        self.pts = []
        self.tex = []
        self.tris = []
        self.pieces = {}
        self.name = ""
        self.land = {}
        self.ply_pairs = []

    def cut(self, name):
        self.name = name
        self.pieces[name] = []

    def vertex(self, p, phase, shade):
        i = len(self.pts)
        self.pts.append(p)
        self.tex.append(swatch(phase, shade))
        return i

    def face(self, *ids):
        self.pieces[self.name].append(len(self.tris))
        self.tris.append(ids)

    def grid(self, points, phase, shade, reverse=False):
        points = np.asarray(points)
        shape = points.shape[:2]
        phase = np.broadcast_to(phase, shape)
        shade = np.broadcast_to(shade, shape)
        ids = np.empty(shape, int)
        for i, j in np.ndindex(shape):
            ids[i, j] = self.vertex(points[i, j], phase[i, j], shade[i, j])
        for i, j in np.ndindex(shape[0] - 1, shape[1] - 1):
            a, b, c, d = ids[i, j], ids[i, j + 1], ids[i + 1, j + 1], ids[i + 1, j]
            if self.name.startswith("facing") and j >= shape[1] // 2:
                a, b, c, d = b, c, d, a
            self.face(*((a, c, b) if reverse else (a, b, c)))
            self.face(*((a, d, c) if reverse else (a, c, d)))
        return ids

    def ray(self, x, y, front=True, skin=False):
        if skin:
            v, f = self.bodyv, self.bodyf
        else:
            v, f = self.v, (self.front if front else self.back)
        t = v[f]
        hits = (
            (t[:, :, 0].min(1) <= x)
            & (t[:, :, 0].max(1) >= x)
            & (t[:, :, 1].min(1) <= y)
            & (t[:, :, 1].max(1) >= y)
        )
        t = t[hits]
        A = t[:, 1, :2] - t[:, 0, :2]
        B = t[:, 2, :2] - t[:, 0, :2]
        R = [x, y] - t[:, 0, :2]
        cross = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        den = cross(A, B)
        den[abs(den) < 1e-12] = np.inf
        u = cross(R, B) / den
        w = cross(A, R) / den
        ok = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1.000001)
        z = t[:, 0, 2] + u * (t[:, 1, 2] - t[:, 0, 2]) + w * (t[:, 2, 2] - t[:, 0, 2])
        if ok.any():
            return (np.max if front else np.min)(z[ok])
        return -1.0 if front else 1.0

    def ribbon(self, path, radius, shade, phase=0.5):
        path = np.asarray(path)
        tangent = unit(np.gradient(path, axis=0))
        side = unit(np.cross(tangent, [0, 0, 1]))
        normal = unit(np.cross(side, tangent))
        angles = np.linspace(0, 2 * np.pi, 7)
        tube = path[:, None] + radius * (
            side[:, None] * np.cos(angles)[None, :, None]
            + normal[:, None] * np.sin(angles)[None, :, None]
        )
        self.grid(tube, phase, shade, True)

    def collar(self):
        ids = np.flatnonzero(self.labels == 7)
        uv = self.uv[ids]
        V = self.v[ids]
        u = uv[:, 0]
        for side in [-1, 1]:
            select = V[:, 0] * side >= -0.002

            def rail(row, s):
                ix = select & (abs(uv[:, 1] - row) < 0.000012)
                pts = V[ix]
                us = u[ix]
                order = np.argsort(us)
                xx, ii = np.unique(us[order].round(6), return_index=True)
                t = (xx - xx[0]) / (xx[-1] - xx[0])
                p = np.array([np.interp(s, t, pts[order[ii], j]) for j in range(3)])
                # Both halves share the centre-back cut.
                if s == 0:
                    p[0] = -0.0013
                return p

            def form(s):
                root = rail(0.00586, s)
                roll = rail(0.03133, s)
                edge = rail(0.06155, s)
                a = ramp((s - 0.27) / 0.60)
                tip = ramp((s - 0.63) / 0.37)
                # Open band ends tilt forward. The returning leaf wraps towards
                # the front, letting the free point lie on the chest.
                roll += [side * 0.002 * a, 0.001 * a + 0.006 * tip, 0.007 * tip]
                root += [0, 0.002 * tip, 0.004 * tip]
                edge += [
                    -side * 0.013 * a + side * 0.015 * tip,
                    0.007 * a + 0.004 * tip,
                    0.009 * a + 0.011 * tip,
                ]
                radial = unit(np.array([roll[0], 0, roll[2] + 0.020]))
                # Give the moving neck circumference ease at the stand. Seat the
                # outside edge against the bodice along the whole shoulder.
                ease = 0.0048 * (1 - ramp((s - 0.45) / 0.4))
                root += radial * ease
                roll += radial * (ease + 0.0015)
                close, dist, face = trimesh.proximity.closest_point(
                    self.bodice, edge[None]
                )
                n = self.bodice.face_normals[face[0]].copy()
                if n @ (edge - [0, 1.22, -0.025]) < 0:
                    n = -n
                edge = close[0] + n * (0.0027 + 0.0018 * tip)
                # The bottom of the fold must pass outside the stand. At the
                # nape the stand is the furthest layer on the bare bodice.
                edge += (
                    radial
                    * max(0, 0.008 - (edge - root) @ radial)
                    * (1 - ramp((s - 0.45) / 0.34))
                )
                if s > 0.36:
                    # A turned point projects furthest laterally at the front
                    # end. Taper the fall over the shoulders on its way there.
                    edge[0] -= (
                        side
                        * 0.018
                        * np.sin(np.pi * np.clip((s - 0.36) / 0.64, 0, 1)) ** 2
                    )
                roll[1] -= 0.007 * tip
                if s > 0.65:
                    tip = ramp((s - 0.65) / 0.35)
                    edge[0] += side * 0.018 * tip
                    edge[1] += 0.010 * tip
                    front_z = self.ray(edge[0], edge[1])
                    if front_z > 0:
                        edge[2] += tip * (front_z + 0.004 - edge[2])
                return root, roll, edge, radial

            ss = np.linspace(0, 1, 53)
            shape = [form(s) for s in ss]
            root, roll, edge, rad = [np.stack(v) for v in zip(*shape)]
            self.cut("stand" + str(side))
            rows = []
            sh = []
            for h, off, shade in [
                (0, 0, 0.70),
                (0.53, 0.0007, 0.78),
                (0.92, 0.001, 0.86),
                (1, 0.0017, 0.90),
                (1, 0.003, 0.96),
                (0.92, 0.0036, 0.91),
                (0, 0.002, 0.73),
            ]:
                rows.append(root * (1 - h) + roll * h + rad * off)
                sh.append(shade)
            self.grid(
                np.swapaxes(rows, 0, 1),
                np.linspace(0.10, 0.74, len(rows)),
                sh,
                side > 0,
            )
            self.cut("leaf" + str(side))
            # Outer shell, rounded nose, returned lower ply and sewn root.
            ts = np.array(
                [0, 0.035, 0.095, 0.18, 0.30, 0.44, 0.59, 0.74, 0.86, 0.94, 0.980, 1.0]
            )
            from scipy.ndimage import gaussian_filter1d

            for rail in [roll, edge]:
                original = rail.copy()
                rail[:] = gaussian_filter1d(rail, 0.95, axis=0, mode="nearest")
                rail[[0, -1]] = original[[0, -1]]
            rows = []
            ph = []
            for t in ts:
                p = roll * (1 - t) + edge * t
                p += rad * (0.0046 * np.sin(np.pi * t) + 0.0053 * (1 - t))
                p[:, 1] += (0.0025 + 0.012 * ramp((ss - 0.65) / 0.35)) * np.sin(
                    np.pi * t
                )
                p[:, 2] += 0.005 * ramp((ss - 0.65) / 0.35) * np.sin(np.pi * t)
                # The leaf turns outside the stand through its entire depth,
                # including the sloped front sections.
                h = np.clip(
                    (p[:, 1] - root[:, 1]) / np.maximum(0.003, roll[:, 1] - root[:, 1]),
                    0,
                    1,
                )
                band = root * (1 - h[:, None]) + roll * h[:, None]
                clear = ((p - band) * rad).sum(1)
                p += rad * np.maximum(0, 0.0065 - clear)[:, None]
                p[0, 0] = -0.0013
                rows.append(p)
                front = ramp((ss - 0.24) / 0.29)
                ph.append(
                    (0.22 + t * 1.10) * (1 - front)
                    + front
                    * (
                        0.35
                        + ((p[:, 0] * side - 0.047) - 0.27 * (1.315 - p[:, 1])) / 0.029
                    )
                )
            P = np.swapaxes(rows, 0, 1)
            ph = np.array(ph).T
            # Extrude along the surface normal. Matching skin weights, row
            # spacing and triangle diagonals keep the underside behind the face.
            N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))) * side
            back = P - N * 0.00145
            back[0, :, 0] = -0.0013
            shades = np.interp(
                ts, [0, 0.06, 0.55, 0.92, 1], [0.88, 1.015, 1, 0.97, 0.91]
            )
            shading = shades * (
                1
                - 0.12
                * np.exp(-(((ss[:, None] - 0.95) / 0.10) ** 2))
                * np.sin(np.pi * ts) ** 2
            )
            outer = self.grid(P, ph, shading, side > 0)
            inner = self.grid(back, ph, 0.62 + 0.08 * ts, side < 0)
            self.ply_pairs.extend(zip(outer.ravel(), inner.ravel()))
            # Turn the two raw cut edges and join the plies at each point.
            for top_edge, bottom_edge, phase in [
                (P[:, -1], back[:, -1], ph[:, -1]),
                (P[-1], back[-1], ph[-1]),
                (P[:, 0], back[:, 0], ph[:, 0]),
            ]:
                self.grid(np.stack([top_edge, bottom_edge]), phase, 0.77, side < 0)
            self.land["leaf_indices" + str(side)] = [
                int(outer[-1, 0]),
                int(outer[-1, -1]),
            ]
            self.land["roll" + str(side)] = roll[-1].tolist()
            self.land["tip" + str(side)] = edge[-1].tolist()

    def fronts(self):
        # Two folded fronts can be followed from the unfastened top button to
        # the hem. Their centres diverge above the first closed button.
        stations = np.array(
            [
                0.748,
                0.785,
                0.85,
                0.93,
                1.01,
                1.09,
                1.17,
                1.21,
                1.235,
                1.251,
                1.271,
                1.290,
                1.309,
                1.317,
            ]
        )
        center = np.array(
            [
                0.004,
                0.002,
                -0.003,
                -0.003,
                -0.004,
                -0.004,
                -0.004,
                -0.003,
                -0.001,
                0.001,
                0.001,
                0.001,
                0.001,
                0.001,
            ]
        )
        gap = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0.004, 0.014, 0.027, 0.040, 0.047])
        cs = PchipInterpolator(stations, center)
        gs = PchipInterpolator(stations, gap)
        lo, hi = stations[[0, -1]]

        def point(side, y, u):
            c = float(cs(y))
            g = float(
                gs(
                    min(
                        hi,
                        y
                        + 0.011
                        * ramp((y - 1.18) / 0.04)
                        * (1 - ramp((y - 1.26) / 0.05)),
                    )
                )
            )
            # At the hem the last button opens into a short split.
            split = 0.003 * ramp((0.795 - y) / 0.047)
            width = 0.0215 + 0.005 * ramp((y - 1.22) / 0.05)
            inner = c + side * (g + split - 0.0098 * (1 - ramp((y - 1.227) / 0.027)))
            x = inner + side * u * width
            # Smooth the stand over the small dimples in the old facing.
            probes = [
                self.ray(c + side * (g + off), y) for off in [0.014, 0.024, 0.035]
            ]
            valid = [z for z in probes if z > -0.1]
            zbase = max(valid) if valid else 0.067
            zcloth = self.ray(x, y)
            zskin = self.ray(x, y, skin=True)
            z = max(
                (zbase - 0.0014) if zcloth < -0.1 else zcloth + 0.00045, zskin + 0.0035
            )
            z += 0.0032 * ramp((y - 1.22) / 0.045) * np.sin(np.pi * u)
            depth = (0.0054 if side == 1 else 0.0016) + 0.0025 * ramp(
                (y - 1.225) / 0.047
            ) * (1 - u)
            return np.array([x, y, z + depth])

        self.frontpoint = point
        for side in [-1, 1]:
            self.cut("facing" + str(side))
            ys = np.unique(np.r_[np.linspace(lo, hi, 75), stations])
            outer = np.array(
                [0, 0.035, 0.09, 0.18, 0.32, 0.45, 0.57, 0.70, 0.82, 0.89, 0.97, 1]
            )
            U = np.r_[outer, outer[::-1]]
            shades = np.r_[
                [0.74, 0.88, 0.96, 1, 1, 0.995, 1, 1, 0.98, 0.97, 0.91, 0.81],
                np.full(len(outer), 0.68),
            ]
            grid = []
            phase = []
            for y in ys:
                surface = np.array([point(side, y, u) for u in outer])
                row = np.vstack([surface, surface[::-1] - [0, 0, 0.0021]])
                grid.append(row)
                phase.append(
                    [0.50 + 1.05 * (u - 0.51) * ramp((y - 1.213) / 0.067) for u in U]
                )
            ids = self.grid(
                grid,
                phase,
                np.array(shades)[None, :]
                * (
                    1
                    - 0.16
                    * ramp((ys[:, None] - 1.228) / 0.035)
                    * (1 - np.array(U)[None, :]) ** 2
                ),
                side < 0,
            )
            self.ply_pairs.extend(
                zip(ids[:, : len(outer)].ravel(), ids[:, len(outer) :][:, ::-1].ravel())
            )
            self.cut("placket topstitch" + str(side))
            # The continuous lockstitch is sunk into the folded edge.
            for j in [2, 9]:
                rail = np.array(grid)[:, j] + [0, 0, 0.00022]
                self.ribbon(rail, 0.00042, 0.79)
        self.land["closure"] = point(1, 1.235, 0).tolist()

    def button(self, p, open_button=False):
        # Perforate a single planar cap, bevel the rim and finish all four bores.
        radius = 0.0053
        n = 36
        circ = lambda n: np.c_[
            np.cos(np.arange(n) * 2 * np.pi / n), np.sin(np.arange(n) * 2 * np.pi / n)
        ]
        dirs = circ(n)
        centres = np.array(
            [[x, y] for x in [-0.00145, 0.00145] for y in [-0.00145, 0.00145]]
        )
        holes = np.concatenate([c + 0.00075 * circ(10) for c in centres])
        planar = np.vstack([dirs * 0.00415, holes])
        tri = Delaunay(planar).simplices
        cent = planar[tri].mean(1)
        tri = tri[
            np.linalg.norm(cent[:, None] - centres[None], axis=2).min(1) > 0.00074
        ]
        cap = [self.vertex(p + [x, y, 0.00145], 0.50, 1.07) for x, y in planar]
        for a, b, c in tri:
            self.face(cap[a], cap[b], cap[c])
        radii = np.array([0.00415, 0.00447, 0.00495, radius, radius, 0.00495, 0.00415])
        heights = np.array([0.00145, 0.00185, 0.00205, 0.00170, 0.0004, 0, 0])
        ring = p + np.concatenate(
            [
                radii[:, None, None] * dirs[None],
                np.broadcast_to(heights[:, None, None], (7, n, 1)),
            ],
            axis=2,
        )
        self.grid(
            np.concatenate([ring, ring[:, :1]], axis=1),
            0.5,
            np.array([1.07, 1.12, 1.13, 1.04, 0.83, 0.72, 0.76])[:, None],
            True,
        )
        for c in centres:
            q = c + 0.00075 * circ(10)
            q = np.vstack([q, q[0]])
            well = np.array([p + np.c_[q, np.full(len(q), h)] for h in [0.00145, 0]])
            self.grid(well, 0.5, np.array([0.67, 0.47])[:, None])
        # Underside repeats the perforated cap.
        under = [self.vertex(p + [x, y, 0], 0.5, 0.73) for x, y in planar]
        for a, b, c in tri:
            self.face(under[c], under[b], under[a])
        for axis in [-1, 1]:
            t = np.linspace(-1, 1, 9)
            self.ribbon(
                p
                + np.c_[
                    t * 0.00145,
                    axis * t * 0.00145,
                    0.0014 + 0.00057 * (1 - t * t) + 0.00013 * axis,
                ],
                0.00029,
                0.84,
            )

    def closure(self):
        rows = [1.176, 1.094, 1.012, 0.930, 0.848]
        self.land["buttons"] = []
        for idx, (side, y, u) in enumerate(
            [(-1, 1.241, 0.38)] + [(1, y, 0.44) for y in rows]
        ):
            self.cut("buttonhole" + str(idx))
            p = self.frontpoint(side, y, u)
            t = np.linspace(0, 2 * np.pi, 37)
            if idx:
                self.ribbon(
                    p + np.c_[0.00065 * np.cos(t), 0.0063 * np.sin(t), 0 * t + 0.0004],
                    0.00042,
                    0.64,
                )
            self.cut("button" + str(idx))
            self.button(p + [0, 0, 0.0006])
            self.land["buttons"].append(p.tolist())
        self.cut("open buttonhole")
        p = self.frontpoint(1, 1.243, 0.41)
        self.ribbon(
            p
            + np.c_[
                0.00065 * np.cos(t) + 0.0026 * np.sin(t),
                0.0051 * np.sin(t),
                t * 0 + 0.00055,
            ],
            0.00055,
            0.54,
        )

    def pocket(self):
        self.cut("patch pocket")
        us = np.linspace(0, 1, 23)
        vs = np.unique(np.r_[np.linspace(0, 1, 32), 0.018, 0.93, 0.97])

        def pt(u, v):
            x = 0.042 + 0.085 * u
            top = 1.194 - 0.009 * u
            bottom = 1.096 - 0.020 * (1 - abs(2 * u - 1)) - 0.004 * u
            y = top * v + bottom * (1 - v)
            z = self.ray(x, y)
            return np.array([x, y, z + 0.00145 + 0.0011 * np.sin(np.pi * u) * v**3])

        P = np.array([[pt(u, v) for u in us] for v in vs])
        phase = (P[:, :, 0] - 0.004) / 0.032 + 0.08
        self.grid(
            P,
            phase,
            np.interp(
                vs,
                [0, 0.018, 0.06, 0.89, 0.93, 0.97, 1],
                [0.77, 0.92, 0.99, 1, 0.96, 0.99, 0.94],
            )[:, None],
        )
        for a in [P[0], P[-1], P[:, 0], P[:, -1]]:
            u = (a[:, 0] - 0.004) / 0.032 + 0.08
            self.grid(np.stack([a, a - [0, 0, 0.0015]]), u, 0.64)
        self.cut("pocket stitching")
        for rail in [
            [pt(u, 0.93) for u in us],
            [pt(u, 0.040) for u in us],
            [pt(0.026, v) for v in vs],
            [pt(0.974, v) for v in vs],
        ]:
            self.ribbon(np.array(rail) + [0, 0, 0.00018], 0.00032, 0.86)

    def seam(self):
        self.cut("back yoke seam")
        x = np.linspace(-0.153, 0.150, 89)
        y = yoke_height(x)
        p = np.array([[a, b, self.ray(a, b, False) - 0.00055] for a, b in zip(x, y)])
        p = p[p[:, 2] < 0]
        self.ribbon(p, 0.00052, 0.81)
        self.ribbon(p + [0, 0.0023, -0.0001], 0.00027, 0.89)
        self.cut("turned shirttail")
        # Close the exposed lower cut with a turned-under return matching its
        # existing front/back arcs and both raised side vents.
        for a, b in edges(self.f[self.groups == 0]):
            v = self.v[[a, b]]
            if max(v[:, 1]) > 0.833 or abs(v[0, 1] - v[1, 1]) > 0.027:
                continue
            n = unit((v - np.array([0, 0, -0.035])))
            n[:, 1] = 0
            n = unit(n)
            shell = np.stack(
                [
                    v + n * 0.00055,
                    v - n * 0.00060 + [0, -0.0005, 0],
                    v - n * 0.0019 + [0, 0.002, 0],
                ]
            )
            self.grid(
                shell, (v[:, 0] - 0.004) / 0.032, np.array([0.90, 0.72, 0.66])[:, None]
            )

    def export(self, out):
        p = np.array(self.pts)
        F = np.array(self.tris)
        src = self.sources
        d, ii = self.kd.query(p, k=8)
        idx = src[ii]
        w = 1 / (0.0025 + d) ** 3
        w /= w.sum(1)[:, None]
        js = self.m["J"][idx]
        ws = self.m["W"][idx] * w[:, :, None]
        mix = np.zeros((len(p), len(self.r.names)))
        for j in range(8):
            for k in range(4):
                np.add.at(mix, (np.arange(len(p)), js[:, j, k]), ws[:, j, k])
        joints = np.argsort(-mix, axis=1, kind="stable")[:, :4]
        weights = np.take_along_axis(mix, joints, axis=1)
        weights /= weights.sum(1)[:, None]
        top, bottom = np.array(self.ply_pairs).T
        joints[bottom] = joints[top]
        weights[bottom] = weights[top]
        mat = np.einsum("nj,njab->nab", weights, self.mats[joints])
        bind = np.linalg.solve(mat[:, :3, :3], (p - mat[:, :3, 3])[..., None])[:, :, 0]
        normal = np.zeros_like(bind)
        q = bind[F]
        nf = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        for k in range(3):
            np.add.at(normal, F[:, k], nf)
        normal = unit(normal)
        normal[np.linalg.norm(normal, axis=1) < 0.1] = [0, 0, 1]
        more = dict(
            POSITION=bind,
            NORMAL=normal,
            TEXCOORD_0=self.tex,
            JOINTS_0=joints,
            WEIGHTS_0=weights,
        )
        for key, ai in self.a.items():
            replace(self.g, ai, np.vstack([self.g.get(ai), more[key]]))
        keep = self.groups != 3
        replace(self.g, self.pr["indices"], np.vstack([self.f[keep], F + len(self.v)]))
        tag = Path(out).stem
        Path("audit/" + tag + "_pieces.json").write_text(
            json.dumps(
                {
                    k: [int(keep.sum() + min(v)), int(keep.sum() + max(v) + 1)]
                    for k, v in self.pieces.items()
                    if v
                },
                indent=1,
            )
        )
        Path("audit/" + tag + "_landmarks.json").write_text(
            json.dumps(self.land, indent=1)
        )
        im = image_ref(self.g, "MaxShirt")
        img = read(self.g, im)
        xx = np.arange(2592, 4080)
        yy = np.arange(1024)
        wave = ramp(0.5 + 2.6 * np.cos(2 * np.pi * (xx - 3330) / 72))
        fabric = (
            np.array([182, 187, 197]) * (1 - wave[:, None])
            + np.array([175, 151, 135]) * wave[:, None]
        )
        grain = (
            np.random.default_rng(903).normal(0, 0.007, (len(yy), len(xx)))
            + 0.004 * np.sin(xx * 2.1)
            + 0.004 * np.sin(yy[:, None] * 1.9)
        )
        img[:1024, 2592:4080] = np.clip(
            fabric[None] * ((0.35 + (yy - 60) / 850)[:, None] + grain)[:, :, None],
            0,
            255,
        )
        finish_textile(self, img)
        write(self.g, im, img)
        self.g.save(out)


def build(suffix, tag="am90"):
    src = "build/eyes_am70" + suffix + ".glb"
    pat = Pattern(src, suffix)
    pat.collar()
    pat.fronts()
    pat.closure()
    pat.pocket()
    pat.seam()
    eyelets(pat)
    pat.export("build/" + tag + suffix + ".glb")


if __name__ == "__main__":
    build(*sys.argv[1:]) if len(sys.argv) > 1 else build("")
