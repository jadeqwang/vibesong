# metric/run.py TAG MODEL.npz GLB ATT.npz|RENDER_FRONT.png [LOOK.json] : solve a camera per reference view against the model, render in Godot, score.
# out: metric/out/TAG/{shots.json, <view>.png, scores.json, dbg_<view>.jpg, sheet.jpg}
import sys, os, json, subprocess
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/metric')
from r15lib import *
from score import score, fmt, anchors, band_of
from fitlib import defreckle
from refprep import masks as _cm
def ref_img(v):
    '''reference with the freckles removed (canon: no freckles; brief: ignore them)'''
    im = cv2.imread(f'{R2}/{v}.png'); return defreckle(im, _cm(im))[0]
import torch.nn.functional as F
NEUTRAL = {'head_front': 0, 'head_q34_l': 22, 'head_q34_r': -22, 'head_q34_high': 18, 'head_q34_low': 18, 'head_high_front': 0}
PROF = {'head_profile_l': 90, 'head_profile_r': -90}
def soft_mask(model, cam, res=512, V=None):
    V = model.V if V is None else V
    keep = torch.as_tensor(np.isin(model.cls, [1, 2, 6]), device=DEV); tri = model.tri[keep]
    clip, _, _ = project(V, cam, res); rast, _, c = raster(clip, tri, res)
    m = (rast[..., 3:4] > 0).float()
    return dr.antialias(m, rast, c[None], tri)[0, ..., 0]
def solve_cam_sil(model, face, band, yaw0, size0, ty0, iters=250, V=None):
    """profile camera from the silhouette (band region), ortho"""
    tgt = T(cv2.resize((face & band).astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA)); bm = T(cv2.resize(band.astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA))
    best = None
    for dx in (-0.03, 0.0, 0.03):
        p = torch.tensor([math.radians(yaw0), 0, 0, math.log(size0), dx, 0.0], device=DEV, requires_grad=True)
        opt = torch.optim.Adam([p], lr=0.004)
        for it in range(iters):
            opt.zero_grad(); B = cam_basis(p[0], p[1], p[2])
            cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T([0, ty0, 0]) + p[4] * B[0] + p[5] * B[1])
            m = soft_mask(model, cam, 512, V) * bm
            loss = ((m - tgt) ** 2).sum() / tgt.sum() + 3.0 * (p[1] ** 2 + p[2] ** 2) + 3.0 * (p[0] - math.radians(yaw0)) ** 2
            loss.backward(); opt.step()
        if best is None or float(loss) < best[0]: best = (float(loss), {k: v.detach() for k, v in cam.items()})
    return best[1], best[0]
def solve_all(model, att, V=None, views=None):
    P, N = lm_points(model, att, V); cams = {}; info = {}
    for v, y in (views or NEUTRAL).items():
        lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); cam, r, vis, _ = solve_cam(P, N, lm, y); cams[v] = cam
        rv = r[vis & att['valid'][INNER]]; info[v] = dict(fit_rms=float(np.sqrt((rv ** 2).mean()) / FH * 100))
    if views is None:
        for v, y in PROF.items():
            mr = np.load(f'{W15}/metric/ref/{v}_masks.npz'); ey, cy, by = anchors(v, None, 1.0, 1024)
            band = band_of(v, mr['face'], ey, cy, by, FH)
            cams[v], l = solve_cam_sil(model, mr['face'], band, y, float(cams['head_front']['size']), float(cams['head_front']['target'][1]), V=V); info[v] = dict(sil_loss=l)
    return cams, info
if __name__ == '__main__':
    tag, npz, glb, attp = sys.argv[1:5]; look = sys.argv[5] if len(sys.argv) > 5 else f'{W15}/godot/look_d.json'
    out = f'{W15}/metric/out/{tag}'; os.makedirs(out, exist_ok=True)
    M = Model(npz)
    if attp.endswith('.png'):
        att = attach_landmarks(M, cv2.imread(attp), mkcam(0)); np.savez(f'{out}/att.npz', **att)
    else: att = dict(np.load(attp))
    cams, info = solve_all(M, att)
    shots = [cam_to_shot(c, v) for v, c in cams.items()]
    shots.insert(0, dict(shots[0], name='zz_settle'))
    json.dump(shots, open(f'{out}/shots.json', 'w'), indent=1)
    subprocess.run([f'{W15}/godot/render.sh', glb, f'{out}/shots.json', out, look], check=True)
    res = {}; tiles = []
    for v, c in cams.items():
        ref = ref_img(v); ren = cv2.imread(f'{out}/{v}.png')
        idn, _, _ = M.ids(c, 1024, nohair=True); idv, _, _ = M.ids(c, 1024)
        lm_ref = np.load(f'{W15}/metric/ref/{v}_mp.npy') if os.path.exists(f'{W15}/metric/ref/{v}_mp.npy') and 'profile' not in v else None
        res[v] = score(ref, ren, v, lm_ref=lm_ref, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]), dbg=f'{out}/dbg_{v}.jpg')
        res[v]['cam'] = cam_to_shot(c, v); res[v].update(info[v]); print(f'{v:16s}', fmt(res[v]))
        tiles.append(cv2.imread(f'{out}/dbg_{v}.jpg'))
    json.dump(res, open(f'{out}/scores.json', 'w'), indent=1)
    cv2.imwrite(f'{out}/sheet.jpg', cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA))
