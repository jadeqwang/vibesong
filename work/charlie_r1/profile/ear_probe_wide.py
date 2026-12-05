from probe import *
T=d['Body/tri'];ear=d['Body/w_ears']>.1;can=[]
for s in shots[1:5]:
    name=s['name'];q=project(s,v);D,idx,b=render(q,T)
    mask=(idx>=0)&(ear[T[idx]].mean(-1)>.55)
    x,y=q[ear&(v[:,0]*side(s)>0),:2].mean(0).astype(int);x,y=x//20*20,y//20*20
    x0,y0=x-150,y-110
    print(name,x0,y0);row=[]
    for directory in [ref,root/'metric/out/o510']:
        im=cv2.imread(str(directory/(name+'.png')))
        if directory!=ref:
            cc=cv2.findContours(mask.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]
            cv2.drawContours(im,cc,-1,(200,180,0),1)
        tile=im[y0:y+130,x0:x+150].copy()
        for k in range(0,300,20):
            cv2.line(tile,(k,0),(k,239),(150,130,110),1);cv2.putText(tile,str(x0+k),(k,12),0,.28,(20,230,230),1)
            cv2.line(tile,(0,k),(299,k),(150,130,110),1);cv2.putText(tile,str(y0+k),(0,k+10),0,.28,(20,235,230),1)
        row.append(cv2.resize(tile,(450,360)))
    can.append(np.hstack(row))
cv2.imwrite(str(root/'profile/ear_grid2.jpg'),np.vstack(can))
