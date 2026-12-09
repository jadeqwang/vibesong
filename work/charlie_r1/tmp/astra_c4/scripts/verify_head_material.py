"""Compare the head tag to its dressed parent. Report all GLB JSON and BIN changes."""
import hashlib
import json
from pathlib import Path
import sys
from male.xcc_glb import GLB
a,b=[GLB(p) for p in sys.argv[1:3]]
ja,jb=a.J,b.J
def diff(p,q):
    return [k for k in p.keys()|q.keys() if p.get(k)!=q.get(k)]
top=diff(ja,jb)
assert set(top)=={'buffers','bufferViews','images'},top
assert jb['bufferViews'][:len(ja['bufferViews'])]==ja['bufferViews'] and len(jb['bufferViews'])==len(ja['bufferViews'])+1
assert len(ja['images'])==len(jb['images'])
ids=[i for i,(x,y) in enumerate(zip(ja['images'],jb['images'])) if x!=y]
assert len(ids)==1
idx=ids[0]
assert diff(ja['images'][idx],jb['images'][idx])==['bufferView']
new=jb['bufferViews'][jb['images'][idx]['bufferView']]
assert ja['images'][idx]['name']=='fringe_t2'
assert memoryview(b.bin)[:len(a.bin)]==memoryview(a.bin)
mats=[]
for mat in jb['materials']:
    info=mat.get('pbrMetallicRoughness',{}).get('baseColorTexture')
    if info and jb['textures'][info['index']]['source']==idx:mats.append(mat['name'])
assert mats==['Charlie_Ringlets']
outfile=Path(sys.argv[3])
outfile.write_text(json.dumps(dict(source=sys.argv[1],candidate=sys.argv[2],identical_source_binary_bytes=len(a.bin),
    changed_glb_sections=top,changed_image_index=idx,changed_image=ja['images'][idx]['name'],only_material_using_image=mats[0],
    added_buffer_length=new['byteLength'],nodes_skins_accessors_meshes_morphs_materials_identical=True),indent=1)+'\n')
