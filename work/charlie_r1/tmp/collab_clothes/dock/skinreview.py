"""Review-only glb: every Charcoal/Denim/Neck-paint primitive (Body + CharlieBody) drawn with one flat skin-tone material (XCC_ReviewSkin, no texture), so the
bare neck/shoulder skin shows (the candidate glb is untouched). usage: skinreview.py IN.glb OUT.glb [r,g,b linear]"""
import sys
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
g = GLB(sys.argv[1]); M = [m['name'] for m in g.J['materials']]
COL = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0.72, 0.47, 0.34]
g.J['materials'].append({'name': 'XCC_ReviewSkin', 'pbrMetallicRoughness': {'baseColorFactor': COL+[1.0], 'metallicFactor': 0.0, 'roughnessFactor': 0.8}})
skin = len(g.J['materials'])-1
for me in g.J['meshes']:
    if me['name'] not in ('Body', 'CharlieBody'): continue
    for p in me['primitives']:
        if M[p['material']] in ('Charlie_Charcoal_Proxy', 'Charlie_Denim_Proxy', 'JadeSkinPaint_Neck'): p['material'] = skin
g.save(sys.argv[2]); print('SKINREVIEW', sys.argv[2])
