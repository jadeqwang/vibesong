# r5/mkjudge5.py RUN SEED BASE CAND : blind pack for ONE candidate: 12 hair zooms (r4 z_plain: top_* 9 views + nape_* 3; drawing crop on top, A/B below) + 4 BALANCE items
# (full-head profile_l/profile_r from metric/out/TAG, each pair in both orders). Order position-balanced: seed parity flips which side the baseline starts on.
import sys, cv2, random, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
RUN, seed, base, c = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; O = f'{HD}/out/judge_{RUN}'; os.makedirs(O, exist_ok=True)
Z = json.load(open(f'{HD}/out/z_plain.json'))[1:]
def dcrop(sh):
    v = sh['name'].split('_', 1)[1]; z = SH[v]['ortho'] / sh['ortho']; cc = g2b(np.array(sh['target'])); p = proj(cam(v), cc); h = 1024 / z / 2
    raw = cv2.imread(f'{R2}/{v}.png'); M = np.float32([[1, 0, h - p[0]], [0, 1, h - p[1]]])
    return cv2.resize(cv2.warpAffine(raw, M, (int(2 * h), int(2 * h)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (420, 420), interpolation=cv2.INTER_AREA)
def full(path_or_img): im = cv2.imread(path_or_img) if isinstance(path_or_img, str) else path_or_img; return cv2.resize(im[0:760, 130:890], (420, 420), interpolation=cv2.INTER_AREA)
items = [('z', sh, None) for sh in Z] + [('bal', v, o) for v in ('head_profile_l', 'head_profile_r') for o in (0, 1)]
rnd = random.Random(seed); rnd.shuffle(items); key = []
for i, (kind, sh, o) in enumerate(items):
    if kind == 'z':
        left_base = (i % 2 == 0) if seed % 2 == 0 else (i % 2 == 1); A, B = (base, c) if left_base else (c, base)
        ims = [cv2.resize(cv2.imread(f'{HD}/out/{t}_z/{sh["name"]}.png'), (420, 420), interpolation=cv2.INTER_AREA) for t in (A, B)]; ref = dcrop(sh); name = sh['name']
    else:
        A, B = (base, c) if o == 0 else (c, base)
        ims = [full(f'{W}/metric/out/{t}/{sh}.png') for t in (A, B)]; ref = full(f'{R2}/{sh}.png'); name = 'balance_' + sh
    top = np.full((440, 860, 3), 255, np.uint8); top[10:430, 220:640] = ref; cv2.putText(top, 'REF', (130, 230), 0, 1.2, (0, 0, 0), 2)
    bot = np.full((470, 860, 3), 255, np.uint8); bot[0:420, 0:420] = ims[0]; bot[0:420, 440:860] = ims[1]
    cv2.putText(bot, 'A', (200, 458), 0, 1.2, (0, 0, 0), 2); cv2.putText(bot, 'B', (640, 458), 0, 1.2, (0, 0, 0), 2)
    cv2.imwrite(f'{O}/item_{i:02d}.jpg', np.vstack([top, bot]), [cv2.IMWRITE_JPEG_QUALITY, 85]); key.append(dict(item=i, shot=name, kind=kind, A=A, B=B, cand=c))
json.dump(key, open(f'{O}/key.json', 'w'), indent=1); print(len(key), 'items ->', O)
