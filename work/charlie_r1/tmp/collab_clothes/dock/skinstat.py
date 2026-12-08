"""Skin albedo stats (xcc): mean Lab of JadeSkinPaint atlas texels for face (cheek/forehead box) vs body regions of CharlieBody.
usage: skinstat.py GLB"""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
import xcc_glb; xcc_glb.NC['MAT4'] = 16; xcc_glb.CT[5121] = 'u1'
g = GLB(sys.argv[1]); J = g.J
def img(ii):
    bv = J['bufferViews'][J['images'][ii]['bufferView']]; o = bv.get('byteOffset', 0)
    return cv2.imdecode(np.frombuffer(bytes(g.bin[o:o+bv['byteLength']]), np.uint8), cv2.IMREAD_COLOR)
def texels(p, sel):
    V = g.get(p['attributes']['POSITION']); UV = g.get(p['attributes']['TEXCOORD_0']); F = g.get(p['indices']).reshape(-1, 3)
    c = V[F].mean(1); F = F[sel(c)]; pts = []
    for t in F:   # sample triangle centroids + vertices' midpoints
        for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)): pts.append(np.dot(b, UV[t]))
    return np.array(pts)
res = {}
for me in J['meshes']:
    for p in me['primitives']:
        m = J['materials'][p['material']]
        if m['name'] != 'JadeSkinPaint': continue
        im = img(J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']); H, W = im.shape[:2]
        lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float)
        regs = {'Body': {'cheek': lambda c: (c[:, 1] > 1.45) & (c[:, 1] < 1.53) & (np.abs(c[:, 0]) > 0.025) & (np.abs(c[:, 0]) < 0.055) & (c[:, 2] > 0.06),
                         'forehead': lambda c: (c[:, 1] > 1.57) & (c[:, 1] < 1.61) & (np.abs(c[:, 0]) < 0.03) & (c[:, 2] > 0.07)},
                'CharlieBody': {'upperarm': lambda c: (np.abs(c[:, 0]) > 0.2) & (c[:, 1] > 1.0) & (c[:, 1] < 1.2),
                                'forearm': lambda c: (np.abs(c[:, 0]) > 0.2) & (c[:, 1] > 0.8) & (c[:, 1] <= 1.0),
                                'hand': lambda c: (np.abs(c[:, 0]) > 0.2) & (c[:, 1] <= 0.8)}}.get(me['name'], {})
        for k, f in regs.items():
            uv = texels(p, f)
            if not len(uv): continue
            x = np.clip((uv[:, 0]*W).astype(int), 0, W-1); y = np.clip((uv[:, 1]*H).astype(int), 0, H-1)
            res[k] = (lab[y, x].mean(0)*[100/255, 1, 1]-[0, 128, 128]).round(1).tolist() + [len(uv)]
for k, v in res.items(): print('SKIN', k, 'L a b n =', v)
