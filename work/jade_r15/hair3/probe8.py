# probe8.py TAG [TAG2] : r8 cheek/jaw probe. Per view: face(skin-region) outline of the drawing (green) vs render (red) drawn on both -> out/TAG_pb.jpg ;
# per 1 cm height band and side: render skin edge minus drawn skin edge in mm where the drawing has HAIR outside the edge (+ = render shows skin where the drawing has hair, - = render hair over drawn skin)
import sys, cv2, json, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
sys.path.insert(0, W + '/metric'); from refprep import masks
def edges(im):
    m = masks(im); f = m['face']; H, Wd = f.shape; L = np.full(H, -1); R = np.full(H, -1)
    for y in range(H):
        xs = np.flatnonzero(f[y])
        if len(xs) > 20: L[y] = xs[0]; R[y] = xs[-1]
    return f, L, R
def run(T, quiet=False):
    tiles = []; res = {}
    for v in V7:
        a = cv2.imread(f'{R2}/{v}.png'); b = cv2.imread(f'{H3}/out/{T}_r/{v}.png'); fa, La, Ra = edges(a); fb, Lb, Rb = edges(b); c = cam(v); mm = c['S'] / 1024 * 1000
        dark = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)[..., 2] < 100
        out = {}
        for side, (A_, B_, sg) in (('L', (La, Lb, -1)), ('R', (Ra, Rb, 1))):
            rows = {}
            for y in range(150, 620):
                if A_[y] < 0 or B_[y] < 0: continue
                xo = np.clip(A_[y] + sg * np.arange(3, 9), 0, 1023)
                if dark[y, xo].mean() < 0.6: continue   # drawing: not hair outside this edge
                z = float(c['t'][1] + (512 - y) * c['S'] / 1024)   # approx height (pitch ~1 deg)
                rows.setdefault(round(z, 2), []).append(sg * (B_[y] - A_[y]) * mm)
            out[side] = {k: round(float(np.mean(x)), 1) for k, x in sorted(rows.items(), reverse=True) if len(x) > 8}
        res[v] = out
        ca = cv2.findContours(fa.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]; cb = cv2.findContours(fb.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
        row = []
        for im in (a, b):
            o = cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_LANCZOS4)
            cv2.drawContours(o, [x * 2 for x in ca], -1, (0, 220, 0), 2); cv2.drawContours(o, [x * 2 for x in cb], -1, (0, 0, 255), 2); row.append(o[240:1300, 400:1660])
        tiles.append(np.hstack(row))
        if not quiet: print(v[5:], ' '.join(f'{s}:' + ','.join(f'{k:.2f}:{x:+.1f}' for k, x in out[s].items()) for s in 'LR'))
        cv2.imwrite(f'{H3}/out/{T}_pb_{v[5:]}.jpg', tiles[-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    json.dump(res, open(f'{H3}/out/{T}_pb.json', 'w')); return res
if __name__ == '__main__':
    r = run(sys.argv[1])
    WV = {'head_front': 3, 'head_q34_l': 2, 'head_q34_r': 2, 'head_q34_high': 2, 'head_q34_low': 2, 'head_profile_l': .85, 'head_profile_r': .85}   # view weights as in Astra's cap fit (front 3, 3/4 2, profile .85)
    pv = {v: float(np.mean([abs(x) for s in r[v].values() for x in s.values()] or [0])) for v in r}
    print('PROBE8 per view mm', ' '.join(f'{v[5:]} {x:.1f}' for v, x in pv.items()), '| weighted %.2f | front+3/4 %.2f' % (sum(WV[v] * pv[v] for v in pv) / sum(WV.values()), np.mean([pv[v] for v in pv if 'profile' not in v])))
    al = [abs(x) for v in r.values() for s in v.values() for x in s.values()]; print('PROBE8', sys.argv[1], 'mean |edge diff| mm %.2f  bands %d' % (np.mean(al), len(al)))
