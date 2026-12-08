# GARMENT-MASKED variant (coordinator 12-07: garment pixels out of the LPIPS crop; cloth only, from a flat-colour ID render). usage: ... RENDER_DIR OUT.json ID_DIR
# Score a folder of renders with the head metric exactly as metric/run15.py does (same masks from build/r24x1_base.npz, same
# refs, same score()), but on renders already made (no render call) and with a private scratch file (run15's _m15.npz is shared).
# usage (GPU, gated): tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock python xmc_score.py RENDER_DIR OUT.json
import sys, os, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
from score import score, fmt
from fitlib import defreckle
from refprep import masks as _cm
SCR = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/audit/_xmc_m15.npz'
def ref_img(v):
    im = cv2.imread(f'{R2}/{v}.png'); return defreckle(im, _cm(im))[0]
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
class M15(Model):
    def __init__(s, path, shapes=None):
        D = load(path); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
        np.savez(SCR, **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); super().__init__(SCR, shapes=shapes)
RD, OUT = sys.argv[1], sys.argv[2]; MD = sys.argv[3]   # MD: garment-ID renders (look audit/xmc_look_id.json: cloth tinted magenta)
B = f'{W15}/build/r24x1'
shots = json.load(open(f'{B}_shots.json')) + json.load(open(f'{B}_expr_shots.json'))
M = M15(f'{B}_base.npz'); res = {}
for sh in shots:
    v = sh['name']; c = shot_to_cam(sh); ref = ref_img(v); ren = cv2.imread(f'{RD}/{v}.png')
    Ms = M15(f'{B}_base.npz', shapes=sh['shapes']) if sh.get('shapes') else M
    idn, _, _ = Ms.ids(c, 1024, nohair=True); idv, _, _ = Ms.ids(c, 1024)
    p = f'{W15}/metric/ref/{v}_mp.npy'; lm_ref = np.load(p) if os.path.exists(p) and 'profile' not in v else None
    key = v + ('_expr' if sh.get('shapes') else '')
    mid = cv2.imread(f'{MD}/{v}.png').astype(int); garm = ((mid[..., 0] + mid[..., 2]) // 2 - mid[..., 1]) > 60; garm = cv2.dilate(garm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    res[key] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]) & ~garm); res[key]['garm_px'] = int(garm.sum())
    print(f'{key:20s}', fmt(res[key]))
json.dump(res, open(OUT, 'w'), indent=1, default=float)
