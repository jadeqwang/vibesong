# r4/mkjudge.py RUN SEED BASE CAND [CAND..] : blind judge set: per zoom shot, drawing crop on top, baseline + candidate below in shuffled, position-balanced order -> out/judge_RUN/item_NN.jpg + key.json
import sys, cv2, random, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
RUN, seed, base, cands = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:]; O = f'{HD}/out/judge_{RUN}'; os.makedirs(O, exist_ok=True)
Z = json.load(open(f'{HD}/out/z_plain.json'))[1:]
def dcrop(sh):
    v = sh['name'].split('_', 1)[1]; z = SH[v]['ortho'] / sh['ortho']; c = g2b(np.array(sh['target'])); p = proj(cam(v), c); h = 1024 / z / 2
    raw = cv2.imread(f'{R2}/{v}.png'); M = np.float32([[1, 0, h - p[0]], [0, 1, h - p[1]]])
    return cv2.resize(cv2.warpAffine(raw, M, (int(2 * h), int(2 * h)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (420, 420), interpolation=cv2.INTER_AREA)
items = [(sh, c) for c in cands for sh in Z]; rnd = random.Random(seed); rnd.shuffle(items); key = []
for i, (sh, c) in enumerate(items):
    left_base = (i % 2 == 0) if seed % 2 == 0 else (i % 2 == 1)
    A, B = (base, c) if left_base else (c, base)
    ims = [cv2.resize(cv2.imread(f'{HD}/out/{t}_z/{sh["name"]}.png'), (420, 420), interpolation=cv2.INTER_AREA) for t in (A, B)]
    top = np.full((440, 860, 3), 255, np.uint8); top[10:430, 220:640] = dcrop(sh); cv2.putText(top, 'REF', (130, 230), 0, 1.2, (0, 0, 0), 2)
    bot = np.full((470, 860, 3), 255, np.uint8); bot[0:420, 0:420] = ims[0]; bot[0:420, 440:860] = ims[1]
    cv2.putText(bot, 'A', (200, 458), 0, 1.2, (0, 0, 0), 2); cv2.putText(bot, 'B', (640, 458), 0, 1.2, (0, 0, 0), 2)
    cv2.imwrite(f'{O}/item_{i:02d}.jpg', np.vstack([top, bot]), [cv2.IMWRITE_JPEG_QUALITY, 85]); key.append(dict(item=i, shot=sh['name'], A=A, B=B, cand=c))
json.dump(key, open(f'{O}/key.json', 'w'), indent=1); print(len(key), 'items ->', O)
