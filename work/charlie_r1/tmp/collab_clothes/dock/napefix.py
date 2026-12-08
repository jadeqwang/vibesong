"""Neck bake paint above the tee: shirt-coloured bake texels that lie ABOVE the drawn crew neckline (+ margin) become skin
(inpainted from the surrounding skin) - the proxy's painted collar used to sit higher at the nape than the drawn neckline.
Appends the fixed image and repoints the bake texture.  usage: napefix.py IN.glb OUT.glb LOOP.npz [margin_m=0.004] [band_px=0]
band_px>0 (xcc20): also repaint a band of band_px around the fixed area (the old painted collar edge left a dark 'necklace'
line and the Telea fill was paler than the skin): fill = Telea over mask+band, Gaussian-smoothed inside, + skin grain."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
g = GLB(sys.argv[1]); Z = np.load(sys.argv[3]); MG = float(sys.argv[4]) if len(sys.argv) > 4 else 0.004
J = g.J; L = Z['L']; TH = Z['TH']; yl = Z['yl']; cz = (L[:, 2].max()+L[:, 2].min())/2
ii = [i for i, im in enumerate(J['images']) if im.get('name') == 'xcc_neckbake'][0]
ti = [i for i, t in enumerate(J['textures']) if t['source'] == ii]
mats = [k for k, m in enumerate(J['materials']) if m.get('pbrMetallicRoughness', {}).get('baseColorTexture', {}).get('index') in ti]
bv = J['bufferViews'][J['images'][ii]['bufferView']]; o = bv.get('byteOffset', 0)
img = cv2.imdecode(np.frombuffer(bytes(g.bin[o:o+bv['byteLength']]), np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
pos = np.zeros((H, W, 3), np.float32); have = np.zeros((H, W), bool)
for me in J['meshes']:
    for p in me['primitives']:
        if p['material'] not in mats: continue
        V = g.get(p['attributes']['POSITION']); UV = g.get(p['attributes']['TEXCOORD_0']); F = g.get(p['indices']).reshape(-1, 3)
        for t in F:
            Q = UV[t]*[W, H]; x0, y0 = np.floor(Q.min(0)).astype(int); x1, y1 = np.ceil(Q.max(0)).astype(int)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W-1), min(y1, H-1)
            if x1 < x0 or y1 < y0: continue
            xs, ys = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
            T = np.array([[Q[0, 0]-Q[2, 0], Q[1, 0]-Q[2, 0]], [Q[0, 1]-Q[2, 1], Q[1, 1]-Q[2, 1]]])
            if abs(np.linalg.det(T)) < 1e-12: continue
            l_ = np.einsum('ij,jhw->ihw', np.linalg.inv(T), np.stack([xs-Q[2, 0], ys-Q[2, 1]]))
            b = np.stack([l_[0], l_[1], 1-l_[0]-l_[1]], -1); m = (b >= -0.01).all(-1)
            py, px = np.nonzero(m); pos[py+y0, px+x0] = np.einsum('nk,kj->nj', b[py, px], V[t]); have[py+y0, px+x0] = True
th = np.arctan2(pos[..., 0], pos[..., 2]-cz); ylim = np.interp(th, np.r_[TH[-1]-2*np.pi, TH, TH[0]+2*np.pi], np.r_[yl[-1], yl, yl[0]])
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
shirt = have & (hsv[..., 1] < 70) & (pos[..., 1] > ylim+MG)
mask = cv2.dilate(shirt.astype(np.uint8), np.ones((5, 5), np.uint8))
BAND = int(sys.argv[5]) if len(sys.argv) > 5 else 0
if BAND > 0:
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*BAND+1,)*2)) & have.astype(np.uint8)
    if 'NAPEDBG' in __import__('os').environ:
        L_ = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32); dl = L_ - cv2.GaussianBlur(L_, (0, 0), 6)
        sk = have & ~mask.astype(bool) & (hsv[..., 1] >= 70); hh = (pos[..., 1]-ylim)*1000
        for b0 in range(-14, 40, 2):
            q = sk & (hh >= b0) & (hh < b0+2)
            if q.sum() > 50: print('h %3d..%3d mm n %6d  L %.1f  dL %+.2f' % (b0, b0+2, q.sum(), L_[q].mean(), dl[q].mean()))
        print('skin height pct', np.percentile((pos[..., 1]-ylim)[sk]*1000, [5, 50, 95]).round(1))
    skin = have & ~mask.astype(bool) & (hsv[..., 1] >= 70)    # fill from SKIN only (shirt texels below the line would darken it)
    sm = np.zeros(img.shape, np.float32); got = np.zeros(img.shape[:2], bool)
    for sg in (1.5*BAND, 3*BAND, 6*BAND, 12*BAND, 24*BAND):  # normalised convolution, fine -> coarse
        num = cv2.GaussianBlur(img.astype(np.float32)*skin[..., None], (0, 0), sg); den = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), sg)
        ok = (den > 0.05) & ~got; sm[ok] = num[ok]/den[ok, None]; got |= ok
    hp = img.astype(np.float32) - cv2.GaussianBlur(img.astype(np.float32), (0, 0), 3)
    grain = np.random.default_rng(7).normal(0, max(1.0, float(hp[skin].std())), img.shape[:2])[..., None] * 0.8
    fix = np.clip(sm + grain, 0, 255).astype(np.uint8)
else:
    fix = cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA)
a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.5 + BAND/2)[..., None]
out = np.clip(img*(1-a)+fix*a, 0, 255).astype(np.uint8)
png = cv2.imencode('.png', out)[1].tobytes(); pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o2 = len(g.bin); g.bin += png
J['bufferViews'].append({'buffer': 0, 'byteOffset': o2, 'byteLength': len(png)}); J['buffers'][0]['byteLength'] = len(g.bin)
J['images'].append({'name': 'xcc_neckbake_nape', 'mimeType': 'image/png', 'bufferView': len(J['bufferViews'])-1})
for t in ti: J['textures'][t]['source'] = len(J['images'])-1
g.save(sys.argv[2]); cv2.imwrite(sys.argv[2].replace('.glb', '_napebake.png'), out)
print('NAPEFIX texels fixed', int(shirt.sum()), 'of', int(have.sum()), '->', sys.argv[2])
