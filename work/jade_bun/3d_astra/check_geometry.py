"""Bitwise identity of all existing geometry, morphs, materials and textures,
apart from the intended hair-down index replacement. Assert on any difference.
"""
import json,sys
from lib3d import CORE,GLB
from pathlib import Path
import numpy as np
def compare(oldpath,newpath):
    a,b=GLB(oldpath),GLB(newpath)
    skip={'JadeHair','JadeBunHair','JadePencils'}
    bm={m['name']:m for m in b.J['meshes']}
    unchanged=[]
    for m in a.J['meshes']:
        if m['name'] in skip: continue
        assert m==bm[m['name']],m['name']
        unchanged.append(m['name'])
    core=GLB(CORE)
    for field in ['accessors','bufferViews','materials','textures','images','skins','animations']:
        src=core.J.get(field,[])
        assert a.J.get(field,[])[:len(src)]==src==b.J.get(field,[])[:len(src)],field
    n=core.J['buffers'][0]['byteLength']
    assert a.bin[:n]==core.bin[:n]==b.bin[:n]
    return unchanged
if __name__=='__main__':
    for p in [CORE,'../3d/build/oj_core_j1c_bun3d.glb']:
        print(p, compare(p,sys.argv[1]))
