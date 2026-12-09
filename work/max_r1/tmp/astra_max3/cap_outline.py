"""Registered sleeve-outline error sampled on both exterior edges below the collar."""
import sys,json
from pathlib import Path
import numpy as np
from am_standing import registered
def edges(mask):
    return np.array([np.flatnonzero(mask[y])[[0,-1]] for y in range(268,313)])
out={}
for tag in sys.argv[1:]:
    folder=Path('../astra_max2/audit' if tag=='am31' else 'audit')/tag/'basebody'
    out[tag]={}
    for v,d,_,m,_ in registered(folder):
        delta=edges(m)-edges(d)
        out[tag][v]=round(float(np.sqrt(np.mean(delta**2))),2)
Path('audit/standing_outline.json').write_text(json.dumps(out,indent=1))
print(out)
