#!/usr/bin/env python3
"""models r8: front grid of a grafted head (graft_head.py npz) -> 64x64 PNG for PixelLab state edits (+ a 10x view).
Pixel (px, py) of the PNG = lattice cell j = J1 - (py - OY), k = K1 - (px - OX) (front view, image-left = +z = her right).
  genface_front.py <tag>   -> engine/out/review/chars3d_r7/face_r8/work/gs/<tag>_front.png (+ _front10.png, _front.json)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
W = Path(__file__).resolve().parents[2] / 'engine/out/review/chars3d_r7/face_r8/work'
J1, J0, K1, K0 = 244, 189, 26, -27        # head-space lattice window (rows 76 .. 98, cols +-10.6)
OX, OY = (64 - (K1 - K0 + 1)) // 2, (64 - (J1 - J0 + 1)) // 2


def front(tag):
    d = np.load(W / f'graft_{tag}.npz'); Q, pal = d['Q'], d['pal']; i0, j0, k0 = int(d['i0']), int(d['j0']), int(d['k0'])
    hit = Q > 0; nx = Q.shape[0]; fi = np.where(hit.any(0), nx - 1 - np.argmax(hit[::-1], 0), -1)
    img = np.zeros((64, 64, 4), np.uint8); qg = np.zeros((64, 64), np.int32)
    for j in range(J0, J1 + 1):
        for k in range(K0, K1 + 1):
            i = fi[j - j0, k - k0]
            if i < 0: continue
            q = Q[i, j - j0, k - k0]; py, px = OY + (J1 - j), OX + (K1 - k)
            img[py, px, :3] = pal[q - 1]; img[py, px, 3] = 255; qg[py, px] = q
    return img, qg, pal


if __name__ == '__main__':
    tag = sys.argv[1]; img, qg, pal = front(tag); (W / 'gs').mkdir(exist_ok=True)
    Image.fromarray(img).save(W / 'gs' / f'{tag}_front.png')
    Image.fromarray(img).resize((640, 640), Image.NEAREST).save(W / 'gs' / f'{tag}_front10.png')
    json.dump(dict(J1=J1, J0=J0, K1=K1, K0=K0, OX=OX, OY=OY), open(W / 'gs' / f'{tag}_front.json', 'w'))
    print('ok', OX, OY)
