"""Select the native back portrait and two body-camera crops for the rear-curl comparison."""
from pathlib import Path
import json,sys
t=sys.argv[1];items=[]
for i,c in [(2,[126,213,83,206]),(3,[126,219,121,270])]:
    items.append(dict(tag=t,source='r_'+t,view=i,crop=c,width=332))
items.append(dict(tag=t,name='head_back.png',base='tmp/rear_oc02',source='tmp/rear_'+t,view=3,
    ref_file='../../../../assets/concepts/charlie_turn_r1/head_back.png',crop=[310,627,202,824],width=420))
Path(t+'_spec.json').write_text(json.dumps(items,indent=1)+'\n')
