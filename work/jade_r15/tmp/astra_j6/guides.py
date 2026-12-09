"""Add drawing toe and heel registration marks to all three panels, same pixel positions."""
from panels import *
import json
import sys
spec={'front':(88,352),'q34':(74,348),'profile':(101,298),'back':(81,353)}
name='placement';keys=json.load(open('readers/'+name+'_key.json'))
for card,k in keys.items():
    path=Path('readers')/name/(card+'.png');im=cv2.imread(str(path));w=im.shape[1]//3
    for j in range(3):
        for x in spec[k['view']]:
            xp=j*w+4+x-35
            for y in range(30,im.shape[0]-3,10):
                cv2.line(im,(xp,y),(xp,y+3),(185,140,90),1)
    cv2.imwrite(str(path),im)
