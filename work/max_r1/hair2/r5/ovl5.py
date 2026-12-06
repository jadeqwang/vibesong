# r5/ovl5.py OUT.jpg TAG [TAG..] : profile_l/profile_r/high_front/q34_l/back silhouette outlines: drawing (red) vs each TAG (colour), C and arc rays every 30 deg, crop on the head
import sys; sys.argv_ = sys.argv; sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0]); sys.argv = sys.argv_
COL = [(255, 160, 0), (0, 200, 0), (255, 0, 255), (0, 255, 255)]
C3 = np.array([0.0, -0.015, 1.50]); tiles = []
for v in ['head_profile_l', 'head_profile_r', 'head_high_front', 'head_q34_l', 'head_q34_r', 'head_back', 'head_front']:
    a, As, Ah, Af = ref(v); o = (a.astype(np.float32) * 0.55 + 100).astype(np.uint8)
    def edge(m): m = m.astype(np.uint8); return cv2.dilate(m, np.ones((3, 3), np.uint8)) - m > 0
    for k, T in enumerate(sys.argv[2:]): o[edge(idmap(T, v) > 0)] = COL[k]
    o[edge(As)] = (0, 0, 255)
    p = proj(cam(v), C3[None])[0]; cv2.circle(o, (int(p[0]), int(p[1])), 4, (0, 0, 0), -1)
    cv2.putText(o, v[5:], (20, 40), 0, 1.2, (0, 0, 0), 2); tiles.append(cv2.resize(o[0:760, 130:890], (500, 500)))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(tiles[0:4]), np.hstack(tiles[4:7] + [tiles[0] * 0 + 255])]), [cv2.IMWRITE_JPEG_QUALITY, 85])
