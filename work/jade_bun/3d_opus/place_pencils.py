"""Place the two library pencils as rigid straight sticks on the fitted 3D lines (pencil_fit.json, or PLACE json given).
Pencil GLB frame: axis +Y, eraser end at the origin, tip at -0.194 Y. Rotation maps -Y onto the cap->tip direction.
Writes out/pencils.npz: per pencil + material: V, N, F, plus a preview (V, F, FC)."""
import sys, json, numpy as np
sys.path.insert(0, '.'); from lib3d import *
J = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'pencil_fit.json'))
def rot_to(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if np.linalg.norm(v) < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K * (1 / (1 + c))
out = {}; PV = []; PF = []; PC = []; o = 0
for col in ('pink', 'blue'):
    g = GLB(f'build/pencil_{col}.glb'); m = g.J['meshes'][0]; R = rot_to(np.array([0, -1.0, 0]), np.array(J[col]['dir'])); C = np.array(J[col]['cap'])
    for i, p in enumerate(m['primitives']):
        wf = J[col].get('width', 1.0); L0 = g.get(p['attributes']['POSITION']).astype(float) * [wf, 1, wf]
        V = L0 @ R.T * J[col]['scale'] + C; N0 = g.get(p['attributes']['NORMAL']).astype(float) * [1 / wf, 1, 1 / wf]; N0 /= np.linalg.norm(N0, axis=1)[:, None]; N = N0 @ R.T; F = g.get(p['indices']).reshape(-1, 3)
        mat = g.J['materials'][p['material']]; name = mat['name']; bc = mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])
        out[f'{col}/{name}/V'] = V; out[f'{col}/{name}/N'] = N; out[f'{col}/{name}/F'] = F; out[f'{col}/{name}/rgba'] = np.array(bc)
        rgb = (np.array(bc[:3]) ** (1 / 2.2) * 255)[::-1]
        PV.append(V); PF.append(F + o); PC.append(np.tile(rgb, (len(F), 1))); o += len(V)
np.savez('out/pencils.npz', **out)
np.savez('out/pencils_prev.npz', V=np.vstack(PV), F=np.vstack(PF), FC=np.vstack(PC))
print(sorted({k.rsplit('/', 1)[0] for k in out}))
