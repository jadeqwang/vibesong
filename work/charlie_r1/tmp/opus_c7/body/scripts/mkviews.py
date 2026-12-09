"""mkviews.py OUT_views.json fit.json [fit.json..] : apply leg-fit u to oc5u views (all shots of view i)"""
import sys,json
sys.path.insert(0,__import__('os').path.dirname(__file__))
from legfit import newpose,views
import numpy as np
for fp in sys.argv[2:]:
    for i,r in json.load(open(fp)).items():
        for s in views:
            if s['name'][-1]==str(i):s['pose']=newpose(s['pose'],np.array(r['u']))
json.dump(views,open(sys.argv[1],'w'),indent=1)
