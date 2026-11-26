"""v2 particles: eraser_crumbs_hi (4 x 28x28, variants big->small like eraser_crumbs.png) cut from the crumbs PixelLab drew in the v2 chase takes,
and eraser_sparkle_hi (2 x 28x32) pixel-drawn. Adds both to v2/sprites_hi.json. Run after build.py + smear_v2.py."""
import sys, json, glob; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
from scipy import ndimage
V = T + 'v2/'; OUTL = (26, 24, 29, 255)
def old_boxes(name, fw, fh, n):
    s = Image.open(ROOT + f'assets/sprites/{name}.png').convert('RGBA'); return [s.crop((k * fw, 0, k * fw + fw, fh)).getbbox() for k in range(n)]
def palette():
    s = np.array(Image.open(V + 'eraser_chase_hi.png').convert('RGBA')); px = s[s[..., 3] > 0][:, :3]; return np.unique(px, axis=0).astype(int)
def snap(im, C):
    a = np.array(im); m = a[..., 3] > 0; p = a[m][:, :3].astype(int); a[m, :3] = C[((p[:, None] - C[None]) ** 2).sum(-1).argmin(1)]; return Image.fromarray(a)
def crumbs():
    cands = []
    for d in ('chaseC', 'chaseA', 'chaseD', 'chaseB'):
        for f in sorted(glob.glob(T + f'_work/v2/{d}/frame_*.png')):
            im = hard_alpha(Image.open(f)); a = np.array(im); lab, n = ndimage.label(a[..., 3] > 0)
            for k, sl in enumerate(ndimage.find_objects(lab), 1):
                h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start; area = (lab[sl] == k).sum()
                if 8 <= max(w, h) <= 26 and min(w, h) >= 7 and area > 0.6 * w * h and sl[1].start > 0 and sl[0].stop < 250:
                    c = a[sl].copy(); c[lab[sl] != k] = 0; cands.append((max(w, h), area, Image.fromarray(c)))
    print('crumb candidates', sorted({c[0] for c in cands}))
    C = palette(); ob = old_boxes('eraser_crumbs', 14, 14, 4); s = Image.new('RGBA', (112, 28), (0, 0, 0, 0)); used = []
    for k, b in enumerate(ob):
        target = 2 * max(b[2] - b[0], b[3] - b[1]) - 2
        best = min((c for c in cands if all(abs(c[2].width - u.width) + abs(c[2].height - u.height) >= 5 for u in used)), key=lambda c: (abs(c[0] - target), -c[1])); used.append(best[2])
        im = outline_fix(snap(best[2], C), OUTL); cx, by = (b[0] + b[2]), 2 * b[3]          # old bbox centre x*2, bottom*2
        s.alpha_composite(im, (k * 28 + min(max(cx - im.width // 2, 0), 28 - im.width), min(max(by - im.height, 0), 28 - im.height)))
    s.save(V + 'eraser_crumbs_hi.png'); return s
def sparkle():
    ob = old_boxes('eraser_sparkle', 14, 16, 2); s = Image.new('RGBA', (56, 32), (0, 0, 0, 0)); a = np.array(s)
    core, mid, edge = (250, 243, 232, 255), (253, 178, 193, 255), (248, 36, 104, 255)
    for k, b in enumerate(ob):
        cx = k * 28 + (b[0] + b[2]) - 0.5; cy = (b[1] + b[3]) - 0.5; R = max(b[2] - b[0], b[3] - b[1]) - 1.0   # radius in hi px
        fill = np.zeros((32, 56), bool)
        for y in range(32):
            for x in range(k * 28, k * 28 + 28):
                dx, dy = abs(x - cx) / R, abs(y - cy) / R; v = dx ** 0.62 + dy ** 0.62     # concave 4-point star
                if v <= 1: fill[y, x] = True; a[y, x] = core if v < 0.5 else mid if v < 0.74 else edge
        ring = ndimage.binary_dilation(fill, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~fill; ring[:, :k * 28] = False; ring[:, k * 28 + 28:] = False; a[ring] = OUTL
    s = Image.fromarray(a); s.save(V + 'eraser_sparkle_hi.png'); return s
def main():
    c = crumbs(); sp = sparkle(); meta = json.load(open(V + 'sprites_hi.json'))
    meta['eraser_crumbs_hi'] = dict(file='eraser_crumbs_hi.png', frame_w=28, frame_h=28, frames=4, anchor=[14, 27], fps=8, loop=False, colors=len(c.getcolors(9999)) - 1, note='particle variants (big -> small), not an animation; same order as eraser_crumbs.png')
    meta['eraser_sparkle_hi'] = dict(file='eraser_sparkle_hi.png', frame_w=28, frame_h=32, frames=2, anchor=[14, 31], fps=8, loop=True, colors=len(sp.getcolors(9999)) - 1)
    json.dump(meta, open(V + 'sprites_hi.json', 'w'), indent=1)
    oc = Image.open(ROOT + 'assets/sprites/eraser_crumbs.png').convert('RGBA').resize((112, 28), Image.NEAREST); os_ = Image.open(ROOT + 'assets/sprites/eraser_sparkle.png').convert('RGBA').resize((56, 32), Image.NEAREST)
    pv = Image.new('RGBA', (112 + 8 + 56, 68), PAPER); pv.alpha_composite(oc, (0, 0)); pv.alpha_composite(os_, (120, 0)); pv.alpha_composite(c, (0, 36)); pv.alpha_composite(sp, (120, 36))
    pv.resize((pv.width * 6, pv.height * 6), Image.NEAREST).save(V + 'previews/particles_old_vs_hi.png'); print(sorted(meta))
if __name__ == '__main__': main()
