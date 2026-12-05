# eyediag.py TAG [nohide] : r20 eye diagnosis. Renders TAG with the eye cards hidden (look _env.hide_lash) in front + both 3/4 views, and writes
# log/eyediag_TAG.jpg: per view, rows = drawing | render with cards | render without cards, each x4 around both eyes, with the DRAWN opening outline (green,
# mediapipe eye contour grown onto sclera/iris pixels) and the GEOMETRIC opening (red, eyeball seen through the skin in the fit rasteriser). Prints opening IoU per eye/view.
import sys, os, json, subprocess; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; S = Scene(f'{W15}/build/r13d_base.npz'); st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); tri = S.btri.long(); RZ = 2048
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]
def drawn(v):
    raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8); out = []
    for ids in RI:
        m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2)
        out.append((lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8))
    return raw, lm, out
def opening(v):
    Vb = T(st['Vb']); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0)
    nf = int(front_t.sum()); Vall = torch.cat([Vb, Ve]); tri_all = torch.cat([tri[front_t], S.etri.long() + len(Vb)]).int(); clip, _, _ = project(Vall, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri_all, (RZ, RZ)); tid = rast[0, ..., 3].long() - 1; e = ((tid >= nf) & (rast[0, ..., 3] > 0)).cpu().numpy().astype(np.uint8)
    return (cv2.resize(e * 255, (1024, 1024), interpolation=cv2.INTER_AREA) > 127).astype(np.uint8)
out = f'{W15}/metric/out/{TAG}/eyediag'; os.makedirs(out, exist_ok=True); VW = ['head_front', 'head_q34_l', 'head_q34_r']
if 'nohide' not in sys.argv:
    look = json.load(open(f'{W15}/build/{TAG}_look.json')); look['_env']['hide_lash'] = True; json.dump(look, open(f'{out}/look.json', 'w'))
    shots = [s for s in json.load(open(f'{W15}/build/{TAG}_shots.json')) if s['name'] in VW]; json.dump([dict(shots[0], name='zz_settle')] + shots, open(f'{out}/shots.json', 'w'))
    subprocess.run([f'{W15}/godot/render.sh', f'{W15}/build/{TAG}.glb', f'{out}/shots.json', out, f'{out}/look.json'], check=True)
rows = []
for v in VW:
    raw, lm, OD = drawn(v); og = opening(v); n_, lab = cv2.connectedComponents(og); ious = []
    ims = [raw.copy(), cv2.imread(f'{W15}/metric/out/{TAG}/{v}.png'), cv2.imread(f'{out}/{v}.png')]
    for i in range(2):
        c = np.argwhere(OD[i]).mean(0)[::-1]; k = lab[int(c[1]), int(c[0])]; ogi = (lab == k).astype(np.uint8) if k else np.zeros_like(og); ious.append((ogi & OD[i]).sum() / max(1, (ogi | OD[i]).sum()))
        for im in ims[1:]:
            cv2.drawContours(im, cv2.findContours(OD[i], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 255, 0), 1)
        cv2.drawContours(ims[2], cv2.findContours(ogi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 0, 255), 1)
    print('EYEDIAG', TAG, v, 'opening IoU image-left %.3f image-right %.3f' % tuple(ious), flush=True)
    y = int(lm[RI[0] + RI[1], 1].mean()); x0 = int(lm[RI[0], 0].min()) - 40; x1 = int(lm[RI[1], 0].max()) + 40
    rows.append(np.vstack([cv2.resize(im[y - 45:y + 40, x0:x1], (1400, int(85 * 1400 / (x1 - x0))), interpolation=cv2.INTER_CUBIC) for im in ims]))
cv2.imwrite(f'{W15}/log/eyediag_{TAG}.jpg', np.vstack(rows)); print('EYEDIAG wrote', f'{W15}/log/eyediag_{TAG}.jpg')
