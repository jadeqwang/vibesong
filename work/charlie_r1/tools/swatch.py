"""swatch.py TAG name=B,G,R ... : Opus interim (2026-12-05). Repaint the flat-colour swatches (fitlib.SW: body, eyebag, inner) in build/TAG_tex_final.png.
eyebag (eye-socket lining, default light grey 208,208,224) shows as a grey patch at the outer lid corner in 3/4; inner (mouth bag + nostril
interiors, default dark brown 30,38,74) shows as black scratches at the lip corners in 3/4."""
import sys, cv2
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[1]
SW = dict(body=(0.03, 0.05), eyebag=(0.09, 0.05), inner=(0.15, 0.05))
p = f'{W}/build/{TAG}_tex_final.png'; a = cv2.imread(p); H, Wd = a.shape[:2]
for kv in sys.argv[2:]:
    k, v = kv.split('='); c = SW[k]; x, y = int(c[0] * Wd), int((1 - c[1]) * H); a[y - 40:y + 40, x - 40:x + 40] = [int(t) for t in v.split(',')]; print('swatch', k, v)
cv2.imwrite(p, a)
