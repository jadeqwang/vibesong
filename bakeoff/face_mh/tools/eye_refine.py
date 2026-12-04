"""eye_refine.py IMG MP.json OUT.json [inset_px] [thr]: painted-eye outline from the texture.
MediaPipe's eye contour sits inside an anime eye (it was trained on real eyes). For each eye: skin colour = median of the
cheek patch below the eye; non-skin pixels in a box round the MP contour = the painted eye (lash line, white, iris);
the connected blob through the eye centre, holes filled; each of the 16 MP contour points is pushed out along its ray from
the eye centre to the blob edge minus inset_px (so the lash line stays on the lid). Writes the refined 478 list + debug png."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__)); from mp_idx import EYE_L, EYE_R
img, mpj, out = sys.argv[1:4]
inset = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
thr = float(sys.argv[5]) if len(sys.argv) > 5 else 70.0
OPEN = int(sys.argv[6]) if len(sys.argv) > 6 else 2
BX, BY = 0.75, 0.95
im = np.asarray(Image.open(img).convert('RGB')).astype(float); H, W = im.shape[:2]
P = np.array(json.load(open(mpj))); Q = P.copy()
dbg = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(dbg)
eye_tex = im.copy(); eye_mask = np.zeros(im.shape[:2], bool); BOXES = []
for idx in (EYE_R, EYE_L):
    pts = P[idx, :2] * [W, H]; c = pts.mean(0)
    w, h = np.ptp(pts[:, 0]), np.ptp(pts[:, 1])
    cheek = im[int(c[1] + 1.6 * h):int(c[1] + 2.6 * h), int(c[0] - 0.25 * w):int(c[0] + 0.25 * w)].reshape(-1, 3)
    skin = np.median(cheek, 0)
    x0, x1 = int(c[0] - BX * w), int(c[0] + BX * w); y0, y1 = int(c[1] - BY * h), int(c[1] + BY * h)
    box = im[y0:y1, x0:x1]
    m = np.linalg.norm(box - skin, axis=2) > thr
    m = ndi.binary_opening(m, iterations=OPEN)
    lab, n = ndi.label(m)
    cy, cx = int(c[1] - y0), int(c[0] - x0)
    # the blob through the centre (or the largest one touching the MP polygon)
    cand = [lab[cy, cx]] if lab[cy, cx] else []
    if not cand:
        cnt = np.bincount(lab.ravel()); cnt[0] = 0; cand = [int(cnt.argmax())]
    blob = ndi.binary_fill_holes(lab == cand[0])
    blob = ndi.binary_closing(blob, iterations=2)
    for k, i in enumerate(idx):
        p = pts[k]; dv = p - c; L = np.linalg.norm(dv); u = dv / max(L, 1e-6)
        r, last = 0.0, 0.0
        while r < 3 * L + 40:
            x, y = c + u * r
            xi, yi = int(round(x - x0)), int(round(y - y0))
            if not (0 <= xi < blob.shape[1] and 0 <= yi < blob.shape[0]): break
            if blob[yi, xi]: last = r
            elif r > last + 4: break
            r += 0.5
        rr = max(L, last - inset)
        Q[i, 0], Q[i, 1] = (c + u * rr) / [W, H]
    outline = np.argwhere(blob ^ ndi.binary_erosion(blob))
    for yy, xx in outline: d.point((xx + x0, yy + y0), fill=(0, 255, 255))
    d.line([tuple(x) for x in pts] + [tuple(pts[0])], fill=(255, 0, 0))
    q = Q[idx, :2] * [W, H]; d.line([tuple(x) for x in q] + [tuple(q[0])], fill=(0, 255, 0), width=2)
    # eyeball texture: inside the painted eye keep the paint, outside it sclera (brightest paint inside the blob), so a ball
    # turned sideways shows white, not projected skin
    sub = eye_tex[y0:y1, x0:x1]; inside = blob
    lum_in = box[inside] @ [0.3, 0.59, 0.11]
    scl = np.median(box[inside][lum_in >= np.percentile(lum_in, 85)], 0) if inside.any() else np.array([235, 235, 235.])
    soft = ndi.gaussian_filter(inside.astype(float), 1.5)[..., None]
    sub[:] = soft * box + (1 - soft) * scl
    eye_mask[y0:y1, x0:x1] |= inside; BOXES.append((y0, y1, x0, x1))
json.dump(Q.tolist(), open(out, 'w'))
boxes = np.zeros(im.shape[:2], bool)
for (a0, a1, b0, b1) in BOXES: boxes[a0:a1, b0:b1] = True
eye_tex[~boxes] = np.array([235, 235, 235.])
Image.fromarray(eye_tex.clip(0, 255).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(out)), 'eye_tex.png'))
dbg.save(os.path.splitext(out)[0] + '_eyes.png'); print('eyes refined ->', out)
