"""Pixel head proof for a dressed build vs its bare body (xcc): per scored view, pixels that differ between metric/out/TAG and
metric/out/BARE; garment pixels from the flat-ID render metric/out/TAG_id. Reports changed px ABOVE the collar line (= topmost
garment row in that view) and changed px outside the garment mask. Writes metric/out/TAG/pixproof.json.  usage: pixproof.py TAG BARE"""
import sys, json, glob, os, numpy as np, cv2
W = '/home/jade/Documents/vibesong/work/charlie_r1/metric/out/'; T, B = sys.argv[1:3]; res = {}
for f in sorted(glob.glob(W+T+'_id/head_*.png')):
    v = os.path.basename(f)[:-4]
    a = cv2.imread(W+T+'/'+v+'.png').astype(int); b = cv2.imread(W+B+'/'+v+'.png').astype(int); mid = cv2.imread(f).astype(int)
    garm = ((mid[..., 0]+mid[..., 2])//2-mid[..., 1]) > 60; d = np.abs(a-b).max(2) > 0
    gy = np.flatnonzero(garm.any(1)); top = int(gy[0]) if len(gy) else a.shape[0]
    gd = cv2.dilate(garm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    res[v] = dict(collar_row=top, changed_above_collar=int(d[:top].sum()), changed_outside_garment=int((d & ~gd).sum()),
                  first_changed_row=int(np.flatnonzero(d.any(1))[0]) if d.any() else None, maxdiff_above_collar=int(np.abs(a-b).max(2)[:top].max()) if top > 0 else 0)
json.dump(res, open(W+T+'/pixproof.json', 'w'), indent=1)
print('PIXPROOF', T, 'vs', B, 'views', len(res), 'changed above collar (sum)', sum(r['changed_above_collar'] for r in res.values()),
      'min collar row', min(r['collar_row'] for r in res.values()), {k: (r['collar_row'], r['changed_above_collar']) for k, r in res.items()})
