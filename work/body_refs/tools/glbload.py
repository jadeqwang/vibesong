# minimal GLB loader for analysis (reads accessors; no writes)
import json, struct, numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class GLB:
    def __init__(s,p):
        b=open(p,'rb').read(); off=12; s.J=None; s.B=b''
        while off<len(b):
            ln,tp=struct.unpack_from('<II',b,off); ch=b[off+8:off+8+ln]
            if tp==0x4E4F534A: s.J=json.loads(ch)
            else: s.B=ch
            off+=8+ln
    def get(s,i):
        a=s.J['accessors'][i]; bv=s.J['bufferViews'][a['bufferView']]
        dt=np.dtype(CT[a['componentType']]); n=NC[a['type']]
        o=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0)
        if st and st!=dt.itemsize*n:
            raw=np.frombuffer(s.B,np.uint8,a['count']*st,o).reshape(a['count'],st)[:,:dt.itemsize*n]
            return np.ascontiguousarray(raw).view(dt).reshape(a['count'],n)
        return np.frombuffer(s.B,dt,a['count']*n,o).reshape(a['count'],n) if n>1 else np.frombuffer(s.B,dt,a['count'],o)
    def image(s,i):
        im=s.J['images'][i]; bv=s.J['bufferViews'][im['bufferView']]; o=bv.get('byteOffset',0)
        return s.B[o:o+bv['byteLength']]
    def mesh(s,name='Body',prim=0):
        for m in s.J['meshes']:
            if m.get('name')==name:
                pr=m['primitives'][prim]; A=pr['attributes']
                d={k:s.get(v) for k,v in A.items()}; d['F']=s.get(pr['indices']).reshape(-1,3); d['material']=pr.get('material'); d['pr']=pr
                return d
