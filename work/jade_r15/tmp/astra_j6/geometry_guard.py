"""Reuse Opus's independent projected-clothing stencil with the J1c pin."""
import os
from pathlib import Path
from panels import OPUS
here=Path(__file__).resolve().parent
os.chdir(here)
source=(OPUS/'head_guard.py').read_text()
source=source.replace('../collab_body/build/xjb03.glb','build/base.glb')
source=source.replace('../collab_body/audit/proof/xjb03/','audit/proof/base/')
source=source.replace("open('audit/head_shots.json')",f"open('{OPUS}/audit/head_shots.json')")
# Include both clothing silhouettes when tighter tailoring reveals background.
source=source.replace("    V,F=surf(new,m)", """    oldmesh=next(q for q in base.J['meshes'] if q['name']==k)
    ov,of=surf(base,oldmesh)
    if k=='JadeBody': of=of[ov[of][...,1].max(1)<=1.352]
    of=of[ov[of][...,1].max(1)>1.00]
    parts.append((ov,of))
    V,F=surf(new,m)""")
exec(compile(source,str(OPUS/'head_guard.py'),'exec'))
