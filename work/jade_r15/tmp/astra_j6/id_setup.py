from panels import *
from splice import Splice
import json
s=Splice('build/base.glb')
cloth=['JadePants2','JadeTop2','JadeJacket2','JadeShoes2','JadeHeadphones','JadeJacketTrim','JadeShoeSole','JadeCargoWebbing']
look=json.load(open(OPUS/'audit/aj_look.json'))
for name in cloth:
    mat=s.J['materials'][s.prim(name)['material']]['name']
    look[mat]={'shader':'j6_id'}
    for node in s.J['nodes']:
        if node.get('name')==name:
            node.pop('mesh');node.pop('skin',None)
s.save('build/bare.glb')
json.dump(look,open('audit/id_look.json','w'))
