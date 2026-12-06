# r6/x/sheet.py OUT TAG... : ear crops (drawing | tags) for profiles, 3/4 and front -> r6/x/OUT.jpg
import sys,cv2,numpy as np
W='/home/jade/Documents/vibesong/work/max_r1/'; R=W+'../../assets/concepts/max_turn_r1/'
out=sys.argv[1]; tags=sys.argv[2:]
CR={'head_profile_l':(300,470,260),'head_profile_r':(300,300,260),'head_q34_l':(330,620,220),'head_q34_r':(330,200,220),'head_front':(350,200,180),'head_front2':(350,640,180)}
rows=[]
for v,(y,x,s) in CR.items():
    vv=v.rstrip('2'); ims=[cv2.imread(R+vv+'.png')]+[cv2.imread(W+f'metric/out/{t}/{vv}.png') for t in tags]
    row=[]
    for im,lab in zip(ims,['ref']+tags):
        c=cv2.resize(im[y:y+s,x:x+s],(300,300)); cv2.putText(c,f'{vv[5:]} {lab}',(4,14),0,.45,(0,0,255),1); row.append(c)
    rows.append(np.hstack(row))
cv2.imwrite(W+'r6/x/'+out+'.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88]); print('SHEET',W+'r6/x/'+out+'.jpg')
