# glTF skeleton helpers (node TRS forward kinematics; Blender frame = (x, -z, y))
import numpy as np
def q2m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def node_globals(J):
    N = J['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; Gm = {}
    def get(i):
        if i in Gm: return Gm[i]
        n = N[i]; M = np.eye(4)
        if 'matrix' in n: M = np.array(n['matrix']).reshape(4, 4).T
        else:
            M[:3, :3] = q2m(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1]))[None]; M[:3, 3] = n.get('translation', [0, 0, 0])
        Gm[i] = (get(par[i]) @ M) if i in par else M; return Gm[i]
    for i in range(len(N)): get(i)
    return Gm
def joints_blender(J):
    Gm = node_globals(J); sk = J['skins'][0]
    return {J['nodes'][j]['name']: np.array([Gm[j][0, 3], -Gm[j][2, 3], Gm[j][1, 3]]) for j in sk['joints']}
