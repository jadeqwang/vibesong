import bpy,numpy as np,sys
sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r13_mh/tools_b'); import stylize
b=bpy.data.objects['Body']; me=b.data; n=len(me.vertices)
co=np.array([list(v.co) for v in me.vertices]); co=stylize.SIM(co)
nr=np.array([list(v.normal) for v in me.vertices])
c0,_=stylize.eye_centres(); d=co-c0[0]; r=np.linalg.norm(d,axis=1)
m=r<stylize.P['eye_r']*1.7
dots=(nr*d).sum(1)/np.maximum(r,1e-9)
print('near',m.sum(),'r min',r.min(),'hist dots',np.histogram(dots[m],bins=8,range=(-1,1))[0])
E=bpy.data.objects['Eyes']; ev=stylize.SIM(np.array([list(v.co) for v in E.data.vertices])); ev=ev[ev[:,0]>0]
print('eye bbox',ev.min(0),ev.max(0),'c0',c0[0])
for lo,hi in ((0,1.0),(1.0,1.15),(1.15,1.4),(1.4,1.7)):
    mm=(r>=lo*stylize.P['eye_r'])&(r<hi*stylize.P['eye_r']); print(lo,hi,mm.sum(),'neg',(dots[mm]<-0.15).sum(),'y range',co[mm,1].min() if mm.any() else None,co[mm,1].max() if mm.any() else None)
