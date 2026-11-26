import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'.'); from dec import load
h=sys.argv[1]; zs=[int(a) for a in sys.argv[2].split(',')]
m,p,occ,ex,col=load(h)
print('occ',occ.sum(),'exposed',ex.sum())
S=4; ims=[]
for z in zs:
    o=occ[:,:,z]; c=col[:,:,z].copy(); c[o&~ex[:,:,z]]=[255,0,0]; c[~o]=[40,40,40]
    I=c.transpose(1,0,2)[::-1]
    im=Image.fromarray(np.ascontiguousarray(I)).resize((I.shape[1]*S,I.shape[0]*S),Image.NEAREST); d=ImageDraw.Draw(im)
    for k in range(0,I.shape[1],10): d.line([(k*S,0),(k*S,6)],fill=(255,255,255)); d.text((k*S+1,7),str(k),fill=(200,200,0))
    for k in range(0,I.shape[0],10): d.line([(0,(I.shape[0]-k)*S),(6,(I.shape[0]-k)*S)],fill=(255,255,255)); d.text((7,(I.shape[0]-k)*S-10),str(k),fill=(200,200,0))
    d.text((5,im.height-12),f'z={z}',fill=(255,255,0)); ims.append(im)
W=sum(i.width for i in ims)+10*len(ims); out=Image.new('RGB',(W,ims[0].height)); x=0
for i in ims: out.paste(i,(x,0)); x+=i.width+10
out.save(f's_{h}.png')
