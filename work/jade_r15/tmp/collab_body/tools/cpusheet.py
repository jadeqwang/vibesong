# CPU rest-pose silhouette sheet: model outline (red) + translucent fill on the drawing, 4 views. usage: cpusheet.py GLB OUT.jpg [skip=Name,Name]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jbglb import *
import cam
def scene_meshes(g, skip=()):
    J = g.J; sc = J['scenes'][J.get('scene', 0)]['nodes']; out = []
    def walk(i):
        n = J['nodes'][i]
        if 'mesh' in n and J['meshes'][n['mesh']]['name'] not in skip:
            m = J['meshes'][n['mesh']]
            for pi in range(len(m['primitives'])): out.append((m['name'], pi, mesh(g, m['name'], pi)))
        for c in n.get('children', []): walk(c)
    for i in sc: walk(i)
    return out
def all_tris(g, skip=('Lash', 'TeethLib', 'TongueLib')):
    P = []; F = []; o = 0
    for nm, pi, d in scene_meshes(g, skip):
        P.append(d['P']); F.append(d['F'] + o); o += len(d['P'])
    return np.concatenate(P), np.concatenate(F)
if __name__ == '__main__':
    g = GLB(sys.argv[1]); skip = ['Lash', 'TeethLib', 'TongueLib'] + [a for x in sys.argv[3:] if x.startswith('skip=') for a in x[5:].split(',')]
    P, F = all_tris(g, skip); D = cam.drawing(); fg = cam.fgmask(D) > 0
    cols = []
    for v in ('front', 'q34', 'profile', 'back'):
        x0, x1 = cam.PANEL[v]; m = cam.raster(P, F, v); o = D.copy()
        o[m] = (0.6 * o[m] + 0.4 * np.array([60, 60, 255])).astype(np.uint8)
        cn, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(o, cn, -1, (0, 0, 255), 1)
        r0 = 229; a = m[r0:, x0:x1]; b = fg[r0:, x0:x1]
        cv2.putText(o, f'{v} IoU>229 {(a & b).sum() / (a | b).sum():.3f}', (x0 + 6, 20), 0, 0.5, (0, 0, 160), 1, cv2.LINE_AA)
        cols.append(o[:, x0:x1])
    cv2.imwrite(sys.argv[2], np.hstack(cols), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('SHEET', sys.argv[2])
