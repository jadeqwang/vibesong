import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from font import draw_text, text_width
out=sys.argv[1]
im=load(ORIG+'north.png'); px=im.load(); M=247
# ---- pencils
for y in range(5,17):
    for x in range(96,115): px[x,y]=T
    for x in range(134,152): px[x,y]=T
dome={23:(113,136),24:(111,138),25:(109,139),26:(108,140)}
for y in range(23,33):
    a,b=dome.get(y,(107,140))
    for x in range(90,160):
        if x<a or x>b: px[x,y]=T
        elif cls(px[x,y]) not in '#k': px[x,y]=C['K']
recolor(im,(116,29,131,31),{c:C['j'] for c in 'Oor'})
recolor(im,(132,12,134,16),{c:C['K'] for c in 'Oors?'})
for x in list(range(105,113))+list(range(135,142)): px[x,17]=T
pencil(im,(103.0,4.0),(118.0,16.0),'U')          # blue = her left = image-left from behind
pencil(im,(M+1-103.0,4.0),(M+1-118.0,16.0),'P')  # pink = her right = image-right from behind
# ---- collar (white band) + headphone band across the nape + cup backs
for y in range(58,66):
    for x in range(111,137):
        if cls(px[x,y]) in 'OorsP?Ww': px[x,y]=C['W']
for x in range(111,137):
    if cls(px[x,65])!='#': px[x,65]=C['g']
    if cls(px[x,64])!='#': px[x,64]=C['w']
for y in range(59,66):
    for x in (111,112,135,136):
        if cls(px[x,y])!='#': px[x,y]=C['g']
# band: rows 54-57 over the nape
for x in range(114,134): px[x,54]=C['K']
for x in range(113,135):
    px[x,55]=C['k']; px[x,56]=C['j']; px[x,57]=C['K']
px[113,55]=px[134,55]=C['K']
px[112,56]=px[135,56]=C['K']; px[112,57]=px[135,57]=C['K']
cupb=["___####",
      "__#Okkj",
      "_#Ookjj",
      "_#Okkjj",
      "_#OkjjK",
      "_#okjjK",
      "_#okjKK",
      "_#rokKK",
      "__#####"]
art(im,103,58,cupb,mirror_axis2=M)
px[110,59]=px[M-110,59]=C['K']
px[105,67]=px[106,67]=px[M-105,67]=px[M-106,67]=C['K']
# ---- back: no stripe; big pale-blue dot + RARE EARTH
for y in range(83,92):
    for x in range(101,148):
        if cls(px[x,y]) in 'Oors?': px[x,y]=C['W']
circle(im,124.0,80.0,16,C['B'])
for (x,y) in [(129,87),(130,86),(131,85),(131,84),(128,87),(127,87)]:   # soft lower-right shade
    if px[x,y]==C['B']: px[x,y]=C['b']
tw=text_width('RARE EARTH')
draw_text(px,'RARE EARTH',124-tw//2,92,C['n'])
# ---- sleeves: remove patch remnant on the right silhouette, add orange bands
ro={87:158,88:158,89:158,90:158,91:158,92:159,93:159,94:159,95:160,96:160,97:160,98:160}
for y,ox in ro.items():
    for x in range(150,170):
        if x>ox: px[x,y]=T
        elif x==ox: px[x,y]=C['K']
        elif cls(px[x,y]) not in 'Ww' and x>=153: px[x,y]=C['W']
if px[87+0,97][3] and cls(px[88,97])=='s': px[88,97]=C['W']
def band(xs, y0):
    for x in xs:
        for y in range(y0,y0+5):
            if cls(px[x,y]) in 'Wwg' : px[x,y]=C['O']
band(range(95,99),86); band(range(88,95),87)
band(range(149,153),86); band(range(153,161),87)
for y in range(86,91): px[98,y]=C['o']; px[149,y]=C['o']
# ---- hem + cuffs white ribbed
rib(im,(102,116,146,121),classes='OorsP?Wwgd')
recolor(im,(102,116,146,116),{c:C['g'] for c in 'OorsP?WwY'}, cond=lambda x,y: cls(px[x,y])!='#')
for x in range(102,147):
    if px[x,116] in (C['W'],C['l']): px[x,116]=C['g']
rib(im,(84,141,97,145),classes='OorsP?Ww'); rib(im,(150,141,164,145),classes='OorsP?Ww')
recolor(im,(84,140,97,140),{c:C['d'] for c in 'ors?'}); recolor(im,(150,140,164,140),{c:C['d'] for c in 'ors?'})
recolor(im,(84,146,97,146),{c:C['d'] for c in 'ors?O'}); recolor(im,(150,146,164,146),{c:C['d'] for c in 'ors?O'})
im.save(out)
