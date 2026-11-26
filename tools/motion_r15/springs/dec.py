import json, numpy as np, sys
A='/home/jade/Documents/vibesong/engine/assets/cast_r10/'
def load(h, part='head'):
    m=json.load(open(A+h+'.json')); b=open(A+h+'.bin','rb').read()
    p=[q for q in m['parts'] if q['name']==part][0]
    nx,ny,nz=p['dims']; N=nx*ny*nz
    bits=np.frombuffer(b[p['occ'][0]:p['occ'][0]+p['occ'][1]],np.uint8)
    occ=np.unpackbits(bits,bitorder='little')[:N].astype(bool).reshape(nz,ny,nx).transpose(2,1,0)  # [x,y,z]
    cols=np.frombuffer(b[p['col'][0]:p['col'][0]+p['col'][1]],np.uint8).reshape(-1,3)
    pad=np.pad(occ,1)
    inner=pad[:-2,1:-1,1:-1]&pad[2:,1:-1,1:-1]&pad[1:-1,:-2,1:-1]&pad[1:-1,2:,1:-1]&pad[1:-1,1:-1,:-2]&pad[1:-1,1:-1,2:]
    ex=occ&~inner
    col=np.zeros((nx,ny,nz,3),np.uint8)
    # index order x fastest, then y, then z
    idx=np.argwhere(ex.transpose(2,1,0))  # z,y,x sorted
    col[idx[:,2],idx[:,1],idx[:,0]]=cols[:len(idx)]
    return m,p,occ,ex,col
