"""Write a single comparable table for the final report and calculate lockcov
with the v5 luminance metric on all three image sets (including the real final a)."""
import sys,json,subprocess
from pathlib import Path
from lib3d import VIEWS,V5
views=[v[5:] for v in VIEWS];a=json.load(open('../3d/renders/e/measure.json')); b=json.load(open('renders/final/measure.json'))
def coverage(directory):
    args=[v+':'+str(Path(directory)/('head_'+v+'.png')) for v in views if v!='back']
    lines=subprocess.check_output([sys.executable,'../v5/lockcov.py',*args],text=True)
    return {line.split()[0]:float(line.split()[-1]) for line in lines.splitlines()}
lock=[coverage(d) for d in [V5,'../3d/renders/e','renders/final']]
draw=json.load(open('../v5/pencils.json'))
from pencil_fit import OWN
out={}
for v in views:
    k='head_'+v
    rec={'area':[a[k]['v5']['prot_area_H2'],a[k]['3d']['prot_area_H2'],b[k]['3d']['prot_area_H2']],
         'lockcov':[x.get(v) for x in lock],'centre_H':[a[k]['v5']['prot_c_H'],a[k]['3d']['prot_c_H'],b[k]['3d']['prot_c_H']],
         'hair_top_y':[a[k]['v5']['top_y'],a[k]['3d']['top_y'],b[k]['3d']['top_y']],'caps':{}}
    for c in ['pink','blue']:
        aa,bb=a[k]['caps'][c],b[k]['caps'][c]
        x,y=draw[v][OWN[v][c][0]][:2]
        rec['caps'][c]={'xy':[[x,y],[x+aa['dx_px'],y+aa['dy_px']],[x+bb['dx_px'],y+bb['dy_px']]],
                        'angle':[aa['angle_v5'],aa['angle_3d'],bb['angle_3d']],
                        'rise_H':[aa['rise_v5_H'],aa['rise_3d_H'],bb['rise_3d_H']]}
    out[v]=rec
Path('out/comparison.json').write_text(json.dumps(out,indent=1))
print([(k,v['area'],v['lockcov']) for k,v in out.items()])
