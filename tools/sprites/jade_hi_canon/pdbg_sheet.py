import sys
from PIL import Image
W=sys.argv[1]; half=sys.argv[2]
ims=[Image.open(W+f'/pdbg_{n}.png') for n in ['south-east','east','north-east','north-west','west','south-west']]
hs=[im.crop((0,0,im.size[0]//2-3,im.size[1])) if half=='L' else im.crop((im.size[0]//2+3,0,im.size[0],im.size[1])) for im in ims]
w=max(h.size[0] for h in hs); hh=max(h.size[1] for h in hs)
sh=Image.new('RGBA',(w*3,hh*2),(0,0,0,255))
for i,h in enumerate(hs): sh.paste(h,((i%3)*w,(i//3)*hh))
sh=sh.resize((sh.size[0]*2//3,sh.size[1]*2//3),Image.NEAREST); sh.save(W+f'/pdbg_all{half}.png')
