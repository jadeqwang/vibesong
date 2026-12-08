"""Append a float accessor for the optical surfaces and their animated weights."""
import numpy as np
from ag_binary import append_bytes

def acc(g,array,kind):
 arr=np.asarray(array,dtype='<f4').reshape(-1,3 if kind=='VEC3' else 1)
 idx=len(g.J['accessors'])
 g.J['accessors'].append(dict(bufferView=append_bytes(g,arr.tobytes()),componentType=5126,count=len(arr),type=kind,min=arr.min(0).tolist(),max=arr.max(0).tolist()))
 return idx
