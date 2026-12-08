import cv2,numpy as np,json,sys
t=sys.argv[1];shots=json.load(open('audit/poses.json'))
arr=[]
for s in shots:
    im=cv2.imread('audit/poses_'+t+'/'+s['name']+'.png')
    assert im is not None and im.shape[:2]==(1100,900)
    tile=cv2.resize(im,(360,440),interpolation=cv2.INTER_AREA)
    cv2.putText(tile,s['name'].replace('_',' '),(10,24),0,.62,(35,35,35),1,cv2.LINE_AA)
    arr.append(tile)
cv2.imwrite('audit/'+t+'_poses.jpg',np.vstack([np.hstack(arr[i:i+3]) for i in (0,3,6)]),[cv2.IMWRITE_JPEG_QUALITY,93])
