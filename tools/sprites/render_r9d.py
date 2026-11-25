#!/usr/bin/env python3
"""r9d: voxel turnaround renderer without terrace rings (same 720x960 spec / framing as rawvox_r9.py render).

  render_r9d.py --npz <vox npz> --out <dir> --id <id> [--old]      (--old = the r9 renderer, for A/B)

Why: the r9 renderer shades each cube face with 35% of its axis normal + a 5x5 planar AO. On a gently curved surface
(cheek, jaw, neck, forearm) the voxel staircase alternates front faces and risers, so every step edge becomes a light/dark
contour line (a topo map). The colours themselves are smooth (checked with an unlit render: r9d/work_mc/diag_*_flat.png).
Here:
  - normal = gradient of a gaussian-smoothed, clipped signed distance field (sigma 2.4 voxels) -> follows the true surface,
    not the steps; only 8% of the axis normal is mixed in (keeps a faint cube read);
  - AO = volumetric (smoothed occupancy sampled 2.5 voxels out along the smooth normal), then averaged along the surface
    (sigma 2.2) so concave folds darken but single steps don't (raw per-voxel AO re-drew the rings);
  - cube edge line 0.95 as r9 (keeps the voxel grid readable at close-up).
Light, ambient and diffuse weights are the r9 ones, so flat areas render as before.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesh2vox as M  # noqa: E402
import rawvox_r9 as R  # noqa: E402

FACE_W = 0.08


def prep(V):
    occ = V['occ']
    d = ndi.distance_transform_edt(~occ) - ndi.distance_transform_edt(occ)
    d = ndi.gaussian_filter(np.clip(d, -6, 6).astype(np.float32), 2.4)
    g = np.stack(np.gradient(d), -1)
    g /= (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-6)
    V['nrm'] = g.astype(np.float32)                      # outward
    V['occb'] = ndi.gaussian_filter(occ.astype(np.float32), 2.0)
    faces = []
    pad = np.pad(occ, 1)
    for n in M.FACE_N:
        front = np.roll(pad, tuple(-n), (0, 1, 2))
        idx = np.argwhere(pad & ~front) - 1
        faces.append(idx)
    V['faces2'] = faces
    # AO per surface voxel, then averaged ALONG the surface (sigma 2.2): broad concavities (under the jaw, behind the ear,
    # arm against body) stay dark, the step-to-step oscillation of the raw AO (which drew the rings) averages out
    surf = occ & ~ndi.binary_erosion(occ)
    si = np.argwhere(surf)
    p = si + 2.5 * V['nrm'][surf]
    a = ndi.map_coordinates(V['occb'], p.T, order=1, mode='constant')
    ao = np.zeros(occ.shape, np.float32); ao[surf] = 1.0 - 0.55 * np.clip((a - 0.08) / 0.45, 0, 1)
    w = ndi.gaussian_filter(surf.astype(np.float32), 2.2)
    V['ao'] = ndi.gaussian_filter(ao, 2.2) / np.maximum(w, 1e-4)


def ao_of(V, ii):
    return V['ao'][ii[:, 0], ii[:, 1], ii[:, 2]]


def render_vox_smooth(V, win, ppu, yaw, el=0.0):
    s, org, rgb = V['size'], V['origin'], V['rgb']
    if 'faces2' not in V:
        prep(V)
    cv = M.Canvas(win, ppu)
    ppv = s * ppu
    k = max(2, int(np.ceil(ppv * 1.6)) + 1)
    g = (np.arange(k) + 0.5) / k - 0.5
    ga, gb = [a.ravel() for a in np.meshgrid(g, g, indexing='ij')]
    edge = np.ones(k * k, np.float32)
    if ppv >= 4.5:
        edge[(np.abs(ga) > 0.5 - 0.9 / ppv) | (np.abs(gb) > 0.5 - 0.9 / ppv)] = 0.95
    nc = M.ncam(M.FACE_N.astype(np.float64), yaw, el)
    for di, idx in enumerate(V['faces2']):
        if nc[di, 2] <= 1e-6 or len(idx) == 0:
            continue
        n = M.FACE_N[di]
        ax = int(np.argmax(np.abs(n))); ua, va = [a for a in range(3) if a != ax]
        cen = (idx + 0.5 + 0.5 * n) * s + org
        xc, yc, _ = M.cam(cen, yaw, el)
        m = (xc > win[0] - s) & (xc < win[1] + s) & (yc > win[2] - s) & (yc < win[3] + s)
        cen, ii = cen[m], idx[m]
        if not len(ii):
            continue
        nmix = FACE_W * n[None] + (1 - FACE_W) * V['nrm'][ii[:, 0], ii[:, 1], ii[:, 2]]
        nmix /= np.linalg.norm(nmix, axis=1, keepdims=True) + 1e-6
        shf = M.shade(M.ncam(nmix.astype(np.float64), yaw, el), 0.78, 0.30)
        col = rgb[ii[:, 0], ii[:, 1], ii[:, 2]].astype(np.float32) * (shf * ao_of(V, ii))[:, None]
        step = max(1, int(4e6 // (k * k)))
        for a in range(0, len(cen), step):
            c = cen[a:a + step]
            P = np.repeat(c, k * k, 0)
            P[:, ua] += np.tile(ga, len(c)) * s; P[:, va] += np.tile(gb, len(c)) * s
            x, y, d = M.cam(P, yaw, el)
            cc = np.repeat(col[a:a + step], k * k, 0) * np.tile(edge, len(c))[:, None]
            cv.splat(x, y, d, cc)
    return cv.image()


def render_npz(npz, out, cid, old=False, views=None):
    z = np.load(npz)
    V = dict(occ=z['occ'], rgb=z['rgb'], size=float(z['voxel_size']), origin=z['origin'])
    h = float(z['height']); hx, hz = [float(v) for v in z['head']]
    top = (np.where(V['occ'].any((0, 2)))[0].max() + 1) * V['size'] + V['origin'][1]
    fn = R.render_vox_soft if old else render_vox_smooth

    def rf(win, ppu, yaw, el):
        im, hit = fn(V, win, ppu, yaw, el)
        arr = np.asarray(im).copy(); arr[~hit] = R.BG
        return Image.fromarray(arr)
    if views:
        sv, sh = R.VIEWS, R.HEADV
        R.VIEWS = [v for v in sv if v[0] in views]; R.HEADV = [v for v in sh if v[0] in views]
        try:
            return R.render_set(rf, h, top, Path(out), cid, hx, hz)
        finally:
            R.VIEWS, R.HEADV = sv, sh
    return R.render_set(rf, h, top, Path(out), cid, hx, hz)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', required=True); ap.add_argument('--out', required=True); ap.add_argument('--id', required=True)
    ap.add_argument('--old', action='store_true'); ap.add_argument('--views', help='comma list (default all six)')
    a = ap.parse_args()
    print(json.dumps(render_npz(a.npz, a.out, a.id, a.old, a.views.split(',') if a.views else None)))
