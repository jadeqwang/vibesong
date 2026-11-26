import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work'); import eng_ana as E, numpy as np
for n in sys.argv[1:]:
    t,D,sole,top,rate=E.load(n); C=E.com(D); pel=D['legs']; gnd=-1.18
    air=(sole['R']>gnd+3.2)&(sole['L']>gnd+3.2)&(t>83.5)&(t<84.6)
    for a,b in E.runs(air,int(0.08*rate)):
        g,c,r=E.fitg(t[a:b+1],C[a:b+1,1]); gp,_,rp=E.fitg(t[a:b+1],pel[a:b+1,1])
        v=np.gradient(C[:,1],1/rate); print(n,f'tight air {t[a]:.3f}-{t[b]:.3f} ({t[b]-t[a]:.3f}s) g COM {g/E.UPM:.2f} pel {gp/E.UPM:.2f} m/s2 rms {r:.2f}u apex rise {(C[a:b+1,1].max()-C[a,1])/E.UPM*100:.1f} cm')
    m=(t>83.3)&(t<85.2); dy=np.diff(pel[m,1]); i=np.where(abs(dy)>1.5)[0]; print('  pops',[(round(t[m][k],3),round(dy[k],1)) for k in i])
    E_=np.savez(f'/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work/{n}_ana.npz', t=t, C=C, pel=pel, soleR=sole['R'], soleL=sole['L'], cR=0, cL=0, ankR=D['ankleR'], ankL=D['ankleL'], gnd=gnd)
