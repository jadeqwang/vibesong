"""Refine the low leather and welt of both boots on a single smooth last."""
from shoe_fit import *
from shoe_measure import steps

class Last(Fit):
    def __init__(self):
        super().__init__()
        # Eight stations (heel to toe). A normal offset and a shoe-width change
        # can vary smoothly on the inside and outside of each last.
        station=np.linspace(-.085,.203,7)
        bases=[]
        for idx,side,foot,lat,t,l,mid in self.feet:
            y=self.q[idx,1];h=1-smooth(.014,.10,y);s=(l-mid)*side
            weight=np.exp(-.5*((t[:,None]-station)/.032)**2)
            weight/=weight.sum(1,keepdims=True)
            half=smooth(-.035,.035,s)
            basis=np.column_stack((weight*(1-half[:,None]),weight*half[:,None]))*h[:,None]
            # Lateral parameter modifies interior/exterior outline at low height; soles keep a continuous lower surface.
            dw=np.clip((l-mid)/.04,-1,1)*h
            bases.append((idx,lat,basis,dw))
        self.bases=bases
    def geom(self,p):
        grid=np.asarray(p).reshape(2,14)
        q=self.q.copy()
        for idx,lat,basis,dw in self.bases:
            q[idx,1]+=basis@grid[0]*.001
            q[idx]+=np.outer(dw*(basis@grid[1])*.001,lat)
        return apply(q,self.inv)
    def score(self,p):
        v=self.geom(p);loss=[]
        for i,view in enumerate(self.views):
            ref=view[-1];m=self.predict(v,i);a=self.metrics(m,ref)
            loss.append(28*(1-a[0])+12*(1-a[1])+a[2]+.34*a[3]+.18*a[4])
            if i==3:loss[-1]+=.48*sum(steps(m))
        g=np.asarray(p).reshape(2,2,7)
        return np.average(loss,weights=[1.4,.95,.85,1.12])+.045*np.mean(abs(g))+.09*np.mean(abs(np.diff(g,axis=2)))
    def solve(self):
        p=np.zeros(28);best=self.score(p)
        for step in [5,2.8,1.5,.80]:
            for k in [0,7,13,6,1,8,12,5,2,9,3,10,4,11,14,21,27,20,15,22,26,19,16,23,17,24,18,25]*2:
                win=p.copy()
                for n in [-2,-1,1,2]:
                    cand=p.copy();cand[k]+=n*step
                    if abs(cand[k])>(12 if k<14 else 8):continue
                    score=self.score(cand)
                    if score<best:best=score;win=cand
                p=win
            print(step,best,self.eval(p).round(3),p.round(2),flush=True)
            (HERE/'last.json').write_text(json.dumps(p.tolist(),indent=1))
        return p
if __name__=='__main__':
    m=Last()
    if len(sys.argv)==1:
        m.solve()
    else:
        m.export(json.loads((HERE/'last.json').read_text()),sys.argv[1],sys.argv[2] if len(sys.argv)>2 else BASE)
