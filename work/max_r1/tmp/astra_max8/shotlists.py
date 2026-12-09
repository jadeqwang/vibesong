from pathlib import Path
import json
from regions import VIEWS
def write(name,shots):Path('audit/'+name+'.json').write_text(json.dumps(shots,indent=1))
shots=json.load(open('../collab_clothes/neck_fable/audit/scored_xmn20.json'))
write('detail2',[dict(s,res=[2048,2048]) for s in shots if s['name'][5:] in VIEWS])
write('blinktest',[dict(shots[0],name=f'close_{int(k*100):03}',shapes={'u_eye-left-closure':k,'u_eye-right-closure':k}) for k in (0,.25,.5,.75,1)])
