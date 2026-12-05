# calibk.py TAG : forehead opening (skin run through the face centre) per height, reference vs render, front hairline zoom. metres.
import sys, json, cv2, numpy as np
T = sys.argv[1]; S = {s['name']: s for s in json.load(open('shots.json'))}; sh = S['hairline_head_front']
s = None
def meas(f):
    g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY); g = cv2.GaussianBlur(g, (5, 5), 0); H, W = g.shape; out = {}
    cx = W // 2
    for y in range(0, H, 16):
        row = g[y] > 95
        # find skin run nearest the centre
        xs = np.nonzero(row)[0]
        if len(xs) == 0 or not row[cx - 40:cx + 40].any(): out[y] = None; continue
        c = xs[np.argmin(abs(xs - cx))]; l = c; r = c
        while l > 0 and row[l - 1]: l -= 1
        while r < W - 1 and row[r + 1]: r += 1
        out[y] = (l, r)
    return out, H, W
a, H, W = meas(f'out/{T}_z_hairline_head_front_ref.png'); b, _, _ = meas(f'out/{T}_z_hairline_head_front_ren.png'); s = H / sh['ortho']
for y in a:
    z = sh['target'][1] + (H / 2 - y) / s
    f = lambda v: 'none        ' if v is None else '%+.3f %+.3f' % ((v[0] - W / 2) / s, (v[1] - W / 2) / s)
    print('z %.3f  ref %s   ren %s' % (z, f(a[y]), f(b[y])))
