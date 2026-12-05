# tm12.py TAG [paths.json] : r12 temple design sheet, CPU only. Per side: the drawings (front, 3/4 l, 3/4 r, that side's profile) cropped 8x on the temple with a pixel grid, the model's solid-hair
# outline (CPU id map of out/TAG_hair.npz, red) and optional 3D polylines (Blender coords, json {name: [[x,y,z],..]}; mirrored for the right side unless the name ends in _L / _R) projected in (green / yellow).
# -> out/tm12_TAG_L.jpg / _R.jpg
import sys, os, json, cv2
os.environ.setdefault('SHJSON', '/home/jade/Documents/vibesong/work/jade_r15/build/u5A_shots.json'); os.environ.setdefault('BASENPZ', '/home/jade/Documents/vibesong/work/jade_r15/hair3/out/base_u5A.npz')
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
import cpu8
T = sys.argv[1]; PA = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
HW = int(os.environ.get('HW', 64)); Z = 8
for side, sx in (('L', 1), ('R', -1)):
    ctr = np.array([sx * 0.066, -0.066, 1.487]); tiles = []
    for v in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_' + side.lower()]:
        c = cam(v); p = proj(c, ctr[None])[0]; px, py = int(round(p[0])), int(round(p[1])); a = cv2.imread(f'{R2}/{v}.png'); idm = cpu8.idmap(T, v)
        M = np.float32([[Z, 0, -Z * (px - HW)], [0, Z, -Z * (py - HW)]]); S = 2 * HW * Z
        im = cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        hm = cv2.warpAffine((idm == 3).astype(np.uint8) * 255, M, (S, S), flags=cv2.INTER_NEAREST); cs, _ = cv2.findContours(hm, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(im, cs, -1, (0, 0, 255), 1)
        for g in range(0, 2 * HW + 1, 16):
            cv2.line(im, (g * Z, 0), (g * Z, 6), (255, 255, 255), 1); cv2.line(im, (0, g * Z), (6, g * Z), (255, 255, 255), 1)
            cv2.putText(im, str(px - HW + g), (g * Z + 2, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1); cv2.putText(im, str(py - HW + g), (8, g * Z + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        for i, (n, pl) in enumerate(PA.items()):
            pl = np.array(pl, float)
            if n.endswith('_L') and side == 'R' or n.endswith('_R') and side == 'L': continue
            if not n.endswith(('_L', '_R')) and side == 'R': pl[:, 0] *= -1
            q = proj(c, pl)[:, :2]; q = (q - [px - HW, py - HW]) * Z; col = [(0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 0, 255)][i % 4]
            cv2.polylines(im, [q.astype(np.int32)], False, col, 1, cv2.LINE_AA)
            for k in range(len(q)): cv2.circle(im, tuple(q[k].astype(int)), 2, col, -1)
        cv2.putText(im, v[5:], (S - 150, S - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2); tiles.append(im)
    cv2.imwrite(f'{H3}/out/tm12_{T}_{side}.jpg', np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])]), [cv2.IMWRITE_JPEG_QUALITY, 90])
