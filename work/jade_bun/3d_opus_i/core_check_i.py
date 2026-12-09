"""Check the fit through the inset Hunyuan core independently of the loose strand surfaces."""
import json
from pathlib import Path
import numpy as np
import trimesh
h=np.load('out/hair_i.npz')
start=np.flatnonzero(h['region']==4)[0]
end=start+86*120
f=h['F'];selected=f[(f>=start).all(1)&(f<end).all(1)]-start
core=trimesh.Trimesh(h['V'][start:end],selected,process=True)
core.update_faces(core.nondegenerate_faces());core.remove_unreferenced_vertices()
result={'watertight':core.is_watertight}
pens=json.loads(Path('out/pens_i.json').read_text())
for color in ['pink','blue']:
    line=pens[color]; cap=np.array(line['cap']); d=np.array(line['dir'])
    pts,_,_=core.ray.intersects_location([cap],[d])
    result[color]=dict(core_intervals_mm=(np.sort((pts-cap)@d)*1000).tolist(),
                       crossing_inside_closed_core=bool(core.contains([line['cross_xyz']])[0]))
Path('out/core_fit_i.json').write_text(json.dumps(result,indent=2))
assert core.is_watertight and all(result[c]['crossing_inside_closed_core'] for c in ['pink','blue'])
