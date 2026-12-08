"""Review-only glb: every Charcoal/Denim/Neck-paint primitive (Body + CharlieBody) drawn with one flat skin-tone material (XCC_ReviewSkin, no texture), so the
bare neck/shoulder skin shows (the candidate glb is untouched). usage: skinreview.py IN.glb OUT.glb [r,g,b linear]"""
import sys, json
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
g = GLB(sys.argv[1]); M = [m['name'] for m in g.J['materials']]
COL = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0.72, 0.47, 0.34]
g.J['materials'].append({'name': 'XCC_ReviewSkin', 'pbrMetallicRoughness': {'baseColorFactor': COL+[1.0], 'metallicFactor': 0.0, 'roughnessFactor': 0.8}})
skin = len(g.J['materials'])-1
import os, struct
BAKE = sys.argv[1].replace('.glb', '_neckbake_skin.png'); bake_mats = {}
if os.path.exists(BAKE) and any(im.get('name') == 'xcc_neckbake' for im in g.J.get('images', [])):
    b = open(BAKE, 'rb').read(); pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o = len(g.bin); g.bin += b
    g.J['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': len(b)}); g.J['buffers'][0]['byteLength'] = len(g.bin)
    g.J['images'].append({'name': 'xcc_neckbake_review', 'mimeType': 'image/png', 'bufferView': len(g.J['bufferViews'])-1})
    g.J['textures'].append({'source': len(g.J['images'])-1}); tv = len(g.J['textures'])-1
    mneck = next(m for m in g.J['materials'] if m['name'] == 'JadeSkinPaint_XccNeck')
    c = json.loads(json.dumps(mneck)); c['name'] = 'JadeSkinPaint_XccNeckReview'; c['pbrMetallicRoughness']['baseColorTexture'] = {'index': tv}
    g.J['materials'].append(c); rv_m = len(g.J['materials'])-1
    for i, m in enumerate(list(g.J['materials'])):
        if m['name'] == 'JadeSkinPaint_XccNeck' or m.get('extras', {}).get('xcc_neckbake'): bake_mats[i] = rv_m
    # everything else that was flat review skin: same paint shader, constant texture of the bake's median skin colour
    import numpy as np, cv2
    Cb = json.load(open(BAKE.replace('.png', '.json')))['fill_bgr']; px = cv2.imencode('.png', np.full((4, 4, 3), Cb, np.uint8))[1].tobytes()
    pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o = len(g.bin); g.bin += px
    g.J['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': len(px)}); g.J['buffers'][0]['byteLength'] = len(g.bin)
    g.J['images'].append({'name': 'xcc_review_flat', 'mimeType': 'image/png', 'bufferView': len(g.J['bufferViews'])-1})
    g.J['textures'].append({'source': len(g.J['images'])-1})
    c2 = json.loads(json.dumps(mneck)); c2['name'] = 'JadeSkinPaint_XccReviewFlat'; c2['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(g.J['textures'])-1}
    g.J['materials'].append(c2); skin = len(g.J['materials'])-1
for me in g.J['meshes']:
    if me['name'] not in ('Body', 'CharlieBody'): continue
    for p in me['primitives']:
        if p['material'] in bake_mats: p['material'] = bake_mats[p['material']]
        elif M[p['material']] in ('Charlie_Charcoal_Proxy', 'Charlie_Denim_Proxy', 'JadeSkinPaint_Neck'): p['material'] = skin
g.save(sys.argv[2]); print('SKINREVIEW', sys.argv[2])
