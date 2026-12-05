import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG=sys.argv[1]; st = np.load(f'{W15}/build/{TAG}_fit.npz'); D = load(f'{W15}/build/r13d_base.npz'); b = D['Body']; tri = b['tri']; mats = list(b['mats']); mat = b['tri_mat']; V = st['Vb']; nT = len(tri)
print(mats, nT, len(V))
uv = new_uvs(D)[0].reshape(nT, 3, 2); P=V[tri]
e1 = uv[:, 1] - uv[:, 0]; e2 = uv[:, 2] - uv[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); a3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-12
dens = au / a3; face=(np.abs(P[...,0]).max(1)<0.05)&(P[...,2].min(1)>0.07)&np.isin(mat,[mats.index('MH_Skin'), mats.index('MH_Face')]) if 'MH_Face' in mats else None
med=np.median(dens[face]); rel=dens/med
l1 = np.linalg.norm(uv - np.roll(uv, 1, 1), axis=-1); l3 = np.linalg.norm(P - np.roll(P, 1, 1), axis=-1) + 1e-9; an = (l1 / l3); aniso = an.max(1) / np.maximum(an.min(1), 1e-9)
for t in [int(x) for x in sys.argv[2].split(',')]: print(t, mats[mat[t]], 'rel %.2f aniso %.1f'%(rel[t],aniso[t]), (P[t].mean(0)*1000).round(1))
