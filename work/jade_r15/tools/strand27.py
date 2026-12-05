# strand27.py TAG [k=v ..] : r24 temple fork, hair half. The drawings' side-bang strand / hair edge beside the outer eye corner (hairline -> across the brow tail -> sideburn) as HAIR CARD
# texture, cut from the FRONT drawing only (one view = no ghosting), instead of paint in the skin albedo ("hair is hair, skin is skin"). Run after temple27.py (needs build/TAG_temple27.npz).
# -> build/TAG_strand27.png (RGBA, front-view pixel space x SS) + build/TAG_strand27.npz (M = model xyz1 -> uv of that image, front dir, eye centres, zone parameters);
#    tools/strand27_bl.py then builds the 'TempleStrand' mesh (skin patch lifted OFF m, uv = front projection, material JadeTempleStrand -> shader temple_strand via the look json).
# alpha = drawn hair (dark, low chroma) x temple weight (lateral of the eye, brow level band, front-facing part of the temple only: fades as the surface turns side-on, so the
# side of the head stays the game hair's) x not-brow (texture brow texels projected) x not-lashes (disc around each eye centre).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import nfill25_common as common; TAG = sys.argv[1]; Q = dict(a.split('=') for a in sys.argv[2:] if '=' in a); f = lambda k, d: float(Q.get(k, d))
common.setup(TAG, globals())
ec = st['ec']; cam, B, tgt = cam_of('head_front'); Bn = B.cpu().numpy(); fdir = Bn[2]; SS = int(f('ss', 2)); R = 1024
P = Pi[cov]; N = Ni[cov]; _, pix, _ = project(T(P), cam, R); pix = pix.cpu().numpy()
A_ = np.hstack([P, np.ones((len(P), 1))]); M, res, _, _ = np.linalg.lstsq(A_[::37], pix[::37], rcond=None); err = np.abs(A_ @ M - pix).max()      # ortho camera: exact affine
d = cv2.imread(f'{R2}/head_front.png'); d = cv2.resize(d, (R, R), interpolation=cv2.INTER_AREA) if d.shape[0] != R else d
big = cv2.resize(d, (R * SS, R * SS), interpolation=cv2.INTER_CUBIC); L = lab(big.astype(np.float32) / 255.0); C = np.hypot(L[..., 1], L[..., 2])
a_h = (1 - sstep(f('l0', 30), f('l1', 58), L[..., 0])) * (1 - sstep(f('c0', 22), f('c1', 32), C))                    # drawn hair: dark and low chroma (skin shadow is saturated)
# temple weight splatted from the surface into the front view
W_ = np.zeros((R * SS, R * SS), np.float32); nf = N @ fdir
for i in (0, 1):
    s = 1.0 if ec[i][0] > 0 else -1.0; xo = s * (P[:, 0] - ec[i][0]); dy = P[:, 1] - ec[i][1]
    w = sstep(f('x0', 0.016), f('x1', 0.022), xo) * sstep(f('ylo', -0.045), f('ylo', -0.045) + 0.020, dy) * (1 - sstep(f('yhi', 0.075), f('yhi', 0.075) + 0.012, dy))
    w = w * sstep(f('nf0', 0.02), f('nf1', 0.08), nf) * (s * P[:, 0] > 0)
    x = np.clip((pix[:, 0] * SS).round().astype(int), 0, R * SS - 1); y = np.clip((pix[:, 1] * SS).round().astype(int), 0, R * SS - 1); np.maximum.at(W_, (y, x), w.astype(np.float32))
W_ = cv2.GaussianBlur(cv2.dilate(W_, np.ones((5, 5), np.uint8)), (0, 0), 2.0)
# not brow, not lashes
z = np.load(f'{W15}/build/{TAG}_temple27.npz'); bp = np.hstack([z['browP'], np.ones((len(z['browP']), 1))]) @ M; bm = np.zeros((R * SS, R * SS), np.uint8)
bm[np.clip((bp[:, 1] * SS).round().astype(int), 0, R * SS - 1), np.clip((bp[:, 0] * SS).round().astype(int), 0, R * SS - 1)] = 1
bm = cv2.GaussianBlur(cv2.dilate(bm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(f('bgrow', 9)),) * 2)).astype(np.float32), (0, 0), 1.5)
yy, xx = np.mgrid[0:R * SS, 0:R * SS]; em = np.ones((R * SS, R * SS), np.float32); ppm = np.linalg.norm(M[0])       # px per m at R
for i in (0, 1):
    c_ = np.append(ec[i], 1) @ M; r_ = np.hypot((xx / SS - c_[0]) / f('erx', 0.0245), (yy / SS - c_[1]) / f('ery', 0.019)) / ppm; em *= sstep(1.0, 1.12, r_)
alpha = np.clip(a_h * W_ * (1 - np.clip(bm, 0, 1) * f('browx', 0.0)) * em, 0, 1)   # browx=1 cuts the texture brow out of the card (default: the card may double the brow tail end, dark on dark); alpha = cv2.GaussianBlur(alpha, (0, 0), f('asig', 0.8))
core = alpha > 0.85; col = np.median(big[core], 0) if core.sum() > 50 else np.array([28, 26, 27.0]); lum = cv2.GaussianBlur(big.astype(np.float32), (0, 0), 1.2)
rgb = np.where(core[..., None], lum, col[None, None]).clip(0, 70)                                                    # strand colour: the drawn hair where solid, its median at the soft edge (no skin halo)
cv2.imwrite(f'{W15}/build/{TAG}_strand27.png', np.dstack([rgb, alpha * 255]).round().astype(np.uint8))
Muv = M.copy(); Muv[:, 0] /= R; Muv[:, 1] = -Muv[:, 1] / R; Muv[3, 1] += 1.0                                         # uv (v up)
np.savez(f'{W15}/build/{TAG}_strand27.npz', M=Muv, fdir=fdir, ec=ec, x0=f('x0', 0.016), ylo=f('ylo', -0.045), yhi=f('yhi', 0.075), nf0=f('nf0', 0.12))
# ---- hanging sheet mesh (sheet=1, default): the drawn bang lock does not hug the temple (which turns side-on within a few mm): the card leaves the skin at the lock's medial
# edge and recedes at `ang` deg to the front plane, never under the skin (+ off) and never more than `maxoff` above it. Grid in front-view pixels, depth along the front direction.
dep = P @ fdir; Dm = np.full((R, R), -9.0, np.float32); fr = nf > 0.02; np.maximum.at(Dm, (np.clip(pix[fr, 1].round().astype(int), 0, R - 1), np.clip(pix[fr, 0].round().astype(int), 0, R - 1)), dep[fr].astype(np.float32))
hole = Dm < -8; Dm[hole] = 0; Dm = cv2.dilate(np.where(hole, -9.0, Dm).astype(np.float32), np.ones((5, 5), np.uint8)); bgm = Dm < -8
Df = cv2.GaussianBlur(np.where(bgm, 0, Dm), (0, 0), 2.0) / np.maximum(cv2.GaussianBlur((~bgm).astype(np.float32), (0, 0), 2.0), 1e-3)
a1 = cv2.resize(alpha, (R, R), interpolation=cv2.INTER_AREA); reg = cv2.dilate((a1 > 0.06).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; reg &= ~cv2.erode(bgm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | True
OFF = f('off', 0.0015); TA = np.tan(np.radians(f('ang', 45))); MAXO = f('maxoff', 0.008); G = int(f('grid', 4)); cxp = (np.append((ec[0] + ec[1]) / 2, 1) @ M)[0]; Dc = np.zeros((R, R), np.float32)
for side in (0, 1):
    m = reg & ((np.arange(R)[None] > cxp) if side else (np.arange(R)[None] < cxp)); rows = np.where(m.any(1))[0]
    if not len(rows): continue
    xm = np.array([(np.where(m[y])[0].min() if side else np.where(m[y])[0].max()) for y in rows], np.float32); xm = cv2.GaussianBlur(cv2.medianBlur(xm.reshape(-1, 1), 5), (0, 0), 6).ravel() if len(rows) > 9 else xm
    for y, x_ in zip(rows, xm):
        xi = int(np.clip(round(float(x_)), 0, R - 1)); t = np.abs(np.arange(R) - x_) / ppm; sk = Df[y]; sheet = sk[xi] + OFF - TA * t; Dc[y] = np.where(m[y], np.minimum(np.maximum(sk + OFF, sheet), sk + MAXO), Dc[y])
Dc = np.where(reg, cv2.GaussianBlur(Dc * reg, (0, 0), 2.5) / np.maximum(cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 2.5), 1e-3), 0); Dc = np.maximum(Dc, (Df + OFF * 0.7) * reg)
gy, gx = np.mgrid[0:R:G, 0:R:G]; inn = reg[gy, gx]; idx = -np.ones(inn.shape, int); idx[inn] = np.arange(inn.sum()); px_ = gx[inn].astype(np.float64); py_ = gy[inn].astype(np.float64); dd = Dc[gy[inn], gx[inn]].astype(np.float64)
Am = np.stack([M[:3, 0], M[:3, 1], fdir]); Vs = np.linalg.solve(Am, np.stack([px_ - M[3, 0], py_ - M[3, 1], dd]))  .T
q = inn[:-1, :-1] & inn[1:, :-1] & inn[:-1, 1:] & inn[1:, 1:]; qi = np.argwhere(q); tris = np.concatenate([np.stack([idx[qi[:, 0], qi[:, 1]], idx[qi[:, 0] + 1, qi[:, 1]], idx[qi[:, 0] + 1, qi[:, 1] + 1]], 1), np.stack([idx[qi[:, 0], qi[:, 1]], idx[qi[:, 0] + 1, qi[:, 1] + 1], idx[qi[:, 0], qi[:, 1] + 1]], 1)])
uvs = np.stack([px_ / R, 1 - py_ / R], 1); so = (Dc - Df)[reg]
np.savez(f'{W15}/build/{TAG}_strand27.npz', M=Muv, fdir=fdir, ec=ec, x0=f('x0', 0.016), ylo=f('ylo', -0.045), yhi=f('yhi', 0.075), nf0=f('nf0', 0.12), V=Vs.astype(np.float32), tri=tris.astype(np.int32), uv=uvs.astype(np.float32))
print(f'STRAND27 {TAG} sheet verts {len(Vs)} tris {len(tris)} stand-off mm p50 {np.median(so) * 1000:.1f} max {so.max() * 1000:.1f}')
ys, xs = np.where(alpha > 0.05); print(f'STRAND27 {TAG} affine err px {err:.3f} px/m {ppm:.0f} alpha>0.5 px {int((alpha > 0.5).sum())} bbox x {xs.min() // SS}-{xs.max() // SS} y {ys.min() // SS}-{ys.max() // SS} colour bgr {np.round(col)}')
if Q.get('dbg'):
    y0, y1, x0, x1 = max(ys.min() - 40, 0), ys.max() + 40, max(xs.min() - 40, 0), xs.max() + 40; a3 = np.dstack([alpha * 255] * 3).astype(np.uint8); comp = (big * (1 - alpha[..., None]) + np.array([0, 255, 0]) * alpha[..., None]).astype(np.uint8)
    cv2.imwrite(f'{W15}/tmp/r27_temple/strand_{TAG}.jpg', cv2.resize(np.vstack([big[y0:y1, x0:x1], a3[y0:y1, x0:x1], comp[y0:y1, x0:x1]]), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)); print('STRAND27 dbg', (y1 - y0, x1 - x0))
if Q.get('path'):   # note for the hair agent: per side, the medial-most drawn hair run per row of the FRONT drawing (centre, width), put on the skin surface (model frame m; x + = character's left)
    for side in (0, 1):
        m = (a1 > 0.5) & ((np.arange(R)[None] > cxp) if side else (np.arange(R)[None] < cxp)); out_ = []
        for y in range(int(np.where(m.any(1))[0].min()), int(np.where(m.any(1))[0].max()), int(f('pstep', 12))):
            xs_ = np.where(m[y])[0]
            if not len(xs_): continue
            xs_ = xs_ if side else xs_[::-1]; run = [xs_[0]]
            for x_ in xs_[1:]:
                if abs(x_ - run[-1]) > 1: break
                run.append(x_)
            xc = float(np.mean(run)); wpx = len(run); xe = float(run[0]); p3 = np.linalg.solve(Am, np.array([xe - M[3, 0], y - M[3, 1], Df[y, int(round(xe))]])); ei = 0 if (ec[0][0] > 0) == bool(side) else 1
            out_.append(f'({p3[0]:+.4f},{p3[1]:.4f},{p3[2]:+.4f}; run {wpx / ppm * 1000:.1f} mm; from eye centre x {abs(p3[0] - ec[ei][0]) * 1000:.0f} y {(p3[1] - ec[ei][1]) * 1000:+.0f} mm)')
        print('STRAND27 path', 'character-left' if side else 'character-right', 'medial hair edge on the skin, top to bottom:', ' '.join(out_))
