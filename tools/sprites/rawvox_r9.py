#!/usr/bin/env python3
"""r9: whole raw Hunyuan body -> voxel figure (no graft, no authored body) + cleaned palette + 720x960 turnarounds.

  rawvox_r9.py vox    --src <gen3d dir with points.npz> --H 390 --out <dir> --id <candidate id> [--k 28] [--eyes y0,y1]
  rawvox_r9.py render --npz <vox npz> --out <dir> --id <id>      (720x960: front, q34, side, back, head_front, head_side)
  rawvox_r9.py mesh   --src <gen3d dir> --out <dir> --id <id>    (same views of the textured mesh samples)

Frame (as mesh2vox): +y up, feet y=0, +z facing, +x = character's LEFT. side = LEFT profile (yaw 270: faces image-left, as the
anime sheets draw it); q34 = front-left 3/4 (yaw 315).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesh2vox as M  # noqa: E402

BG = (206, 206, 202)


def _render_vox_soft():
    """mesh2vox.render_vox with a softer cube-edge line (0.95 instead of 0.86): the 0.86 grid reads as a net over faces
    at close-up size."""
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(M.render_vox)).replace('] = 0.86', '] = 0.95').replace('def render_vox(', 'def render_vox_soft(')
    ns = dict(vars(M)); exec(src, ns)
    return ns['render_vox_soft']


render_vox_soft = _render_vox_soft()                    # neutral light grey (shared spec with the Jade agent)
W, H_PX = 720, 960
VIEWS = [('front', 0, 0), ('q34', 315, 0), ('side', 270, 0), ('back', 180, 0)]
HEADV = [('head_front', 0, 0), ('head_side', 270, 0)]


def load_points(src, n=None):
    z = np.load(Path(src) / 'points.npz')
    P, C, N = z['P'].astype(np.float64), z['C'].astype(np.float64), z['N'].astype(np.float64)
    if n and len(P) > n:
        i = np.random.default_rng(3).choice(len(P), n, replace=False); P, C, N = P[i], C[i], N[i]
    return P, C, N


WLAB = np.array([1.25, 2.2, 2.2])   # OKLab weights: hue/chroma errors (pale skin -> shirt grey) cost more


def kmeans_palette(cols, k, rng):
    """OKLab k-means on surface voxel colours (lightness weighted up so dark hair / white eye detail keep own entries)."""
    lab = M.srgb2oklab(cols) * WLAB
    C = lab[rng.choice(len(lab), k, replace=False)]
    for _ in range(30):
        lbl = np.argmin(((lab[:, None] - C[None]) ** 2).sum(-1), 1)
        for j in range(k):
            m = lbl == j
            if m.any(): C[j] = lab[m].mean(0)
    lbl = np.argmin(((lab[:, None] - C[None]) ** 2).sum(-1), 1)
    pal = np.array([np.median(cols[lbl == j], 0) for j in range(k) if (lbl == j).any()])
    return np.clip(pal, 0, 255)


def surface(occ, d=2):
    return occ & ~ndi.binary_erosion(occ, iterations=d)


def clean_r9(V, k, eyes_frac=None, h=None):
    """Palette quantize (own k-means palette) + occupancy de-noise + speck removal. Specks on skin (stubble-like dark
    dots) are removed everywhere except inside the eye band; eye-band near-whites snap to a crisp white."""
    rng = np.random.default_rng(5)
    occ = V['occ']
    frac = ndi.uniform_filter(occ.astype(np.float32), 3, mode='constant')
    occ2 = ndi.binary_fill_holes(np.where(occ, frac > 8.5 / 27, frac > 17.5 / 27))
    ind = ndi.distance_transform_edt(~occ, return_distances=False, return_indices=True)
    rgb = V['rgb'][ind[0], ind[1], ind[2]].astype(np.float64)
    surf = surface(occ2)
    # light edge-preserving smoothing on the surface (OKLab), as mesh2vox.clean
    L = np.zeros(occ.shape + (3,), np.float32); L[surf] = M.srgb2oklab(rgb[surf])
    acc = L.copy(); ws = surf.astype(np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == dy == dz == 0: continue
                Ln = np.roll(L, (dx, dy, dz), (0, 1, 2)); sn = np.roll(surf, (dx, dy, dz), (0, 1, 2))
                w = (sn & surf & (((Ln - L) ** 2).sum(-1) < 0.045 ** 2)).astype(np.float32)
                acc += Ln * w[..., None]; ws += w
    lab = (acc[surf] / ws[surf][:, None]).astype(np.float64)
    cols = rgb[surf]
    pal = kmeans_palette(cols[rng.choice(len(cols), min(len(cols), 60000), replace=False)], k, rng)
    lab_p = M.srgb2oklab(pal); lab_p_w = lab_p.copy(); lab_p_w *= WLAB; lab_w = lab * WLAB
    best = np.argmin(((lab_w[:, None] - lab_p_w[None]) ** 2).sum(-1), 1)
    # r9: a voxel whose nearest palette colour is far off (pale cheek -> shirt grey, under-eye -> strap navy) gets its own
    # colour as an extra palette entry (coarsely rounded so they merge) instead of a wrong snap
    far = ((lab_w - lab_p_w[best]) ** 2).sum(1) > 0.045 ** 2
    if far.any():
        extra = kmeans_palette(cols[far], min(12, int(far.sum())), rng) if far.sum() >= 12 else cols[far]
        ew = M.srgb2oklab(extra) * WLAB
        best[far] = len(pal) + np.argmin(((lab_w[far][:, None] - ew[None]) ** 2).sum(-1), 1); pal = np.vstack([pal, extra])
        print('far voxels', int(far.sum()), 'extra colours', len(extra), flush=True)
    pi = np.full(occ.shape, 65535, np.uint16); pi[surf] = best
    # eye band (in voxel y) protected from speck removal
    ys = np.arange(occ.shape[1])[None, :, None]
    prot = np.zeros(occ.shape, bool)
    if eyes_frac is not None:
        top = np.where(occ2.any((0, 2)))[0].max() + 1
        y0, y1 = int(eyes_frac[0] * top), int(np.ceil(eyes_frac[1] * top))
        zmax = np.where(occ2.any((0, 1)))[0].max()
        front = np.zeros(occ.shape, bool); front[:, :, int(zmax - 0.10 * top * 0.5):] = True   # front-facing slab of the face
        prot = surf & (ys >= y0) & (ys <= y1) & front
        # crisp eye whites: light low-chroma voxels in the band -> white
        Lp = M.srgb2oklab(pal)
        bi = np.argwhere(prot)
        lb = lab[np.searchsorted(np.flatnonzero(surf.ravel()), np.ravel_multi_index(bi.T, occ.shape))]
        # local contrast: an eye white is clearly lighter than the skin around it (broad pale cheeks are not)
        Lf = np.zeros(occ.shape, np.float32); Lf[surf] = lab[:, 0]
        loc = ndi.uniform_filter(Lf, 7, mode='constant') / np.maximum(ndi.uniform_filter(surf.astype(np.float32), 7, mode='constant'), 1e-3)
        wh = (lb[:, 0] > 0.80) & (np.hypot(lb[:, 1], lb[:, 2]) < 0.035) & (lb[:, 0] - loc[tuple(bi.T)] > 0.07)
        pal = np.vstack([pal, [248, 247, 243]]); white = len(pal) - 1
        pi[tuple(bi[wh].T)] = white
    for _ in range(3):
        own = np.zeros(occ.shape, np.float32); bc = np.zeros(occ.shape, np.float32); bi_ = np.full(occ.shape, 65535, np.uint16)
        for j in np.unique(pi[surf]):
            c = ndi.uniform_filter((pi == j).astype(np.float32), 3, mode='constant') * 27
            m = pi == j; own[m] = c[m]
            m = c > bc; bc[m] = c[m]; bi_[m] = j
        rep = surf & (own <= 2.5) & (bc >= 4.5) & ~prot
        pi[rep] = bi_[rep]
    ind = ndi.distance_transform_edt(pi == 65535, return_distances=False, return_indices=True)
    pa = pi[ind[0], ind[1], ind[2]]
    rgb2 = pal[pa].astype(np.uint8); rgb2[~occ2] = 0
    return dict(occ=occ2, rgb=rgb2, size=V['size'], origin=V['origin']), pal.astype(np.uint8)


def windows(h, top, head_top=None):
    """Body: figure height fills 85% of 960. Head: top 22% of the figure fills the frame."""
    ppu = 0.85 * H_PX / h
    y0 = -0.075 * H_PX / ppu
    body = (-W / 2 / ppu, W / 2 / ppu, y0, y0 + H_PX / ppu)
    hh = 0.205 * h; ppu_h = H_PX / (hh / 0.85)
    yt = top + 0.06 * H_PX / ppu_h
    head = (-W / 2 / ppu_h, W / 2 / ppu_h, yt - H_PX / ppu_h, yt)
    return (body, ppu), (head, ppu_h)


def fit(im):
    im = im.convert('RGB')
    if im.size != (W, H_PX): im = im.crop((0, 0, W, H_PX)) if im.width >= W and im.height >= H_PX else im.resize((W, H_PX))
    return im


def head_xc(P_or_occ, h):
    return 0.0


def render_set(render_fn, h, top, out, cid, head_x=0.0, head_z=0.0):
    (bw, bp), (hw, hp) = windows(h, top)
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for nm, yaw, el in VIEWS:
        im = render_fn(bw, bp, yaw, el); p = out / f'{cid}_{nm}.png'; fit(im).save(p); paths[nm] = str(p)
    for nm, yaw, el in HEADV:
        # centre the head: project its (x, z) centre for this yaw
        t = np.radians(yaw); xc = head_x * np.cos(t) + head_z * np.sin(t)
        w = (hw[0] + xc, hw[1] + xc, hw[2], hw[3])
        im = render_fn(w, hp, yaw, el); p = out / f'{cid}_{nm}.png'; fit(im).save(p); paths[nm] = str(p)
    return paths


def head_centre(P, h):
    m = P[:, 1] > 0.90 * P[:, 1].max()
    return float(np.median(P[m, 0])), float(np.median(P[m, 2]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['vox', 'render', 'mesh'])
    ap.add_argument('--src'); ap.add_argument('--npz'); ap.add_argument('--out', required=True); ap.add_argument('--id', required=True)
    ap.add_argument('--H', type=int, default=390); ap.add_argument('--k', type=int, default=44)
    ap.add_argument('--eyes', help='eye band as fractions of figure height, e.g. 0.905,0.925')
    a = ap.parse_args()
    out = Path(a.out)
    M.BG = BG
    if a.cmd == 'mesh':
        P, C, N = load_points(a.src)
        h = float(P[:, 1].max()); hx, hz = head_centre(P, h)
        # mesh2vox.Canvas.image uses its module BG default; pass ours
        def rf(win, ppu, yaw, el):
            x, y, d = M.cam(P, yaw, el); nc = M.ncam(N, yaw, el)
            keep = (x > win[0]) & (x < win[1]) & (y > win[2]) & (y < win[3])
            cv = M.Canvas(win, ppu); col = (C[keep] * M.shade(nc[keep], 0.80, 0.24)[:, None]).astype(np.float32)
            o = (0.5 if ppu < 1200 else 1.4) / ppu       # head close-ups: wider splats so the back shows through no gaps
            for dx, dy in [(-o, -o), (o, -o), (-o, o), (o, o), (0, 0), (0, o), (0, -o), (o, 0), (-o, 0)]:
                cv.splat(x[keep] + dx, y[keep] + dy, d[keep], col)
            return cv.image(fill_holes=True, bg=BG)[0]
        paths = render_set(rf, h, h, out, a.id, hx, hz)
        print(json.dumps(paths)); return
    if a.cmd == 'vox':
        P, C, N = load_points(a.src)
        h = float(P[:, 1].max())
        V, vi = M.voxelize((P, C, N), h, a.H)
        out.mkdir(parents=True, exist_ok=True)
        M.save_vox(V, out / f'{a.id}_raw.npz')
        eyes = [float(x) for x in a.eyes.split(',')] if a.eyes else None
        Vc, pal = clean_r9(V, a.k, eyes, h)
        np.savez_compressed(out / f'{a.id}_clean.npz', occ=Vc['occ'], rgb=Vc['rgb'], voxel_size=Vc['size'], origin=Vc['origin'],
                            palette=pal, height=h, head=np.array(head_centre(P, h)))
        np.savez_compressed(out / f'{a.id}_raw.npz', occ=V['occ'], rgb=V['rgb'], voxel_size=V['size'], origin=V['origin'],
                            height=h, head=np.array(head_centre(P, h)))
        print('vox', a.id, V['occ'].shape, 'palette', len(pal), vi, flush=True); return
    z = np.load(a.npz)
    V = dict(occ=z['occ'], rgb=z['rgb'], size=float(z['voxel_size']), origin=z['origin'])
    h = float(z['height']); hx, hz = [float(v) for v in z['head']]
    top = (np.where(V['occ'].any((0, 2)))[0].max() + 1) * V['size'] + V['origin'][1]
    def rf(win, ppu, yaw, el):
        im, hit = render_vox_soft(V, win, ppu, yaw, el)
        arr = np.asarray(im).copy(); arr[~hit] = BG
        return Image.fromarray(arr)
    paths = render_set(rf, h, top, out, a.id, hx, hz)
    print(json.dumps(paths))


if __name__ == '__main__':
    main()
