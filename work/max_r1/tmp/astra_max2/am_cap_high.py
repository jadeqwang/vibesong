"""Raise the upper armhole on the approved sleeve, with a continuous outer deltoid."""
import sys
import numpy as np
from ab_build import GLB,primitive,reshape,ramp
from am_finish_shirt import finish

def body(p,strength):
    x,y,z=p.T;a=np.abs(x);q=p.copy()
    frontback=ramp((abs(z+.03)-.012)/.045)
    support=ramp((a-.089)/.040)*ramp((.305-a)/.065)
    # Raise the sewn shoulder at the front and back of the sleeve. The drawn
    # shoulder seam meets the sleeve above the inward bend of the older cap.
    seam=np.exp(-((a-.160)/.062)**2-((y-1.261)/.057)**2)*support
    q[:,1]+=strength*.012*seam*(.45+.55*frontback)
    q[:,0]+=strength*np.sign(x)*(.006*seam*frontback+.005*np.exp(-((a-.237)/.065)**2-((y-1.157)/.078)**2)*support)
    # Smooth the ridge on the outer cap without lowering the seam at the back.
    q[:,1]-=strength*.004*np.exp(-((a-.200)/.034)**2-((y-1.28)/.039)**2)*support
    profile=np.exp(-((y-1.198)/.078)**2)*ramp((.19-a)/.095)
    q[:,2]+=strength*profile*(.007*ramp((-.072-z)/.055)-.003*ramp((z-.045)/.029))
    return q

def build(tag,scale):
    g=GLB('../astra_hair/build/ah10c.glb')
    for part in ('MaxBody','MaxShirt'):reshape(g,part,lambda p:body(p,scale))
    dst='audit/'+tag+'_control.glb';g.save(dst);finish(dst,'build/'+tag+'.glb')
if __name__=='__main__':build(sys.argv[1],float(sys.argv[2]))
