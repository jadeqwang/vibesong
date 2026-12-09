import json
from pathlib import Path
import copy
src=Path('../opus_c3/build')
shots=json.load(open(src/'oc02_render.json'))+json.load(open(src/'oc02_render_expr.json'))
Path('build/ac8_portraits.json').write_text(json.dumps(shots))
diag={n:{'_shader':'ac8_hair_id'} for n in ['Charlie_Ringlets','Charlie_Crown','Charlie_Scalp','JadeEyePaint_CharlieCurlVolume_R','JadeEyePaint_CharlieNape']}
diag['Charlie_Twill']={'_shader':'ac8_cap_id'}
look=json.load(open('ac_look.json'))
for k,v in diag.items():look.setdefault(k,{}).update(v)
Path('build/ac8_material_look.json').write_text(json.dumps(look))
