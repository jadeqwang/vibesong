"""Prepare the hair-off look and a matching garment-free bun for gate renders."""
from badge import HERE,J6,j6
from splice import Splice
from review import write_json
import json

look=json.loads((j6.OPUS/'audit/aj_look.json').read_text())
tag_look=json.loads((j6.OPUS/'audit/aj_look.json').read_text())
tag_look['_env']['accessory_id']=True
write_json(HERE/'audit/hair_id_look.json',tag_look)
look['_env']['hide_hair']=True
write_json(HERE/'audit/nohair_look.json',look)
g=Splice(str(HERE/'build/oj_core_j1c_bun3d_f_aj7.glb'))
clothing={'JadePants2','JadeTop2','JadeJacket2','JadeShoes2','JadeHeadphones','JadeJacketTrim','JadeShoeSole','JadeCargoWebbing'}
for node in g.J['nodes']:
    if node.get('name') in clothing:
        node.pop('mesh')
        node.pop('skin',None)
g.save(str(HERE/'tmp/bun_bare.glb'))
