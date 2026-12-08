"""Boots + legs vs the drawing (xcc26+), 4 body views. Drawing: seg_body_turn.npz classes (3 jeans, 4 boots); model: flat-tint ID
render (boots magenta, jeans cyan) RDIR_ID + normal render RDIR. Reports per view boot bbox (top, height, width), area, Lab mean
(L, a, b) drawing vs model, and in front/back the per-height leg centres and the gap between the legs.
usage: legboot.py RDIR RDIR_ID [TAG]  -> view/legboot_TAG.jpg (overlay)"""
import sys, json, numpy as np, cv2
rd, rid = sys.argv[1:3]; tag = sys.argv[3] if len(sys.argv) > 3 else 'x'
C = np.load('seg_body_turn.npz')['cls']; ref = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
cam = json.load(open('xcc_cam2.json')); tiles = []
def bb(m):
    ys, xs = np.nonzero(m); return (ys.min(), ys.max(), xs.min(), xs.max()) if len(ys) else None
for r, v in zip(cam, ['front', 'q34', 'side', 'back']):
    x0, x1 = r['crop']; n = r['shot']['name']; im = cv2.imread(f'{rd}/{n}.png'); idm = cv2.imread(f'{rid}/{n}.png').astype(int)
    dr = ref[:, x0:x1]; dc = C[:, x0:x1]
    B, G, R = idm[..., 0], idm[..., 1], idm[..., 2]
    mb = (R > G*1.6) & (B > G*1.3) & (R > 60); mj = (G > R*1.5) & (B > R*1.5) & (G > 50)
    db, dj = dc == 4, dc == 3
    lab_d = cv2.cvtColor(dr, cv2.COLOR_BGR2LAB).reshape(-1, 3)[db.ravel()].astype(float).mean(0)
    lab_m = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).reshape(-1, 3)[cv2.erode(mb.astype(np.uint8), np.ones((3, 3), np.uint8)).ravel() > 0].astype(float).mean(0)
    a, b_ = bb(db), bb(mb)
    print('BOOT %-5s drawing top %d h %d w %d area %d Lab %s | model top %d h %d w %d area %d Lab %s' % (
        v, a[0], a[1]-a[0], a[3]-a[2], db.sum(), np.round(lab_d).astype(int), b_[0], b_[1]-b_[0], b_[3]-b_[2], mb.sum(), np.round(lab_m).astype(int)))
    if v in ('front', 'back'):
        mid = (x1-x0)//2
        for y in range(560, 900, 40):
            def legs(m):
                xs = np.flatnonzero(m[y]); L = xs[xs < mid]; Rr = xs[xs >= mid]
                return (L.min(), L.max(), Rr.min(), Rr.max()) if len(L) and len(Rr) else None
            dl, ml = legs(dj | db), legs(mj | mb)
            if dl and ml: print('   y %d drawing legs L %d-%d R %d-%d gap %d | model L %d-%d R %d-%d gap %d' % (y, *dl, dl[2]-dl[1], *ml, ml[2]-ml[1]))
    ov = im.copy(); cnt, _ = cv2.findContours(db.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, (0, 255, 0), 1)
    cnt, _ = cv2.findContours(dj.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, (0, 200, 255), 1)
    tiles.append(ov[480:1024])
cv2.imwrite(f'view/legboot_{tag}.jpg', np.hstack(tiles)); print('LEGBOOT overlay view/legboot_%s.jpg (green = drawn boots, orange = drawn jeans)' % tag)
