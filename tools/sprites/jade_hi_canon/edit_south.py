import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
L=C
src=ORIG+'south.png'
out=sys.argv[1]
im=load(src); px=im.load(); M=247
# ---- 1 pencils: erase old upper ends
for y in range(5,16):
    for x in range(96,115): px[x,y]=T
    for x in range(133,152): px[x,y]=T
# tidy bun left/right edge outline (already black)
# lower ends: head dome
dome={21:(110,137),22:(109,138)}
for y in range(21,30):
    a,b=dome.get(y,(108,139))
    for x in range(90,158):
        if x<a or x>b: px[x,y]=T
        elif cls(px[x,y]) not in '#k': px[x,y]=C['K']
# hair-tie orange line -> dark
recolor(im,(117,19,130,21),{'o':C['j'],'O':C['j'],'r':C['j']})
recolor(im,(131,10,133,13),{c:C['K'] for c in 'Oors'})
pencil(im,(103.0,4.0),(118.0,16.0),'P')
pencil(im,(M+1-103.0,4.0),(M+1-118.0,16.0),'U')
# ---- 2 collar + headphones
# collar flaps + top arc -> white
for (x,y) in [(114,57),(115,57),(113,58),(114,58),(111,59),(112,59),(110,60),(111,60),(110,61),(111,61),(110,62),
              (132,57),(133,57),(133,58),(134,58),(135,59),(136,60),(137,60),(136,61),(137,61),(137,62),(137,63),(137,64)]:
    px[x,y]=white_from_orange(x,y,px[x,y])
recolor(im,(99,66,109,75),{c:white_from_orange for c in 'Oors?k'})
recolor(im,(138,66,148,75),{c:white_from_orange for c in 'Oors?kn'})
cup=["___#####___",
     "__#HHOOO#__",
     "_#HHOOOOo#_",
     "_#HOkkkOo#_",
     "#HOkkjjkOo#",
     "#HOkjjjjkO#",
     "#OkjjKKjkO#",
     "#OkjjKKjkO#",
     "#OkjjKKjkO#",
     "#OkjjjjjkO#",
     "#OOkjjjkOr#",
     "_#OOkkkOr#_",
     "_#rOOOOrr#_",
     "__#rrrrr#__",
     "___#####___"]
art(im,108,62,cup,mirror_axis2=M,legend=L)
# band highlight (black band, dark-grey edge)
for (x,y) in [(113,61),(113,60),(114,59),(115,58)]:
    px[x,y]=C['k']; px[M-x,y]=C['k']
# snap on her right collar flap (image-left), as in the paper art
px[106,71]=C['e']; px[106,72]=C['D']
# ---- 3 chest dot
for y in range(82,88):
    for x in range(137,145):
        if cls(px[x,y])=='w': px[x,y]=C['W']
circle(im,141.0,85.0,6,C['B'])
# ---- 4 sleeves: remove patches, add bands, patch on her LEFT (image-right)
lo={88:90,89:90,90:89,91:89,92:88,93:88,94:88,95:87,96:87,97:87,98:86,99:86,100:86,101:85}
for y,ox in lo.items():
    for x in range(80,98):
        if x<ox: px[x,y]=T
        elif x==ox: px[x,y]=C['K']
        else: px[x,y]=C['W']
ro={88:158,89:159,90:159,91:160,92:160,93:160,94:160,95:161,96:161,97:161,98:162,99:162,100:162,101:162}
for y,ox in ro.items():
    for x in range(150,170):
        if x>ox: px[x,y]=T
        elif x==ox: px[x,y]=C['K']
        else: px[x,y]=C['W']
def band(xs, y0, mirror=False):
    for x in xs:
        for y in range(y0,y0+5):
            if cls(px[x,y]) in 'Ww': px[x,y]=C['O']
band(range(94,98),88); band(range(86,94),89)
band(range(150,154),88); band(range(154,162),89)
px[97,88]=px[97,89]=px[97,90]=px[97,91]=px[97,92]=C['o']
px[150,88]=px[150,89]=px[150,90]=px[150,91]=px[150,92]=C['o']
patch=["__####__",
       "_#WWWW#_",
       "#WKKKKW#",
       "#WWWWWW#",
       "#WkKKkW#",
       "#WWWWWW#",
       "_#WWWW#_",
       "__####__"]
art(im,152,87,patch,legend=L)
recolor(im,(136,126,138,126),{'s':C['g'],'?':C['g']}); recolor(im,(150,140,151,140),{'?':C['g'],'s':C['g']})
# ---- 5 hem + cuffs white ribbed
rib(im,(101,120,109,125)); rib(im,(138,120,146,125))
recolor(im,(100,119,110,119),{'?':C['g'],'o':C['g'],'s':C['g']}); recolor(im,(137,119,147,119),{'?':C['g'],'o':C['g'],'s':C['g']})
recolor(im,(109,126,110,126),{'?':C['g']})
rib(im,(86,140,95,145),classes='OorsP?Ww'); rib(im,(152,140,161,145),classes='OorsP?Ww')
recolor(im,(86,146,95,146),{'r':C['d'],'o':C['d'],'O':C['d']}); recolor(im,(152,146,161,146),{'r':C['d'],'o':C['d'],'O':C['d']})
recolor(im,(84,139,98,139),{'?':C['g']}); recolor(im,(150,139,164,139),{'?':C['g']})
# ---- 6 chain off
keep={141:(149,151),142:(149,151),143:(149,151),144:(150,151),145:(150,151),146:(150,152),147:(150,152),148:(151,152),149:(150,151),140:(149,149),139:(149,149),138:(149,149)}
for y in range(138,150):
    a,b=keep[y]
    for x in range(139,a): px[x,y]=C['n']
    for x in range(a,b+1): px[x,y]=C['K']
im.save(out)
