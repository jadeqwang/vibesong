"""Two complementary orders. Identical controls traverse the same encode/render path."""
import numpy as np, cv2, pathlib, random, json, sys
from comparison import drawing, render
tag=sys.argv[1]; out=pathlib.Path('audit/readers')/tag
out.mkdir(parents=True,exist_ok=True)
base=sys.argv[2] if len(sys.argv)>2 else 'xjb09'
rng=random.Random(12082026+(base!='xjb09')); views=['front','q34','profile','back']
first=[base,tag,base,tag];rng.shuffle(first)
truth={}
for r in range(2):
    cases=[]
    for view,key in zip(views,first):
        order=[key,tag if key==base else base][::1 if r==0 else -1]
        cases.append((view,order))
    cases.append((['q34','profile'][r],[base,base] if r==0 else [tag,tag]))
    rng.shuffle(cases)
    dest=out/('set'+str(r+1));dest.mkdir(exist_ok=True)
    for i,(v,order) in enumerate(cases,1):
        draw=drawing(v)[0]
        def cell(im):
            return im[:1010,16:432]
        rens=[render(('../collab_body/' if k=='xjb09' else '')+'audit/out/'+k+'/body',v) for k in order]
        cells=[cell(rens[0]),cell(draw),cell(rens[1])]
        canvas=np.hstack(cells)
        for j,h in enumerate(['LEFT','DRAWING','RIGHT']):
            cv2.putText(canvas,h,(j*416+12,24),0,.62,(30,30,30),1,cv2.LINE_AA)
        cv2.imwrite(str(dest/f'card{i}.png'),cv2.resize(canvas,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA))
        truth[f'{r+1}/{i}']=[v,*order]
json.dump(truth,open(out/'key.json','w'),indent=1)
