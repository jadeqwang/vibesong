"""Splice the updo into oj_core_j1c: new mesh JadeBunHair = fitted Hunyuan updo (material JadeBunHair, film_hair, flow in COLOR_0,
strand map as base colour texture); JadeHair (hair down) cut to its forehead hairline band (CAP=1); + mesh JadePencils (library pencils, one primitive per material). Rigid on the Head joint.
Everything else in the GLB keeps its bytes. usage: build.py HAIR.npz PENCILS.npz OUT.glb"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5'); from splice import Splice
CORE = '/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5/build/oj_core_j1c.glb'
hair, pen, out = sys.argv[1:4]
s = Splice(CORE); h = np.load(hair); HEAD = [n.get('name') for n in [s.J['nodes'][j] for j in s.J['skins'][0]['joints']]].index('Head')
def add_image(png, name):
    s.J['images'].append(dict(bufferView=s._append(png), mimeType='image/png', name=name)); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0))
    return len(s.J['textures']) - 1
tex = add_image(open('out/hair_streak.png', 'rb').read(), 'JadeBunHairStreak')
s.J['materials'].append(dict(name='JadeBunHair', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex), metallicFactor=0, roughnessFactor=0.6)))
hm = len(s.J['materials']) - 1
n = len(h['V']); f = h['flow']
col = np.c_[(f[:, 0] + 1) / 2, (-f[:, 2] + 1) / 2, (f[:, 1] + 1) / 2, np.ones(n)]   # viewer: f = (r*2-1, b*2-1, -(g*2-1))
J = np.zeros((n, 4), np.uint8); J[:, 0] = HEAD; W = np.zeros((n, 4), np.float32); W[:, 0] = 1
uv2 = np.c_[h['UV'][:, 0], np.ones(n)]   # depth_dark off (UV2.y = 1)
def add_mesh(name, attrs, F, mat):
    acc = {}
    for k, (arr, dt, norm) in attrs.items():
        acc[k] = s.new_accessor(arr, np.dtype(dt))
        if norm: s.J['accessors'][acc[k]]['normalized'] = True
    prim = dict(attributes=acc, indices=s.new_accessor(F.reshape(-1), np.dtype('<u4') if F.max() > 65535 else np.dtype('<u2'), index=True), material=mat)
    s.J['meshes'].append(dict(name=name, primitives=[prim])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1, skin=0))
    s.J['nodes'][100]['children'].append(len(s.J['nodes']) - 1)
add_mesh('JadeBunHair', dict(POSITION=(h['V'].astype(np.float32), '<f4', False), NORMAL=(h['N'].astype(np.float32), '<f4', False), TEXCOORD_0=(h['UV'].astype(np.float32), '<f4', False),
         TEXCOORD_1=(uv2.astype(np.float32), '<f4', False), COLOR_0=(np.round(col * 65535).astype('<u2'), '<u2', True), JOINTS_0=(J, 'u1', False), WEIGHTS_0=(W, '<f4', False)), h['F'].astype(np.uint32), hm)
# hair-down mesh: keep only its forehead hairline band (CAP=1: faces above y 1.50 m, in front of z 0, within 12 mm of the scalp:
# the approved high centre-parted hairline under the updo), else drop it (indices -> one degenerate triangle)
import os
from scipy.spatial import cKDTree
HV = s.attr('JadeHair', 'POSITION').astype(float); HF = s.attr('JadeHair', 'indices')
if os.environ.get('CAP', '1') == '1':
    BV = s.attr('Body', 'POSITION').astype(float); dd, _ = cKDTree(BV[BV[:, 1] > 1.25]).query(HV)
    keepf = (HV[HF][:, :, 1].min(1) > 1.50) & (HV[HF][:, :, 2].min(1) > 0.0) & (dd[HF].max(1) < 0.012)
    print('hair-down hairline band faces', int(keepf.sum()))
    s.prim('JadeHair')['indices'] = s.new_accessor(HF[keepf].reshape(-1).astype(np.uint32), np.dtype('<u4'), index=True)
else:
    s.prim('JadeHair')['indices'] = s.new_accessor(np.zeros(3, np.uint32), np.dtype('<u4'), index=True)
# pencils
P = np.load(pen); prims = []
for key in sorted({k.rsplit('/', 1)[0] for k in P.files}):
    V = P[key + '/V'].astype(np.float32); N = P[key + '/N'].astype(np.float32); F = P[key + '/F']; rgba = P[key + '/rgba']
    name = key.replace('/', '_')
    s.J['materials'].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[float(x) for x in rgba], metallicFactor=0, roughnessFactor=0.6)))
    j = np.zeros((len(V), 4), np.uint8); j[:, 0] = HEAD; w = np.zeros((len(V), 4), np.float32); w[:, 0] = 1
    prims.append(dict(attributes=dict(POSITION=s.new_accessor(V, np.dtype('<f4')), NORMAL=s.new_accessor(N, np.dtype('<f4')),
                      JOINTS_0=s.new_accessor(j, np.dtype('u1')), WEIGHTS_0=s.new_accessor(w, np.dtype('<f4'))),
                      indices=s.new_accessor(F.reshape(-1), np.dtype('<u4') if F.max() > 65535 else np.dtype('<u2'), index=True), material=len(s.J['materials']) - 1))
s.J['meshes'].append(dict(name='JadePencils', primitives=prims))
s.J['nodes'].append(dict(name='JadePencils', mesh=len(s.J['meshes']) - 1, skin=0)); s.J['nodes'][100]['children'].append(len(s.J['nodes']) - 1)   # under the Armature, like the other skinned meshes
s.save(out); print('saved', out, 'hair verts', n, 'pencil prims', len(prims))
