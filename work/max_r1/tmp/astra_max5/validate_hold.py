"""Check the delivered hold and exact prop placement independently of its solver."""
import json
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np
from xmg_rig import Rig
from xmg_pick import pick_mesh

def read(path):
    return json.loads(Path(path).read_text())

doc=read('build/am60_pose.json')
rig=Rig('build/am60.glb',meshes=['GuitarPick','MaxBody','GuitarStrap','GuitarLeather'])
q=read('audit/am60_quality.json')
assert max(q['string_contacts_mm'].values()) < .5 and q['fretboard_inside_vertices']==0
assert q['forearm_lower_bout_surface_gap_mm']>0
assert read('audit/am60_surfaces.json')['forearm']['min_axial_gap_mm']>0
assert all(0<=v['min_gap_mm']<.05 and v['contact_samples']>0 for v in read('audit/am60_pick_surfaces.json').values())
garment=read('audit/am60_garments.json')
assert garment['entire_shirt_exact_intersecting_triangle_pairs']==0
assert garment['left_collar']['exact_intersecting_triangle_pairs']==0
release=read('phys/am60_string_release.json')
assert release['sim_s']==6 and release['final_linvel_mm_s']==release['final_angvel_deg_s']==0
clip=read('audit/am60_clip.json')
assert all(v['displacement_mm']==[0,0,0] and v['rotation_deg']==0 for v in clip['ankles'].values())
p=doc['pose']
test, *_=pick_mesh(rig,p,doc['place'],frame=doc['pick_frame'])
actual=rig.skin('GuitarPick',p)
def deviation(a,b):
    return max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max())*1000
pick=deviation(test,actual)
ribbon=deviation(np.load('build/am60_strap.npz')['V'],np.vstack([rig.skin(n,p) for n in ('GuitarStrap','GuitarLeather')]))
assert max(pick,ribbon)<.01,(pick,ribbon)
print(json.dumps(dict(pick_frame_export_delta_mm=pick,ribbon_export_delta_mm=ribbon)))
