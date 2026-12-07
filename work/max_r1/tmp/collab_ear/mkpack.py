# collab_ear/mkpack.py OUTDIR BASEDIR CANDDIR mode=wh|cr [seed=1] [max=30] [minpx=40] [names=a,b] : neutral A/B judge pack.
# wh: 640 whole head (1280 render downsampled), cr: 2x ear-root crop (384 native shown at 576). Pairs side by side, labelled 1 | 2.
# Only shots whose candidate differs (> minpx changed px at 640 / crop) are used; position-balanced: p1 random left, p2 swapped.
# key -> OUTDIR_key.json (outside the pack). Judges answer one JSON line per file: {"file": "07.jpg", "pick": "1"|"2"|"T", "diff": "..."}
import sys, os, json, random, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from earlib import *
OUT, BD, CD = sys.argv[1:4]; A = dict(a.split('=', 1) for a in sys.argv[4:] if '=' in a)
MODE = A.get('mode', 'wh'); rnd = random.Random(int(A.get('seed', 1))); MX = int(A.get('max', 30)); MINPX = int(A.get('minpx', 40))
names = A['names'].split(',') if 'names' in A else sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{CD}/*.png') if os.path.exists(f'{BD}/{os.path.basename(f)}'))
def get(d, n):
    if MODE == 'wh': return cv2.resize(cv2.imread(f'{d}/{n}.png'), (640, 640), interpolation=cv2.INTER_AREA)
    return cv2.resize(crop(d, n), (576, 576), interpolation=cv2.INTER_CUBIC)
cands = []
for n in names:
    if n not in allsh: continue
    b, c = get(BD, n), get(CD, n); px = int((np.abs(b.astype(int) - c).sum(2) > 12).sum())
    if px > MINPX: cands.append((px, n))
cands.sort(reverse=True); sel = sorted(n for _, n in cands[:MX]); rnd.shuffle(sel)
key = {}
for p in ('p1', 'p2'): os.makedirs(f'{OUT}/{p}', exist_ok=True)
for i, n in enumerate(sel):
    f = f'{i:02d}.jpg'; L = 'AB'[i % 2]; key[f] = dict(name=n, p1_left=L)   # exactly half pin-left (order already shuffled)
    for p, left in (('p1', L), ('p2', 'B' if L == 'A' else 'A')):
        im = {'A': get(BD, n), 'B': get(CD, n)}; l, r = im[left], im['B' if left == 'A' else 'A']
        sep = np.full((l.shape[0], 12, 3), 255, np.uint8); row = np.hstack([l, sep, r])
        lab = np.full((30, row.shape[1], 3), 255, np.uint8)
        cv2.putText(lab, '1', (l.shape[1] // 2, 23), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 0), 2); cv2.putText(lab, '2', (l.shape[1] + 12 + l.shape[1] // 2, 23), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 0), 2)
        cv2.imwrite(f'{OUT}/{p}/{f}', np.vstack([lab, row]), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(key, open(f'{OUT.rstrip("/")}_key.json', 'w'), indent=1)
Q = ('Each image shows the same 3D character render twice (1 and 2), from the same camera. They differ in small details. '
     'Look closely, especially where the ears meet the face, hair and neck. For each image, first write the one most concrete visible '
     'difference you can find and which side has the problem, then pick the render that looks cleaner and more believable as a polished '
     'game character (fewer glitches: seams, hard edges, patches, gaps, specks). The better render is on the left about half the time. '
     'Answer T only if you truly see no difference.')
for p in ('p1', 'p2'): open(f'{OUT}/{p}/QUESTION.txt', 'w').write(Q + '\n')
print(len(sel), 'pairs; diff px range', cands[:1], cands[len(sel) - 1:len(sel)] if sel else '')
