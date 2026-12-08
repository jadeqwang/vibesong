# collar close-up judge packs: per view [render | drawing (head sheet, neck+collar part) | render]. usage: xmm_collar_pack.py A B OUTDIR
import sys, json, cv2, numpy as np
A, B, OD = sys.argv[1:4]; DR = '/home/jade/Documents/vibesong/assets/concepts/max_turn_r1'
V = [('front', 'head_front', '+000'), ('q34', 'head_q34_l', '+045'), ('side', 'head_profile_l', '+090'), ('back', 'head_back', '+180')]
H = 520
def rs(im): return cv2.resize(im, (int(im.shape[1] * H / im.shape[0]), H), interpolation=cv2.INTER_AREA)
rows = {}
for nm, d, y in V:
    dr = rs(cv2.imread(f'{DR}/{d}.png')[500:1024, 150:874])
    r = {t: rs(cv2.imread(f'audit/out/{t}/collar_x63/collar_y{y}.png')[80:600, 120:648]) for t in (A, B)}
    rows[nm] = (r, dr)
sep = np.full((H, 10, 3), 255, np.uint8)
for order in ('AB', 'BA'):
    L, R = (A, B) if order == 'AB' else (B, A)
    ims = []
    for nm, (r, dr) in rows.items():
        row = np.hstack([r[L], sep, dr, sep, r[R]]); cv2.imwrite(f'{OD}/collar_{order}_{nm}.jpg', row, [cv2.IMWRITE_JPEG_QUALITY, 90]); ims.append(row)
    cv2.imwrite(f'{OD}/collar_{order}_all.jpg', np.vstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump({'AB': {'LEFT': A, 'RIGHT': B}, 'BA': {'LEFT': B, 'RIGHT': A}}, open(f'{OD}/collar_key.json', 'w'), indent=1)
print('COLLARPACK', OD)
