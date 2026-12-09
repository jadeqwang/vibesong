from panels import *
import json, importlib.util
spec=importlib.util.spec_from_file_location('shoe',OPUS/'shoes/measure_shoes.py')
shoe=importlib.util.module_from_spec(spec);spec.loader.exec_module(shoe)
def registered(tag,v):
    if tag=='drawing':
        im,m=C.drawing(v); im=im[880:].astype(int)
        return im,shoe.dmask(im)&m[880:]
    im=C.render(str(HERE/'audit'/tag),v)[880:].astype(int)
    mask=C.mask(str(HERE/'audit'/(tag+'_mask')),v)[880:]
    return im,mask
shoe.get=registered
stats=shoe.main(['base','aj62'])
(HERE/'audit/shoes.json').write_text(json.dumps(stats,indent=1))
for v,r in stats.items():print(v,[(t,d['shoe_cx'],d['shoe_bbox'],d.get('shoe_iou'),d.get('bestshift_dxdy')) for t,d in r.items()])
