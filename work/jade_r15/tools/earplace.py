# earplace.py TAG [back=19 down=3 scale=1.07 out=0 backL= backR= ...] : r18 hand placement of the ears. The ear = the MakeHuman 'ears' vertex group (w_ears > 0.5; 313 vertices a side),
# NOT picked from the image. Each ear keeps its fitted shape (the fit placed it on the front / 3-4 outlines; rebuilding it from the base ear made it stand out too far in front), is scaled about its front attachment, and moved back / down / outwards by the given mm
# (per-side overrides backL, backR, downL, ...); the skin around it follows by a harmonic spread over 5 vertex rings. Edits Vb in build/TAG_fit.npz.
# Overlay of the result on the drawings: log/earplace_TAG.jpg (profiles and 3/4 views; yellow = ear wireframe).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
V0, tri, A, N0, _sk = geoclean.topo(); V = st['Vb'].astype(np.float64); ear = b['w_ears'] > 0.5
def par(k, side, d): return float(Aa.get(k + side, Aa.get(k, d)))
for side, sx in (('L', 1), ('R', -1)):
    e = ear & (V0[:, 0] * sx > 0); c = V0[e].mean(0); sc = par('scale', side, 1.20)   # scale = depth (front-back) scale; sx (outwards) and sy (height) separately: the front drawing fixes how far the ear stands out and how tall it is
    Ve_ = V[e]; a_ = np.array([sx * np.abs(Ve_[:, 0]).min(), Ve_[:, 1].mean(), Ve_[:, 2].max()])   # scale about the front attachment (where the ear joins the cheek), so it grows back / up / down / out
    tgt = (Ve_ - a_) * np.array([par('sx', side, 1.0), par('sy', side, 1.05), sc]) + a_ + np.array([sx * par('out', side, 0), -par('down', side, 2), -par('back', side, 5)]) / 1000.0
    D = V - V0; Dn = D.copy(); Dn[e] = tgt - V0[e]; ring = geoclean.grow(e, A, 5) & ~e & (np.abs(N0).sum(1) > 0)
    Dn = geoclean.harmonic(Dn, ring, A); V = V0 + Dn; print('EARPLACE', side, 'verts', int(e.sum()), 'ring', int(ring.sum()), 'centre', (c + (tgt - V0[e]).mean(0)).round(4), flush=True)
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st); tiles = []; e_ = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); e_ = e_[ear[e_].all(1)]
for v in ('head_profile_l', 'head_profile_r', 'head_q34_l', 'head_q34_r', 'head_front'):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
    _, pix, _ = project(T(V), cam, 1024); pix = pix.cpu().numpy(); im = cv2.resize(cv2.imread(f'{R2}/{v}.png'), (2048, 2048), interpolation=cv2.INTER_CUBIC); facing = (V - V.mean(0)) @ B.cpu().numpy()[2]
    for sx in (1, -1):
        m = ear & (V0[:, 0] * sx > 0)
        if ('profile_l' in v and sx < 0) or ('profile_r' in v and sx > 0) or ('q34_l' in v and sx < 0) or ('q34_r' in v and sx > 0) or 'front' in v: continue
        for a, c_ in e_[m[e_[:, 0]]]: cv2.line(im, tuple((pix[a] * 2).astype(int)), tuple((pix[c_] * 2).astype(int)), (0, 255, 255), 1)
        c0 = (pix[m].mean(0) * 2).astype(int).clip(200, 1848); tiles.append(im[c0[1] - 200:c0[1] + 200, c0[0] - 200:c0[0] + 200])
cv2.imwrite(f'{W15}/log/earplace_{TAG}.jpg', np.hstack(tiles))
