# Garment head proof (1): pixel diff of a dressed build's scored renders vs the bare xmn10 renders.
# usage: xmc_headproof.py DRESSED_scored DRESSED_scored_id BARE_scored OUT.json
# collar_row = first image row holding cloth in the flat ID render (mask (B+R)/2-G > 60); reports the max diff above it
# and the max diff / count >8 outside the 3x3-dilated cloth mask.
import sys, os, json, numpy as np, cv2
A, AI, B, OUT = sys.argv[1:5]; res = {}
for f in sorted(os.listdir(A)):
    if not f.endswith('.png') or not os.path.exists(os.path.join(B, f)): continue
    a = cv2.imread(os.path.join(A, f)).astype(int); b = cv2.imread(os.path.join(B, f)).astype(int); idm = cv2.imread(os.path.join(AI, f)).astype(int)
    gm = ((idm[..., 0] + idm[..., 2]) / 2 - idm[..., 1]) > 60; gmd = cv2.dilate(gm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    rows = np.flatnonzero(gmd.any(1)); cr = int(rows.min()) if len(rows) else a.shape[0]   # collar line = top of the dilated cloth mask
    d = np.abs(a - b).max(2)
    res[f] = dict(collar_row=cr, maxdiff_nongarment=int(d[~gmd].max()), px_gt8=int((d[~gmd] > 8).sum()), maxdiff_above_collar=int(d[:cr].max()) if cr > 0 else 0)
json.dump(res, open(OUT, 'w'), indent=1)
print('HEADPROOF', 'max_above_collar', max(r['maxdiff_above_collar'] for r in res.values()), 'max_px_gt8', max(r['px_gt8'] for r in res.values()), len(res), 'shots')
