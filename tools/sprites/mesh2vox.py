#!/usr/bin/env python3
"""Textured GLB -> upright coloured voxel figure (+ a palette-cleaned variant) -> review renders.

Frame of every output: +y up (feet on y = 0), +z = the way the character faces, +x = the character's LEFT
(image-right in a front view). Arrays are indexed [x, y, z].

  mesh2vox.py vox    <model.glb> --name hy31_mv6 [--src <rotations dir>] [--heights 250,390] [--yaw auto|deg]
  mesh2vox.py render --name hy31_mv6 [--src <rotations dir>]
  mesh2vox.py all    <model.glb> --name hy31_mv6

Outputs: engine/out/review/chars3d_r7/gen3d/<name>/ : vox_<H>.npz, vox_<H>_clean.npz, points.npz (mesh samples),
dir_<direction>.png (sprite | mesh | voxels raw | voxels clean), between.png, raised.png, closeups_*.png, info.json.
Run with python -I when the GLB is an untrusted download.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'engine/out/review/chars3d_r7/gen3d'
DIRS = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
YAW = {d: 45.0 * i for i, d in enumerate(DIRS)}       # yaw of the CHARACTER about +y; 90 = she faces image-right
BG = (58, 60, 72)
LIGHT = np.array([-0.45, 0.62, 0.64]); LIGHT /= np.linalg.norm(LIGHT)


# ---------------------------------------------------------------- colour helpers
def srgb2oklab(c):
    c = np.asarray(c, np.float64) / 255.0
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(l @ M1.T) @ M2.T


def sprite_palette(src: Path, k=32):
    """The sprite's own colours. If it has more than k, weighted k-means in OKLab, snapped to real sprite colours."""
    px = []
    for d in DIRS:
        a = np.array(Image.open(src / f'{d}.png').convert('RGBA'))
        px.append(a[a[..., 3] > 127][:, :3])
    px = np.concatenate(px)
    cols, cnt = np.unique(px, axis=0, return_counts=True)
    order = np.argsort(-cnt); cols, cnt = cols[order], cnt[order]
    if len(cols) <= k:
        return cols, cnt
    lab = srgb2oklab(cols)
    # farthest-point init weighted by frequency
    cen = [0]
    dmin = np.linalg.norm(lab - lab[0], axis=1)
    for _ in range(k - 1):
        i = int(np.argmax(dmin * np.log1p(cnt)))
        cen.append(i); dmin = np.minimum(dmin, np.linalg.norm(lab - lab[i], axis=1))
    C = lab[cen].copy()
    for _ in range(40):
        lbl = np.argmin(((lab[:, None] - C[None]) ** 2).sum(-1), axis=1)
        for j in range(k):
            m = lbl == j
            if m.any():
                C[j] = np.average(lab[m], axis=0, weights=cnt[m])
    lbl = np.argmin(((lab[:, None] - C[None]) ** 2).sum(-1), axis=1)
    pal, pc = [], []
    for j in range(k):
        m = np.where(lbl == j)[0]
        if len(m):
            pal.append(cols[m[np.argmax(cnt[m])]]); pc.append(cnt[m].sum())   # most used real colour of the cluster
    return np.array(pal), np.array(pc)


# ---------------------------------------------------------------- mesh -> coloured surface samples
def load_parts(glb):
    import trimesh
    sc = trimesh.load(glb, force='scene', process=False)
    parts = []
    for m in sc.dump(concatenate=False):
        if not hasattr(m, 'faces') or len(m.faces) == 0:
            continue
        tex, uv, vcol, base = None, None, None, np.array([200, 200, 200], np.float64)
        vis = m.visual
        if vis.kind == 'texture':
            mat = vis.material
            img = getattr(mat, 'baseColorTexture', None) or getattr(mat, 'image', None)
            f = getattr(mat, 'baseColorFactor', None)
            if f is not None:
                f = np.asarray(f, np.float64)
                base = f[:3] * (255.0 if f.max() <= 1.0 else 1.0)
            if img is not None and vis.uv is not None:
                tex, uv = np.asarray(img.convert('RGB'), np.float64), np.asarray(vis.uv, np.float64)
        elif vis.kind == 'vertex':
            vcol = np.asarray(vis.vertex_colors, np.float64)[:, :3]
        parts.append(dict(v=np.asarray(m.vertices, np.float64), f=np.asarray(m.faces), uv=uv, tex=tex, vcol=vcol,
                          base=base, vn=np.asarray(m.vertex_normals, np.float64)))
    return parts


def sample_parts(parts, n, rng):
    """Area-weighted surface samples: positions, colours (texture, bilinear), smooth normals."""
    areas = []
    for p in parts:
        a, b, c = (p['v'][p['f'][:, i]] for i in range(3))
        p['area'] = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        areas.append(p['area'].sum())
    tot = sum(areas)
    P, C, N = [], [], []
    jobs = []
    for p, ar in zip(parts, areas):
        k = int(round(n * ar / tot))
        while k > 0:
            jobs.append((p, ar, min(k, 1_500_000))); k -= 1_500_000
    for p, ar, k in jobs:
        fi = rng.choice(len(p['f']), size=k, p=p['area'] / ar)
        r1, r2 = np.sqrt(rng.random(k)), rng.random(k)
        w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
        tri = p['f'][fi]
        pos = (p['v'][tri] * w[..., None]).sum(1)
        nrm = (p['vn'][tri] * w[..., None]).sum(1)
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
        if p['tex'] is not None:
            uv = (p['uv'][tri] * w[..., None]).sum(1)
            H, W = p['tex'].shape[:2]
            x = np.clip(uv[:, 0] % 1.0 * W - 0.5, 0, W - 1); y = np.clip((1 - uv[:, 1] % 1.0) * H - 0.5, 0, H - 1)
            x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
            x1, y1 = np.minimum(x0 + 1, W - 1), np.minimum(y0 + 1, H - 1)
            fx, fy = (x - x0)[:, None], (y - y0)[:, None]
            T = p['tex']
            col = (T[y0, x0] * (1 - fx) + T[y0, x1] * fx) * (1 - fy) + (T[y1, x0] * (1 - fx) + T[y1, x1] * fx) * fy
        elif p['vcol'] is not None:
            col = (p['vcol'][tri] * w[..., None]).sum(1)
        else:
            col = np.repeat(p['base'][None], k, 0)
        P.append(pos.astype(np.float32)); C.append(np.clip(col, 0, 255).astype(np.uint8)); N.append(nrm.astype(np.float32))
    return np.concatenate(P), np.concatenate(C), np.concatenate(N)


# ---------------------------------------------------------------- camera + splat renderer
def cam(P, yaw, el):
    t, f = np.radians(yaw), np.radians(el)
    x = P[:, 0] * np.cos(t) + P[:, 2] * np.sin(t)
    z = -P[:, 0] * np.sin(t) + P[:, 2] * np.cos(t)
    y = P[:, 1] * np.cos(f) - z * np.sin(f)
    d = P[:, 1] * np.sin(f) + z * np.cos(f)
    return x, y, d


class Canvas:
    """Orthographic z-buffer. win = (x0, x1, y0, y1) in camera units, ppu = pixels per unit."""
    def __init__(self, win, ppu):
        self.win, self.ppu = win, ppu
        self.W = int(np.ceil((win[1] - win[0]) * ppu)); self.H = int(np.ceil((win[3] - win[2]) * ppu))
        self.z = np.full(self.W * self.H, -np.inf); self.rgb = np.zeros((self.W * self.H, 3), np.float32)

    def splat(self, x, y, d, col):
        px = np.floor((x - self.win[0]) * self.ppu).astype(np.int64)
        py = np.floor((self.win[3] - y) * self.ppu).astype(np.int64)
        ok = (px >= 0) & (px < self.W) & (py >= 0) & (py < self.H)
        if not ok.any():
            return
        pix, d, col = (py[ok] * self.W + px[ok]), d[ok], col[ok]
        o = np.argsort(d, kind='stable')
        zc = np.full(self.W * self.H, -np.inf); ic = np.zeros(self.W * self.H, np.int64)
        zc[pix[o]] = d[o]; ic[pix[o]] = o
        m = zc > self.z
        self.z[m] = zc[m]; self.rgb[m] = col[ic[m]]

    def image(self, fill_holes=False, bg=BG):
        hit = np.isfinite(self.z).reshape(self.H, self.W)
        rgb = self.rgb.reshape(self.H, self.W, 3).copy()
        if fill_holes:      # point splats: fill single-pixel pinholes from their neighbours
            for _ in range(2):
                cnt = ndi.uniform_filter(hit.astype(np.float32), 3) * 9
                s = np.stack([ndi.uniform_filter(rgb[..., i] * hit, 3) * 9 for i in range(3)], -1)
                m = (~hit) & (cnt >= 5)
                rgb[m] = s[m] / cnt[m][:, None]; hit = hit | m
        out = np.empty((self.H, self.W, 3), np.uint8); out[:] = bg
        out[hit] = np.clip(rgb[hit], 0, 255).astype(np.uint8)
        return Image.fromarray(out), hit


def shade(nc, amb=0.66, dif=0.40):
    return amb + dif * np.clip(nc @ LIGHT, 0, 1)


def ncam(Nw, yaw, el):
    x, y, d = cam(Nw, yaw, el)
    return np.stack([x, y, d], 1)


def render_points(pts, win, ppu, yaw, el=0.0, clay=False, big=False):
    P, C, N = pts
    x, y, d = cam(P, yaw, el)
    nc = ncam(N, yaw, el)
    keep = (x > win[0]) & (x < win[1]) & (y > win[2]) & (y < win[3])
    base = np.full((keep.sum(), 3), 205.0) if clay else C[keep]
    s = shade(nc[keep], 0.45, 0.62) if clay else shade(nc[keep], 0.80, 0.24)
    cv = Canvas(win, ppu)
    col = (base * s[:, None]).astype(np.float32)
    o = 0.5 / ppu
    for dx, dy in ([(-o, -o), (o, -o), (-o, o), (o, o)] if big else [(0, 0)]):
        cv.splat(x[keep] + dx, y[keep] + dy, d[keep], col)
    return cv.image(fill_holes=True)


FACE_N = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]])


def vox_faces(occ):
    """Exposed faces per direction with a 5x5 ambient-occlusion term."""
    pad = np.pad(occ, 1)
    out = []
    for n in FACE_N:
        front = np.roll(pad, tuple(-n), (0, 1, 2))            # front[i] = pad[i + n]
        exp = pad & ~front
        size = [1 if n[a] else 5 for a in range(3)]
        occl = ndi.uniform_filter(front.astype(np.float32), size=size, mode='constant')
        idx = np.argwhere(exp)
        ao = 1.0 - 0.38 * occl[exp]
        out.append((idx - 1, ao))
    return out


def render_vox(V, win, ppu, yaw, el=0.0):
    """Flat-shaded cubes: lambert per face direction * AO, 1 px edge darkening when voxels are big enough."""
    s, org, rgb = V['size'], V['origin'], V['rgb']
    if 'faces' not in V:
        V['faces'] = vox_faces(V['occ'])
        # smooth per-voxel normal (gradient of blurred occupancy): mixed into the per-face lambert so curved
        # surfaces do not show terrace rings
        f = ndi.gaussian_filter(V['occ'].astype(np.float32), 1.6)
        g = np.stack(np.gradient(f), -1); g /= (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-6)
        V['nrm'] = (-g).astype(np.float32)
    cv = Canvas(win, ppu)
    ppv = s * ppu
    k = max(2, int(np.ceil(ppv * 1.6)) + 1)
    g = (np.arange(k) + 0.5) / k - 0.5
    ga, gb = [a.ravel() for a in np.meshgrid(g, g, indexing='ij')]
    edge = np.ones(k * k, np.float32)
    if ppv >= 4.5:
        edge[(np.abs(ga) > 0.5 - 0.9 / ppv) | (np.abs(gb) > 0.5 - 0.9 / ppv)] = 0.86
    nc = ncam(FACE_N.astype(np.float64), yaw, el)
    sh = shade(nc, 0.80, 0.26)
    for di, (idx, ao) in enumerate(V['faces']):
        if nc[di, 2] <= 1e-6 or len(idx) == 0:
            continue
        n = FACE_N[di]
        ax = int(np.argmax(np.abs(n))); ua, va = [a for a in range(3) if a != ax]
        cen = (idx + 0.5 + 0.5 * n) * s + org
        xc, yc, _ = cam(cen, yaw, el)
        m = (xc > win[0] - s) & (xc < win[1] + s) & (yc > win[2] - s) & (yc < win[3] + s)
        cen, ii, aoo = cen[m], idx[m], ao[m]
        nmix = 0.35 * n[None] + 0.65 * V['nrm'][ii[:, 0], ii[:, 1], ii[:, 2]]
        nmix /= np.linalg.norm(nmix, axis=1, keepdims=True) + 1e-6
        shf = shade(ncam(nmix.astype(np.float64), yaw, el), 0.78, 0.30)
        col = rgb[ii[:, 0], ii[:, 1], ii[:, 2]].astype(np.float32) * (shf * aoo)[:, None]
        step = max(1, int(4e6 // (k * k)))
        for a in range(0, len(cen), step):
            c = cen[a:a + step]
            P = np.repeat(c, k * k, 0)
            P[:, ua] += np.tile(ga, len(c)) * s; P[:, va] += np.tile(gb, len(c)) * s
            x, y, d = cam(P, yaw, el)
            cc = np.repeat(col[a:a + step], k * k, 0) * np.tile(edge, len(c))[:, None]
            cv.splat(x, y, d, cc)
    return cv.image()


# ---------------------------------------------------------------- orientation
def orient(parts, src, yaw_opt, rng, up_opt=None):
    """Upright on +y (GLB convention, checked), feet at y=0, centred, yaw chosen so the front matches south.png."""
    P, C, N = sample_parts(parts, 400_000, rng)
    ext = P.max(0) - P.min(0)
    info = {'extent_raw': ext.tolist()}
    up = int(np.argmax(ext)) if up_opt is None else 'xyz'.index(up_opt)   # r8e: --up forces the GLB up axis (a bust is wider than tall)
    if up != 1:                                   # tallest axis is not y: rotate it onto y
        info['note'] = f'tallest axis was {"xyz"[up]}, rotated onto y'
    def R_up(A):
        if up == 1: return A
        if up == 2: return np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1)        # z-up -> y-up
        return np.stack([-A[:, 1], A[:, 0], A[:, 2]], 1)                    # x-up -> y-up
    def R_yaw(A, deg):
        t = np.radians(deg)
        return np.stack([A[:, 0] * np.cos(t) + A[:, 2] * np.sin(t), A[:, 1], -A[:, 0] * np.sin(t) + A[:, 2] * np.cos(t)], 1)
    P, N = R_up(P), R_up(N)
    scores = {}
    if yaw_opt == 'auto':
        ref = {d: np.array(Image.open(src / f'{d}.png').convert('RGBA')).astype(np.float64) for d in DIRS}
        ys = np.where(ref['south'][..., 3] > 127)[0]
        fy0, fy1 = ys.min(), ys.max() + 1
        def score(Pq, Cq, Nq, d):
            mn, mx = Pq.min(0), Pq.max(0)
            ppu = (fy1 - fy0) / (mx[1] - mn[1])
            cx = 0.5 * (mn[0] + mx[0])
            top = mx[1] + fy0 / ppu
            win = (cx - 128 / ppu, cx + 128 / ppu, top - 256 / ppu, top)
            x, y, dd = cam(Pq, 0, 0)
            cv = Canvas(win, ppu); cv.splat(x, y, dd, Cq.astype(np.float32))
            im, hit = cv.image()
            a = np.asarray(im, np.float64)[:256, :256]; hit = hit[:256, :256]
            r = ref[d[:-5]][:, ::-1] if d.endswith('_flip') else ref[d]; rm = r[..., 3] > 127
            # sprite is placed by its own canvas; align x by silhouette centroid
            sx = int(round(np.where(rm)[1].mean() - np.where(hit)[1].mean()))
            a = np.roll(a, sx, 1); hit = np.roll(hit, sx, 1)
            both = rm & hit
            iou = both.sum() / max(1, (rm | hit).sum())
            cd = np.abs(a[both] - r[both][:, :3]).mean() if both.any() else 255
            return float(iou), float(cd)
        for yaw in (0, 90, 180, 270):
            Pq, Nq = R_yaw(P, yaw), R_yaw(N, yaw)
            scores[yaw] = score(Pq, C, Nq, 'south')
        best = min(scores, key=lambda k: scores[k][1] - 60 * scores[k][0])
        # handedness diagnostic: her right side (camera at -x) should look like east.png, not west.png
        Pq = R_yaw(R_yaw(P, best), 90)
        # (iou, colour diff) of her right side against east.png and against mirrored west.png (her left side)
        info['right_side_vs'] = {'east': score(Pq, C, None, 'east'), 'west_mirrored': score(Pq, C, None, 'west_flip')}
    else:
        best = float(yaw_opt)
    info['yaw_scores(iou, colour diff)'] = {str(k): v for k, v in scores.items()}
    info['yaw'] = best

    def T(A, is_dir=False):
        A = R_yaw(R_up(A), best)
        return A
    Pq = T(P)
    mn, mx = Pq.min(0), Pq.max(0)
    off = np.array([0.5 * (mn[0] + mx[0]), mn[1], 0.5 * (mn[2] + mx[2])])
    info['height'] = float(mx[1] - mn[1]); info['extent'] = (mx - mn).tolist()
    return (lambda A: T(A) - off), (lambda A: T(A)), info


# ---------------------------------------------------------------- voxelize
def voxelize(pts, height, H):
    P, C, _ = pts
    s = height / H
    pad = 3
    org = np.array([P[:, 0].min(), 0.0, P[:, 2].min()]) - pad * s
    idx = np.floor((P - org) / s).astype(np.int64)
    dims = idx.max(0) + 1 + pad
    flat = (idx[:, 0] * dims[1] + idx[:, 1]) * dims[2] + idx[:, 2]
    n = int(np.prod(dims))
    cnt = np.bincount(flat, minlength=n)
    rgb = np.stack([np.bincount(flat, weights=C[:, i], minlength=n) for i in range(3)], 1)
    shell = (cnt > 0).reshape(dims)
    solid = ndi.binary_fill_holes(shell)
    info = {'shell': int(shell.sum()), 'filled': int(solid.sum())}
    if solid.sum() < 1.6 * shell.sum():          # leaked: close 1 voxel, fill, keep the closing only inside
        closed = ndi.binary_fill_holes(ndi.binary_dilation(shell, iterations=1))
        solid = ndi.binary_erosion(closed, iterations=1) | shell
        info['filled_after_close'] = int(solid.sum())
    col = np.zeros((n, 3), np.float32)
    m = cnt > 0
    col[m] = rgb[m] / cnt[m][:, None]
    col = col.reshape(*dims, 3)
    # colour for solid voxels without samples: nearest sampled voxel
    ind = ndi.distance_transform_edt(~shell, return_distances=False, return_indices=True)
    col = col[ind[0], ind[1], ind[2]]
    col[~solid] = 0
    return dict(occ=solid, rgb=np.clip(col, 0, 255).astype(np.uint8), size=s, origin=org), info


def clean(V, pal):
    """Deliberate-looking variant: de-noise the solid (27-neighbour majority), snap colours to the sprite palette,
    then replace isolated palette speckles on the surface."""
    occ = V['occ']
    frac = ndi.uniform_filter(occ.astype(np.float32), 3, mode='constant')
    occ2 = np.where(occ, frac > 8.5 / 27, frac > 17.5 / 27)
    occ2 = ndi.binary_fill_holes(occ2)
    lab_p = srgb2oklab(pal)
    ind = ndi.distance_transform_edt(~occ, return_distances=False, return_indices=True)
    rgb = V['rgb'][ind[0], ind[1], ind[2]]
    surf = occ2 & ~ndi.binary_erosion(occ2, iterations=2)       # two-voxel skin is all that can ever show
    pi = np.full(occ.shape, 255, np.uint8)
    cols = rgb[surf].astype(np.float64)
    # smooth the raw colour a little along the surface before snapping (kills texture noise, keeps edges ~1 voxel)
    lab = srgb2oklab(cols)
    L = np.zeros(occ.shape + (3,), np.float32); L[surf] = lab
    acc = L.copy(); wsum = surf.astype(np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == dy == dz == 0: continue
                Ln = np.roll(L, (dx, dy, dz), (0, 1, 2)); sn = np.roll(surf, (dx, dy, dz), (0, 1, 2))
                w = (sn & surf & (((Ln - L) ** 2).sum(-1) < 0.07 ** 2)).astype(np.float32)
                acc += Ln * w[..., None]; wsum += w
    lab = (acc[surf] / wsum[surf][:, None]).astype(np.float64)
    best = np.zeros(len(lab), np.int64); bd = np.full(len(lab), np.inf)
    for j, lp in enumerate(lab_p):
        d = ((lab - lp) ** 2).sum(1)
        m = d < bd; bd[m] = d[m]; best[m] = j
    pi[surf] = best
    for _ in range(2):
        own = np.zeros(occ.shape, np.float32); bc = np.zeros(occ.shape, np.float32); bi = np.full(occ.shape, 255, np.uint8)
        for j in np.unique(pi[surf]):
            c = ndi.uniform_filter((pi == j).astype(np.float32), 3, mode='constant') * 27
            m = pi == j; own[m] = c[m]
            m = c > bc; bc[m] = c[m]; bi[m] = j
        rep = surf & (own <= 2.5) & (bc >= 4.5)
        pi[rep] = bi[rep]
    ind = ndi.distance_transform_edt(pi == 255, return_distances=False, return_indices=True)
    pi_all = pi[ind[0], ind[1], ind[2]]
    rgb2 = pal[pi_all].astype(np.uint8); rgb2[~occ2] = 0
    pi_all[~occ2] = 255
    return dict(occ=occ2, rgb=rgb2, size=V['size'], origin=V['origin'], pal_idx=pi_all, palette=pal.astype(np.uint8))


def save_vox(V, path):
    extra = {k: V[k] for k in ('pal_idx', 'palette') if k in V}
    np.savez_compressed(path, occ=V['occ'], rgb=V['rgb'], voxel_size=V['size'], origin=V['origin'],
                        axes='index [x,y,z]; +y up, feet at y=0; +z = facing; +x = character left', **extra)


def load_vox(path):
    z = np.load(path)
    return dict(occ=z['occ'], rgb=z['rgb'], size=float(z['voxel_size']), origin=z['origin'])


def separation(V):
    """Per-height count of connected blobs in horizontal slices (8-connected): where legs / arms are free."""
    occ = V['occ']; H = occ.shape[1]
    top = np.where(occ.any((0, 2)))[0].max() + 1
    rows = []
    for y in range(top):
        lab, n = ndi.label(occ[:, y, :], structure=np.ones((3, 3)))
        sizes = np.bincount(lab.ravel())[1:]
        n_big = int((sizes >= max(6, 0.03 * sizes.sum())).sum()) if n else 0
        xs = np.where(occ[:, y, :].any(1))[0]
        rows.append((y / top, n_big, int(occ[:, y, :].sum()), int(xs.max() - xs.min() + 1) if len(xs) else 0))
    # run-length summary
    runs, a = [], 0
    for i in range(1, len(rows) + 1):
        if i == len(rows) or rows[i][1] != rows[a][1]:
            runs.append({'from': round(rows[a][0], 3), 'to': round(rows[i - 1][0], 3), 'blobs': rows[a][1]})
            a = i
    runs = [r for r in runs if r['to'] - r['from'] >= 0.008]
    # neck: narrowest slice area between 78% and 90% of height
    seg = [(r[2], r[0]) for r in rows if 0.73 <= r[0] <= 0.83]
    neck = min(seg) if seg else (0, 0)
    head = max((r[2] for r in rows if r[0] > neck[1]), default=0)
    return {'runs(height fraction from floor)': runs, 'neck_area_vox': neck[0], 'neck_at': round(neck[1], 3),
            'max_head_area_vox': head}


# ---------------------------------------------------------------- sheets
def label(im, text):
    d = ImageDraw.Draw(im); d.text((6, 4), text, fill=(235, 235, 235)); return im


def hstack(ims, gap=6):
    H = max(i.height for i in ims); W = sum(i.width for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGB', (W, H), BG); x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.width + gap
    return out


def vstack(ims, gap=6):
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGB', (W, H), BG); y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height + gap
    return out


def sprite_panel(src, d, win, ppu, height, fig_px=None):
    """The source sprite scaled (nearest) so its figure is as tall as the rendered model, feet on the same line."""
    im = Image.open(src / f'{d}.png').convert('RGBA')
    ref = np.array(Image.open(src / 'south.png').convert('RGBA'))[..., 3] > 127
    ys = np.where(ref)[0]; fy0, fy1 = ys.min(), ys.max() + 1
    sc = height * ppu / (fy1 - fy0)
    W = int(np.ceil((win[1] - win[0]) * ppu)); H = int(np.ceil((win[3] - win[2]) * ppu))
    big = im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.NEAREST)
    out = Image.new('RGBA', (W, H), BG + (255,))
    a = np.array(im)[..., 3] > 127
    xs = np.where(a.any(0))[0]
    cx = 0.5 * (xs.min() + xs.max() + 1) * sc
    x = int(round((0 - win[0]) * ppu - cx)); y = int(round((win[3] - 0) * ppu - fy1 * sc))
    out.paste(big, (x, y), big)
    return out.convert('RGB')


def do_render(name, src, fig_px=760):
    odir = OUT / name
    info = json.loads((odir / 'info.json').read_text())
    z = np.load(odir / 'points.npz')
    pts = (z['P'].astype(np.float64), z['C'].astype(np.float64), z['N'].astype(np.float64))
    h = info['height']
    V = {}
    for H in info['heights']:
        V[H] = load_vox(odir / f'vox_{H}.npz'); V[f'{H}c'] = load_vox(odir / f'vox_{H}_clean.npz')
    Hs = info['heights']
    ppu = fig_px / h
    half = 0.5 * max(info['extent'][0], info['extent'][2]) * 1.18 + 0.02 * h
    win = (-half, half, -0.03 * h, 1.04 * h)

    # 8 sprite directions: sprite | mesh | raw + clean voxels per height
    small = []
    for d in DIRS:
        row = [label(sprite_panel(src, d, win, ppu, h), f'sprite {d}'),
               label(render_points(pts, win, ppu, YAW[d])[0], 'mesh (textured)')]
        for H in Hs:
            row.append(label(render_vox(V[H], win, ppu, YAW[d])[0], f'voxels {H} raw'))
            row.append(label(render_vox(V[f'{H}c'], win, ppu, YAW[d])[0], f'voxels {H} clean'))
        sheet = hstack(row); sheet.save(odir / f'dir_{d}.png')
        small.append(sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS))
        print('dir', d, flush=True)
    vstack([hstack(small[:4]), hstack(small[4:])]).save(odir / 'dirs_overview.png')

    Hb = Hs[-1]
    # in-between angles (clean voxels at the larger size, and the mesh)
    a = [label(render_vox(V[f'{Hb}c'], win, ppu, 22.5 + 45 * i)[0], f'clean {Hb}  yaw {22.5 + 45 * i:g}') for i in range(8)]
    b = [label(render_points(pts, win, ppu, 22.5 + 45 * i)[0], f'mesh  yaw {22.5 + 45 * i:g}') for i in range(8)]
    hstack(a).save(odir / 'between_clean.png'); hstack(b).save(odir / 'between_mesh.png')
    c = [label(render_points(pts, win, ppu, 45 * i, clay=True)[0], f'mesh geometry  yaw {45 * i:g}') for i in range(8)]
    hstack(c).save(odir / 'clay.png')
    print('between', flush=True)

    # raised 3/4
    winr = (-half * 1.15, half * 1.15, -0.10 * h, 1.02 * h)
    r = [label(render_points(pts, winr, ppu, 35, 22)[0], 'mesh'), label(render_points(pts, winr, ppu, 35, 22, clay=True)[0], 'geometry')]
    for H in Hs:
        r.append(label(render_vox(V[H], winr, ppu, 35, 22)[0], f'{H} raw'))
        r.append(label(render_vox(V[f'{H}c'], winr, ppu, 35, 22)[0], f'{H} clean'))
    r += [label(render_vox(V[f'{Hb}c'], winr, ppu, 215, 22)[0], f'{Hb} clean back 3/4')]
    hstack(r).save(odir / 'raised.png')
    print('raised', flush=True)

    # close-ups: (label, yaw, el, x-centre, x-half-width, y0, y1) in height fractions
    ex = info['extent'][0] / h
    shots = {
        'head': [('front', 0, 0, 0, 0.14, 0.76, 1.01), ('3/4', 35, 10, 0, 0.14, 0.76, 1.01),
                 ('side', 90, 0, 0, 0.14, 0.76, 1.01), ('back', 180, 0, 0, 0.14, 0.76, 1.01)],
        'jacket_front': [('front', 0, 0, 0, 0.24, 0.42, 0.82), ('3/4', 35, 10, 0, 0.24, 0.42, 0.82)],
        'jacket_back': [('back', 180, 0, 0, 0.24, 0.42, 0.82), ('back 3/4', 215, 10, 0, 0.24, 0.42, 0.82)],
        'hands': [('her right hand, front', 0, 0, -0.33 * ex, 0.10, 0.30, 0.50), ('her left hand, front', 0, 0, 0.33 * ex, 0.10, 0.30, 0.50),
                  ('her right hand, side', 90, 0, 0, 0.10, 0.30, 0.50), ('her left hand, side', 270, 0, 0, 0.10, 0.30, 0.50)],
        'legs_shoes': [('front', 0, 0, 0, 0.22, -0.02, 0.36), ('3/4', 35, 14, 0, 0.22, -0.02, 0.36), ('side', 90, 0, 0, 0.22, -0.02, 0.36)],
    }
    for nm, lst in shots.items():
        rows = []
        for (lb, yaw, el, xc, hw, y0, y1) in lst:
            w = (xc * h - hw * h, xc * h + hw * h, y0 * h, y1 * h)
            if el:      # keep the framed part in view when the camera is raised
                zc = 0.0
                sh = -zc * np.sin(np.radians(el))
                w = (w[0], w[1], w[2] * np.cos(np.radians(el)) + sh - 0.02 * h, w[3] * np.cos(np.radians(el)) + sh + 0.02 * h)
            p = 700 / (w[3] - w[2])
            cells = [label(render_points(pts, w, p, yaw, el, big=True)[0], f'{nm} {lb}: mesh'),
                     label(render_vox(V[f'{Hs[0]}c'], w, p, yaw, el)[0], f'clean {Hs[0]}'),
                     label(render_vox(V[Hb], w, p, yaw, el)[0], f'raw {Hb}'),
                     label(render_vox(V[f'{Hb}c'], w, p, yaw, el)[0], f'clean {Hb}')]
            if el == 0 and yaw % 45 == 0 and xc == 0:
                d = DIRS[int(yaw // 45)]
                cells.insert(0, label(sprite_panel(src, d, w, p, h), f'sprite {d}'))
            rows.append(hstack(cells))
        vstack(rows).save(odir / f'closeups_{nm}.png')
        print('closeup', nm, flush=True)


def sprite_paint(V, src, h, min_w=0.12):
    """Experimental: repaint the surface with the SPRITE's own pixels. Each surface voxel takes the pixel of the
    sprite direction that sees it most head-on (no blending, so it stays crisp); voxels no sprite sees keep their
    colour. Each view is registered by stretching the model's projected bounding box onto the sprite's."""
    occ, s, org = V['occ'], V['size'], V['origin']
    f = ndi.gaussian_filter(occ.astype(np.float32), 1.6)
    g = np.stack(np.gradient(f), -1); g /= (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-6)
    surf = occ & ~ndi.binary_erosion(occ, iterations=2)
    idx = np.argwhere(surf)
    cen = (idx + 0.5) * s + org
    nrm = -g[surf]
    bestw = np.full(len(idx), min_w); col = V['rgb'][surf].copy(); src_view = np.full(len(idx), -1)
    for vi, d in enumerate(DIRS):
        im = np.array(Image.open(src / f'{d}.png').convert('RGBA'))
        a = im[..., 3] > 127
        ys, xs = np.where(a)
        bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        x, y, dep = cam(cen, YAW[d], 0)
        u = bx0 + (x - x.min()) / (x.max() - x.min()) * (bx1 - bx0)
        v = by1 - (y - y.min()) / (y.max() - y.min()) * (by1 - by0)
        R = 2                                   # depth buffer at 2x sprite resolution
        pu = np.clip((u * R).astype(int), 0, 256 * R - 1); pv = np.clip((v * R).astype(int), 0, 256 * R - 1)
        zb = np.full((256 * R, 256 * R), -np.inf); np.maximum.at(zb, (pv, pu), dep)
        zb = ndi.maximum_filter(zb, 3)
        vis = dep >= zb[pv, pu] - 3.0 * s
        iu = np.clip(u.astype(int), 0, 255); iv = np.clip(v.astype(int), 0, 255)
        w = np.clip(ncam(nrm.astype(np.float64), YAW[d], 0)[:, 2], 0, 1) * vis * a[iv, iu]
        if d in ('south', 'north', 'east', 'west'):
            w = w * 1.15                        # the four straight views are the most trustworthy drawings
        m = w > bestw
        bestw[m] = w[m]; col[m] = im[iv[m], iu[m], :3]; src_view[m] = vi
    rgb = V['rgb'].copy(); rgb[surf] = col
    info = {'painted_fraction': float((src_view >= 0).mean()),
            'by_view': {d: float((src_view == i).mean()) for i, d in enumerate(DIRS)}}
    return dict(occ=occ, rgb=rgb, size=s, origin=org), info


def do_paint(name, src, H=None, fig_px=760):
    odir = OUT / name
    info = json.loads((odir / 'info.json').read_text())
    h = info['height']; H = H or info['heights'][-1]
    V = load_vox(odir / f'vox_{H}_clean.npz')
    Vp, pi = sprite_paint(V, src, h)
    save_vox(Vp, odir / f'vox_{H}_paint.npz')
    print(json.dumps(pi, indent=1))
    ppu = fig_px / h
    half = 0.5 * max(info['extent'][0], info['extent'][2]) * 1.18 + 0.02 * h
    win = (-half, half, -0.03 * h, 1.04 * h)
    rows = []
    for grp in (DIRS[:4], DIRS[4:]):
        cells = []
        for d in grp:
            cells += [label(sprite_panel(src, d, win, ppu, h), f'sprite {d}'),
                      label(render_vox(Vp, win, ppu, YAW[d])[0], f'voxels {H}, sprite-painted')]
        rows.append(hstack(cells))
    rows.append(hstack([label(render_vox(Vp, win, ppu, 22.5 + 45 * i)[0], f'painted  yaw {22.5 + 45 * i:g}') for i in range(8)]))
    winr = (-half * 1.15, half * 1.15, -0.10 * h, 1.02 * h)
    rows.append(hstack([label(render_vox(Vp, winr, ppu, a, 22)[0], f'painted raised yaw {a}') for a in (35, 125, 215, 305)]))
    vstack(rows).save(odir / f'paint_{H}.png')
    cells = []
    for lb, yaw, el in (('front', 0, 0), ('yaw 22.5', 22.5, 0), ('yaw 45', 45, 0), ('3/4 raised', 35, 12), ('side', 90, 0), ('back', 180, 0)):
        w = (-0.14 * h, 0.14 * h, 0.76 * h, 1.01 * h)
        cells.append(label(render_vox(Vp, w, 700 / (0.25 * h), yaw, el)[0], f'painted head {lb}'))
    w = (-0.24 * h, 0.24 * h, 0.42 * h, 0.82 * h)
    body = [label(render_vox(Vp, w, 700 / (0.40 * h), yaw, 0)[0], f'painted torso yaw {yaw}') for yaw in (0, 45, 180, 225)]
    vstack([hstack(cells[:3]), hstack(cells[3:]), hstack(body[:2]), hstack(body[2:])]).save(odir / f'paint_{H}_closeups.png')


def do_vox(glb, name, src, heights, yaw, up=None):
    odir = OUT / name; odir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    parts = load_parts(glb)
    nf = sum(len(p['f']) for p in parts)
    tfm, tfm_dir, info = orient(parts, src, yaw, rng, up)
    info.update(glb=str(glb), faces=int(nf), parts=len(parts), heights=heights,
                texture=[list(p['tex'].shape[:2]) if p['tex'] is not None else None for p in parts])
    h = info['height']
    pal, pc = sprite_palette(src)
    info['palette'] = ['#%02x%02x%02x' % tuple(c) for c in pal]
    P, C, N = sample_parts(parts, 10_000_000, rng)
    P, N = tfm(P).astype(np.float32), tfm_dir(N).astype(np.float32)
    np.savez(odir / 'points.npz', P=P, C=C, N=N.astype(np.float16))
    for H in heights:
        V, vi = voxelize((P, C, N), h, H)
        save_vox(V, odir / f'vox_{H}.npz')
        Vc = clean(V, pal)
        save_vox(Vc, odir / f'vox_{H}_clean.npz')
        vi['dims'] = list(V['occ'].shape); vi['solid_clean'] = int(Vc['occ'].sum())
        vi['separation'] = separation(Vc)
        info[f'vox_{H}'] = vi
        print('voxelized', H, vi['dims'], vi['shell'], vi['filled'], flush=True)
    (odir / 'info.json').write_text(json.dumps(info, indent=1))
    Image.fromarray(np.repeat(np.repeat(pal[None].astype(np.uint8), 24, 0), 24, 1)).save(odir / 'palette.png')
    print(json.dumps({k: info[k] for k in info if k not in ('palette',)}, indent=1)[:3000])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['vox', 'render', 'all', 'paint'])
    ap.add_argument('glb', nargs='?')
    ap.add_argument('--name', required=True)
    ap.add_argument('--src', default=str(ROOT / 'assets/sprites/pixellab/jade_v3_hi/Idle/rotations'))
    ap.add_argument('--heights', default='250,390')
    ap.add_argument('--yaw', default='auto')
    ap.add_argument('--up', choices=['x', 'y', 'z'], help='r8e: force the GLB up axis (default: the tallest extent)')
    a = ap.parse_args()
    src = Path(a.src)
    if a.cmd in ('vox', 'all'):
        if not a.glb:
            sys.exit('need a .glb')
        do_vox(Path(a.glb), a.name, src, [int(x) for x in a.heights.split(',')], a.yaw, a.up)
    if a.cmd in ('render', 'all'):
        do_render(a.name, src)
    if a.cmd == 'paint':
        do_paint(a.name, src)
