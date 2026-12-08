"""Neck-bake triangles above the tee neckline -> skin material (xcc21+). Charlie_Charcoal_XccNeck (cloth shading + proxy hide mask)
and JadeSkinPaint_XccNeck share the neck bake texture; the Charcoal_XccNeck triangles visible inside the crew neckline rendered as a
paler, jagged-edged band = the 'necklace'. Triangles with centroid above (drawn neckline loop - NI) move to JadeSkinPaint_XccNeck.
usage: neckskin.py IN.glb LOOP.npz OUT.glb [NI=0.01]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
IN, LP, OUT = sys.argv[1:4]; NI = float(sys.argv[4]) if len(sys.argv) > 4 else 0.01
g = GLB(IN); J = g.J; me = [m for m in J['meshes'] if m['name'] == 'CharlieBody'][0]
mat = {J['materials'][p['material']]['name']: p for p in me['primitives']}
pc, ps = mat['Charlie_Charcoal_XccNeck'], mat['JadeSkinPaint_XccNeck']
V = g.get(pc['attributes']['POSITION']).astype(float); Fc = g.get(pc['indices']).reshape(-1, 3); Fs = g.get(ps['indices']).reshape(-1, 3)
Z = np.load(LP); L = Z['L']; TH = Z['TH']; yl = Z['yl']; cz = (L[:, 2].max()+L[:, 2].min())/2
cen = V[Fc].mean(1); th = np.arctan2(cen[:, 0], cen[:, 2]-cz)
ylim = np.interp(th, np.r_[TH[-1]-2*np.pi, TH, TH[0]+2*np.pi], np.r_[yl[-1], yl, yl[0]])
mv = cen[:, 1] > ylim - NI
def newidx(F):
    b = F.astype('<u4').ravel().tobytes(); pad = (-len(g.bin)) % 4; g.bin += b'\0'*pad; o = len(g.bin); g.bin += b
    J['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': len(b), 'target': 34963}); J['buffers'][0]['byteLength'] = len(g.bin)
    J['accessors'].append({'bufferView': len(J['bufferViews'])-1, 'componentType': 5125, 'count': int(F.size), 'type': 'SCALAR'}); return len(J['accessors'])-1
pc['indices'] = newidx(Fc[~mv]); ps['indices'] = newidx(np.r_[Fs, Fc[mv]])
g.save(OUT); print('NECKSKIN moved', int(mv.sum()), 'of', len(Fc), 'tris ->', OUT)
