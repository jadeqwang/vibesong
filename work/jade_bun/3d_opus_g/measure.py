"""Per view, 3D render vs v5 painting (same camera and frame; H = v5 chin - hair top, px).
 - top: highest dark-hair row; rise of 3D vs v5 (H, + = 3D higher)
 - bun protrusion (v5: dark-hair mask, closed + holes filled; 3D: exact raster of the hair mesh): hair outside Jade's head + a 3.3 cm hair shell (the painted r2 hair thickness), above the chin:
   centroid height above the chin (H) and extent (H). Same mask rules on both images.
 - 3D bun exact: projected bun centre height above the chin (H) and bun diameter (2 x p90 radius of the bun vertices, H)
 - caps: 3D eraser-cap centre vs the drawn cap (v5 pencils.json), px and H; cap rise above the hair top (H); image angle from
   vertical of each pencil (3D projection vs drawn piece).
Also lockcov_3d (see code; v5 values are in work/jade_bun/v5/final/lockcov.json).
usage: measure.py RENDER_DIR HAIR.npz PENCIL_FIT.json -> RENDER_DIR/measure.json"""
import sys, json; sys.path.insert(0, '.'); from lib3d import *
from scipy import ndimage
rd, hp, pf = sys.argv[1:4]
P = json.load(open(ROOT + '/work/jade_bun/v5/pencils.json')); PF = json.load(open(pf)); h = np.load(hp)
from pencil_fit import OWN
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25
_rb = 4 if (h['region'] == 4).any() else 2; bunV = h['V'][h['region'] == _rb]; Cb = bunV.mean(0)   # bun c: the knot (region 4)
def hairmask(im, chin):
    lum = im.astype(float) @ [0.11, 0.59, 0.3]; m = ndimage.binary_opening(lum < 70, iterations=3); m[chin:] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); return lab == (np.argmax(s) + 1)
out = {}
for v in VIEWS:
    c = cams.cam(v); k = c.res / c.S * c.s; L = LM[v]; H = L['chin'] - L['top']
    a = cv2.imread(f'{V5}/{v}.png'); b = cv2.imread(f'{rd}/{v}.png')
    head = raster([(BV, BF[keep], 1)], v) > 0; shell = cv2.dilate(head.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(0.033 * k) + 1,) * 2)) > 0
    r = {'H_px': H}
    lab3 = raster([(BV, BF[keep], 1), (h['V'], h['F'], 2)], v); hm3 = lab3 == 2; hm3[L['chin']:] = False
    # lock coverage, 3D: visible hair pixels (exact raster) in the v5/lockcov.py band: top + 0.42 H .. chin, face side of the ear
    y0 = int(L['top'] + 0.42 * H); ear = L.get('ear'); band = hm3[y0:L['chin']]
    if ear: band = band[:, :ear[0]] if v.endswith('_l') else band[:, ear[0]:]
    r['lockcov_3d'] = round(float(band.sum()) / H / H, 4)
    for tag, im in (('v5', a), ('3d', b)):
        if tag == 'v5': m = ndimage.binary_fill_holes(ndimage.binary_closing(hairmask(im, L['chin']), iterations=4))
        else: m = hm3      # exact hair silhouette (the render's lighter strand highlights would break a luminance threshold)
        ys, xs = np.nonzero(m); top = ys.min(); pr = m & ~shell
        lab, n = ndimage.label(pr); d = {'top_y': int(top)}
        if n:
            s = ndimage.sum(pr, lab, range(1, n + 1)); big = lab == (np.argmax(s) + 1); yy, xx = np.nonzero(big)
            d.update(prot_area_H2=round(float(big.sum()) / H / H, 4), prot_c_H=round((L['chin'] - yy.mean()) / H, 3), prot_cx=int(xx.mean()),
                     prot_w_H=round((xx.max() - xx.min()) / H, 3), prot_h_H=round((yy.max() - yy.min()) / H, 3))
        r[tag] = d
    r['top_rise_3d_minus_v5_H'] = round((r['v5']['top_y'] - r['3d']['top_y']) / H, 3)
    uvb = c.project(Cb)[0][0]; rad = np.percentile(np.linalg.norm(bunV - Cb, axis=1), 90)
    r['bun3d_c_H'] = round((L['chin'] - uvb[1]) / H, 3); r['bun3d_d_H'] = round(2 * rad * k / H, 3); r['bun3d_centre_px'] = uvb.round(0).tolist()
    caps = {}
    for col in ('pink', 'blue'):
        cap3 = c.project(np.array(PF[col]['cap']))[0][0]; tip3 = c.project(np.array(PF[col]['tip']))[0][0]
        x0, y0, x1, y1 = P[v[5:]][OWN[v[5:]][col][0]]
        ang3 = np.degrees(np.arctan2(tip3[0] - cap3[0], tip3[1] - cap3[1])); ang2 = np.degrees(np.arctan2(x1 - x0, y1 - y0))
        caps[col] = dict(dx_px=int(round(cap3[0] - x0)), dy_px=int(round(cap3[1] - y0)), d_H=round(float(np.hypot(cap3[0] - x0, cap3[1] - y0)) / H, 3),
                         rise_3d_H=round((r['3d']['top_y'] - cap3[1]) / H, 3), rise_v5_H=round((r['v5']['top_y'] - y0) / H, 3),
                         angle_3d=round(float(ang3), 1), angle_v5=round(float(ang2), 1))
    r['caps'] = caps; out[v] = r
    print(v, json.dumps({k2: r[k2] for k2 in ('top_rise_3d_minus_v5_H', 'bun3d_c_H', 'bun3d_d_H')}), {t: {k3: r[t].get(k3) for k3 in ('prot_c_H', 'prot_w_H', 'prot_h_H', 'prot_area_H2')} for t in ('v5', '3d')}, {c2: (caps[c2]['dx_px'], caps[c2]['dy_px'], caps[c2]['rise_3d_H'], caps[c2]['rise_v5_H'], caps[c2]['angle_3d'], caps[c2]['angle_v5']) for c2 in caps})
json.dump(out, open(f'{rd}/measure.json', 'w'), indent=1)
