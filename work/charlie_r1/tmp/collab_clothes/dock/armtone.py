"""Body skin tone = Charlie's skin (xcc, Jade 12-07: body skin matched to Charlie, not Max). The CharlieBody arm/hand triangles use
JadeSkinPaint with UVs collapsed onto one pale swatch texel (L82 b41: renders pale yellow next to the face). They get their own
material JadeSkinPaint_XccArm (same paint_skin shader by name prefix) with a flat 4x4 texture whose colour = Charlie's cheek albedo
(head atlas, linear mean) x the drawing's own arm/face skin ratio (turnaround front/q34/side panels, skin class). Head untouched.
usage: armtone.py IN.glb OUT.glb"""
import sys, json, numpy as np, cv2, copy
R = '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/'
sys.path.insert(0, R+'male'); sys.path.insert(0, R); from xcc_glb import GLB
import xcc_glb, camlib as cl; xcc_glb.NC['MAT4'] = 16; xcc_glb.CT[5121] = 'u1'
lin = lambda c: np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
srgb = lambda c: np.where(c <= 0.0031308, c*12.92, 1.055*np.power(np.clip(c, 0, None), 1/2.4)-0.055)
g = GLB(sys.argv[1]); J = g.J
def img(ii):
    bv = J['bufferViews'][J['images'][ii]['bufferView']]; o = bv.get('byteOffset', 0)
    return cv2.imdecode(np.frombuffer(bytes(g.bin[o:o+bv['byteLength']]), np.uint8), cv2.IMREAD_COLOR)
mi = [k for k, m in enumerate(J['materials']) if m['name'] == 'JadeSkinPaint'][0]; M = J['materials'][mi]
atlas = img(J['textures'][M['pbrMetallicRoughness']['baseColorTexture']['index']]['source']); H, W = atlas.shape[:2]
body = [p for p in J['meshes'][0]['primitives'] if p['material'] == mi][0]
V = g.get(body['attributes']['POSITION']); UV = g.get(body['attributes']['TEXCOORD_0']); F = g.get(body['indices']).reshape(-1, 3); c = V[F].mean(1)
sel = (c[:, 1] > 1.45) & (c[:, 1] < 1.53) & (np.abs(c[:, 0]) > 0.025) & (np.abs(c[:, 0]) < 0.055) & (c[:, 2] > 0.06)
uv = UV[F[sel]].mean(1); px = atlas[np.clip((uv[:, 1]*H).astype(int), 0, H-1), np.clip((uv[:, 0]*W).astype(int), 0, W-1)][:, ::-1]/255.0
cheek = lin(px).mean(0)
# drawing ratio arm/face (linear RGB), panels front, q34, side
C = np.load(R+'seg_body_turn.npz')['cls']; IM = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')[..., ::-1]/255.0
rat = []
for r in json.load(open(R+'xcc_cam2.json'))[:3]:
    cam = (r['yaw'], r['pitch'], r['roll'], r['px_per_m'], r['cx'], r['cy']); x0, x1 = r['crop']
    row = lambda y: int(cl.project(np.array([[0, y, 0]]), *cam)[0][1])
    sk = (C == 1); sk[:, :x0] = sk[:, x1:] = False; sk = cv2.erode(sk.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    f = sk.copy(); f[:row(1.53)] = False; f[row(1.42):] = False; a = sk.copy(); a[:row(1.12)] = False; a[row(0.86):] = False
    rat.append(lin(IM[a]).mean(0)/lin(IM[f]).mean(0))
rat = np.mean(rat, 0); tgt = np.clip(cheek*rat, 0, 1); rgb = np.clip(srgb(tgt)*255+0.5, 0, 255).astype(np.uint8)
png = cv2.imencode('.png', np.tile(rgb[::-1][None, None, :], (4, 4, 1)))[1].tobytes()
pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o2 = len(g.bin); g.bin += png
J['bufferViews'].append({'buffer': 0, 'byteOffset': o2, 'byteLength': len(png)}); J['buffers'][0]['byteLength'] = len(g.bin)
J['images'].append({'name': 'xcc_armtone', 'mimeType': 'image/png', 'bufferView': len(J['bufferViews'])-1})
t0 = J['textures'][M['pbrMetallicRoughness']['baseColorTexture']['index']]; J['textures'].append(dict(t0, source=len(J['images'])-1))
M2 = copy.deepcopy(M); M2['name'] = 'JadeSkinPaint_XccArm'; M2['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(J['textures'])-1}
J['materials'].append(M2); mnew = len(J['materials'])-1; n = 0
for me in J['meshes']:
    if me['name'] != 'CharlieBody': continue
    for p in me['primitives']:
        if p['material'] == mi: p['material'] = mnew; n += 1
g.save(sys.argv[2])
old = atlas[int(0.95*H) if int(0.95*H) < H else H-1, int(0.03*W)][::-1]
print('ARMTONE prims', n, 'cheek srgb', np.round(srgb(cheek)*255).astype(int).tolist(), 'drawing arm/face ratio', np.round(rat, 3).tolist(),
      'arm rgb', rgb.tolist(), 'old swatch rgb', old.tolist(), '->', sys.argv[2])
