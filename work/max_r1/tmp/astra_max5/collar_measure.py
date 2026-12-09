"""Repeat the registered skin-opening and profile edge measurements at fixed rows."""
import json
from pathlib import Path
import numpy as np
from am_standing import registered,art
from vmeasure import profile
before=dict((v,(d,a,m)) for v,d,a,m,_ in registered('audit/om42a/basebody'))
after=dict((v,(d,a,m)) for v,d,a,m,_ in registered('audit/am63/basebody'))
rows=list(range(215,236,5));cx=575
profiles=[profile(i,cx,rows) for i in (art,before['q34'][1],after['q34'][1])]
edge=[int(np.flatnonzero(m[230])[0]) for m in (before['side'][0],before['side'][2],after['side'][2])]
result=dict(q34_widths={y:[p[y] for p in profiles] for y in rows},profile_edge_row230=edge)
Path('audit/am63_measures.json').write_text(json.dumps(result,indent=1))
print(result)
