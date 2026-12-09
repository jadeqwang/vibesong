import ctypes
import numpy as np
def raster(v,f,h,w):
    v=np.ascontiguousarray(v,np.float32);f=np.ascontiguousarray(f,np.int32)
    tri=np.full((h,w),-1,np.int32);b=np.zeros((h,w,3),np.float32);z=np.full((h,w),-1e9,np.float32)
    ctypes.CDLL('./ac_raster.so').raster(w,h,len(f),*[x.ctypes.data_as(ctypes.c_void_p) for x in (v,f,tri,b,z)])
    return tri,b,z
