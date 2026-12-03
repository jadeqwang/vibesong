"""glbcmp.py A.glb B.glb: compare skeleton nodes (names, TRS) and inverse bind matrices"""
import json, struct, sys, numpy as np
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); bin0 = 20 + n + 8
    return J, b[bin0:]
def acc(J, B, i):
    a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    nc = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    return np.frombuffer(B, np.float32, a['count'] * nc, o).reshape(a['count'], nc)
(JA, BA), (JB, BB) = load(sys.argv[1]), load(sys.argv[2])
sa, sb = JA['skins'][0], JB['skins'][0]
na = [JA['nodes'][j]['name'] for j in sa['joints']]; nb = [JB['nodes'][j]['name'] for j in sb['joints']]
print('joints', len(na), len(nb), 'extra in B:', [n for n in nb if n not in na], 'missing in B:', [n for n in na if n not in nb])
IA, IB = acc(JA, BA, sa['inverseBindMatrices']), acc(JB, BB, sb['inverseBindMatrices'])
worst = 0
for i, n in enumerate(na):
    if n not in nb: continue
    j = nb.index(n); a = JA['nodes'][sa['joints'][i]]; b = JB['nodes'][sb['joints'][j]]
    for k, d in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
        worst = max(worst, float(np.abs(np.array(a.get(k, d)) - np.array(b.get(k, d))).max()))
    worst = max(worst, float(np.abs(IA[i] - IB[j]).max()))
print('max TRS/IBM diff over shared joints: %.2e' % worst)
print('meshes A', [m['name'] for m in JA['meshes']], 'B', [m['name'] for m in JB['meshes']])
