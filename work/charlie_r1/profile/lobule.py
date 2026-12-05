from probe import *
D=np.load(root/'profile/ear_inner.npy')
x,y,z=v.T
w=np.exp(-.5*((abs(x)-.083)/.009)**2-.5*((y-1.447)/.008)**2-.5*((z+.008)/.013)**2)
D[:,0]-=np.sign(x)*w*.004
D[:,1]-=w*.0055
D[:,2]+=w*.0025
np.save(root/'profile/ear_lobule.npy',D)
