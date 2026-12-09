# metric/run15.py TAG : score build/TAG.glb with build/TAG_look.json at the cameras + gaze of build/TAG_shots.json (the fit's own solved cameras)
import sys, os, json, subprocess
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/metric')
from r15lib import *
from score import score, fmt
from fitlib import defreckle
from refprep import masks as _cm
def ref_img(v):
    '''reference with the freckles removed (canon: no freckles; brief: ignore them)'''
    im = cv2.imread(f'{R2}/{v}.png'); return defreckle(im, _cm(im))[0]
W15 = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]; out = f'{W15}/metric/out/{tag}'; os.makedirs(out, exist_ok=True)
Model.PARTS = ['Body', 'Eyes', 'CharlieCurls', 'CharlieCap', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
class M15(Model):
    def __init__(s, path):
        D = load(path)
        if 'MH_Face' in D['Body']['mats']: return super().__init__(D)
        D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
        super().__init__(D)
M = M15(f'{W15}/build/{tag}_base.npz')
shots = json.load(open(f'{W15}/build/{tag}_shots.json')) if len(sys.argv) < 3 or not sys.argv[2].endswith('.json') else json.load(open(sys.argv[2]))
def main():
    json.dump([dict(shots[0], name='zz_settle')] + shots, open(f'{out}/shots.json', 'w'), indent=1)
    # Score each expression using the same posed mesh as its render.
    # Renderer invoked separately by eval.sh.
    # subprocess.run([f'{W15}/godot/render.sh', f'{W15}/build/{tag}.glb', f'{out}/shots.json', out, f'{W15}/build/{tag}_look.json'], check=True)
    res = {}; tiles = []
    for sh in shots:
        v = sh['name']; c = shot_to_cam(sh); ref = ref_img(v); ren = cv2.imread(f'{out}/{v}.png')
        V = M.V
        if sh.get('shapes'):
            V = V.clone()
            for name, off in M.off.items():
                d = M.D[name]
                if 'keys' not in d: continue
                for k, value in sh['shapes'].items():
                    if k in d['key_names']:
                        V[off:off+len(d['V'])] += value*T(d['keys'][list(d['key_names']).index(k)] - d['keys'][0])
        idn, _, _ = M.ids(c, 1024, nohair=True,V=V); idv, _, _ = M.ids(c, 1024,V=V)
        p = f'{W15}/metric/ref/{v}_mp.npy'; lm_ref = np.load(p) if os.path.exists(p) and 'profile' not in v else None
        res[v] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]), dbg=f'{out}/dbg_{v}.jpg')
        res[v]['cam'] = sh; print(f'{v:16s}', fmt(res[v])); tiles.append(cv2.imread(f'{out}/dbg_{v}.jpg'))
    sfx = '_expr' if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else ''
    json.dump(res, open(f'{out}/scores{sfx}.json', 'w'), indent=1)
    cv2.imwrite(f'{out}/sheet{sfx}.jpg', cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
if __name__ == '__main__': main()
