"""Pitch the crown and round the rear volume to sit on the nape, keeping the bill seated."""
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
def transform(v,part,amount):
    p=v.copy()
    x,y,z=p.T
    angle=np.arctan2(x,-(y-.012))
    front=np.clip(-(y-.01)/.143,-1,1)
    lower=np.clip((1.648-z)/.097,0,1.3)
    dz=amount*(.040*front*lower-.010+.009*np.maximum(0,-front)*(1-lower))
    # Apply the cap correction at the fringe roots only, preserving the curl tips below the brim.
    if part=='fringe':
        level=np.interp(abs(angle),np.deg2rad([0,60,90,135,180]),[1.560,1.545,1.530,1.514,1.510])
        w=np.clip((z-level+.025)/.029,0,1)
        dz*=w
    p[:,2]+=dz
    p[:,0]*=1-amount*.024
    return p
for factor in [.60,.85,1.0]:
    dst=P/f'tilt{int(factor*100)}';dst.mkdir(exist_ok=True)
    for part in ['cap','fringe']:
        d=np.load(P/(part+'.npz'))
        np.savez_compressed(dst/(part+'.npz'),v=transform(d['v'],part,factor),tri=d['tri'],uv=d['uv'])
