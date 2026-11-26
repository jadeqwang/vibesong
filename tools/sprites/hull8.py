#!/usr/bin/env python
"""hull8.py: 8-direction pixel-art turnaround -> coloured voxel figure by silhouette carving.

Input : a folder holding {south,south-east,east,north-east,north,north-west,west,south-west}.png
        (RGBA, transparent background, same canvas size). The folder itself, or a parent that
        contains Idle/rotations/ or rotations/, may be given.
Output: <out>/<variant>_s<scale>.npz (+ .vox), review sheets, diagnostics, metrics JSON.

CONVENTIONS (worked out from the jade_v3_hi sprites, see report)
  Direction name = the way the character FACES on screen. south = facing the viewer.
  theta = 0 (south), 45 (south-east), 90 (east) ... 315 (south-west).
  Character frame: +Z = her front, +X = her LEFT (image-right in the south view), +Y = up.
  View theta shows  u (image right) =  X cos(theta) + Z sin(theta)
                    t (toward viewer)= -X sin(theta) + Z cos(theta)
  so the camera sits at direction (-sin(theta), 0, cos(theta)) from her: east shows her RIGHT side
  (round black patch), west her LEFT side (orange rectangular patch).
  Optional oblique term: image row += shear * t (camera slightly above eye level).
  Grid arrays are indexed [j, i, k] = [row from top (image rows), X index, Z index].

Usage examples: see engine/out/review/chars3d_r7/hull/run.sh
"""
import argparse
import json
import math
import os
import struct
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.interpolate import CubicSpline

DIRS = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
BG = (70, 72, 84)
T0 = time.time()


def log(*a):
    print('[%6.1fs]' % (time.time() - T0), *a, flush=True)


# ----------------------------------------------------------------------------- loading

def find_rot_dir(folder):
    for sub in ('', 'rotations', os.path.join('Idle', 'rotations')):
        d = os.path.join(folder, sub)
        if os.path.exists(os.path.join(d, 'south.png')):
            return d
    raise SystemExit('no south.png under ' + folder)


def load_views(folder):
    d = find_rot_dir(folder)
    views = []
    for i, name in enumerate(DIRS):
        rgba = np.array(Image.open(os.path.join(d, name + '.png')).convert('RGBA'))
        views.append(dict(name=name, theta=45.0 * i, rgba=rgba, sil=rgba[..., 3] > 127))
    return views


def clean_colour(rgba, band=1, dark=50):
    """Remove the dark sprite outline: dark pixels within `band` px of the silhouette edge are
    replaced by the nearest non-outline silhouette pixel; the result is also extended outwards
    (nearest fill) so slightly-outside samples get a sane colour. Returns (rgb, outline_mask)."""
    sil = rgba[..., 3] > 127
    rgb = rgba[..., :3].astype(np.float32)
    luma = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    d_in = ndi.distance_transform_edt(sil)
    outline = sil & (d_in <= band) & (luma < dark)
    outline |= sil & (d_in <= band + 1) & (luma < 12)
    valid = sil & ~outline
    idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    out = rgba[..., :3][idx[0], idx[1]]
    return out, outline


# ----------------------------------------------------------------------------- geometry

class Geo:
    """Grid + per-view projection maps."""

    def __init__(self, views, reg, scale=1):
        self.s = s = scale
        self.H0, self.W0 = views[0]['sil'].shape
        self.H, self.W = self.H0 * s, self.W0 * s
        self.N = N = int(reg.get('grid_n', 128)) * s
        self.ci = self.ck = N // 2
        self.shear = float(reg.get('shear', 0.0))
        X = (np.arange(N) - self.ci).astype(np.float32)
        Z = (np.arange(N) - self.ck).astype(np.float32)
        self.cols, self.roff, self.tmap, self.dy = [], [], [], []
        for v, view in enumerate(views):
            th = math.radians(view['theta'])
            c, sn = math.cos(th), math.sin(th)
            u = X[:, None] * c + Z[None, :] * sn
            t = -X[:, None] * sn + Z[None, :] * c
            cx = reg['cx'][v] * s + (s - 1) / 2.0
            self.cols.append(np.floor(u + cx + 0.5).astype(np.int32))
            self.roff.append(np.floor(self.shear * t + 0.5).astype(np.int32))
            self.tmap.append(t)
            self.dy.append(int(reg['dy'][v]) * s)

    def gather(self, v, img):
        """Back-project a 2D image (H,W) of view v into the grid -> (H,N,N)."""
        rows = np.arange(self.H, dtype=np.int32)[:, None, None] + (self.roff[v] + self.dy[v])[None]
        cols = self.cols[v][None]
        ok = (rows >= 0) & (rows < self.H) & (cols >= 0) & (cols < self.W)
        out = img[np.clip(rows, 0, self.H - 1), np.clip(cols, 0, self.W - 1)]
        if out.dtype == bool:
            out &= ok
        return out

    def pix(self, v, j, i, k, ddx=0, ddy=0):
        """Pixel (row, col) of voxels (j,i,k) in view v."""
        return j + self.roff[v][i, k] + self.dy[v] + ddy, self.cols[v][i, k] + ddx

    def reproject(self, v, occ=None, vox=None):
        if vox is None:
            vox = np.nonzero(occ)
        r, c = self.pix(v, *vox)
        ok = (r >= 0) & (r < self.H) & (c >= 0) & (c < self.W)
        R = np.zeros(self.H * self.W, bool)
        R[r[ok] * self.W + c[ok]] = True
        return R.reshape(self.H, self.W)


def up(img, s):
    return img if s == 1 else img.repeat(s, 0).repeat(s, 1)


def initial_reg(views, grid_n=128):
    cx, dy = [], []
    floor = max(np.nonzero(v['sil'].any(1))[0].max() for v in views)
    for v in views:
        ys, xs = np.nonzero(v['sil'])
        cx.append(float(round(xs.mean())))
        dy.append(0)
    return dict(cx=cx, dy=dy, shear=0.0, grid_n=grid_n, floor_row=int(floor), note='initial: centroid axis, raw rows')


def score_reg(views, reg):
    """Silhouette pixels left unexplained by the strict hull (lower is better)."""
    geo = Geo(views, reg, 1)
    occ = np.ones((geo.H, geo.N, geo.N), bool)
    for v in range(8):
        occ &= geo.gather(v, views[v]['sil'])
    vox = np.nonzero(occ)
    miss = 0
    for v in range(8):
        miss += int(views[v]['sil'].sum() - geo.reproject(v, vox=vox).sum())
    return miss, int(occ.sum())


def align(views, reg, sweeps=3, rx=5, ry=3, fixed_dx=(0, 2), fixed_dy=(0,), verbose=True):
    """Coordinate descent on per-view (dx, dy) minimising unexplained silhouette pixels of the
    strict hull. South is the reference (dx=dy=0); east's dx is fixed too (it only sets the Z
    origin). Everything is done at 1 voxel per sprite pixel."""
    reg = json.loads(json.dumps(reg))
    total_sil = sum(int(v['sil'].sum()) for v in views)
    for sweep in range(sweeps):
        changed = False
        geo = Geo(views, reg, 1)
        occs = [geo.gather(v, views[v]['sil']) for v in range(8)]
        for v in range(8):
            O = np.ones_like(occs[0])
            for w in range(8):
                if w != v:
                    O &= occs[w]
            vox = np.nonzero(O)
            flat = []
            for w in range(8):
                r, c = geo.pix(w, *vox)
                flat.append(np.clip(r, 0, geo.H - 1) * geo.W + np.clip(c, 0, geo.W - 1))
            r0, c0 = geo.pix(v, *vox)
            sil = views[v]['sil']
            best = None
            dxs = [0] if v in fixed_dx else range(-rx, rx + 1)
            dys = [0] if v in fixed_dy else range(-ry, ry + 1)
            for ddx in dxs:
                for ddy in dys:
                    rr = np.clip(r0 + ddy, 0, geo.H - 1)
                    cc = np.clip(c0 + ddx, 0, geo.W - 1)
                    keep = sil[rr, cc]
                    expl = 0
                    for w in range(8):
                        R = np.zeros(geo.H * geo.W, bool)
                        R[flat[w][keep]] = True
                        expl += int(R.sum())
                    # tiny preference for staying put
                    key = (expl - 0.01 * (abs(ddx) + abs(ddy)))
                    if best is None or key > best[0]:
                        best = (key, ddx, ddy, expl)
            _, ddx, ddy, expl = best
            if ddx or ddy:
                changed = True
                reg['cx'][v] += ddx
                reg['dy'][v] += ddy
                geo = Geo(views, reg, 1)
                occs[v] = geo.gather(v, sil)
            if verbose:
                log('  align sweep %d %-10s d=(%+d,%+d) cx=%.0f dy=%d unexplained=%d (%.2f%%)' % (
                    sweep, views[v]['name'], ddx, ddy, reg['cx'][v], reg['dy'][v], total_sil - expl,
                    100.0 * (total_sil - expl) / total_sil))
        if not changed:
            break
    reg['note'] = 'aligned'
    return reg


# ----------------------------------------------------------------------------- carving

def dilate2d(m, r):
    if r <= 0:
        return m
    return ndi.binary_dilation(m, structure=np.ones((3, 3), bool), iterations=r)


def view_occs(views, geo, dil=0, only=None):
    out = []
    for v in range(8):
        sil = up(dilate2d(views[v]['sil'], dil[v] if isinstance(dil, (list, tuple)) else dil), geo.s)
        out.append(geo.gather(v, sil))
    return out


def carve_strict(views, geo):
    occ = np.ones((geo.H, geo.N, geo.N), bool)
    for v in range(8):
        occ &= geo.gather(v, up(views[v]['sil'], geo.s))
    return occ


def carve_votes(views, geo, dil=0):
    votes = np.zeros((geo.H, geo.N, geo.N), np.uint8)
    for v in range(8):
        sil = up(dilate2d(views[v]['sil'], dil), geo.s)
        votes += geo.gather(v, sil)
    return votes


def round_slices(occ, geo, n_fine=32, tol=0.5):
    """Per height slice and connected component, replace the octagonal cross-section that 8 views
    give by a rounder one: the support function is known in 8 directions; interpolate it
    periodically (cubic) and carve with the interpolated half-planes in between."""
    out = occ.copy()
    N = geo.N
    X = (np.arange(N) - geo.ci).astype(np.float32)[:, None] * np.ones((1, N), np.float32)
    Z = (np.arange(N) - geo.ck).astype(np.float32)[None, :] * np.ones((N, 1), np.float32)
    a8 = np.arange(8) * (math.pi / 4)
    af = np.arange(n_fine) * (2 * math.pi / n_fine)
    fine_only = [m for m in range(n_fine) if (m * 8) % n_fine != 0]
    st = np.ones((3, 3), bool)
    for j in np.nonzero(occ.any((1, 2)))[0]:
        lab, n = ndi.label(occ[j], structure=st)
        if n == 0:
            continue
        sl = out[j]
        for comp, box in enumerate(ndi.find_objects(lab), 1):
            m = lab[box] == comp
            if m.sum() < 12:
                continue
            x = X[box][m]
            z = Z[box][m]
            ctr = (x.mean(), z.mean())
            x0, z0 = x - ctr[0], z - ctr[1]
            h8 = np.array([(x0 * math.cos(a) + z0 * math.sin(a)).max() for a in a8])
            cs = CubicSpline(np.append(a8, 2 * math.pi), np.append(h8, h8[0]), bc_type='periodic')
            keep = np.ones(m.sum(), bool)
            for mi in fine_only:
                a = af[mi]
                keep &= (x0 * math.cos(a) + z0 * math.sin(a)) <= float(cs(a)) + tol
            sub = sl[box]
            mm = m.copy()
            mm[m] = keep
            sub[m & ~mm] = False
    return out


def complete_silhouettes(occ, votes, views, geo, order, min_votes=5, thick=3):
    """Make the hull explain every silhouette pixel of the views in `order`: for each sprite pixel
    the hull does not cover, add a thin slab on that pixel's ray where the other views agree most
    (max vote count), centred on the middle of the best-supported run."""
    occ = occ.copy()
    added = {}
    H, N, W = geo.H, geo.N, geo.W
    jj = np.arange(H, dtype=np.int32)[:, None, None]
    for v in order:
        sil = up(views[v]['sil'], geo.s)
        miss = sil & ~geo.reproject(v, occ)
        if not miss.any():
            added[views[v]['name']] = 0
            continue
        cand = geo.gather(v, miss)
        vox = np.nonzero(cand)
        r, c = geo.pix(v, *vox)
        flat = r * W + c
        vt = votes[vox]
        raymax = np.zeros(H * W, np.uint8)
        np.maximum.at(raymax, flat, vt)
        sel = (vt == raymax[flat]) & (vt >= min_votes)
        vox = tuple(a[sel] for a in vox)
        flat = flat[sel]
        t = geo.tmap[v][vox[1], vox[2]]
        o = np.lexsort((t, flat))
        flat_s, t_s = flat[o], t[o]
        starts = np.nonzero(np.r_[True, flat_s[1:] != flat_s[:-1]])[0]
        ends = np.r_[starts[1:], len(flat_s)]
        med = t_s[(starts + ends - 1) // 2]
        grp = np.repeat(np.arange(len(starts)), ends - starts)
        keep = np.abs(t_s - med[grp]) <= thick * geo.s / 2.0
        sel_vox = tuple(a[o][keep] for a in vox)
        occ[sel_vox] = True
        added[views[v]['name']] = int(keep.sum())
    return occ, added


def surface_samples(occ, views, geo, P, cleaned):
    """Surface voxels of occ with normals and, per view, pixel / visibility / n.cam / colour."""
    s = geo.s
    box = crop_box(occ, pad=6 * s)
    o = occ[box]
    off = [b.start for b in box]
    surf = o & ~ndi.binary_erosion(o, border_value=0)
    g = ndi.gaussian_filter(o.astype(np.float32), P.normal_sigma * s)
    gj, gi, gk = np.gradient(g)
    sv = np.nonzero(surf)
    n = np.stack([-gi[sv], gj[sv], -gk[sv]], 1)  # (X, Yup, Z)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    J, I, K = sv[0] + off[0], sv[1] + off[1], sv[2] + off[2]
    phi = math.atan(geo.shear)
    per = []
    for v in range(8):
        th = math.radians(views[v]['theta'])
        cam = np.array([-math.sin(th) * math.cos(phi), math.sin(phi), math.cos(th) * math.cos(phi)], np.float32)
        r, c = geo.pix(v, J, I, K)
        r = np.clip(r, 0, geo.H - 1)
        c = np.clip(c, 0, geo.W - 1)
        t = geo.tmap[v][I, K]
        flat = r * geo.W + c
        dm = np.full(geo.H * geo.W, -1e9, np.float32)
        np.maximum.at(dm, flat, t)
        vis = t >= dm[flat] - P.depth_tol * s
        per.append(dict(r=r, c=c, vis=vis, ndc=np.clip(n @ cam, 0, 1), inside=up(views[v]['sil'], s)[r, c]))
    return (J, I, K), n, per


def photo_carve(occ, views, geo, P):
    """Colour-consistency carving (space-carving flavour, deliberately conservative): a surface
    voxel is removed when the view that sees it best and another view that also sees it show
    flagrantly different colours there (e.g. white sleeve vs navy trousers), even allowing a
    few pixels of slack. Rays of every view keep at least a few voxels, so no silhouette opens."""
    s = geo.s
    occ = occ.copy()
    cleaned = [up(clean_colour(v['rgba'], P.outline_band)[0], s).astype(np.float32) for v in views]
    nb = P.pc_slack * s
    offs = [(a, b) for a in range(-nb, nb + 1, s) for b in range(-nb, nb + 1, s)]
    removed = []
    for it in range(P.pc_iters):
        (J, I, K), n, per = surface_samples(occ, views, geo, P, cleaned)
        sc = np.stack([(p['ndc'] + 0.03) * np.where(p['vis'], 1, 0.02) * (P.card_bias if v % 2 == 0 else 1) for v, p in enumerate(per)], 1)
        A = sc.argmax(1)
        colA = np.zeros((len(A), 3), np.float32)
        rA = np.zeros(len(A), np.int32)
        cA = np.zeros(len(A), np.int32)
        for v in range(8):
            m = A == v
            colA[m] = cleaned[v][per[v]['r'][m], per[v]['c'][m]]
        bad = np.zeros(len(A), bool)
        for B in range(8):
            pb = per[B]
            cand = pb['vis'] & (pb['ndc'] > P.pc_min_ndc) & (A != B) & pb['inside']
            if not cand.any():
                continue
            idx = np.nonzero(cand)[0]
            r, c = pb['r'][idx], pb['c'][idx]
            colB = cleaned[B][r, c]
            d1 = np.full(len(idx), 1e9, np.float32)   # A's colour vs B's neighbourhood
            d2 = np.full(len(idx), 1e9, np.float32)   # B's colour vs A's neighbourhood
            for v in range(8):
                mm = A[idx] == v
                if not mm.any():
                    continue
                ra, ca = per[v]['r'][idx[mm]], per[v]['c'][idx[mm]]
                for (a, b) in offs:
                    rr = np.clip(r[mm] + a, 0, geo.H - 1)
                    cc = np.clip(c[mm] + b, 0, geo.W - 1)
                    d1[mm] = np.minimum(d1[mm], np.linalg.norm(cleaned[B][rr, cc] - colA[idx[mm]], axis=1))
                    rr = np.clip(ra + a, 0, geo.H - 1)
                    cc = np.clip(ca + b, 0, geo.W - 1)
                    d2[mm] = np.minimum(d2[mm], np.linalg.norm(cleaned[v][rr, cc] - colB[mm], axis=1))
            bad[idx[(d1 > P.pc_thr) & (d2 > P.pc_thr)]] = True
        # keep every ray of every view at least pc_keep voxels thick
        vox = np.nonzero(occ)
        for v in range(8):
            r, c = geo.pix(v, *vox)
            cnt = np.bincount(np.clip(r, 0, geo.H - 1) * geo.W + np.clip(c, 0, geo.W - 1), minlength=geo.H * geo.W)
            bad &= cnt[per[v]['r'] * geo.W + per[v]['c']] > P.pc_keep * s
        nbad = int(bad.sum())
        removed.append(nbad)
        if nbad == 0:
            break
        occ[J[bad], I[bad], K[bad]] = False
        if nbad < 20:
            break
    return occ, removed


def drop_floaters(occ, min_frac=0.0005):
    lab, n = ndi.label(occ, structure=np.ones((3, 3, 3), bool))
    if n <= 1:
        return occ, 0
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    keep = sizes >= max(8, min_frac * sizes.sum())
    keep[0] = False
    return keep[lab], int(n - keep.sum())


def build_variant(name, views, geo, P):
    info = {}
    if name == 'strict':
        occ = carve_strict(views, geo)
    elif name == 'dil1':
        occ = carve_votes(views, geo, 1) >= 8
    elif name == 'vote7':
        occ = carve_votes(views, geo, 0) >= 7
    elif name == 'tolerant':
        occ = carve_votes(views, geo, 1) >= 7
    elif name in ('refined', 'refined_noround'):
        # cardinals strict; diagonals dilated by P.diag_dil and >= P.diag_need of 4 must agree
        occ = np.ones((geo.H, geo.N, geo.N), bool)
        for v in (0, 2, 4, 6):
            occ &= geo.gather(v, up(dilate2d(views[v]['sil'], P.card_dil), geo.s))
        dv = np.zeros(occ.shape, np.uint8)
        for v in (1, 3, 5, 7):
            dv += geo.gather(v, up(dilate2d(views[v]['sil'], P.diag_dil), geo.s))
        occ &= dv >= P.diag_need
        del dv
        hull = occ
        if name == 'refined' and P.round:
            before = int(occ.sum())
            occ = round_slices(occ, geo)
            info['rounding_removed_frac'] = round(float(1 - occ.sum() / before), 4)
        if name == 'refined' and P.smooth3d > 0:
            # remove row-to-row jitter: gaussian + threshold, never growing more than 1 voxel
            # beyond the un-rounded hull (so gaps such as the one between the legs stay open)
            sg = P.smooth3d * geo.s
            g = ndi.gaussian_filter(occ.astype(np.float32), (sg * P.smooth_vert, sg, sg))
            occ = (g > P.smooth_thr) & ndi.binary_dilation(hull, iterations=1)
            del g
        if name == 'refined' and P.photo:
            pre = occ
            occ, removed = photo_carve(occ, views, geo, P)
            info['photo_carve_removed_per_iter'] = removed
            g = ndi.gaussian_filter(occ.astype(np.float32), 0.8 * geo.s)
            occ = (g > 0.5) & pre
            del g, pre
        if P.complete:
            votes = carve_votes(views, geo, 1)
            order = [0, 4, 2, 6] + ([1, 3, 5, 7] if P.complete == 'all' else [])
            occ, added = complete_silhouettes(occ, votes, views, geo, order, P.complete_votes, P.complete_thick)
            info['completion_added_voxels'] = added
            del votes
    else:
        raise SystemExit('unknown variant ' + name)
    occ, nfl = drop_floaters(occ)
    info['floaters_dropped'] = nfl
    info['voxels'] = int(occ.sum())
    return occ, info


def metrics(occ, views, geo):
    out = {}
    vox = np.nonzero(occ)
    tm = tx = ts = 0
    for v in range(8):
        sil = up(views[v]['sil'], geo.s)
        R = geo.reproject(v, vox=vox)
        miss = int((sil & ~R).sum())
        extra = int((R & ~sil).sum())
        iou = float((sil & R).sum() / (sil | R).sum())
        out[views[v]['name']] = dict(iou=round(iou, 4), missing_px=miss, extra_px=extra,
                                     missing_pct=round(100.0 * miss / sil.sum(), 2),
                                     extra_pct=round(100.0 * extra / sil.sum(), 2))
        tm += miss
        tx += extra
        ts += int(sil.sum())
    out['all'] = dict(missing_pct=round(100.0 * tm / ts, 2), extra_pct=round(100.0 * tx / ts, 2),
                      mean_iou=round(float(np.mean([out[v['name']]['iou'] for v in views])), 4))
    return out


def diag_image(occ, views, geo, zoom=2):
    """Per view: grey = sprite & hull, red = sprite only (lost), blue = hull only (extra)."""
    tiles = []
    vox = np.nonzero(occ)
    for v in range(8):
        sil = up(views[v]['sil'], geo.s)
        R = geo.reproject(v, vox=vox)
        im = np.zeros(sil.shape + (3,), np.uint8)
        im[:] = (30, 30, 34)
        im[sil & R] = (150, 150, 150)
        im[sil & ~R] = (255, 40, 40)
        im[R & ~sil] = (60, 120, 255)
        z = zoom if geo.s == 1 else max(1, zoom // geo.s)
        tiles.append(Image.fromarray(im).resize((sil.shape[1] * z, sil.shape[0] * z), Image.NEAREST))
    w, h = tiles[0].size
    sheet = Image.new('RGB', (w * 4, h * 2))
    for n, t in enumerate(tiles):
        sheet.paste(t, ((n % 4) * w, (n // 4) * h))
        ImageDraw.Draw(sheet).text(((n % 4) * w + 6, (n // 4) * h + 4), views[n]['name'], fill=(255, 255, 0), font=font(16))
    return sheet


# ----------------------------------------------------------------------------- colour

def crop_box(occ, pad=4):
    nz = [np.nonzero(occ.any(tuple(a for a in range(3) if a != ax)))[0] for ax in range(3)]
    return tuple(slice(max(0, int(n.min()) - pad), min(occ.shape[ax], int(n.max()) + pad + 1)) for ax, n in enumerate(nz))


def colourise(occ, views, geo, P):
    """Colour surface voxels from the sprites; fill the interior with the nearest surface colour.
    Returns rgb volume (H,N,N,3) uint8 and the per-voxel chosen view (uint8, 255 = none)."""
    s = geo.s
    box = crop_box(occ, pad=6 * s)
    o = occ[box]
    off = [b.start for b in box]
    surf = o & ~ndi.binary_erosion(o, border_value=0)
    g = ndi.gaussian_filter(o.astype(np.float32), P.normal_sigma * s)
    gj, gi, gk = np.gradient(g)
    sv = np.nonzero(surf)
    n = np.stack([-gi[sv], gj[sv], -gk[sv]], 1)  # (X, Yup, Z)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    del g, gj, gi, gk
    J, I, K = sv[0] + off[0], sv[1] + off[1], sv[2] + off[2]
    phi = math.atan(geo.shear)
    scores = []
    samples = []
    surf_f = surf.astype(np.float32)
    for v in range(8):
        th = math.radians(views[v]['theta'])
        cam = np.array([-math.sin(th) * math.cos(phi), math.sin(phi), math.cos(th) * math.cos(phi)], np.float32)
        r, c = geo.pix(v, J, I, K)
        r = np.clip(r, 0, geo.H - 1)
        c = np.clip(c, 0, geo.W - 1)
        t = geo.tmap[v][I, K]
        flat = r * geo.W + c
        dm = np.full(geo.H * geo.W, -1e9, np.float32)
        np.maximum.at(dm, flat, t)
        vis = t >= dm[flat] - P.depth_tol * s
        inside = up(views[v]['sil'], s)[r, c]
        ndc = np.clip(n @ cam, 0, 1)
        sc = (ndc ** P.ndot_pow + 0.03) * np.where(vis, 1.0, 0.02) * np.where(inside, 1.0, 0.5)
        if v % 2 == 0:
            sc *= P.card_bias
        if v in (0, 4):
            sc *= P.front_bias
        vol = np.zeros(o.shape, np.float32)
        vol[sv] = sc
        if P.label_smooth > 0:
            vol = ndi.uniform_filter(vol, 2 * P.label_smooth * s + 1, mode='constant')
        scores.append(vol[sv])
        samples.append((r, c))
        del vol
    scores = np.stack(scores, 1)
    lab = scores.argmax(1).astype(np.uint8)
    col = np.zeros((len(lab), 3), np.uint8)
    cleaned = [up(clean_colour(v['rgba'], P.outline_band)[0], s) for v in views]
    for v in range(8):
        m = lab == v
        r, c = samples[v]
        col[m] = cleaned[v][r[m], c[m]]
    rgb_c = np.zeros(o.shape + (3,), np.uint8)
    rgb_c[sv] = col
    # interior: nearest surface colour
    idx = ndi.distance_transform_edt(~surf, return_distances=False, return_indices=True)
    inner = o & ~surf
    iv = np.nonzero(inner)
    rgb_c[iv] = rgb_c[idx[0][iv], idx[1][iv], idx[2][iv]]
    rgb = np.zeros(occ.shape + (3,), np.uint8)
    rgb[box] = rgb_c
    labv = np.full(occ.shape, 255, np.uint8)
    lc = np.full(o.shape, 255, np.uint8)
    lc[sv] = lab
    labv[box] = lc
    share = {views[v]['name']: round(float((lab == v).mean()), 3) for v in range(8)}
    return rgb, labv, share


# ----------------------------------------------------------------------------- render

_FONTS = {}


def font(size):
    if size not in _FONTS:
        try:
            _FONTS[size] = ImageFont.truetype('DejaVuSans-Bold.ttf', size)
        except Exception:
            _FONTS[size] = ImageFont.load_default()
    return _FONTS[size]


FACES = [  # (dj, di, dk) index offset of the neighbour, normal in (X, Yup, Z)
    ((-1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, -1, 0)),
    ((0, 1, 0), (1, 0, 0)), ((0, -1, 0), (-1, 0, 0)),
    ((0, 0, 1), (0, 0, 1)), ((0, 0, -1), (0, 0, -1)),
]


class Model:
    def __init__(self, occ, rgb, s=1, ao=1.3, lambert=0.3):
        self.ao = ao
        self.lambert = lambert
        box = crop_box(occ, pad=4)
        self.occ = occ[box]
        self.rgb = rgb[box]
        self.s = s
        N = occ.shape[1]
        self.ci = N // 2 - box[1].start
        self.ck = N // 2 - box[2].start
        rows_occ = np.nonzero(self.occ.any((1, 2)))[0]
        self.j0 = int(rows_occ.max()) + 1          # floor line (bottom of the lowest occupied row)
        self.floor_grid = self.j0 + box[0].start   # same, in full-grid rows
        self.ksz = 11 * s
        self.blur = ndi.uniform_filter(np.pad(self.occ, 1).astype(np.float32), self.ksz, mode='constant')
        self.pad = np.pad(self.occ, 1)
        X = np.nonzero(self.occ.any((0, 2)))[0]
        Z = np.nonzero(self.occ.any((0, 1)))[0]
        self.radius = float(np.hypot(max(abs(X.min() - self.ci), abs(X.max() + 1 - self.ci)),
                                     max(abs(Z.min() - self.ck), abs(Z.max() + 1 - self.ck))))
        self.height = self.j0 - int(rows_occ.min())

    def frame(self, pitch, ppv, shear, halfw=None):
        hw = (halfw if halfw is not None else self.radius + 2)
        ph = math.radians(pitch)
        Wc = int(math.ceil(2 * hw * ppv))
        depth_pad = self.radius * (abs(math.sin(ph)) + abs(shear))
        Hc = int(math.ceil((self.height * math.cos(ph) + 2 * depth_pad + 6) * ppv)) + 8
        return Wc, Hc, Wc / 2.0, Hc - 8 - depth_pad * ppv

    def render(self, theta, pitch=0.0, ppv=3.0, shade=True, rows=None, bg=BG, halfw=None, label_vol=None, shear=0.0):
        """Orthographic flat-shaded cubes. theta as for the sprite directions; pitch>0 raises the
        camera. rows=(j_top, j_bot) in *model* voxel rows from the top of the figure restricts the
        output to that band (close-ups). Returns RGB uint8 image; figure's axis is at the centre
        column, the floor line (pitch 0) at 8 px above the bottom."""
        th, ph = math.radians(theta), math.radians(pitch)
        r = np.array([math.cos(th), 0, math.sin(th)])
        c0 = np.array([-math.sin(th), 0, math.cos(th)])
        yh = np.array([0, 1.0, 0])
        cam = c0 * math.cos(ph) + yh * math.sin(ph)
        upv = yh * math.cos(ph) - c0 * math.sin(ph)
        if shear:  # oblique projection used by the sprites: screen-up = Y - shear * t
            upv = yh - shear * c0
            cam = (c0 + shear * yh) / math.hypot(1, shear)
        L = -0.45 * r + 0.55 * upv + 0.70 * cam
        L /= np.linalg.norm(L)
        Wc, Hc, ox, oy = self.frame(pitch, ppv, shear, halfw)
        ns = int(math.ceil(ppv * 1.5))
        ab = (np.arange(ns) + 0.5) / ns - 0.5
        A, B = np.meshgrid(ab, ab, indexing='ij')
        A, B = A.ravel(), B.ravel()
        P_all, D_all, C_all = [], [], []
        occ = self.occ
        for (dj, di, dk), nrm in FACES:
            nrm = np.array(nrm, float)
            ndc = float(nrm @ cam)
            if ndc <= 1e-6:
                continue
            nb = self.pad[1 + dj:1 + dj + occ.shape[0], 1 + di:1 + di + occ.shape[1], 1 + dk:1 + dk + occ.shape[2]]
            fj, fi, fk = np.nonzero(occ & ~nb)
            if len(fj) == 0:
                continue
            # voxel centre in (X, Yup, Z)
            cen = np.stack([fi - self.ci, self.j0 - fj - 0.5, fk - self.ck], 1).astype(np.float32)
            cen += 0.5 * nrm.astype(np.float32)
            axes = [a for a in range(3) if nrm[a] == 0]
            ta = np.zeros(3, np.float32)
            tb = np.zeros(3, np.float32)
            ta[axes[0]] = 1
            tb[axes[1]] = 1
            if shade:
                lam = (1 - self.lambert) + self.lambert * max(0.0, float(nrm @ L)) / float(cam @ L)
                a = self.blur[1 + fj + dj, 1 + fi + di, 1 + fk + dk]
                flat = (self.ksz // 2) / float(self.ksz)
                ao = np.clip(1.0 - self.ao * (a - flat), 0.6, 1.08)
                f = (lam * ao)[:, None]
            else:
                f = 1.0
            base = (label_vol if label_vol is not None else self.rgb)[fj, fi, fk].astype(np.float32)
            colf = np.clip(base * f, 0, 255).astype(np.uint8)
            sx0 = cen @ r.astype(np.float32)
            sy0 = cen @ upv.astype(np.float32)
            d0 = cen @ cam.astype(np.float32)
            ar, au = float(ta @ r), float(ta @ upv)
            br, bu = float(tb @ r), float(tb @ upv)
            sx = (sx0[:, None] + A[None] * ar + B[None] * br) * ppv + ox
            sy = oy - (sy0[:, None] + A[None] * au + B[None] * bu) * ppv
            px = np.floor(sx).astype(np.int32)
            py = np.floor(sy).astype(np.int32)
            ok = (px >= 0) & (px < Wc) & (py >= 0) & (py < Hc)
            fidx = np.broadcast_to(np.arange(len(fj))[:, None], px.shape)
            P_all.append((py[ok] * Wc + px[ok]))
            D_all.append(np.broadcast_to(d0[:, None], px.shape)[ok])
            C_all.append(colf[fidx[ok]])
        img = np.zeros((Hc * Wc, 3), np.uint8)
        img[:] = bg
        if P_all:
            Pp = np.concatenate(P_all)
            Dd = np.concatenate(D_all)
            Cc = np.concatenate(C_all)
            o = np.argsort(Dd, kind='stable')
            img[Pp[o]] = Cc[o]
        img = img.reshape(Hc, Wc, 3)
        if rows is not None:
            y0 = int(oy - (self.height - rows[0]) * ppv * math.cos(ph)) - 4
            y1 = int(oy - (self.height - rows[1]) * ppv * math.cos(ph)) + 4
            img = img[max(0, y0):min(Hc, y1)]
        return img


def sprite_tile(view, k, frame, floor_row, cx, height_px, bg=BG, rows=None):
    """Source sprite in the same frame as Model.render (frame = Model.frame(...) at k px per
    sprite px). floor_row / cx: sprite row / column that map to the model floor / axis."""
    rgba = view['rgba']
    H, W = rgba.shape[:2]
    Wc, Hc, ox, oy = frame
    canvas = Image.new('RGBA', (Wc, Hc), bg + (255,))
    k = int(round(k))
    big = Image.fromarray(rgba).resize((W * k, H * k), Image.NEAREST)
    x = int(round(ox - (cx + 0.5) * k))
    y = int(round(oy - floor_row * k))
    canvas.alpha_composite(big, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    img = np.array(canvas.convert('RGB'))
    if rows is not None:
        y0 = int(oy - (height_px - rows[0]) * k) - 4
        y1 = int(oy - (height_px - rows[1]) * k) + 4
        img = img[max(0, y0):min(Hc, y1)]
    return img


def hstack(tiles, gap=6, bg=(24, 24, 28)):
    h = max(t.shape[0] for t in tiles)
    w = sum(t.shape[1] for t in tiles) + gap * (len(tiles) - 1)
    out = np.zeros((h, w, 3), np.uint8)
    out[:] = bg
    x = 0
    for t in tiles:
        out[h - t.shape[0]:h, x:x + t.shape[1]] = t
        x += t.shape[1] + gap
    return out


def vstack(tiles, gap=6, bg=(24, 24, 28)):
    w = max(t.shape[1] for t in tiles)
    h = sum(t.shape[0] for t in tiles) + gap * (len(tiles) - 1)
    out = np.zeros((h, w, 3), np.uint8)
    out[:] = bg
    y = 0
    for t in tiles:
        out[y:y + t.shape[0], :t.shape[1]] = t
        y += t.shape[0] + gap
    return out


def labelled(img, text, size=18):
    bar = Image.new('RGB', (img.shape[1], size + 10), (24, 24, 28))
    ImageDraw.Draw(bar).text((6, 3), text, fill=(255, 220, 90), font=font(size))
    return np.vstack([np.array(bar), img])


def make_sheets(model, views, reg, tag, outdir, s, P):
    """All review sheets for one model. Returns list of written paths."""
    paths = []
    ppv = P.ppv / s          # screen px per voxel
    k = P.ppv                # screen px per sprite px
    hw = model.radius + 2
    sh = reg['shear']
    hpx = model.height / s
    floor_px = model.floor_grid / s

    def src(v, rows=None, kk=None):
        kk = kk or k
        fr = model.frame(0, kk / s, sh, hw)
        return sprite_tile(views[v], kk, fr, floor_px + reg['dy'][v], reg['cx'][v], hpx, rows=rows)

    def save(img, name):
        p = os.path.join(outdir, '%s_%s.png' % (tag, name))
        Image.fromarray(img).save(p)
        paths.append(p)

    cam = 'sprite camera (oblique %.2f)' % sh
    # 1) the 8 sprite directions: source | voxels, same camera as the sprites
    for half, vs in (('a', [0, 1, 2, 3]), ('b', [4, 5, 6, 7])):
        tiles = []
        for v in vs:
            a = labelled(src(v), 'sprite %s' % views[v]['name'])
            b = labelled(model.render(views[v]['theta'], 0, ppv, halfw=hw, shear=sh), 'voxels %d deg' % views[v]['theta'])
            tiles.append(hstack([a, b], gap=2))
        save(hstack(tiles, gap=10), 'dirs_' + half)
    # 2) in-between angles (no sprite exists)
    for half, ks in (('a', [0, 1, 2, 3]), ('b', [4, 5, 6, 7])):
        tiles = [labelled(model.render(22.5 + 45 * n, 0, ppv, halfw=hw, shear=sh), 'voxels %.1f deg, %s' % (22.5 + 45 * n, cam), 14) for n in ks]
        save(hstack(tiles, gap=10), 'between_' + half)
    # 3) raised 3/4 camera and true eye level
    tiles = [labelled(model.render(a, 25, ppv, halfw=hw), 'yaw %g pitch 25' % a) for a in (30, 330, 150, 210)]
    tiles.append(labelled(model.render(30, 50, ppv, halfw=hw), 'yaw 30 pitch 50'))
    save(hstack(tiles, gap=10), 'raised34')
    tiles = [labelled(model.render(a, 0, ppv, halfw=hw), 'yaw %g eye level' % a) for a in (0, 22.5, 67.5, 90, 180)]
    save(hstack(tiles, gap=10), 'eyelevel')
    # geometry only
    clay = Model.__new__(Model)
    clay.__dict__.update(model.__dict__)
    clay.rgb = np.full(model.rgb.shape, 205, np.uint8)
    clay.lambert = 0.42
    tiles = [labelled(clay.render(a, pp, ppv, halfw=hw), 'geometry only, yaw %g pitch %g' % (a, pp), 14) for a, pp in ((0, 0), (22.5, 0), (45, 0), (90, 0), (180, 0), (30, 25))]
    save(hstack(tiles, gap=10), 'clay')
    # 4) close-ups (rows are in sprite pixels from the top of the figure)
    H = hpx
    regions = [('head', (0, 0.30 * H), [(0, 22.5), (1, None), (2, None), (4, None)]),
               ('torso_front', (0.22 * H, 0.60 * H), [(0, 22.5), (1, None), (7, 337.5)]),
               ('torso_back', (0.22 * H, 0.60 * H), [(4, 157.5), (3, None), (5, 202.5)]),
               ('legs', (0.52 * H, H + 1), [(0, 22.5), (1, None), (2, None), (4, None)])]
    kc = P.ppv_close
    for name, (r0, r1), items in regions:
        tiles = []
        rows_v = (r0 * s, r1 * s)
        for v, extra in items:
            th = views[v]['theta']
            tiles.append(labelled(src(v, rows=(r0, r1), kk=kc), 'sprite %s' % views[v]['name'], 16))
            tiles.append(labelled(model.render(th, 0, kc / s, rows=rows_v, halfw=hw, shear=sh), 'voxels %g' % th, 16))
            if extra is not None:
                tiles.append(labelled(model.render(extra, 0, kc / s, rows=rows_v, halfw=hw, shear=sh), 'voxels %g' % extra, 16))
        rows_, cur, wsum = [], [], 0
        for t in tiles:  # wrap to keep sheets viewable
            if cur and wsum + t.shape[1] > 2700:
                rows_.append(hstack(cur, gap=6))
                cur, wsum = [], 0
            cur.append(t)
            wsum += t.shape[1] + 6
        rows_.append(hstack(cur, gap=6))
        save(vstack(rows_, gap=8), 'close_' + name)
    return paths


# ----------------------------------------------------------------------------- save

def save_npz(path, occ, rgb, reg, s, variant, info):
    box = crop_box(occ, pad=2)
    meta = dict(axes='occ[j,i,k]: j=row from top (up = -j), i=X (her left = +), k=Z (her front = +)',
                voxels_per_sprite_px=s, variant=variant, box_start=[b.start for b in box],
                grid_shape=list(occ.shape), axis_index=[occ.shape[1] // 2 - box[1].start, occ.shape[2] // 2 - box[2].start],
                floor_row=(reg['floor_row'] + 1) * s - box[0].start, reg=reg, info=info)
    np.savez_compressed(path, occ=occ[box], rgb=rgb[box], meta=json.dumps(meta))


def _chunk(cid, content=b'', children=b''):
    return cid + struct.pack('<ii', len(content), len(children)) + content + children


def _dict(d):
    b = struct.pack('<i', len(d))
    for k_, v_ in d.items():
        kb, vb = k_.encode(), str(v_).encode()
        b += struct.pack('<i', len(kb)) + kb + struct.pack('<i', len(vb)) + vb
    return b


def save_vox(path, occ, rgb, shell=None):
    """MagicaVoxel .vox (x = her left, y = her back (so the default front view sees her face),
    z = up). Models are limited to 256 per axis, so tall figures are split into stacked models
    joined by a scene graph. Palette: up to 255 colours (quantised if needed)."""
    box = crop_box(occ, pad=0)
    o = occ[box]
    c = rgb[box]
    if shell:  # keep only a shell of this thickness (smaller files); default keeps the solid
        o = o & ~ndi.binary_erosion(o, iterations=shell)
    cols = c[o]
    uniq, inv = np.unique(cols.reshape(-1, 3), axis=0, return_inverse=True)
    if len(uniq) > 255:
        pim = Image.fromarray(uniq[None].astype(np.uint8), 'RGB').quantize(255, method=Image.Quantize.MEDIANCUT)
        pal = np.array(pim.getpalette()[:255 * 3], np.uint8).reshape(-1, 3)
        inv = np.array(pim).ravel()[inv]
        uniq = pal
    J, I, K = np.nonzero(o)
    hgt, nx, nz = o.shape
    vx = I
    vy = (nz - 1) - K
    vz = (hgt - 1) - J
    if nx > 256 or nz > 256:
        raise ValueError('footprint over 256')
    body = b''
    parts = []
    z0 = 0
    while z0 < hgt:
        z1 = min(hgt, z0 + 256)
        m = (vz >= z0) & (vz < z1)
        xyzi = np.stack([vx[m], vy[m], vz[m] - z0, inv.ravel()[m] + 1], 1).astype(np.uint8)
        body += _chunk(b'SIZE', struct.pack('<iii', nx, nz, z1 - z0))
        body += _chunk(b'XYZI', struct.pack('<i', len(xyzi)) + xyzi.tobytes())
        parts.append((z0, z1 - z0))
        z0 = z1
    if len(parts) > 1:
        body += _chunk(b'nTRN', struct.pack('<i', 0) + _dict({}) + struct.pack('<iiii', 1, -1, -1, 1) + _dict({}))
        body += _chunk(b'nGRP', struct.pack('<i', 1) + _dict({}) + struct.pack('<i', len(parts)) +
                       b''.join(struct.pack('<i', 2 + 2 * n) for n in range(len(parts))))
        for n, (pz, ph) in enumerate(parts):
            tr = '%d %d %d' % (nx // 2, nz // 2, pz + ph // 2)
            body += _chunk(b'nTRN', struct.pack('<i', 2 + 2 * n) + _dict({}) + struct.pack('<iiii', 3 + 2 * n, -1, -1, 1) + _dict({'_t': tr}))
            body += _chunk(b'nSHP', struct.pack('<i', 3 + 2 * n) + _dict({}) + struct.pack('<i', 1) + struct.pack('<i', n) + _dict({}))
    pal = np.zeros((256, 4), np.uint8)
    pal[:len(uniq), :3] = uniq
    pal[:, 3] = 255
    body += _chunk(b'RGBA', pal.tobytes())
    with open(path, 'wb') as f:
        f.write(b'VOX ' + struct.pack('<i', 150) + _chunk(b'MAIN', b'', body))
    return len(J), len(uniq), len(parts)


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--in', dest='inp', required=True, help='sprite folder (8 direction PNGs)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--variants', default='strict,tolerant,refined')
    ap.add_argument('--scale', type=int, default=1, help='voxels per sprite pixel (1 or 2)')
    ap.add_argument('--tag', default='')
    ap.add_argument('--no-align', action='store_true')
    ap.add_argument('--realign', action='store_true', help='ignore cached reg.json')
    ap.add_argument('--align-rx', type=int, default=5, help='per-sweep horizontal search range (px)')
    ap.add_argument('--align-ry', type=int, default=5, help='per-sweep vertical search range (px)')
    ap.add_argument('--shear', default='auto', help="oblique rows-per-depth term (camera above eye level); 'auto' = fit by scan")
    ap.add_argument('--scan-shear', default='', help='comma list: align for each shear value, print scores, exit')
    ap.add_argument('--sheets', default='all', help='all | none | comma list of variants')
    ap.add_argument('--ppv', type=float, default=3.0, help='screen px per sprite px in sheets')
    ap.add_argument('--ppv-close', type=float, default=7.0)
    # refined-variant knobs
    ap.add_argument('--card-dil', type=int, default=0)
    ap.add_argument('--diag-dil', type=int, default=1)
    ap.add_argument('--diag-need', type=int, default=4)
    ap.add_argument('--round', type=int, default=1)
    ap.add_argument('--complete', default='cardinal', help="refined: re-add sprite pixels the hull lost as thin slabs: '' | cardinal | all")
    ap.add_argument('--complete-votes', type=int, default=5)
    ap.add_argument('--complete-thick', type=float, default=3)
    ap.add_argument('--smooth3d', type=float, default=1.2, help='refined: gaussian sigma (sprite px) for hull smoothing, 0 = off')
    ap.add_argument('--smooth-vert', type=float, default=1.5, help='vertical sigma multiplier')
    ap.add_argument('--smooth-thr', type=float, default=0.5)
    ap.add_argument('--photo', type=int, default=0, help='refined: colour-consistency carving on top of the hull (0/1)')
    ap.add_argument('--pc-iters', type=int, default=14)
    ap.add_argument('--pc-thr', type=float, default=150.0, help='RGB distance that counts as a flagrant colour conflict')
    ap.add_argument('--pc-slack', type=int, default=2, help='sprite px of misalignment tolerated')
    ap.add_argument('--pc-min-ndc', type=float, default=0.12)
    ap.add_argument('--pc-keep', type=int, default=3)
    # colour knobs
    ap.add_argument('--normal-sigma', type=float, default=1.6)
    ap.add_argument('--depth-tol', type=float, default=1.5)
    ap.add_argument('--ndot-pow', type=float, default=1.0)
    ap.add_argument('--card-bias', type=float, default=1.45, help='colour: weight of cardinal over diagonal views (>=1.42: diagonals only where cardinals cannot see)')
    ap.add_argument('--front-bias', type=float, default=1.3, help='colour: extra weight of south/north over east/west')
    ap.add_argument('--ao', type=float, default=1.3)
    ap.add_argument('--lambert', type=float, default=0.3, help='render: diffuse share (rest is ambient); sprites carry painted shading already')
    ap.add_argument('--label-smooth', type=int, default=2)
    ap.add_argument('--outline-band', type=int, default=1)
    ap.add_argument('--vox', type=int, default=1)
    P = ap.parse_args()

    os.makedirs(P.out, exist_ok=True)
    views = load_views(P.inp)
    log('loaded', find_rot_dir(P.inp), views[0]['sil'].shape)
    reg_path = os.path.join(P.out, 'reg.json')

    if P.scan_shear:
        for sh in [float(x) for x in P.scan_shear.split(',')]:
            reg = initial_reg(views)
            reg['shear'] = sh
            reg = align(views, reg, sweeps=2, verbose=False)
            miss, vol = score_reg(views, reg)
            log('shear %.3f -> unexplained px %d, hull voxels %d, cx %s dy %s' % (sh, miss, vol, reg['cx'], reg['dy']))
        return

    reg0 = initial_reg(views)
    if os.path.exists(reg_path) and not P.realign:
        reg = json.load(open(reg_path))
        log('registration from', reg_path, '(use --realign to recompute)')
    else:
        m0 = score_reg(views, reg0)
        log('initial registration (centroid axis, raw rows, eye level): unexplained px %d, hull voxels %d' % m0)
        if P.no_align:
            reg = reg0
            reg['shear'] = 0.0 if P.shear == 'auto' else float(P.shear)
        else:
            cands = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25] if P.shear == 'auto' else [float(P.shear)]
            best, scan = None, {}
            for shv in cands:
                r = dict(reg0, cx=list(reg0['cx']), dy=list(reg0['dy']), shear=shv)
                r = align(views, r, rx=P.align_rx, ry=P.align_ry, verbose=False)
                m = score_reg(views, r)
                scan['%.2f' % shv] = m[0]
                log('  shear %.2f aligned: unexplained px %d, hull voxels %d' % (shv, m[0], m[1]))
                if best is None or m[0] < best[1][0]:
                    best = (r, m)
            reg, m1 = best
            reg['shear_scan_unexplained_px'] = scan
            reg['score_initial'], reg['score_aligned'] = m0, m1
            reg['total_silhouette_px'] = sum(int(v['sil'].sum()) for v in views)
        json.dump(reg, open(reg_path, 'w'), indent=1)
    log('reg cx', reg['cx'], 'dy', reg['dy'], 'shear', reg['shear'], 'floor_row', reg['floor_row'])

    s = P.scale
    geo = Geo(views, reg, s)
    all_metrics = {}
    mpath = os.path.join(P.out, 'metrics%s_s%d.json' % (P.tag, s))
    for name in [x for x in P.variants.split(',') if x]:
        tag = '%s%s_s%d' % (name, P.tag, s)
        occ, info = build_variant(name, views, geo, P)
        m = metrics(occ, views, geo)
        info['metrics'] = m
        log('%s: voxels %d, missing %.2f%% extra %.2f%% mean IoU %.4f %s' % (
            tag, info['voxels'], m['all']['missing_pct'], m['all']['extra_pct'], m['all']['mean_iou'],
            {k_: v_ for k_, v_ in info.items() if k_ not in ('metrics', 'voxels')}))
        diag_image(occ, views, geo).save(os.path.join(P.out, '%s_diag.png' % tag))
        rgb, labv, share = colourise(occ, views, geo, P)
        info['colour_view_share'] = share
        log('  coloured; view share', share)
        save_npz(os.path.join(P.out, tag + '.npz'), occ, rgb, reg, s, name, info)
        if P.vox:
            try:
                nv, nc, nparts = save_vox(os.path.join(P.out, tag + '.vox'), occ, rgb)
                info['vox'] = dict(voxels=nv, colours=nc, models=nparts)
            except Exception as e:  # noqa
                info['vox'] = 'failed: %s' % e
        if P.sheets == 'all' or name in P.sheets.split(','):
            model = Model(occ, rgb, s, P.ao, P.lambert)
            paths = make_sheets(model, views, reg, tag, P.out, s, P)
            log('  sheets:', len(paths))
        all_metrics[tag] = info
        del occ, rgb, labv
    old = json.load(open(mpath)) if os.path.exists(mpath) else {}
    old.update(all_metrics)
    json.dump(old, open(mpath, 'w'), indent=1)
    log('done')


if __name__ == '__main__':
    main()
