"""RMS vertical error at the same 18 shoulder stations used in the four-view roof fit."""
import json
from pathlib import Path
import numpy as np
from am_standing import registered
def measure(folder):
    out={}
    for v,d,_,m,_ in registered(folder):
        de=np.flatnonzero(d[282]);dc=round((de[0]+de[-1])/2)
        me=np.flatnonzero(m[282]);mc=round((me[0]+me[-1])/2)
        offsets=[sign*round(np.ptp(de)*r/2) for r in (.47,.55,.63,.7,.76,.82,.88,.92,.95) for sign in (-1,1)]
        def upper(mask,x):return np.flatnonzero(mask[202:,x])[0]+202
        diffs=[upper(d,dc+x)-upper(m,mc+x) for x in offsets if upper(m,mc+x)>218]
        out[v]=round(float(np.sqrt(np.mean(np.square(diffs)))),2)
    return out
rows={tag:measure(folder) for tag,folder in [('am31','../astra_max2/audit/am31/basebody'),('am50s','audit/am50s/basebody')]}
Path('audit/roof_rmse.json').write_text(json.dumps(rows,indent=1))
