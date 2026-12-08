"""Rename the neck-bake proxy-class material (extras.xcc_neckbake, same name as the proxy for the bare-body proof) to
Charlie_Charcoal_XccNeck so it gets its own hide mask (its UVs are the bake's, not the proxy atlas). usage: renamebake.py IN.glb OUT.glb"""
import sys
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
g = GLB(sys.argv[1]); n = 0
for m in g.J['materials']:
    if m.get('extras', {}).get('xcc_neckbake'): m['name'] = 'Charlie_Charcoal_XccNeck'; n += 1
g.save(sys.argv[2]); print('RENAMEBAKE', n, sys.argv[2])
