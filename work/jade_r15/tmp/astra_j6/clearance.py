"""Minimum horizontal clearance from referenced arm vertices to interpolated sleeve rings."""
from panels import *
from splice import Splice
def clearance(g):
    p=g.attr('JadeJacket2','POSITION');uv=g.attr('JadeJacket2','TEXCOORD_0')*2048
    ids=np.flatnonzero((uv[:,1]>1023)&(uv[:,0]<1022))
    grid=p[ids[np.lexsort((uv[ids,0],np.round(uv[ids,1],2)))].reshape(64,80)][:,0:79]
    b=g.attr('JadeBody','POSITION')[np.unique(g.attr('JadeBody','indices'))]
    b=b[(b[:,1]>1.026)&(b[:,1]<1.24)&(b[:,0]>.153)]
    out=[]
    for x,y,z in b:
        poly=np.float32([[np.interp(y,col[::-1,1],col[::-1,ax]) for ax in (0,2)] for col in grid.transpose(1,0,2)])
        out.append(cv2.pointPolygonTest(poly,(float(x),float(z)),True))
    return np.array(out)
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=clearance(Splice(f));print(f,len(d),(d<0).sum(),d.min()*1000)
