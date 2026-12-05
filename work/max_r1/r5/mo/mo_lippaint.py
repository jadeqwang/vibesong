# r5/mo/mo_lippaint.py TAG : (MO_TEX step, before apply_fit) paints a depth ramp strip into an UNUSED texel box of build/TAG_tex_final.png (uv u .220-.260, v .160-.190;
# free in n9's UV layout, nobody else's island) : lip tone (t=0, at the closed-lip contact) -> dark mouth red (t=1). r5/mo/mo_mouth.py lipuv=1 maps the inner-lip roll polys
# (frozen build/mo_lipin.npz: hidden in every closed pose, shown in open poses) onto it by depth. (Painting their own texels leaked: the spherical UV shares them with outer skin.)
# env MO_LIP='r,g,b' MO_LIPDK='r,g,b' (sRGB)
import sys, os, cv2, numpy as np
W='/home/jade/Documents/vibesong/work/max_r1'; T=sys.argv[1]; p=f'{W}/build/{T}_tex_final.png'; im=cv2.imread(p); H,Wd=im.shape[:2]
lip=np.array([float(x) for x in os.environ.get('MO_LIP','196,124,108').split(',')])[::-1]; dk=np.array([float(x) for x in os.environ.get('MO_LIPDK','90,32,30').split(',')])[::-1]
x0,x1=int(0.220*Wd),int(0.260*Wd); y0,y1=int((1-0.190)*H),int((1-0.160)*H)
U0,U1=0.225,0.255
for x in range(x0,x1):
    t=np.clip((x/Wd-U0)/(U1-U0),0,1); s=t*t*(3-2*t); im[y0:y1,x]=lip+(dk-lip)*s
cv2.imwrite(p,im); print('MO lipstrip lip',lip[::-1],'dark',dk[::-1])
