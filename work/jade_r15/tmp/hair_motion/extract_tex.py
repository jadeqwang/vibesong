# Extract the jacket texture from the glb and build the back-dot decal mask in UV space (colour key on the blue circle).
import json, struct, sys, io, numpy as np
from PIL import Image
from scipy import ndimage
p = sys.argv[1]; b = open(p, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
im = [i for i in g['images'] if i.get('name') == 'JadeJacket2_tex'][0]
bv = g['bufferViews'][im['bufferView']]
data = b[bin0 + bv.get('byteOffset', 0): bin0 + bv.get('byteOffset', 0) + bv['byteLength']]
img = Image.open(io.BytesIO(data)).convert('RGB'); img.save('mask/jacket_tex.png')
a = np.asarray(img).astype(float)
r, gg, bb = a[..., 0], a[..., 1], a[..., 2]
blue = (bb > 120) & (bb - r > 60) & (bb - gg > 25)
lab, n = ndimage.label(blue); sizes = ndimage.sum(blue, lab, range(1, n + 1))
print(img.size, 'blue comps', n, sorted(sizes)[-6:])
for k in np.argsort(sizes)[::-1][:4]:
    ys, xs = np.nonzero(lab == k + 1); print('comp', k + 1, sizes[k], 'bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'mean', a[ys, xs].mean(0).round())
k = int(np.argmax(sizes)) + 1
dot = ndimage.binary_fill_holes(lab == k)
ys, xs = np.nonzero(dot); cx, x0, x1, y1 = xs.mean(), xs.min(), xs.max(), ys.max()
# RARE EARTH lettering: dark ink in the band just under the dot
dark = (a.sum(-1) < 200); band = np.zeros_like(dark); band[y1 + 20:y1 + 160, int(cx) - 260:int(cx) + 260] = True
txt = ndimage.binary_dilation(dark & band, iterations=2)
ys2, xs2 = np.nonzero(txt); print('lettering px', txt.sum(), 'bbox', xs2.min(), xs2.max(), ys2.min(), ys2.max())
out = np.zeros(a.shape, np.uint8); out[..., 1] = dot * 255; out[..., 0] = txt * 255
Image.fromarray(out).save('mask/decal_mask_uv.png'); print('dot px', dot.sum())
