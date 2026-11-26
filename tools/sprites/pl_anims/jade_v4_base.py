"""Jade v4 base (88 px): canon pixel fixes on the Jade v2a rotations (S/E/W/N).
Canon (memory jade-character-rules): two yellow pencils through the bun, BOTH eraser caps UP (pink = her right, blue = her
left), no lower ends / tips showing; headphones AROUND THE NECK (dark cups, orange rims); pale-blue chest dot (her left);
round b/w patch on her LEFT arm band. usage: jade_v4_base.py <v2a rotations dir> <out dir>"""
import sys, os, shutil
from PIL import Image
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
T=(0,0,0,0); K=(12,10,14,255); Y=(246,186,36,255); FER=(206,212,224,255); PINK=(236,84,140,255); BLUE=(92,150,230,255)
O=(238,98,26,255); C=(30,28,36,255); DOT=(160,202,242,255); W=(240,244,245,255)
def setp(px,pts,c):
    for x,y in pts: px[x,y]=c
def region(px,x0,y0,x1,y1,c,only_opaque=False):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if only_opaque and px[x,y][3]<128: continue
            px[x,y]=c
def ring5(px,cx,cy):  # 5x5 round cup, orange rim, dark centre
    for dy in (-2,2):
        for dx in (-1,0,1): px[cx+dx,cy+dy]=O
    for dy in (-1,0,1):
        px[cx-2,cy+dy]=O; px[cx+2,cy+dy]=O
        for dx in (-1,0,1): px[cx+dx,cy+dy]=C
def patch3(px,x,y):
    region(px,x,y,x+2,y+2,W); px[x+1,y+1]=(20,20,24,255)

def south(px):
    region(px,35,2,39,5,T); region(px,40,3,41,5,K,True); region(px,52,2,57,5,T); region(px,50,3,51,5,K,True)
    region(px,33,8,37,11,T); region(px,38,9,38,10,K); region(px,54,8,57,11,T); px[53,8]=T; region(px,52,8,53,11,K,True); px[53,8]=T
    setp(px,[(40,3),(39,3),(39,2),(38,2)],Y); setp(px,[(38,1),(37,1)],FER); setp(px,[(37,0),(36,0),(36,1)],PINK)
    setp(px,[(49,3),(50,3),(50,2),(51,2)],Y); setp(px,[(51,1),(52,1)],FER); setp(px,[(52,0),(53,0),(53,1)],BLUE)
    for x0 in (38,50):
        setp(px,[(x0+1,25),(x0+2,25),(x0+1,29),(x0+2,29)],O)
        for y in (26,27,28): px[x0,y]=O; px[x0+3,y]=O; px[x0+1,y]=C; px[x0+2,y]=C
    region(px,53,30,54,31,DOT)
    setp(px,[(56,32),(56,33)],W); patch3(px,57,33)
def east(px):
    setp(px,[(40,2),(41,2),(41,3),(41,4),(41,5)],T); region(px,39,3,39,5,K); region(px,39,6,40,7,K)
    setp(px,[(39,10),(39,11),(40,10),(40,11),(39,12),(38,12),(39,13),(39,14)],K)
    for y,xm in ((13,35),(14,36),(15,37),(16,37),(17,38),(18,38),(19,38)): region(px,28,y,xm,y,T)
    setp(px,[(36,13),(37,13),(38,13),(37,14),(38,14),(38,15),(38,16)],K)
    setp(px,[(37,2),(36,2)],Y); px[36,1]=FER; setp(px,[(35,0),(36,0)],BLUE)
    setp(px,[(39,2),(40,2)],Y); px[40,1]=FER; setp(px,[(40,0),(41,0)],PINK)
    ring5(px,45,26); setp(px,[(41,23),(42,24)],C)
def west(px):
    setp(px,[(46,2),(47,2),(45,3),(46,3),(47,3)],T); region(px,46,4,47,5,K); setp(px,[(50,4),(49,5),(50,5),(48,6),(49,6),(47,7),(48,7),(49,11),(49,12),(50,12)],K)
    region(px,49,13,51,13,K); region(px,52,13,60,13,T); region(px,49,14,50,14,K); region(px,51,14,60,14,T); px[49,15]=K; region(px,50,15,60,19,T)
    setp(px,[(48,2),(47,2)],Y); px[47,1]=FER; setp(px,[(46,0),(47,0)],PINK)
    setp(px,[(50,2),(51,2)],Y); px[51,1]=FER; setp(px,[(51,0),(52,0)],BLUE)
    ring5(px,42,26); setp(px,[(45,24),(46,23)],C)
    region(px,40,30,41,31,DOT); patch3(px,47,35)
def north(px):
    region(px,28,0,38,5,T); region(px,50,0,60,5,T); region(px,49,4,49,5,K)
    region(px,28,8,35,11,T); setp(px,[(36,8),(37,8),(50,8),(51,8)],T); px[38,8]=K; region(px,36,9,37,9,K); region(px,49,9,51,9,K); region(px,50,10,51,10,K); region(px,52,8,60,11,T)
    region(px,43,11,44,18,K)
    setp(px,[(39,3),(38,3),(38,2),(37,2)],Y); setp(px,[(37,1),(36,1)],FER); setp(px,[(36,0),(35,0),(35,1)],BLUE)
    setp(px,[(48,3),(49,3),(49,2),(50,2)],Y); setp(px,[(50,1),(51,1)],FER); setp(px,[(51,0),(52,0),(52,1)],PINK)
    region(px,40,23,47,23,C); region(px,38,22,39,24,O); px[39,23]=C; region(px,48,22,49,24,O); px[48,23]=C
F={'south':south,'east':east,'west':west,'north':north}
for d in ['south','south-east','east','north-east','north','north-west','west','south-west']:
    im=Image.open(f'{src}/{d}.png').convert('RGBA')
    if d in F: F[d](im.load())
    im.save(f'{out}/{d}.png')
