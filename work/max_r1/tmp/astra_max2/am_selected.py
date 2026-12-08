"""Apply the four-view slope fit while preserving the higher sewn sleeve and protected neckline."""
from pathlib import Path
import json,sys,numpy as np
from ab_build import GLB,reshape,ramp
from am_refit import change
from am_finish_shirt import finish
from am_cap_high import body
def build(out):
    coeff=np.array(json.loads(Path('am_refit.json').read_text()))
    g=GLB('../astra_hair/build/ah10c.glb')
    def form(p):return change(body(p,1.),coeff)
    def undercloth(p):
        q=form(p);x,y,z=p.T
        q[:,2]-=.012*np.exp(-((abs(x)-.143)/.042)**2-((y-1.179)/.044)**2-((z-.048)/.04)**2)*ramp((z+.012)/.04)
        return q
    for name,fn in [('MaxBody',undercloth),('MaxShirt',form)]:reshape(g,name,fn)
    g.save('audit/am_selected_control.glb');finish('audit/am_selected_control.glb',out)
if __name__=='__main__':build(sys.argv[1])
