# Pad (dilate) a texture atlas past its UV islands so mipmapped/filtered sampling at island borders never pulls in the empty
# background (seam bleeding = dark/white specks that flicker as the character moves, e.g. round the eyes).
#   python tex_pad.py <in.png> <uv_tris.npy (N,3,2)> <out.png> [pad_px]
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
src, tris, out = sys.argv[1], np.load(sys.argv[2]), sys.argv[3]; pad = int(sys.argv[4]) if len(sys.argv) > 4 else 16
im = Image.open(src).convert('RGBA'); W, H = im.size; A = np.array(im)
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
for t in tris:
    d.polygon([(float(u * W), float((1 - v) * H)) for u, v in t], fill=255)
M = np.array(mask) > 0
M = ndimage.binary_dilation(M, iterations=1)          # rasteriser rounding: keep the island's own edge texels
dist, (iy, ix) = ndimage.distance_transform_edt(~M, return_indices=True)
fill = (~M) & (dist <= pad)
A[fill] = A[iy[fill], ix[fill]]
Image.fromarray(A).save(out)
print('TEXPAD', W, H, 'island_frac', round(float(M.mean()), 3), 'padded_px', int(fill.sum()))
