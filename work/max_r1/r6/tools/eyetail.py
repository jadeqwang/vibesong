"""r6 eye tail (Max lead): SRC build -> TAG on the GLB, after mbuild (+ fit_expr). Steps (env-free flags):
  globe   Astra's a1 globe: pivot to the eyeball sphere centre, flat iris plane, clean front-projected eyeball atlas, gaze re-solved per shot from the drawn limbus
  socket  socket-lining swatch (body uv .09/.95) painted lid-shadow skin so it never reads as a white triangle
  look    paint_lash hand-over (hand_mid/hand_w) instead of the tent cross-fade + profile card gate side_lo/side_hi
Writes build/TAG.glb, TAG_base.npz, TAG_shots.json, TAG_expr_shots.json, TAG_look.json (others symlinked from SRC)."""
import sys,os,json,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
os.chdir(Path(__file__).resolve().parents[2])
import numpy as np,cv2
from a_glb import Glb
import e6_geometry as G
src,tag=sys.argv[1],sys.argv[2];opts=dict(a.split('=',1) if '=' in a else (a,'1') for a in sys.argv[3:])
assert tag.startswith('r6') and tag!=src
G.SRC=src
for suf in ('_base.npz','_shots.json','_expr_shots.json','_look.json'): shutil.copy(f'build/{src}{suf}',f'build/{tag}{suf}')
for suf in ('_fit.npz','_expr.json'):
    p=Path(f'build/{tag}{suf}')
    if not p.exists() and Path(f'build/{src}{suf}').exists(): p.symlink_to(f'{src}{suf}')
b=Glb(f'build/{src}.glb')
if 'globe' in opts: G.globe(b,tag)
if 'acards' in opts:
    from a_cards import cards
    cards(b,tag,False);print('EYETAIL acards (Astra a_cards)')
if 'q34cards' in opts:
    from e6_cards import q34cards
    q34cards(b,tag)
if 'profbag' in opts:
    from e6_cards import q34cards
    q34cards(b,tag,views=('head_profile_l','head_profile_r'),K=1,remove=False,bagonly=True,front=int(opts.get('pfront',0)))
if 'profcards' in opts:
    from e6_cards import q34cards
    q34cards(b,tag,views=('head_profile_l','head_profile_r'),K=1)
if 'noclosed' in opts:
    # M4 closed-eye patches (Lash u%1 .334-.437) slide in from inside the head and show as skin blocks mid-blink; Astra's lids carry the closure instead
    prim=b.mesh('Lash')['primitives'][0];uv=b.array(prim['attributes']['TEXCOORD_0']);f=b.array(prim['indices']).reshape(-1,3);uu=(uv[f,0]%1).mean(1)
    rm=(uu>.333)&(uu<.437);prim['indices']=b.accessor(f[~rm],'SCALAR',5123);print('EYETAIL noclosed removed',int(rm.sum()))
if 'closedsnap' in opts:
    # M4 closed-eye patches: rest = 6% copy deep behind the eye (Astra's closed-card trick) so mid-blink weights keep them hidden; in place at closure ~.985
    m=b.mesh('Lash');prim=m['primitives'][0];names=m['extras']['targetNames'];uv=b.array(prim['attributes']['TEXCOORD_0']);f=b.array(prim['indices']).reshape(-1,3);uu=(uv[f,0]%1).mean(1)
    pos=b.array(prim['attributes']['POSITION']);vs=np.unique(f[(uu>.333)&(uu<.437)]);back=float(opts.get('csback',.076))
    for k in ('u_eye-left-closure','u_eye-right-closure'):
        ti=names.index(k);d=b.array(prim['targets'][ti]['POSITION']);sel=vs[np.abs(d[vs]).max(1)>1e-4]
        P1=pos[sel]+d[sel];c=P1.mean(0);P0=.06*P1+.94*c-[0,0,back];pos[sel]=P0;d[sel]=(P1-P0)*float(opts.get('csgain',1.015))
        prim['targets'][ti]['POSITION']=b.accessor(d,'VEC3',bounds=True);print('EYETAIL closedsnap',k,len(sel))
    prim['attributes']['POSITION']=b.accessor(pos,'VEC3',bounds=True)
if 'frontcollapse' in opts:
    # M4 front eye cards (u%1 < .035 and .176-.202): closure delta -> collapse toward a point 34 mm behind the card (Astra's per-view card rule), so a mid-blink never shows a torn drawn lid
    m=b.mesh('Lash');prim=m['primitives'][0];names=m['extras']['targetNames'];uv=b.array(prim['attributes']['TEXCOORD_0']);f=b.array(prim['indices']).reshape(-1,3);uu=(uv[f,0]%1).mean(1)
    pos=b.array(prim['attributes']['POSITION'])
    for k,sel_f in (('u_eye-right-closure',uu<.036),('u_eye-left-closure',(uu>.175)&(uu<.203))):
        vs=np.unique(f[sel_f]);ti=names.index(k);d=b.array(prim['targets'][ti]['POSITION'])
        hid=pos[vs].mean(0)+[0,-.002,-.034];d[vs]=hid-pos[vs];prim['targets'][ti]['POSITION']=b.accessor(d,'VEC3',bounds=True);print('EYETAIL frontcollapse',k,len(vs),'centre x mm',round(pos[vs,0].mean()*1000))
if 'lids' in opts:
    from a_lids import add_lids
    add_lids(b,tag);print('EYETAIL lids (Astra a_lids)')
if 'socket' in opts:
    q=next(v for v in b.g['images'] if 'tex_final' in v['name'] and 'etex' not in v['name'])
    tex=cv2.imdecode(np.frombuffer(b.view(q['bufferView']),np.uint8),cv2.IMREAD_COLOR);h,w=tex.shape[:2]
    col=[int(c) for c in opts['socket'].split(',')] if ',' in opts['socket'] else [96,128,170]
    tex[int(h*.95)-9:int(h*.95)+10,int(w*.09)-9:int(w*.09)+10]=col
    q['bufferView']=b.addview(cv2.imencode('.png',tex)[1].tobytes());print('EYETAIL socket swatch',col)
for ck,rk,rd in (('chip','chipr',34),('spots','spotr',14)):
  if ck in opts:
      # baked lash/shadow streaks beside the outer canthus that the front card hides only in front: dark texels -> local skin (median of the window)
      q=next(v for v in b.g['images'] if 'tex_final' in v['name'] and 'etex' not in v['name'])
      tex=cv2.imdecode(np.frombuffer(b.view(q['bufferView']),np.uint8),cv2.IMREAD_COLOR);h,w=tex.shape[:2];R=int(opts.get(rk,rd))
      for uv in opts[ck].split(';'):
          u,v=map(float,uv.split(','));x,y=int(u*w),int(v*h);win=tex[y-2*R:y+2*R,x-2*R:x+2*R].astype(np.float32)
          med=cv2.medianBlur(np.clip(win,0,255).astype('u1'),41).astype(np.float32)
          lum=win.mean(2);ml=med.mean(2);yy,xx=np.mgrid[-2*R:2*R,-2*R:2*R];rad=np.clip((R*1.0-np.hypot(xx,yy))/(R*.3),0,1)
          dev=np.clip((ml-lum-6)/10,0,1)+np.clip((np.abs(win-med).max(2)-28)/14,0,1)+(np.clip((lum-ml-5)/8,0,1) if ck=='spots' else 0)
          a=cv2.GaussianBlur(np.clip(dev,0,1),(0,0),1.5)*rad
          tex[y-2*R:y+2*R,x-2*R:x+2*R]=np.clip(win*(1-a[...,None])+med*a[...,None],0,255).astype('u1')
          print('EYETAIL',ck,u,v,'texels changed',int((a>.05).sum()))
      q['bufferView']=b.addview(cv2.imencode('.png',tex)[1].tobytes())
if 'browser' in opts:
    # Plain glTF (browser viewer) has no view gating: split Lash so the view-gated 3/4 and profile cards (kind 1, 2) sit in their own primitive whose
    # sampler clamps U; kind >= 1 then reads the atlas's last column, made transparent, so only the front decals show in a plain PBR viewer. Godot unchanged (shader offsets U itself).
    g=b.g;m=b.mesh('Lash');prim=m['primitives'][0];uv=b.array(prim['attributes']['TEXCOORD_0']);f=b.array(prim['indices']).reshape(-1,3);k=np.floor(uv[f,0].mean(1))
    gated=(k==1)|(k==2);prim['indices']=b.accessor(f[~gated],'SCALAR',5123)
    mat=dict(g['materials'][prim['material']]);mat=json.loads(json.dumps(mat));mat['name']='JadeLashPaintB'
    ti=mat['pbrMetallicRoughness']['baseColorTexture']['index'];src=g['textures'][ti]['source'];im=g['images'][src]
    atl=cv2.imdecode(np.frombuffer(b.view(im['bufferView']),np.uint8),cv2.IMREAD_UNCHANGED);atl[:,-3:,3]=0
    g['images'].append(dict(name='lash_gated',mimeType='image/png',bufferView=b.addview(cv2.imencode('.png',atl)[1].tobytes())))
    smp=dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071);g['samplers'].append(smp)
    g['textures'].append(dict(source=len(g['images'])-1,sampler=len(g['samplers'])-1));mat['pbrMetallicRoughness']['baseColorTexture']['index']=len(g['textures'])-1
    g['materials'].append(mat);p2=dict(prim);p2['indices']=b.accessor(f[gated],'SCALAR',5123);p2['material']=len(g['materials'])-1;m['primitives'].append(p2)
    print('EYETAIL browser split gated tris',int(gated.sum()),'of',len(f))
if 'openexpr' in opts:
    # the smile/sing drawings keep the neutral open eye: drop the small eye keys fit_expr adds there (they tear the lid against the rigid lid/lash cards)
    pth=f'build/{tag}_expr_shots.json';ex=json.load(open(pth))
    for sh in ex:
        if 'blink' in sh['name']: continue
        drop={k:v for k,v in sh.get('shapes',{}).items() if k.startswith('u_eye-')};sh['shapes']={k:v for k,v in sh['shapes'].items() if k not in drop}
        print('EYETAIL openexpr',sh['name'],'dropped',{k:round(v,3) for k,v in drop.items()})
    json.dump(ex,open(pth,'w'),indent=1)
look=json.load(open(f'build/{tag}_look.json'))
if 'look' in opts:
    L=look.setdefault('paintlash',{})
    L.update(hand_mid=float(opts.get('hmid',14)),hand_w=float(opts.get('hw',3)),side_lo=float(opts.get('slo',.95)),side_hi=float(opts.get('shi',.985)))
    if 'hmo' in opts:
        for m in b.g['materials']:
            if 'r6q34' in m['name']:
                # hmil/hmir: inward hand-over of the 3/4 cards, set so the 3/4 card is full exactly where the front card starts fading (no half-covered gap)
                hmi=float(opts.get('hmil' if '_l' in m['name'] else 'hmir',L['hand_mid']))
                hmo=float(opts.get('hmol' if '_l' in m['name'] else 'hmor',opts['hmo']))   # outward: 3/4 card gone just before the profile card starts (they sit in different places: no double eye)
                look[m['name']]=dict(hand_mid=hmi,hand_w=L['hand_w'],hand_mid_out=hmo)
    if 'sideh' in opts: L['side_h']=1.0
    print('EYETAIL look',L,'hmo',opts.get('hmo'))
json.dump(look,open(f'build/{tag}_look.json','w'),indent=1)
b.save(f'build/{tag}.glb');print('EYETAIL',tag,'from',src,sorted(opts))
