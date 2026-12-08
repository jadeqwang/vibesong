# metric/run15.py TAG : score build/TAG.glb with build/TAG_look.json at the cameras + gaze of build/TAG_shots.json (the fit's own solved cameras)
import sys, os, json, subprocess
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/metric')
from r15lib import *
from score import score, fmt
from fitlib import defreckle
from refprep import masks as _cm
def ref_img(v):
    '''reference with the freckles removed (canon: no freckles; brief: ignore them)'''
    im = cv2.imread(f'{R2}/{v}.png'); return defreckle(im, _cm(im))[0]
tag = sys.argv[1]; GLBP = sys.argv[2]; LOOKP = sys.argv[3]; out = f'/home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body/audit/proof/{tag}'; os.makedirs(out, exist_ok=True)
MASKDIR = sys.argv[4] if len(sys.argv) > 4 else None
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
_SCR = '/home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body/audit/_m15_%d.npz' % os.getpid(); os.makedirs(f'{W15}/tmp', exist_ok=True)   # r20: scratch on disk (/tmp tmpfs is full), per process, removed at exit
import atexit; atexit.register(lambda: os.path.exists(_SCR) and os.remove(_SCR))
class M15(Model):
    def __init__(s, path):
        D = load(path); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
        np.savez(_SCR, **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); super().__init__(_SCR); os.remove(_SCR)   # r20: /tmp is a 16 GB tmpfs and filled up with these (22 MB per run)
M = M15(f'{W15}/build/r38x1_base.npz')   # pin geometry for the ID masks (head identical; masks = the pin's)
shots = json.load(open(f'{W15}/build/r38x1_shots.json'))
for _s in shots: _s['pose'] = {}   # A-pose rest: arms are already down (pin shots rotate the old T-pose arms)
def main():
    json.dump([dict(shots[0], name='zz_settle')] + shots, open(f'{out}/shots.json', 'w'), indent=1)
    M.__init__  # model masks are computed at rest; expression views use the neutral mask (approximation, reported only)
    if not os.environ.get('NORENDER'): subprocess.run(['/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh', '/home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body/godot/render.sh', GLBP, f'{out}/shots.json', out, LOOKP], check=True)
    res = {}; tiles = []
    for sh in shots:
        v = sh['name']; c = shot_to_cam(sh); ref = ref_img(v); ren = cv2.imread(f'{out}/{v}.png')
        if MASKDIR:   # garment builds: cloth pixels (flat-colour ID render) replaced by the bare render's pixels -> cloth masked out
            idm = cv2.imread(f'{MASKDIR}/{v}.png'); bare = cv2.imread(f'{MASKDIR}_bare/{v}.png'); cm = cloth_mask(idm); ren = ren.copy(); ren[cm] = bare[cm]
        V = None
        if os.environ.get('EXPR_POSED') and sh.get('shapes'):   # r23 metric (Astra / Charlie lesson): ID masks from the POSED mesh of this shot; unset = neutral mask as before
            V = M.V.clone()
            for name, off in M.off.items():
                d = M.D[name]
                if 'keys' not in d: continue
                kn = list(d['key_names'])
                for k, w in sh['shapes'].items():
                    if k in kn: V[off:off + len(d['V'])] += w * T(d['keys'][kn.index(k)] - d['keys'][0])
        idn, _, _ = M.ids(c, 1024, nohair=True, V=V); idv, _, _ = M.ids(c, 1024, V=V)
        p = f'{W15}/metric/ref/{v}_mp.npy'; lm_ref = np.load(p) if os.path.exists(p) and 'profile' not in v else None
        res[v] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]), dbg=f'{out}/dbg_{v}.jpg')
        res[v]['cam'] = sh; print(f'{v:16s}', fmt(res[v])); tiles.append(cv2.imread(f'{out}/dbg_{v}.jpg'))
    sfx = '_expr' if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else ''
    json.dump(res, open(f'{out}/scores{sfx}.json', 'w'), indent=1)
    cv2.imwrite(f'{out}/sheet{sfx}.jpg', cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
if __name__ == '__main__': main()
