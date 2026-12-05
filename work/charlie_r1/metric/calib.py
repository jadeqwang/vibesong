# noise floors: (1) ref vs itself shifted 2 px + JPEG 85; (2) ref vs gpt-image re-draw of the same view (raw *_a = before the earlobe pass, *_e = after:
# the whole image was re-drawn by gpt-image-2 edit, face unchanged by intent); (3) two independent master takes (head_front_a vs _b)
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/metric')
from score import score, fmt, INNER
from detect import detect
def align(b, a):
    '''similarity-warp image b onto image a using mediapipe inner landmarks'''
    la, lb = detect(a), detect(b)
    Mx, _ = cv2.estimateAffinePartial2D(lb[INNER, :2], la[INNER, :2], method=cv2.LMEDS)
    return cv2.warpAffine(b, Mx, (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(212, 212, 213))
R2 = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1'
SC = {}
for l in open(f'{R2}/raw/_normalise.txt'):
    p = l.split(); 
    if 'scale=' in l: SC[p[0]] = float([x for x in p if x.startswith('scale=')][0][6:])
res = {'shift': {}, 'redraw': {}, 'takes': {}}
for v in ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_q34_high', 'head_q34_low']:
    ref = cv2.imread(f'{R2}/{v}.png')
    sh = np.roll(ref, (2, 2), (0, 1)); _, enc = cv2.imencode('.jpg', sh, [cv2.IMWRITE_JPEG_QUALITY, 85]); sh = cv2.imdecode(enc, 1)
    res['shift'][v] = score(ref, sh, v); print('shift ', v, fmt(res['shift'][v]))
    a = cv2.imread(f'{R2}/raw/{v}_a.png'); e = cv2.imread(f'{R2}/raw/{v}_e.png')
    if e is None: continue   # Max: no re-draw passes exist (only the two front master takes)
    # bring both raw takes to the normalised scale (same resize for both; framing identical between a and e)
    s = SC[v]; a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); e = cv2.resize(e, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    h = a.shape[0]; o = (h - 1024) // 2
    # crop 1024 window so that the eye line lands near y=404 as in the normalised set: find vertical offset by matching e to ref
    r = cv2.matchTemplate(e, ref[350:650, 380:644], cv2.TM_CCOEFF_NORMED); _, _, _, loc = cv2.minMaxLoc(r); dx, dy = loc[0] - 380, loc[1] - 350
    Mx = np.float32([[1, 0, -dx], [0, 1, -dy]]); a = cv2.warpAffine(a, Mx, (1024, 1024), borderValue=(212, 212, 213)); e = cv2.warpAffine(e, Mx, (1024, 1024), borderValue=(212, 212, 213))
    if 'profile' not in v: a = align(a, e)
    res['redraw'][v] = score(e, a, v, dbg=f'/home/jade/Documents/vibesong/work/charlie_r1/metric/ref/calib_{v}.jpg'); print('redraw', v, fmt(res['redraw'][v]))
a = cv2.imread(f'{R2}/raw/head_front_a.png'); b = cv2.imread(f'{R2}/raw/head_front_b.png')
b = align(b, a)
res['takes']['head_front'] = score(a, b, 'head_front', scale=1 / SC["head_front"], dbg='/home/jade/Documents/vibesong/work/charlie_r1/metric/ref/calib_takes.jpg'); print('takes  head_front', fmt(res['takes']['head_front']))
json.dump(res, open('/home/jade/Documents/vibesong/work/charlie_r1/metric/ref/calib.json', 'w'), indent=1)
