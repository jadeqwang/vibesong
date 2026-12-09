"""v5 painting with the 3D hair silhouette (cyan), knot (region 4, magenta) and pencils (yellow lines cap->tip) outlined.
usage: overlay.py HAIR.npz OUT.jpg [PENS.json]"""
import sys,json; sys.path.insert(0,'.'); from lib3d import *
h=np.load(sys.argv[1]); pj=json.load(open(sys.argv[3])) if len(sys.argv)>3 else None
g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
rf=h['region'][h['F'][:,0]]; tiles=[]
for v in VIEWS:
    lab=raster([(BV,BF,1),(h['V'],h['F'][rf!=4],2),(h['V'],h['F'][rf==4],3)],v); im=cv2.imread(f'{V5}/{v}.png')
    for l,col in [(2,(255,255,0)),(3,(255,0,255))]:
        m=(lab==l) if l==3 else (lab>=2)
        cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,col,2)
    if pj:
        c=cams.cam(v)
        for k,col in [('pink',(180,105,255)),('blue',(255,150,0))]:
            a=c.project(np.array(pj[k]['cap']))[0][0]; b=c.project(np.array(pj[k]['tip']))[0][0]; cv2.line(im,tuple(a.astype(int)),tuple(b.astype(int)),col,3)
    cv2.putText(im,v,(20,60),0,1.5,(0,0,0),3); tiles.append(im[100:820,100:924])
tiles.append(np.full_like(tiles[0],255)); im=np.vstack([np.hstack(tiles[i:i+4]) for i in (0,4)])
cv2.imwrite(sys.argv[2],cv2.resize(im,None,fx=.45,fy=.45))
