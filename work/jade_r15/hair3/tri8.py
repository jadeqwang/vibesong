# tri8.py TAG : triangulate the face-framing hair edge (skin|hair boundary) in 3D from front + 3/4 near-side views, for the DRAWING and the render TAG; prints x, y (blender m) per height and the skin y at that x
import sys, cv2; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
from probe8 import edges
D = np.load(os.environ['BASENPZ']); V = D['pV']
def skin_y(x, z):   # front-most skin y near (x, z)
    m = (abs(V[:, 0] - x) < 0.004) & (abs(V[:, 2] - z) < 0.004); return V[m, 1].min() if m.any() else np.nan
def solve(e, side):   # e: dict view -> (L, R); side +1 = +x
    out = []
    q = 'head_q34_l' if side > 0 else 'head_q34_r'; cf = cam('head_front'); cq = cam(q)
    for z in np.arange(1.58, 1.445, -0.01):
        xy = np.array([0.06, -0.09])
        for _ in range(3):
            rows = []; A = []; b = []
            for c, v in ((cf, 'head_front'), (cq, q)):
                g = np.array([side * xy[0], z, -xy[1]]) - c['t']; py = int(round(512 - g @ c['u'] / c['S'] * 1024)); E = e[v][1 if side > 0 else 0]
                if E[py] < 0: rows = None; break
                px = E[py]; A.append([side * c['r'][0], -c['r'][2]]); b.append((px - 512) * c['S'] / 1024 + c['t'] @ c['r'] - z * c['r'][1])
            if rows is None: xy = None; break
            xy = np.linalg.solve(np.array(A), np.array(b))
        out.append((z, None if xy is None else xy))
    return out
T = sys.argv[1]
eD = {v: edges(cv2.imread(f'{R2}/{v}.png'))[1:] for v in V5[:3]}; eR = {v: edges(cv2.imread(f'{H3}/out/{T}_r/{v}.png'))[1:] for v in V5[:3]}
for side in (1, -1):
    print('side', side, ' z | drawing x y | render x y | skin y at drawing x')
    for (z, a), (_, b) in zip(solve(eD, side), solve(eR, side)):
        f = lambda p: '   --   ' if p is None else '%.3f %+.3f' % (p[0], p[1])
        print('%.2f | %s | %s | %s' % (z, f(a), f(b), '--' if a is None else '%+.3f' % skin_y(a[0], z)))
