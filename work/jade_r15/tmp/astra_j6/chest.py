"""Fade the two painted chest lines beside the dot, retaining the zipper and decal."""
from sleeve import IMAGE as NAME
from splice import decode,png_bytes
from shape import smooth
import numpy as np

def clean_chest(g):
    atlas=decode(g.image_bytes(NAME))
    # The jacket uses an authored panel atlas. Only neutral jacket cloth is
    # eligible; the dot, zip teeth, orange stripe and neck hardware are excluded.
    y,x=np.mgrid[:1024,:400]
    tile=atlas[:1024,:400]
    cloth=(tile[:,:,2].astype(int)-tile[:,:,0]>0)&(tile[:,:,2].astype(int)-tile[:,:,0]<15)
    row_weight=smooth((y-115)/60)*smooth((436-y)/65)
    # Preserve the physical zip; soften the duplicate grey line 8 mm outside it.
    for start,end,level in [(20,37,.91),(178,307,.79)]:
        eligible=(x>=start)&(x<end)&cloth
        strip=np.clip((x-start)/(end-start),0,1)[:,:,None]
        left=tile[:,start-1:start].copy();right=tile[:,end:end+1].copy()
        target=(1-strip)*left+strip*right
        w=(level*row_weight*eligible*smooth((x-start)/3)*smooth((end-x)/3))[:,:,None]
        tile[:]=np.rint(tile*(1-w)+target*w)
    g.replace_image(NAME,png_bytes(atlas))
