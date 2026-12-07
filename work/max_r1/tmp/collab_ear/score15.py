# collab_ear/score15.py = metric/run15_r6m.py rendering via tools/collab/gpu_yield.sh + isolated godot copy (COLLAB ears)
# metric/run15_r6m.py: copy of run15.py with a per-process scratch npz (the shared tmp/_m15.npz races between agents: BadZipFile)
# metric/run15.py TAG : score build/TAG.glb with build/TAG_look.json at the cameras + gaze of build/TAG_shots.json (the fit's own solved cameras)
import atexit as _ax, os as _os; _ax.register(lambda: _os.path.exists(f'/home/jade/Documents/vibesong/work/max_r1/tmp/_m15_r6m_{_os.getpid()}.npz') and _os.remove(f'/home/jade/Documents/vibesong/work/max_r1/tmp/_m15_r6m_{_os.getpid()}.npz'))
import sys, os, json, subprocess
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
from score import score, fmt
from fitlib import defreckle
from refprep import masks as _cm
def ref_img(v):
    '''reference with the freckles removed (canon: no freckles; brief: ignore them)'''
    im = cv2.imread(f'{R2}/{v}.png'); return defreckle(im, _cm(im))[0]
tag = sys.argv[1]; out = f'{W15}/metric/out/{tag}'; os.makedirs(out, exist_ok=True)
Model.PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'Teeth', 'Tongue']
class M15(Model):
    def __init__(s, path, shapes=None):
        D = load(path); D['Body']['mats'] = np.array(['MH_Skin', 'MH_Face', 'MH_Inner', 'MH_EyeBag']); D['Body']['tri_mat'] = np.zeros(len(D['Body']['tri']), np.int32)
        np.savez('/home/jade/Documents/vibesong/work/max_r1/tmp/_m15_r6m_' + str(os.getpid()) + '.npz', **{f'{o}/{k}': v for o, d in D.items() for k, v in d.items()}); super().__init__('/home/jade/Documents/vibesong/work/max_r1/tmp/_m15_r6m_' + str(os.getpid()) + '.npz', shapes=shapes)
M = M15(f'{W15}/build/{tag}_base.npz')
shots = json.load(open(f'{W15}/build/{tag}_shots.json')) if len(sys.argv) < 3 or not sys.argv[2].endswith('.json') else json.load(open(sys.argv[2]))
def main():
    json.dump([dict(shots[0], name='zz_settle')] + shots, open(f'{out}/shots.json', 'w'), indent=1)
    M.__init__  # model masks are computed at rest; expression views use the neutral mask (approximation, reported only)
    subprocess.run(['/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh', '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_ear/godot/render.sh', f'{W15}/build/{tag}.glb', f'{out}/shots.json', out, f'{W15}/build/{tag}_look.json'], check=True)
    res = {}; tiles = []
    for sh in shots:
        v = sh['name']; c = shot_to_cam(sh); ref = ref_img(v); ren = cv2.imread(f'{out}/{v}.png')
        Ms = M
        if sh.get('shapes'):   # r4 (Astra's lesson): expression shots score with the POSED mesh's masks (the neutral mask mis-scored open mouths / closed lids)
            Ms = M15(f'{W15}/build/{tag}_base.npz', shapes=sh['shapes'])
        idn, _, _ = Ms.ids(c, 1024, nohair=True); idv, _, _ = Ms.ids(c, 1024)
        p = f'{W15}/metric/ref/{v}_mp.npy'; lm_ref = np.load(p) if os.path.exists(p) and 'profile' not in v else None
        res[v] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]), dbg=f'{out}/dbg_{v}.jpg')
        res[v]['cam'] = sh; print(f'{v:16s}', fmt(res[v])); tiles.append(cv2.imread(f'{out}/dbg_{v}.jpg'))
    sfx = '_expr' if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else ''
    json.dump(res, open(f'{out}/scores{sfx}.json', 'w'), indent=1)
    cv2.imwrite(f'{out}/sheet{sfx}.jpg', cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
if __name__ == '__main__': main()
