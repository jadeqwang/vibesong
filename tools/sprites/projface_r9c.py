#!/usr/bin/env python3
"""r9c exp2 route b (local): project the PAPER face drawing onto the r9 anime-sheet Hunyuan geometry (orthographic, along +z),
aligned on three landmarks (eye centres + mouth centre). Works on the surface samples (gen3d/<name>/points.npz), so any
voxel density re-voxelizes from the result with rawvox_r9.py.

  projface_r9c.py map   <gen3d name> <out.png>                      front ortho map of the head (grid every 0.01 world u)
  projface_r9c.py apply <gen3d src> <gen3d dst> <spec.json>          write gen3d/<dst>/points.npz (+info.json copy)
spec.json: {"paper": <png>, "paper_lm": {"eyeL":[x,y],"eyeR":[x,y],"mouth":[x,y]},   (paper px; eyeL = image-left eye)
            "world_lm": {...same keys, world x,y...}, "mask": {"cx":..,"cy":..,"rx":..,"ry":..} (paper px ellipse, feathered),
            "feather": px, "min_nz": 0.25, "strength": 1.0, "skin_only": true}
Only colours change; geometry untouched.
"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
G = ROOT / 'engine/out/review/chars3d_r7/gen3d'


def load(name):
    z = np.load(G / name / 'points.npz')
    return z['P'].astype(np.float64), z['C'].astype(np.float64), z['N'].astype(np.float64)


def head_window(P):
    h = P[:, 1].max(); m = P[:, 1] > 0.80 * h
    xc = np.median(P[m, 0])
    return xc - 0.10 * h, xc + 0.10 * h, 0.78 * h, h + 0.01 * h


def cmd_map(name, out):
    P, C, N = load(name)
    x0, x1, y0, y1 = head_window(P)
    ppu = 1000 / (y1 - y0); W = int((x1 - x0) * ppu); H = 1000
    m = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)
    px = ((P[m, 0] - x0) * ppu).astype(int); py = ((y1 - P[m, 1]) * ppu).astype(int)
    z = P[m, 2]; o = np.argsort(z)
    img = np.full((H, W, 3), 200, np.uint8); img[py[o].clip(0, H - 1), px[o].clip(0, W - 1)] = C[m][o].clip(0, 255)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    step = 0.01 * ppu
    for i in range(int(W / step) + 1):
        X = i * step; d.line([(X, 0), (X, 8)], fill=(255, 0, 0)); d.text((X + 1, 9), f'{x0 + i * 0.01:.2f}', fill=(255, 0, 0))
    for j in range(int(H / step) + 1):
        Y = j * step; d.line([(0, Y), (8, Y)], fill=(255, 0, 0)); d.text((9, Y - 5), f'{y1 - j * 0.01:.3f}', fill=(255, 0, 0))
    im.save(out)
    json.dump(dict(x0=x0, y1=y1, ppu=ppu), open(str(out) + '.json', 'w'))
    print('map', out, W, H, 'x0', x0, 'y1', y1, 'ppu', ppu)


def affine3(src, dst):
    """exact affine from 3 point pairs: dst = A @ [x, y, 1]"""
    S = np.array([[*p, 1.0] for p in src]); D = np.array(dst)
    return np.linalg.solve(S, D).T   # 2x3


def cmd_apply(src, dst, spec_p):
    sp = json.load(open(spec_p))
    P, C, N = load(src)
    paper = np.asarray(Image.open(ROOT / sp['paper']).convert('RGB')).astype(np.float64)
    keys = ['eyeL', 'eyeR', 'mouth']
    A = affine3([sp['world_lm'][k] for k in keys], [sp['paper_lm'][k] for k in keys])   # world -> paper px
    u = A[0, 0] * P[:, 0] + A[0, 1] * P[:, 1] + A[0, 2]; v = A[1, 0] * P[:, 0] + A[1, 1] * P[:, 1] + A[1, 2]
    mk = sp['mask']; f = sp.get('feather', 12.0)
    # feathered ellipse mask in paper px
    r = np.sqrt(((u - mk['cx']) / mk['rx']) ** 2 + ((v - mk['cy']) / mk['ry']) ** 2)
    rpx = (r - 1) * min(mk['rx'], mk['ry'])
    w = np.clip(-rpx / f, 0, 1)
    # front-facing only (the projection direction is +z), fade by normal
    nz = N[:, 2] / np.maximum(np.linalg.norm(N, axis=1), 1e-6)
    w *= np.clip((nz - sp.get('min_nz', 0.25)) / 0.25, 0, 1)
    # front-most layer only: points well behind the local front surface (e.g. under hair) keep their colour
    hw = head_window(P); inwin = (P[:, 1] > hw[2]) & (P[:, 0] > hw[0]) & (P[:, 0] < hw[1])
    g = 0.002
    ix = ((P[:, 0] - hw[0]) / g).astype(int); iy = ((P[:, 1] - hw[2]) / g).astype(int)
    zmax = np.full((ix[inwin].max() + 2, iy[inwin].max() + 2), -9.0)
    np.maximum.at(zmax, (ix[inwin], iy[inwin]), P[inwin, 2])
    zmax = ndi.maximum_filter(zmax, 3)
    front = np.zeros(len(P), bool)
    front[inwin] = P[inwin, 2] > zmax[ix[inwin], iy[inwin]] - 0.006
    w *= front * inwin
    if sp.get('skin_only', False):   # don't paint over hair/cap: skip dark or low-lightness existing colour
        L = C.mean(1); w *= np.clip((L - 70) / 40, 0, 1)
    sel = w > 0
    uu = np.clip(u[sel], 0, paper.shape[1] - 1.001); vv = np.clip(v[sel], 0, paper.shape[0] - 1.001)
    smp = np.stack([ndi.map_coordinates(paper[..., c], [vv, uu], order=1) for c in range(3)], 1)
    # match the paper skin tone to the mesh skin tone (per-channel gain from the masked-region medians)
    if sp.get('tone_match', True):
        core = w[sel] > 0.9
        gain = np.median(C[sel][core], 0) / np.maximum(np.median(smp[core], 0), 1)
        gain = np.clip(gain, 0.75, 1.25) ** sp.get('tone_amount', 1.0)
        smp = smp * gain
    s = sp.get('strength', 1.0) * w[sel][:, None]
    C2 = C.copy(); C2[sel] = (1 - s) * C[sel] + s * smp
    (G / dst).mkdir(parents=True, exist_ok=True)
    np.savez(G / dst / 'points.npz', P=P.astype(np.float32), C=np.clip(C2, 0, 255).astype(np.float32), N=N.astype(np.float16))
    for fn in ('info.json',):
        if (G / src / fn).exists(): shutil.copy(G / src / fn, G / dst / fn)
    json.dump(dict(spec=sp, src=src, A=A.tolist(), painted=int(sel.sum())), open(G / dst / 'projface.json', 'w'), indent=1)
    print('apply', dst, 'painted', int(sel.sum()))


if __name__ == '__main__':
    if sys.argv[1] == 'map': cmd_map(sys.argv[2], sys.argv[3])
    else: cmd_apply(sys.argv[2], sys.argv[3], sys.argv[4])
