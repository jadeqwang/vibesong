"""uvsheet.py atlas.png faceuv.json out.png : the face-front UV triangles outlined on the texture atlas (downscaled)."""
import sys, json
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); F=json.load(open(sys.argv[2])); W=im.size[0]
d=ImageDraw.Draw(im)
for f in F:
    if f['m']!=0: continue
    p=[(u*W,(1-v)*W) for u,v in f['uv']]; d.polygon(p,outline=(255,0,0))
im.resize((1400,1400),Image.LANCZOS).save(sys.argv[3])
