import cv2,numpy as np
def collar(file):
    a=cv2.imread(str(file)).astype(int)
    cloth=(a[:,:,0]+a[:,:,2])/2-a[:,:,1]>60
    rows=np.where(cv2.dilate(cloth.astype('uint8'),np.ones((3,3),'uint8')))[0]
    return int(rows.min()) if len(rows) else len(a)
