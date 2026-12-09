"""Contrast of the grey jacket lines at dot height and evidence from matched ablations."""
from panels import *
import json
def gray(tag,v='front'):
    a=C.drawing(v)[0] if tag=='drawing' else C.render(str(HERE/'audit'/tag),v)
    return a.astype(float).mean(2)
def measure(tag):
    im=gray(tag)
    # Locate the narrow secondary line independently of the metal zip itself.
    # On the drawing the zip sits farther right; use corresponding cloth beside it.
    if tag=='drawing':
        coords=[(254,258,261,265),(287,303,282,287)]
    else:
        coords=[(256,260,261,265),(287,298,284,287)]
    vals=[]
    for x0,x1,a,b in coords:
        values=im[261:286,x0:x1].min(1)
        cloth=np.median(im[261:286,a:b],axis=1)
        vals.append(round(float(np.median(cloth-values)),2))
    return vals
tags=['drawing','base','aj61','flat','nohp','even','bun_base','bun_aj61']
data={'median_line_contrast':{k:measure(k) for k in tags}}
delta={}
for v in C.views:
    base=C.render('audit/base',v).astype(int);new=C.render('audit/aj61',v).astype(int)
    before=C.render('audit/bun_base',v).astype(int);after=C.render('audit/bun_aj61',v).astype(int)
    d=new-base;e=after-before
    delta[v]={'changed_panel_pixels':int((d!=0).any(2).sum()),'bun_changed_panel_pixels':int((e!=0).any(2).sum()),'max_difference_between_lighting_test_deltas':int(abs(d-e).max())}
data['registered_deltas']=delta
json.dump(data,open(HERE/'audit/chest.json','w'),indent=1);print(data)
