"""Add per-frame attach points to anim_manifest.json, measured on the final strips (texel coords, top-left origin).
auto rules: tip = right-most opaque texel (pencil tip / headstock / throwing hand of an east-facing reach);
boots/hands for the front-view parachute pose = lowest / highest opaque texel in the left and right halves.
manual: MANUAL below (read off gridded zooms). usage: attach.py"""
import json
from PIL import Image
ROOT='assets/sprites/pixellab/'; mp=ROOT+'anim_manifest.json'; m=json.load(open(mp))
TIP={'jade_draw_graphite':'pencil_tip','jade_draw_rainbow':'pencil_tip','max_power_chord':'muzzle','charlie_hat_throw':'hand','jade_erase':'pencil_tip','jade_run_hairdown':'pencil_tip','jade_run_hairdown_cycle':'pencil_tip'}
MANUAL={}
exec(open('tools/sprites/pl_anims/attach_manual.py').read()) if __import__('os').path.exists('tools/sprites/pl_anims/attach_manual.py') else None
def op(im):
    px=im.load(); return [(x,y) for y in range(im.height) for x in range(im.width) if px[x,y][3]>=128]
for e in m['entries']:
    fr=[Image.open(f"{ROOT}{e['src']}/frame_{k:03d}.png").convert('RGBA') for k in range(e['frames'])]
    at={}
    if e['old_strip'] in TIP:
        pts=[]
        for f in fr:
            o=op(f); mx=max(p[0] for p in o); ys=[p[1] for p in o if p[0]==mx]; pts.append([mx,round(sum(ys)/len(ys))])
        at[TIP[e['old_strip']]]=pts
    if e['old_strip']=='charlie_parachute_carry':
        bo=[];ha=[]
        for f in fr:
            o=op(f); cx=e['anchor'][0]; L=[p for p in o if p[0]<cx-8]; R=[p for p in o if p[0]>cx+8]
            def ext(S,top):
                y=min(p[1] for p in S) if top else max(p[1] for p in S); xs=[p[0] for p in S if p[1]==y]; return [round(sum(xs)/len(xs)),y]
            bo.append([ext(L,False),ext(R,False)]); ha.append([ext(L,True),ext(R,True)])
        at['boots']=bo; at['hands']=ha
    if e['old_strip']=='charlie_hat_throw':  # frame 0 = wind-up: the cap is in his raised hand = top-most blob; hand = just under the cap
        o=op(fr[0]); ty=min(p[1] for p in o); xs=[p[0] for p in o if p[1]<=ty+2]; at['hand'][0]=[round(sum(xs)/len(xs)),ty+7]; at['cap']=[[round(sum(xs)/len(xs)),ty+3],at['hand'][1]]
    if e['old_strip'] in MANUAL: at.update(MANUAL[e['old_strip']])
    if at: e['attach']=at; print(e['old_strip'],e['dir'],json.dumps(at))
json.dump(m,open(mp,'w'),indent=1)
