"""Registered image measurements and pose-space checks for the final candidates."""
import json,sys,cv2,numpy as np
from pathlib import Path
from am_caps import capmask
from am_standing import registered,art,roof
from am_review import guitar,oldg
from ab_build import GLB
from xmg_rig import Rig
from xmgf_loops import loops
from xmg_place import T_of,apply
from xmg_guitar import FEAT
artseams={'front':[(120,145),(326,351)],'q34':[(489,501),(651,698)],'side':[(887,960)],'back':[(1162,1192),(1359,1390)]}
def body(st):
 sources=[('../astra_hair/build/ah10c.glb','../astra_hair/audit/ah10c/basebody','ah10c'),(f'build/{st}.glb',f'audit/{st}/basebody',st)];out={}
 for model,folder,key in sources:
  g=GLB(model)
  for v,d,im,m,reg in registered(folder):
   row=out.setdefault(v,{});sl=capmask(g,v,reg);ends=(np.where(np.diff(np.r_[0,sl[290],0].astype(int)))[0]).reshape(-1,2);widths=(ends[:,1]-ends[:,0]).tolist()
   for stage,mask in [('drawing',d),(key,m)]:
    rr=roof(mask,v,d);row[stage]=dict(span282=rr['span282'],span300=rr['span300'],slope_left_right_deg=rr['slope'],cap_widths290_px=[b-a+1 for a,b in artseams[v]] if stage=='drawing' else widths)
 return out
def playing(st,guitar_tag):
 rows={};phys={}
 for k,folder,mfile,pfile in [('ag14',oldg,'../astra_guitar/build/ag14.glb','../astra_guitar/build/ag14_pose.json'),(guitar_tag,Path('audit')/guitar_tag/'match',f'build/{guitar_tag}.glb',f'build/{guitar_tag}_pose.json')]:
  r=Rig(mfile,meshes=['MaxShirt']);d=json.load(open(pfile));q,x=r.fk(d['pose']);tg=x['LeftHandMiddle2'];eye=(x['LeftEye']+x['RightEye'])/2;vec=q['Head'].inv().apply(tg-eye);vec/=np.linalg.norm(vec)
  phys[k]=dict(gaze_pitch_yaw=d['gaze'],elbow_mm=np.round(x['RightForeArm']*1000,2).tolist(),elev_deg=d['place']['elev'],origin_height_mm=round(d['place']['C'][1]*1000,2))
  shots=json.load(open('../astra_guitar/audit/ag14_match.json'))
  base=Rig(f'build/{st}.glb',meshes=['MaxShirt']);rr=loops(base.M['MaxShirt']['P'],base.M['MaxShirt']['F'])
  rs=sorted([l for l in rr if l['side']=='Right' and len(l['w'])>=30],key=lambda l:l['c']@(base.pos['RightHand']-base.pos['RightForeArm']))
  V=r.skin('MaxShirt',d['pose']);rim=[V[[a[0] for a in l['idx']]].mean(0) for l in [rs[0],rs[-1]]]
  for i,(v,(ref,im)) in enumerate(guitar(folder,'torso').items()):
   s=shots[i];c=np.array(s['target']);ang=np.radians(s['yaw']);u=np.array([np.cos(ang),0,-np.sin(ang)]);scale=470/s['ortho'];xy=lambda P:np.stack([250+(P-c)@u*scale,235-(P-c)[...,1]*scale],-1)
   row=rows.setdefault(v,{})
   for stage,a in [('drawing',ref),(k,im)]:
    A=np.asarray(a);h,sat,val=cv2.split(cv2.cvtColor(A,cv2.COLOR_RGB2HSV));ys,xs=np.indices(h.shape)
    # For the drawn board, sample two stretches clear of the fretting fingers,
    # one over the torso and one beside the nut. For the models use the exact
    # transformed longitudinal axis of the exported fingerboard.
    if stage=='drawing':
     bands=[(241,267),(367,376)] if v=='Front' else [(245,270),(380,390)]
     mid=[]
     for lo,hi in bands:
      pts=[]
      for col in range(lo,hi+1):
       rough=(247 if v=='Front' else 256)-.51*(col-245)
       hits=np.flatnonzero((abs(ys[:,col]-rough)<19)&(sat[:,col]>60)&(val[:,col]<165)&(h[:,col]<27))
       if len(hits)>6:pts.append([col,np.median(hits)])
      mid.append(np.median(pts,axis=0))
     dx,dy=np.subtract(mid[1],mid[0]);slope=float(np.degrees(np.arctan2(-dy,dx)))
    else:
     ax=xy(apply(T_of(d['place']),np.array([[0.,0,0],[.5,0,0]])))
     dx,dy=ax[1]-ax[0];slope=float(np.degrees(np.arctan2(-dy,dx)))
    # Top of the large upper wooden horn. Use its flat colour for the art and model.
    window=(xs>=173)&(xs<=224)&(ys>=173)&(ys<251)
    hue=window&(h>8)&(h<25)&(sat>95)&(val>125)
    seg=cv2.connectedComponentsWithStats(hue.astype('uint8'));ids=seg[2][1:];component=ids[np.argmax(ids[:,4])];horn=int(component[1])
    row[stage]=dict(board_rise_deg=round(slope,2),upper_horn_top_y=horn)
    if stage==k:
     row[stage].update(pick_elbow_xy=xy(x['RightForeArm']).round(1).tolist(),pick_cuff_projected_axial_length_px=round(float(np.linalg.norm(np.diff(xy(np.array(rim)),axis=0))),1))
    else:
     row[stage].update(pick_elbow_xy=[44,211] if v=='Front' else [33,218],pick_cuff_projected_axial_length_px=30 if v=='Front' else 32)
 return rows,phys
if __name__=='__main__':
 st,g=sys.argv[1:];rows,phys=playing(st,g);result=dict(standing=body(st),playing=rows,pose=phys)
 Path('audit/am_measurements.json').write_text(json.dumps(result,indent=1));print(json.dumps(result,indent=1))
