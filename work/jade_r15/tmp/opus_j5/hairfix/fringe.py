"""Fringe metric: near-white pixels (all channels > 200) in a band around the hair hem, over the jacket.
usage: fringe.py HAIR.png BARE.png HAIR_NOSHADOW.png BARE_NOSHADOW.png [band_px]
  hair coverage H  = pixels where the no-shadow hair render differs from the no-shadow bare (hair collapsed) render
  band             = (dilate(H, band) & ~H) | (H & ~erode(H, band)),  restricted to the lower half of the hair (the hem)
                     and to pixels that are jacket-white in the bare render (min channel > 170, not background)
Prints: band size, near-white count in the HAIR render inside the band, and the same in the bare render (what the jacket alone gives).
"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion

L = lambda p: np.array(Image.open(p).convert('RGB')).astype(int)


def measure(hair, bare, hair_ns, bare_ns, band=6):
    a, b = L(hair), L(bare)
    H = np.abs(L(hair_ns) - L(bare_ns)).max(2) > 2
    ys = np.where(H.any(1))[0]; ymid = (ys.min() + ys.max()) // 2
    bg = np.abs(b - b[2, 2]).max(2) <= 3
    rim = (binary_dilation(H, iterations=band) & ~H) | (H & ~binary_erosion(H, iterations=band))
    rim[:ymid] = False
    rim &= (b.min(2) > 170) & ~bg
    white = lambda im: ((im.min(2) > 200) & rim).sum()
    return dict(band=int(rim.sum()), white_hair=int(white(a)), white_bare=int(white(b)))


if __name__ == '__main__':
    print(measure(*sys.argv[1:5], *(int(x) for x in sys.argv[5:6])))
