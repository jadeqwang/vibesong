"""Rebuild the selected playing asset from the original GLB and compare its bytes."""
import sys,hashlib,subprocess,shutil
from pathlib import Path
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
original=sha('build/am59.glb');root=Path('tmp/replay');root.mkdir(exist_ok=True)
# Scripts build into working-relative audit and build. The original round-two assets
# are read beside this work root. Use separate output names for the replay intermediates.
from eyes import build as eye
from corner import mend
from stance import fit
from ab_build import GLB,primitive
from ab_fabric import write,read,image_ref
base=Path('../astra_max2/build/am49.glb')
eye(str(base),str(root/'eyes.glb'));mend(str(root/'eyes.glb'),str(root/'optics.glb'))
shirt=Path('release_shirt.txt').read_text().strip()
if shirt!='am49':
    g=GLB(root/'optics.glb');s=GLB('build/'+shirt+'.glb')
    for name,attrs in [('MaxShirt',('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')),('MaxBody',('POSITION','NORMAL'))]:
        if name=='MaxBody' and shirt!='am51s':continue
        a,b=[primitive(x,name)['attributes'] for x in (g,s)]
        for k in attrs:g.put(a[k],s.get(b[k]))
    if shirt!='am51s':write(g,image_ref(g,'MaxShirt'),read(s,image_ref(s,'MaxShirt')))
    g.save(root/'optics.glb')
fit(str(root/'optics.glb'),'release_replay')
if shirt=='am51s':
    from seat import seat
    seat('build/release_replay.glb','build/release_replay.glb','tmp/replay/strap.npz')
replay=sha('build/release_replay.glb')
print('am59',original,'replay',replay);assert replay==original
