"""Report the cuff ridge prominence within 7 to 17 rows inward from the skin edge."""
import json,sys
import numpy as np
d=json.load(open(sys.argv[1]))
for name,views in d.items():
    ans=[]
    for r in views:
        l=np.array(r['L'])
        data=[l[n]-(l[n-4]+l[n+4])/2 for n in range(7,18)]
        n=int(np.argmax(data))
        ans.append((n+7,round(float(data[n]),2)))
    print(name,ans)
