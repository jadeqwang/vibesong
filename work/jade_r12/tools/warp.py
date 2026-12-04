# Spatial warp F(x,y,z) applied to every shape key of Face (and Body neck) so expressions stay consistent.
import numpy as np
P=dict(
 jaw_fill=0.0,   # m, radial fill of the jaw corners (rounder lower face)
 jaw_ang=38.0,      # deg from straight-down where the fill peaks
 jaw_sig=20.0,
 chin_up=0.007, chin_tip=0.005, heart=0.10,     # raise chin tip (shorter, rounder chin)
 chin_wide=0.0,
 cheek=0.0,       # widen cheeks at mouth-nose level
 eye_sy=1.38, eye_sx=1.13, eye_r=0.042,  # eye opening scale about each eye centre
 eye_cx=0.0312, eye_cz=1.4445,
 eye_dz=0.004, eye_in=0.0035,
 low_len=1.18,    # lengthen the lower face (below the eyes)
 ear_in=0.42,
 mouth_w=1.55,
 face_narrow=0.95,     # widen the mouth     # move eyes down a touch (bigger forehead)
)
WT_Z=[1.300,1.340,1.343,1.350,1.360,1.375,1.390,1.410,1.430,1.460,1.60]
WT_W=[0.004,0.006,0.017,0.030,0.042,0.055,0.065,0.074,0.080,0.085,0.086]
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def F(co,p=P):
    co=co.copy()
    # lengthen lower face about z=1.43, fading into the neck and behind the ears
    z0=co[:,2]; fr=smooth((0.02-co[:,1])/0.05); nk=smooth((z0-1.335)/0.012)
    co[:,2]=np.where(z0<1.43, z0+(p['low_len']-1)*(z0-1.43)*fr*nk, z0)
    # ears closer to the head
    ax=np.abs(co[:,0]); em=smooth((co[:,2]-1.37)/0.03)   # head only (was squashing hands/midriff)
    co[:,0]=np.where(ax>0.078, np.sign(co[:,0])*(0.078+(ax-0.078)*(1+(p['ear_in']-1)*em)), co[:,0])
    x,y,z=co[:,0],co[:,1],co[:,2]
    C=np.array([0.0,1.445])
    dx=x; dz=z-C[1]; r=np.hypot(dx,dz)+1e-9
    ang=np.degrees(np.arctan2(np.abs(dx),-dz))      # 0 = straight down, 90 = sideways
    front=smooth((0.035-y)/0.05)                    # 1 on the face front, fading to 0 behind the ear line
    low=smooth((1.435-z)/0.02)                      # only below the eyes
    neck=smooth((z-1.352)/0.015)                    # fade out into the neck
    rad=smooth((r-0.02)/0.04)                       # not near the centre (keep nose/mouth)
    g=np.exp(-0.5*((ang-p['jaw_ang'])/p['jaw_sig'])**2)
    amt=p['jaw_fill']*g*front*low*neck*rad
    co[:,0]+=amt*dx/r; co[:,2]+=amt*dz/r
    # chin tip up: flatten the point into a soft round chin
    gc=np.exp(-0.5*(x/p.get('chin_sx',0.02))**2)*smooth((1.372-z)/0.03)*smooth((0.0-y)/0.03)
    co[:,2]+=p['chin_up']*gc
    co[:,2]+=p.get('chin_tip',0.006)*np.exp(-0.5*(x/0.009)**2)*smooth((1.36-z)/0.02)*smooth((0.0-y)/0.03)
    # cheeks
    gk=np.exp(-0.5*((z-1.405)/0.02)**2)*front*smooth((np.abs(x)-0.03)/0.03)
    co[:,0]+=np.sign(x)*p['cheek']*gk
    # narrower lower face
    nw=smooth((1.50-z)/0.10)*smooth((0.04-y)/0.08)*smooth((z-1.33)/0.03)
    co[:,0]*=1+(p['face_narrow']-1)*nw
    # heart shape: taper lower cheeks and jaw towards the chin (04b)
    hw=np.exp(-((co[:,2]-1.392)/0.030)**2)*smooth((0.045-co[:,1])/0.07)*smooth((co[:,2]-1.325)/0.02)
    co[:,0]*=1-p.get('heart',0)*hw
    x=co[:,0]
    # mouth wider
    mw=np.exp(-0.5*((z-1.378)/0.012)**2)*smooth((0.055-np.abs(x))/0.040)*smooth((-0.03-y)/0.02)
    co[:,0]+=mw*(p['mouth_w']-1)*x
    # eyes: scale about each eye centre
    for s in (-1,1):
        ex=s*p['eye_cx']; ez=p['eye_cz']
        d=np.hypot((x-ex),(z-ez)); w=np.exp(-0.5*(d/p['eye_r'])**2)*smooth((0.0-y)/0.03)
        co[:,0]+=w*((p['eye_sx']-1)*(x-ex)-s*p['eye_in']); co[:,2]+=w*((p['eye_sy']-1)*(z-ez)+p['eye_dz'])
    # move the whole feature block up (shorter forehead, more chin)
    z=co[:,2]; y=co[:,1]
    co[:,2]+=p.get('feat_up',0.008)*smooth((z-1.345)/0.035)*smooth((1.545-z)/0.045)*smooth((0.0-y)/0.04)
    return co

NECK=0.018
def G(co,dz=NECK):
    # lengthen the neck: everything above the collar line rises by dz (applied to all meshes and bones after assembly)
    co=co.copy(); co[:,2]+=dz*smooth((co[:,2]-1.325)/0.035); return co
