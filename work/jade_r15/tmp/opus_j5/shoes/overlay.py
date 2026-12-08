"""overlay drawing shoe mask (green) vs render shoe mask (magenta), white=both. usage: overlay.py TAG OUT"""
import sys
tag,outp=sys.argv[1],sys.argv[2]; sys.argv=[sys.argv[0]]
exec(open('/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5/shoes/measure_shoes.py').read().split("if __name__")[0])
rows=[]
for v in C.views:
    _,ds,dd=metrics('drawing',v); _,rs,rd=metrics(tag,v,ds)
    o=np.full(ds.shape+(3,),60,'u1'); o[ds]=[0,200,0]; o[rs]=[200,0,200]; o[ds&rs]=[230,230,230]
    o[dd&rs]=[120,120,120]
    rows.append(np.pad(o,((0,4),(0,0),(0,0)),constant_values=255))
cv2.imwrite(outp,cv2.resize(np.vstack(rows),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
