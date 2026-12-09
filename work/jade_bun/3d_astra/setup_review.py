"""Prepare the shot sets and independent Godot material-ID looks."""
import json
from pathlib import Path
def read(p): return json.loads(Path(p).read_text())
def save(p,d): Path(p).write_text(json.dumps(d,indent=1))
shots=read('../3d/godot_render/shots7.json')+read('../3d/godot_render/shots_extra.json')[1:]
canon=read('../3d/proof/bun3d_e/shots.json')
save('out/shots.json',shots)
save('out/canon.json',canon)
# Include the canonical score cameras with unique filenames in the tag pass.
save('out/tagshots.json',shots+[dict(s,name='proof_'+s['name']) for s in canon[1:]])
look=read('../3d/godot_render/look_bun.json')
look['_env']['accessory_id']=True
save('out/taglook.json',look)
