"""Fit the lower lace rows inside the denim opening, leaving the toe box and welt intact."""
from ac4v import *
class ContactCuff(Cuff):
    @staticmethod
    def deform(parts,params):
        drop,spread,flank,back,tuck,lower,pull,dip=params
        v=Cuff.deform(parts,[drop,spread,flank,back,tuck,lower])
        boot,m,inv,q=parts[0]
        y=q[:,1];z=q[:,2]
        patch=smooth(.041,.080,y)*(1-smooth(.105,.155,z))*smooth(-.015,.058,z)
        new=apply(v[0],m)
        new[:,2]-=.001*pull*patch
        new[:,1]-=.001*dip*patch
        sel=patch>0
        v[0][sel]=apply(new[sel],inv[sel])
        return v
if __name__=='__main__':
    if len(sys.argv)>1:
        ContactCuff.build(json.loads((HERE/'contact_last.json').read_text()),sys.argv[1],sys.argv[2])
    else:
        from cuff_crossings import crossings
        c=ContactCuff()
        for p in [[15,13,1,2,9,8,13,6],[15,13,1,2,9,8,22,10],[18,16,1,2,9,8,25,10],[18,16,1,2,9,8,32,12],[14,13,1,2,9,8,24,16],[19,22,0,1,9,8,28,5],[17,18,3,2,9,8,24,18]]:
            results=[]
            for parts,vs in c.models:
                verts=c.deform(parts,p);results.append([crossings(parts,verts,vi)[1] for vi in vs])
            print(p,results,c.evaluate(p,True),flush=True)
