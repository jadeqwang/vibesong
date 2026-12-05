# smile24.py TAG [k=v] : r23 open mouths (env O24_SMILE=1 in build24, before apply_fit; unset = n5). SMILE CORNER SHARDS. Edits x_smile in build/TAG_xkeys.npz (backup TAG_xkeys_presmile24.npz,
# always restarts from it). Cause (tmp/r24_open/smileprobe.py: rim rings drawn over the smile zoom): beside each corner the x_smile key squeezes rings A..H of both lips into a 1 mm
# sliver and the upper and lower strands CROSS (lower rings end up above upper ones); the parting ring H sticks out of the crossing as a small pocket = the shard.
# Fix: for the K column pairs beside each corner (upper column c0-d / lower column c0+d round the loop), rings B..H are put back in order on the straight segment from their own
# outer loop A to the pair's common parting point M (mean of the two H vertices), inner rings a hair behind the surface; weight 1 beside the corner, 0 at K+1.
import sys, os, shutil, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; T = sys.argv[1]; Q = dict(a.split('=') for a in sys.argv[2:] if '=' in a); K = int(Q.get('k', 5)); BACK = float(Q.get('back', 0.0004)); KEY = Q.get('key', 'x_smile')
xp = f'{W}/build/{T}_xkeys.npz'; bk = f'{W}/build/{T}_xkeys_presmile24.npz'
if not os.path.exists(bk): shutil.copy(xp, bk)
X = dict(np.load(bk, allow_pickle=True)); Vb = np.load(f'{W}/build/{T}_fit.npz')['Vb']; R = np.load(f'{W}/build/{T}_rim21.npz'); SEQ = np.concatenate([R['OUT'][:, ::-1], R['HL'][:, None], R['INN']], 1)[:, :9]; NC = len(SEQ)
P = Vb + X[KEY]; N = P.copy(); moved = []
for c0 in (int(np.argmin(Vb[R['HL'], 0])), int(np.argmax(Vb[R['HL'], 0]))):
    for d in range(0, K + 1):
        a, b = (c0 - d) % NC, (c0 + d) % NC; w = float(np.clip((K + 1 - d) / 2.0, 0, 1)); M = 0.5 * (P[SEQ[a, 8]] + P[SEQ[b, 8]])
        for c in ({a, b}):
            A = P[SEQ[c, 1]]
            for r in range(2, 9):
                t = (r - 1) / 7.0; tgt = A + t * (M - A); tgt[2] -= BACK * t; v = SEQ[c, r]; N[v] = P[v] + w * (tgt - P[v]); moved.append(np.linalg.norm(N[v] - P[v]) * 1000)
X[KEY] = (X[KEY] + (N - P)).astype(X[KEY].dtype); np.savez(xp, **X); print('SMILE24', T, KEY, 'corner columns re-ordered: verts', len(moved), 'moved mm p50 %.2f max %.2f' % (np.median(moved), np.max(moved)))
