"""Fit the Hunyuan whorl and an inset gathered core to the final c seat, keeping c's fitted pencils."""
import argparse
import numpy as np
from scipy.interpolate import PchipInterpolator
from messy import shellgrid, Fold, join, subset, unit, taper_locks

def gathered_seat():
    # Cross sections of hair drawn back from the crest into the tie.
    # Lower sections disappear inside c's crown and its posterior hair shell.
    controls=np.array([[-128,1574,19,16],[-112,1584,48,28],[-90,1593,56,35],
                       [-66,1606,55,34],[-40,1617,52,31],[-15,1625,46,25],
                       [8,1625,32,18],[30,1617,12,10],[44,1609,1,1]],float)*.001
    z=np.linspace(controls[0,0],controls[-1,0],112)
    y,rx,ry=PchipInterpolator(controls[:,0],controls[:,1:],axis=0)(z).T
    t=np.linspace(0,1,len(z))[:,None]; s=np.arange(128)[None,:]*2*np.pi/128
    phi=s+.52*np.sin(np.pi*t)+.15*np.sin(2*s)*np.sin(np.pi*t)
    corr=1+.047*np.cos(8*s+.38*np.sin(3*s))
    x=rx[:,None]*np.cos(phi)*corr
    yy=y[:,None]+ry[:,None]*np.sin(phi)*corr
    v=np.stack(np.broadcast_arrays(x,yy,z[:,None]),axis=-1)
    uv=np.stack(np.broadcast_arrays(.73+.17*np.cos(6*s),.08+.84*t),axis=-1)
    return shellgrid(v,np.gradient(v,axis=0),uv)

def build(a):
    c=np.load('sources/c.npz'); b=np.load('sources/b.npz')
    frozen=subset(c,c['F'][~np.isin(c['region'][c['F']],[2,4]).any(1)])
    if a.locks: frozen=taper_locks(frozen)
    whorl=subset(b,b['F'][(b['region'][b['F']]==2).all(1)])
    # Keep the curling whorl's original tangents and relax its upper ledge towards the crown.
    v=whorl['V']; t=np.clip((v[:,1]-1.535)/.140,0,1); g=t*t*(3-2*t)
    slope=np.where((t>0)&(t<1),6*t*(1-t)/.140,0)
    sx=1.03; sy=.94; sz=.97
    v[:,0]=sx*v[:,0]+.003
    v[:,1]=1.586+sy*(v[:,1]-1.60)+.017*g
    v[:,2]=-.099+sz*(v[:,2]+.077)+.003*g
    if a.seat:
        v[:,1]+=.003*g-.003*(1-g)
        v[:,2]+=.047*g**1.5
    f=whorl['flow'];n=whorl['N'];oy=f[:,1].copy()
    f[:,0]*=sx;f[:,1]*=sy+.017*slope;f[:,2]=sz*f[:,2]+.003*slope*oy
    n[:,0]/=sx;n[:,2]/=sz;n[:,1]=(n[:,1]-.003*slope*n[:,2])/(sy+.017*slope)
    whorl['flow']=unit(f);whorl['N']=unit(n);whorl['region'][:]=4
    fold=Fold(a)
    # A compact round rear knot supplies the missing crossing volume and a round contour below the old whorl.
    knot=fold.build()
    if a.seat:
        frozen=join(frozen,gathered_seat())
    return join(join(frozen,knot),whorl)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out');p.add_argument('--seat',action='store_true');p.add_argument('--locks',action='store_true')
    for k,v in dict(y=1.578,z=-.110,width=.058,height=.046,depth=.039).items(): p.add_argument('--'+k,type=float,default=v)
    a=p.parse_args();a.round=True;a.crown=False
    np.savez(a.out,**build(a))
