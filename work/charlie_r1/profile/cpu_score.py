"""Use the project score unmodified with a CPU orthographic ID raster during GPU contention."""
import os,sys,runpy
from pathlib import Path
os.environ['LPIPS_DEVICE']='cpu'
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'hair'))
from preview import render
sys.path[:0]=[str(root/'tools'),str(root/'metric')]
import r15lib as lib
import numpy as np
lib.DEV='cpu'
def ids(model,cam,res=1024,nohair=False,V=None):
    select=~np.isin(model.cls,[3,5]) if nohair else np.ones(len(model.cls),bool)
    _,px,dep=lib.project(model.V if V is None else V,cam,res)
    tri=model.tri.numpy()[select]
    _,idx,_=render(np.c_[px.numpy(),dep.numpy()],tri,res,res)
    return np.where(idx>=0,model.cls[select][np.maximum(0,idx)],0),None,tri
lib.Model.ids=ids
script=sys.argv.pop(1)
runpy.run_path(str(root/'metric'/script),run_name='__main__')
