"""Compose the accepted optical/stance edits and optionally transfer a judged guitar shirt."""
from pathlib import Path
import sys
from ab_build import GLB,primitive
from ab_fabric import image_ref,read,write
from corner import mend
from stance import fit

def assemble(shirt):
    mend('build/am52.glb','tmp/optics.glb')
    if shirt!='am49':
        g=GLB('tmp/optics.glb');source=GLB('build/'+shirt+'.glb')
        if shirt=='am51s':
            a,b=[primitive(f,'MaxBody')['attributes'] for f in (g,source)]
            for key in ('POSITION','NORMAL'):g.put(a[key],source.get(b[key]))
        a,b=[primitive(f,'MaxShirt')['attributes'] for f in (g,source)]
        for key in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):g.put(a[key],source.get(b[key]))
        if shirt!='am51s':write(g,image_ref(g,'MaxShirt'),read(source,image_ref(source,'MaxShirt')))
        g.save('tmp/optics.glb')
    fit('tmp/optics.glb','am59')
    if shirt=='am51s':
        from seat import seat
        seat('build/am59.glb','build/am59.glb','build/am59_strap.npz')
if __name__=='__main__':assemble(sys.argv[1])
