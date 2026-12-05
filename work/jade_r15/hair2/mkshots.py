import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
out=[dict(SH['head_front'],name='zz_settle')]+[SH[v] for v in V5]
for r,(c,vs) in REG.items():
    for v in vs: out.append(dict(SH[v],name=f'{r}_{v}',target=[float(x) for x in c],ortho=SH[v]['ortho']/ZOOM))
json.dump(out,open(H2+'/shots.json','w'),indent=1); print(len(out),'shots')
