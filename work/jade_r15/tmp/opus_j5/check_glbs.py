import sys,hashlib,json,numpy as np
sys.path.insert(0,'tools')
from jbglb import GLB
def check(path):
    g=GLB(path); J=g.J; active=set()
    def visit(i):
        n=J['nodes'][i]
        if 'mesh' in n:active.add(n['mesh'])
        for c in n.get('children',[]):visit(c)
    for i in J['scenes'][J.get('scene',0)]['nodes']:visit(i)
    result={}
    for i in sorted(active):
        m=J['meshes'][i]; cnt=0
        for p in m['primitives']:
            a=p['attributes'];v=g.get(a['POSITION']);ix=g.get(p['indices'])
            assert np.isfinite(v).all() and ix.min()>=0 and ix.max()<len(v)
            for k in ['NORMAL','TEXCOORD_0','WEIGHTS_0']:
                if k in a:assert np.isfinite(g.get(a[k])).all()
            if m['name'].endswith('2') or m['name'] in ('JadeHeadphones','JadeJacketTrim','JadeShoeSole'):
                w=g.get(a['WEIGHTS_0']);assert max(abs(w.sum(1)-1))<1e-4
            cnt+=len(ix)//3
        result[m['name']]=cnt
    return dict(sha256=hashlib.sha256(open(path,'rb').read()).hexdigest(),active_triangles=result,embedded_images=len(J['images']))
json.dump({k:check('build/'+k+'.glb') for k in [sys.argv[2] if len(sys.argv)>2 else 'aj_bare',sys.argv[1]]},open('audit/'+sys.argv[1]+'_glbs.json','w'),indent=1)
