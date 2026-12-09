"""Review the combined pose at figure, torso, and eye scale in the same calibrated view."""
import sys
from PIL import Image,ImageOps
import plates
from am_review import R,bg
def stack(ims):
    out=Image.new('RGB',(420,680),bg)
    for im,y,height in zip(ims,[0,352,570],[350,215,109]):
        tile=ImageOps.contain(im,(420,height),R);out.paste(tile,((420-tile.width)//2,y))
    return out
original=plates.plate_data
def combined(kind,tag):
    full=list(original('stance',tag));body=list(original('play',tag));eyes=dict(original('eyes',tag))
    for (view,a),(_,b) in zip(full,body,strict=True):
        yield view,[stack(parts) for parts in zip(a,b,eyes[view],strict=True)]
if __name__=='__main__':
    plates.plate_data=combined
    plates.pack('stance',sys.argv[1])
