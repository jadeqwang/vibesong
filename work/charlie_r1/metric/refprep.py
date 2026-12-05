# reference masks per view: bg / skin(filled face region incl. eyes, brows, lips) / hair+outfit ("other"); feature masks (dark = brows+lashes+iris, sclera, lips)
import numpy as np, cv2, sys, os, json
R2 = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1'
OUT = '/home/jade/Documents/vibesong/work/charlie_r1/metric/ref'
VIEWS = ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_q34_high', 'head_q34_low', 'head_high_front',
         'head_front_smile', 'head_front_sing', 'head_front_blink', 'head_q34_smile', 'head_q34_sing']
def masks(bgr):
    """returns dict of bool masks for a head image (painting or render) on the flat light-grey background"""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    b, g, r = [bgr[..., i].astype(np.float32) for i in range(3)]
    skin_raw = ((h < 40) | (h > 345)) & (s > 0.16) & (v > 0.42) & (r - b > 28)
    skin_raw &= (r - g) > 1.28 * np.maximum(g - b, 1)
    skin_raw = cv2.morphologyEx(skin_raw.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # biggest skin component = face(+neck, ears)
    n, lab, st, _ = cv2.connectedComponentsWithStats(skin_raw, connectivity=8)
    if n < 2: z = np.zeros(bgr.shape[:2], bool); return dict(skin=z, face=z, bg=z, other=~z, dark=z, sclera=z, lips=z)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); skin = lab == k
    for j in range(1, n):   # keep other big skin blobs near it (e.g. far ear / neck separated by hair strand)
        if j != k and st[j, cv2.CC_STAT_AREA] > 400: skin |= lab == j
    # fill: close small gaps then fill holes (eyes, brows, lips, nostrils)
    cl = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cl = cv2.morphologyEx(cl, cv2.MORPH_CLOSE, np.ones((45, 1), np.uint8))   # vertical close: brows that touch the hair stay in the face region
    ff = cl.copy(); m2 = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 2)
    face = (ff != 2)
    bg = (s < 0.06) & (v > 0.74) & (v < 0.90) & ~face
    bgm = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bgm, connectivity=4)
    bg = np.zeros_like(bg)
    for j in range(1, n):
        x, y, w, hh, a = st[j]
        if a > 3000 and (x == 0 or y == 0 or x + w == bgr.shape[1]): bg |= lab == j
    other = ~face & ~bg
    dark = face & (v < 0.36)
    sclera = face & (s < 0.17) & (v > 0.62)
    # Max: his lips are only slightly redder than his skin (hue ~20 vs ~27): looser hue/redness rule, then keep blobs > 150 px (drops nostril/ear specks)
    lips = (face & ((h < 23) | (h > 345)) & (s > 0.40) & (r - g > 63) & (v > 0.5)).astype(np.uint8)
    lips = cv2.morphologyEx(lips, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); _n, _lab, _st, _ = cv2.connectedComponentsWithStats(lips, connectivity=8)
    lips = np.isin(_lab, [j for j in range(1, _n) if _st[j, cv2.CC_STAT_AREA] > 150])
    # Charlie's sclera is warm ivory. Constrain the chroma test to the detected lid aperture.
    from detect import detect
    lm = detect(bgr)
    if lm is not None:
        eyes = np.zeros(face.shape, np.uint8)
        for ids in ([33,160,159,158,133,153,145,144],[362,385,386,387,263,373,374,380]):
            cv2.fillConvexPoly(eyes, cv2.convexHull(lm[ids,:2].astype(np.int32)), 1)
        sclera = face & (eyes > 0) & (s < .335) & (v > .56)
        mouth = np.zeros(face.shape, np.uint8)
        cv2.fillConvexPoly(mouth, cv2.convexHull(lm[[61,40,37,0,267,270,291,321,314,17,84,91],:2].astype(np.int32)), 1)
        lips &= cv2.dilate(mouth, np.ones((9,9),np.uint8)).astype(bool)
    return dict(skin=skin & face, face=face, bg=bg, other=other, dark=dark, sclera=sclera, lips=lips)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); tiles = []
    for vn in VIEWS:
        im = cv2.imread(f'{R2}/{vn}.png'); m = masks(im)
        np.savez_compressed(f'{OUT}/{vn}_masks.npz', **m)
        vis = im.copy() // 3
        vis[m['face']] = (120, 180, 120); vis[m['bg']] = (60, 60, 60); vis[m['dark']] = (255, 80, 80); vis[m['sclera']] = (255, 255, 255); vis[m['lips']] = (80, 80, 255)
        tiles.append(cv2.resize(vis, (384, 384)))
    while len(tiles) % 7: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(f'{OUT}/_masks.jpg', np.vstack([np.hstack(tiles[i:i + 7]) for i in range(0, len(tiles), 7)]))
