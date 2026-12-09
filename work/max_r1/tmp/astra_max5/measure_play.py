"""Measure projected playing hands in the calibrated 500 x 470 drawing-pixel crop."""
import json
from pathlib import Path
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from am_review import guitar, font, bg
from xmg_rig import Rig
from xmgf_loops import loops

# Drawing landmarks identified on the approved body_guitar.png (torso crop).
# Cuff aperture centre, wrist/palm junction centre, distal fingertip candidates,
# and signed offsets of the two visible skin edges on the mid-forearm transect.
ART = {
    'Front': {
        'pick': ((52,244),(82,275),[(149,296),(144,309),(140,317),(132,327)],(-16.5,15.3)),
        'fret': ((315,240),(333,236),[(343,170),(328,191),(342,186),(323,206)],(-17.3,11.4))},
    'Three-quarter': {
        'pick': ((49,244),(87,275),[(161,297),(157,310),(152,318),(144,328)],(-16.5,15.4)),
        'fret': ((299,248),(341,235),[(350,178),(342,195),(357,194),(338,208)],(-8.0,10.9))}
}

def width_line(cuff, wrist):
    mid = (cuff + wrist) / 2
    axis = wrist - cuff
    perp = np.array([-axis[1], axis[0]]) / np.linalg.norm(axis)
    return mid, perp

def record(cuff, wrist, tip, ends):
    points = np.asarray(ends)
    return {
        'projected_hand_px': round(float(np.linalg.norm(tip - wrist)),1),
        'visible_mid_forearm_px': round(float(np.linalg.norm(points[1] - points[0])),1),
        'cuff': np.round(cuff,2).tolist(),
        'wrist': np.round(wrist,2).tolist(),
        'tip': np.round(tip,2).tolist(),
        'width_ends': np.round(points,2).tolist(),
    }

def art_measure(view, side):
    cuff, wrist, tips, bounds = ART[view][side]
    cuff,wrist,tips = np.array(cuff),np.array(wrist),np.array(tips)
    mid,perp = width_line(cuff,wrist)
    tip = tips[np.linalg.norm(tips-wrist,axis=1).argmax()]
    return record(cuff,wrist,tip, [mid+t*perp for t in bounds])

def model_measure(tag):
    base = Path('../astra_max3' if tag=='am59' else '.')
    mesh_names = ['MaxBody','MaxShirt','GuitarBoard','GuitarNeck','GuitarMetal','GuitarBody','GuitarGuard','GuitarPick']
    r = Rig(base / f'build/{tag}.glb', meshes=mesh_names)
    pose=json.loads((base / f'build/{tag}_pose.json').read_text())['pose']
    _,joints = r.fk(pose)
    mats = r.mats(pose)
    skin = r.M['MaxBody']
    xyz = {k:r.skin(k,pose,mats) for k in mesh_names}
    skin_names = np.array(r.names)[skin['J'][np.arange(len(skin['J'])),skin['W'].argmax(1)]]
    ref = Rig('../astra_max2/build/am31.glb',meshes=['MaxShirt']).M['MaxShirt']
    rings = loops(ref['P'], ref['F'])
    # Use the original distal cuff loop indices. Handfix preserves this topology.
    cuff_centres = {}
    for side in ['Left','Right']:
        arm_axis = r.pos[side+'Hand']-r.pos[side+'ForeArm']
        rim = max([l for l in rings if l['side']==side and len(l['w'])>=30],key=lambda l:l['c']@arm_axis)
        cuff_centres[side] = xyz['MaxShirt'][[ids[0] for ids in rim['idx']]].mean(0)

    # One ordered set of visible-surface rays. The first triangle identifies the exposed skin.
    # Triangles are unmodified and two-sided. This also handles the lower fretboard edge.
    mesh = trimesh.util.concatenate([trimesh.Trimesh(xyz[k],r.M[k]['F'],process=False) for k in mesh_names])
    cams=json.loads(Path('../astra_max3/audit/am59_match.json').read_text())[:2]
    out={}
    for view,cam in zip(ART,cams):
        scale=470/cam['ortho']
        a=np.deg2rad(cam['yaw'])
        horiz=np.array([np.cos(a),0,-np.sin(a)])
        z=np.array([np.sin(a),0,np.cos(a)])
        up=np.array([0,1.,0])
        def project(p):
            rel=p-cam['target']
            return np.stack([250+scale*(rel@horiz),235-scale*(rel@up)],axis=-1)
        def rays(xy):
            xy=np.atleast_2d(xy)
            origins=cam['target']+np.outer((xy[:,0]-250)/scale,horiz)+np.outer((235-xy[:,1])/scale,up)+2*z
            dirs=np.tile(-z,(len(origins),1))
            hit=np.full((len(xy),3),np.nan)
            f=np.full(len(xy),-1,int)
            pts,i,tri=mesh.ray.intersects_location(origins,dirs,multiple_hits=False)
            hit[i]=pts;f[i]=tri
            return hit,f
        out[view]={}
        for side,bone in [('pick','Right'),('fret','Left')]:
            wrist=project(joints[bone+'Hand']);cuff=project(cuff_centres[bone])
            mid,perp=width_line(cuff,wrist)
            offset=np.arange(-44,44.05,.125)
            line=mid+np.outer(offset,perp)
            _,f=rays(line)
            visible=(f>=0)&(f<len(skin['F']))
            fore_weights=(skin['W']*(skin['J']==r.bi[bone+'ForeArm'])).sum(1)
            visible[visible] &= fore_weights[skin['F'][f[visible]]].mean(1)>.5
            runs=np.flatnonzero(np.diff(np.r_[False,visible,False])).reshape(-1,2)
            # Pick the skin interval crossing the centre, or the closest visible interval
            # when the neck covers the centre of the fretting forearm.
            lo,end=min(runs,key=lambda pair:np.min(np.abs(offset[pair[0]:pair[1]])))
            # Visible distal phalanx vertices define the wrist-to-visible-fingertip extent.
            distal=np.flatnonzero(np.char.startswith(skin_names,bone+'Hand') & np.char.endswith(skin_names,'3'))
            xy=project(xyz['MaxBody'][distal])
            hit,_=rays(xy)
            visible=(np.abs((hit-xyz['MaxBody'][distal])@z) < .0006)
            assert visible.any()
            outer=np.linalg.norm(xy-wrist,axis=1)
            choice=np.where(visible,outer,-np.inf).argmax()
            res=record(cuff,wrist,xy[choice],[line[lo],line[end-1]])
            res['digit']=skin_names[distal[choice]]
            out[view][side]=res
    return out

def overlay(result, tags):
    panels={t:guitar(Path('audit')/t/'match','torso') for t in tags}
    canvas=Image.new('RGB',(len(result)*500,2*205),bg)
    for j,(view,by_side) in enumerate(ART.items()):
        for i,(name,res) in enumerate(result.items()):
            im=(panels[tags[0]][view][0] if name=='drawing' else panels[name][view][1]).copy()
            pen=ImageDraw.Draw(im)
            for v in res[view].values():
                def mark(key,colour,r=2):
                    x,y=v[key]
                    pen.ellipse((x-r,y-r,x+r,y+r),fill=colour,outline='black')
                pen.line([tuple(v['cuff']),tuple(v['wrist'])],fill='#287cdf',width=1)
                pen.line([tuple(v['wrist']),tuple(v['tip'])],fill='#a5007f',width=2)
                pen.line([tuple(p) for p in v['width_ends']],fill='#07d6c9',width=2)
                mark('cuff','#287cdf');mark('wrist','#a5007f');mark('tip','#a5007f')
            canvas.paste(im.crop((0,157,500,350)),(i*500, j*205+12))
            ImageDraw.Draw(canvas).text((i*500+4,j*205),view+' / '+name,fill='#171c23',font=font(11))
    canvas.save('audit/measure_play_landmarks.png')

if __name__=='__main__':
    tags=sys.argv[1:] or ['am59','am60']
    result={'drawing':{v:{k:art_measure(v,k) for k in ART[v]} for v in ART}}
    result.update({t:model_measure(t) for t in tags})
    Path('audit/measure_play.json').write_text(json.dumps(result,indent=2)+'\n')
    overlay(result,tags)
    for name,res in result.items():
        print(name, {v:{k:(a['projected_hand_px'],a['visible_mid_forearm_px']) for k,a in s.items()} for v,s in res.items()})
