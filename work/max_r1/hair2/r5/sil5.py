# r5/sil5.py OUT.jpg TAG [TAG..] : profile_r + profile_l silhouettes (hair black, skin tan, CPU raster): drawing | each TAG ; drawing outline in red over every tile
import sys; sys.argv_ = sys.argv; sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0]); sys.argv = sys.argv_
rows = []
for v in ['head_profile_r', 'head_profile_l', 'head_q34_l', 'head_front']:
    a, As, Ah, Af = ref(v); e = As.astype(np.uint8); e = (cv2.dilate(e, np.ones((3, 3), np.uint8)) - e) > 0
    def tile(hm, sm):
        o = np.full((1024, 1024, 3), 235, np.uint8); o[sm] = (150, 190, 230); o[hm] = (25, 25, 25); o[e] = (0, 0, 255); return cv2.resize(o[0:760, 130:890], (380, 380))
    t = [tile(Ah, As)]
    for T in sys.argv[2:]: im = idmap(T, v); t.append(tile(im == 3, im > 0))
    rows.append(np.hstack(t))
    cv2.putText(rows[-1], v[5:], (10, 30), 0, 0.9, (0, 0, 200), 2)
lab = np.full((40, rows[0].shape[1], 3), 255, np.uint8)
for k, T in enumerate(['drawing'] + sys.argv[2:]): cv2.putText(lab, T, (10 + 380 * k, 28), 0, 0.9, (0, 0, 0), 2)
cv2.imwrite(sys.argv[1], np.vstack([lab] + rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
