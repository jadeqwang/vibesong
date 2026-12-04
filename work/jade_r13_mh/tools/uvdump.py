import bpy,numpy as np,sys
from PIL import Image,ImageDraw
out=sys.argv[sys.argv.index('--')+1]
for nm in ('Body','Eyes','Lashes','Teeth'):
    me=bpy.data.objects[nm].data; uv=me.uv_layers[0].data
    im=Image.new('RGB',(1024,1024),'white'); d=ImageDraw.Draw(im)
    for p in me.polygons:
        pts=[(uv[l].uv[0]*1024,(1-uv[l].uv[1])*1024) for l in p.loop_indices]
        d.polygon(pts,outline=(0,0,0))
    im.save(f'{out}/uv_{nm}.png')
