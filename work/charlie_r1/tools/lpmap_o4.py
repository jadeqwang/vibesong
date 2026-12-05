# lpmap.py VIEW TAG [TAG2 ...] : spatial LPIPS-alex map of each build vs the reference on the exact score crop (score.py masks, renders already in metric/out/TAG).
# -> scratchpad lpmap.jpg (ref crop | render crop | heat per tag); prints lpips of sub-boxes so a regression can be located.
import sys, os, cv2, numpy as np, torch, lpips
W = '/home/jade/Documents/vibesong/work/charlie_r1'; V = sys.argv[1]; tags = sys.argv[2:]
sys.argv = ['run15', tags[0]]; sys.path.insert(0, f'{W}/metric'); sys.path.insert(0, f'{W}/tools')
import run15, score
net = lpips.LPIPS(net='alex', spatial=True, verbose=False).cuda()
def T_(im): return torch.tensor(im[:, :, ::-1].copy()).permute(2, 0, 1)[None].float().cuda() / 127.5 - 1
crops = {}; orig = score.lpips_d
def grab(a, b, n): crops.setdefault(n, (a, b)); return orig(a, b, n)
score.lpips_d = grab; rows = []
boxes = dict(forehead=(40, 0, 216, 60), eyes=(30, 60, 226, 120), nose_mouth=(80, 115, 176, 210), cheeks=(20, 120, 236, 200), ears=(0, 60, 256, 200), jaw=(30, 200, 226, 256))
for t in tags:
    crops.clear(); M = run15.M15(f'{W}/build/{t}_base.npz'); sh = [s for s in __import__('json').load(open(f'{W}/build/{t}_shots.json')) if s['name'] == V][0]; c = run15.shot_to_cam(sh)
    idn, _, _ = M.ids(c, 1024, nohair=True); idv, _, _ = M.ids(c, 1024)
    p = f'{W}/metric/ref/{V}_mp.npy'; lm = np.load(p) if os.path.exists(p) and 'profile' not in V else None
    o = score.score(run15.ref_img(V), cv2.imread(f'{W}/metric/out/{t}/{V}.png'), V, lm_ref=lm, ren_face_nohair=np.isin(idn, [1, 2, 6]), ren_face_vis=np.isin(idv, [1, 2, 5, 6]))
    a, b = crops['alex']
    with torch.no_grad(): m = net(T_(a), T_(b))[0, 0].cpu().numpy()
    m = cv2.resize(m, (256, 256)); hm = cv2.applyColorMap(np.clip(m / 0.4 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
    ex = np.zeros((256, 256), bool); ex[:, 50:206] = True; ex[:60] = True; ex[200:] = True
    vals = {k: m[y0:y1, x0:x1].mean() for k, (x0, y0, x1, y1) in boxes.items()}; vals['ears'] = m[60:200][:, list(range(0, 50)) + list(range(206, 256))].mean()
    print(t, V, 'lpips %.4f map %.4f' % (o['lpips'], m.mean()), ' '.join('%s %.3f' % kv for kv in vals.items()), flush=True)
    rows.append(np.hstack([a, b, hm]))
cv2.imwrite('/home/jade/Documents/vibesong/work/charlie_r1/tmp/o4/lpmap_'+V+'.jpg', np.vstack(rows))
