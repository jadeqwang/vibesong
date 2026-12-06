# r5/sheet5.py AFTER [BEFORE=h5B0] : out/r5_profile_sheet.jpg = per profile: drawing | before | after | outlines (red drawing, blue before, green after; CPU raster) + caption
import sys; _A = list(sys.argv); sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0]); sys.argv = _A
AF = sys.argv[1]; BF = sys.argv[2] if len(sys.argv) > 2 else 'h5B0'; S = 460
def crop(im): return cv2.resize(im[0:760, 130:890], (S, S), interpolation=cv2.INTER_AREA)
def edge(m): m = m.astype(np.uint8); return (cv2.dilate(m, np.ones((5, 5), np.uint8)) - m) > 0
rows = []
for v in ['head_profile_r', 'head_profile_l', 'head_q34_l', 'head_front']:
    a, As, Ah, Af = ref(v); o = np.full((1024, 1024, 3), 245, np.uint8)
    for T, col in ((BF, (255, 120, 0)), (AF, (0, 170, 0))): o[edge(idmap(T, v) > 0)] = col
    o[edge(As)] = (0, 0, 255)
    rows.append(np.hstack([crop(a), crop(cv2.imread(f'{W}/metric/out/{BF}/{v}.png')), crop(cv2.imread(f'{W}/metric/out/{AF}/{v}.png')), crop(o)]))
cap = np.full((150, 4 * S, 3), 255, np.uint8)
L = [f'Max hair r5 (profile balance) - CANDIDATE, NOT ADOPTED (blind judges: no win). Columns: drawing | before (r4 = {BF}) | after ({AF}) | outlines: red drawing, blue before, green after.',
     'Fixed crown height (Jade). The r4 profile was a uniform ~45 mm helmet from forehead to occiput (box, flat top); r5 compresses the front-top corner',
     '(up to 12 mm at 50-60 deg) and the back-top corner so the thickness peaks at the crown like the drawing. Front/3-4 silhouettes do not grow.',
     ' '.join(sys.argv[3:]) if len(sys.argv) > 3 else '']
for i, t in enumerate(L): cv2.putText(cap, t, (12, 32 + 34 * i), 0, 0.72, (0, 0, 0), 2)
lab = np.full((40, 4 * S, 3), 255, np.uint8)
for k, t in enumerate(['drawing', f'before ({BF} = r4)', f'after ({AF})', 'outlines']): cv2.putText(lab, t, (10 + S * k, 28), 0, 0.8, (0, 0, 0), 2)
cv2.imwrite(f'{HD}/out/r5_profile_sheet.jpg', np.vstack([cap, lab] + rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('sheet ok')
