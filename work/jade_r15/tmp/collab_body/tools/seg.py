# drawing class masks (colour rules + row priors). seg() -> dict of bool masks (full drawing size)
import numpy as np, cv2
import cam
def seg():
    D = cam.drawing().astype(int); b, g, r = D[:, :, 0], D[:, :, 1], D[:, :, 2]
    fg = cam.fgmask(D.astype(np.uint8)) > 0
    mx = D.max(2); mn = D.min(2)
    rows = np.arange(D.shape[0])[:, None] * np.ones((1, D.shape[1]), int)
    skin = fg & (r - b > 25) & (r - b < 95) & (r > 140) & (r > g) & (g > b) & (r - g < 60)
    orange = fg & (r > 180) & (r - b > 110) & (g > 80) & (g < 190)
    navy = fg & (b - r > 8) & (mx < 120)
    black = fg & (mx < 70) & (np.abs(b - r) <= 10)
    white = fg & (mn > 150) & (mx - mn < 30)
    M = dict(fg=fg, skin=skin, orange=orange, navy=navy, black=black, white=white)
    pants = fg & (rows >= 403) & (navy | orange | black) & ~skin
    # close small gaps (stitching / highlights), only inside the pants rows
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    pants = cv2.morphologyEx(pants.astype(np.uint8), cv2.MORPH_CLOSE, k) > 0
    M['pants'] = pants & (rows >= 403)
    # jacket: hole-filled silhouette (the white jacket is close to the background colour) minus skin / dark (hair, top, belt) / navy
    from scipy.ndimage import binary_fill_holes
    f2 = cv2.morphologyEx((cam.fgmask(D.astype(np.uint8), 8) > 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
    f2 = binary_fill_holes(f2 > 0); M['fill'] = f2
    J = f2 & ~skin & ~(mx < 90) & ~navy & (rows >= 190) & (rows <= 510) & ~((rows < 240) & orange)
    M['jacket'] = cv2.morphologyEx(J.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))) > 0
    return M
if __name__ == '__main__':
    M = seg(); D = cam.drawing(); o = D.copy()
    for k, c in (('pants', (0, 0, 255)), ('skin', (0, 255, 0)), ('white', (255, 0, 0)), ('orange', (0, 255, 255))):
        o[M[k]] = (0.5 * o[M[k]] + 0.5 * np.array(c)).astype(np.uint8)
    cv2.imwrite('/tmp/claude-1000/s/277803574728/scratchpad/seg.jpg', o)
