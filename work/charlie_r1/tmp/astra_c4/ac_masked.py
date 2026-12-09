"""Garment-masked head scores (xcc; coordinator rule 12-07 for garment builds): metric/run15.py's scoring on renders already in
metric/out/TAG (+ expression renders), with cloth pixels (flat ID render in metric/out/TAG_id: garment materials tinted magenta,
mask (B+R)/2-G > 60, 3x3 dilate) removed from ren_face_vis. Writes metric/out/TAG_m/scores.json + scores_expr.json (audit_cells.py TAG_m).
usage (GPU gated by the caller): score_masked.py TAG"""
import sys, os, json
W15 = '/home/jade/Documents/vibesong/work/charlie_r1'
sys.path.insert(0, W15+'/tools'); sys.path.insert(0, W15+'/metric')
from r15lib import *
from score import score, fmt
from fitlib import defreckle
from refprep import masks as _cm
import ac_run15 as R
W15 = R.W15
tag = sys.argv[1]; out = f'{W15}/metric/out/{tag}'; idd = out+'_id'; mo = out+'_m'; os.makedirs(mo, exist_ok=True)
M = R.M
for sfx, f in (('', f'{W15}/build/{tag}_shots.json'), ('_expr', f'{W15}/build/{tag}_expr_shots.json')):
    res = {}
    for sh in json.load(open(f)):
        v = sh['name']; c = shot_to_cam(sh); ref = R.ref_img(v); ren = cv2.imread(f'{out}/{v}.png')
        V = M.V
        if sh.get('shapes'):
            V = V.clone()
            for name, off in M.off.items():
                d = M.D[name]
                if 'keys' not in d: continue
                for k, value in sh['shapes'].items():
                    if k in d['key_names']: V[off:off+len(d['V'])] += value*T(d['keys'][list(d['key_names']).index(k)] - d['keys'][0])
        idn, _, _ = M.ids(c, 1024, nohair=True, V=V); idv, _, _ = M.ids(c, 1024, V=V)
        mid = cv2.imread(f'{idd}/{v}.png').astype(int); garm = ((mid[..., 0]+mid[..., 2])//2-mid[..., 1]) > 60
        garm = cv2.dilate(garm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        p = f'{W15}/metric/ref/{v}_mp.npy'; lm_ref = np.load(p) if os.path.exists(p) and 'profile' not in v else None
        res[v] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]) & ~garm)
        res[v]['garm_px'] = int(garm.sum()); print(f'{v:16s}', fmt(res[v]), 'garm_px', int(garm.sum()))
    json.dump(res, open(f'{mo}/scores{sfx}.json', 'w'), indent=1, default=float)
