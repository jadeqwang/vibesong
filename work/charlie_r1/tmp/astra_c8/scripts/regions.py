"""Classify every nonzero change in the canonical union mask at native resolution."""
import json,sys
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_fill_holes
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parents[1]/'metric'))
from detect import detect

regions=['hairline','temple_sideburn','ear','jaw','nape','cap_skin_only','other_interior','eye','brow','nose','mouth']
# Native-image ear centres and lower earlobe rows, measured on the baseline.
# They subdivide hair-positive pixels only. They never decide eligibility.
ears={
'head_front':([(315,447),(698,447)],503),'head_front_blink':([(317,467),(700,466)],512),
'head_front_smile':([(317,448),(697,445)],497),'head_front_sing':([(300,446),(722,448)],510),
'head_high_front':([(343,493),(708,490)],525),'zz_neutral_blink':([(315,465),(703,461)],511),
'head_q34_l':([(684,455)],500),'head_q34_low':([(690,459)],517),'head_q34_high':([(718,453)],501),
'head_q34_sing':([(675,467)],520),'head_q34_smile':([(679,451)],505),'head_q34_r':([(344,453)],501),
'head_profile_l':([(528,442)],496),'head_profile_r':([(514,432)],495)}
colors=[(81,197,226),(175,127,235),(250,177,67),(90,190,145),(231,127,165),
        (250,75,38),(247,47,70),(247,47,70),(247,47,70),(247,47,70),(247,47,70)]
features={
'eye':[[33,160,159,158,133,153,145,144],[362,385,386,387,263,373,374,380]],
'brow':[[46,53,52,65,55,70,63,105,66,107],[276,283,282,295,285,300,293,334,296,336]],
'nose':[[168,197,5,4,2,98,97,326,327,294,64]],
'mouth':[[61,40,37,0,267,270,291,321,314,17,84,91]]}
def mask(im):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    skin=((lab[...,1]>137)&(lab[...,0]>90)&(lab[...,2]>140)).astype('uint8')
    skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    _,lab,stats,_=cv2.connectedComponentsWithStats(skin)
    return binary_fill_holes(cv2.morphologyEx((lab==1+stats[1:,4].argmax()).astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)))
def read(t,k):return cv2.imread(f'metric/out/{t}/{k}.png')
def haircap(im):
    b,g,r=im.astype(int).transpose(2,0,1)
    return (np.minimum(b,g)-r>18),(np.minimum(b,r)-g>18)
def improve_lm(im,k):
    p=Path('tmp')/(k+'_base_mp.npy')
    if p.exists():return np.load(p)
    lm=detect(im)
    if lm is None:raise ValueError('No model landmarks for '+k)
    np.save(p,lm);return lm
def runs(m):
    y,x=np.nonzero(m);g=np.flatnonzero((np.diff(y)!=0)|(np.diff(x)!=1))+1
    return [[int(y[a]),int(x[a]),int(x[b-1])] for a,b in zip(np.r_[0,g],np.r_[g,len(y)]) if b>a]
def audit(tag,material):
    stats=json.load(open(f'metric/out/{tag}/faceproof.json'))
    counts={};coords={};tiles=[];all_features={};feature_runs={}
    out=Path('view')/(tag+'_regions');out.mkdir(parents=True,exist_ok=True)
    for k,r in stats.items():
        base=read('oc5u',k);new=read(tag,k)
        delta=(base!=new).any(2);delta[r['collar_row']:]=False
        face=mask(base)|mask(new);changed=delta & face
        assert changed.sum()==r['changed_in_face']
        h0,c0=haircap(read('ac8_control_hairid',k));h1,c1=haircap(read(material+'_hairid',k))
        # Two-pixel halo permits antialiasing at a material boundary. A
        # cap/skin-only sample stays distinct from the permitted hair edge.
        def near(m):return cv2.dilate(m.astype('uint8'),np.ones((5,5),np.uint8))>0
        hair=near(h0|h1);cap=near(c0|c1)
        labels=np.full(face.shape,regions.index('other_interior'),np.uint8)
        labels[cap]=regions.index('cap_skin_only')
        yy,xx=np.indices(face.shape);cs,lobe=ears[k]
        eye_y=np.mean([c[1] for c in cs])-43
        skin_region=np.zeros_like(labels)
        skin_region[yy>=eye_y-65]=1
        for x,y in cs:
            skin_region[((xx-x)/58)**2+((yy-y)/61)**2<=1]=2
        skin_region[yy>lobe]=3
        skin_region[yy>lobe+52]=4
        labels[hair]=skin_region[hair]
        lm=improve_lm(base,k)
        guard=np.zeros_like(labels)
        # Single visible eye in the profiles. FaceLandmarker extrapolates the
        # hidden half and places the near brow on the eyelid. Use traced native
        # polygons for the visible brow and eye incl. upper-lid crease.
        profiles={
            'head_profile_l':{
              'brow':[(281,342),(288,333),(308,326),(334,326),(354,330),(380,343),(401,355),(397,361),(365,354),(337,350),(315,351),(287,357),(281,352)],
              'eye':[(317,379),(322,367),(335,360),(351,363),(373,377),(390,397),(393,407),(372,423),(343,429),(329,413),(319,395)]},
            'head_profile_r':{
              'brow':[(640,360),(654,345),(677,335),(706,327),(738,326),(757,330),(778,335),(779,352),(752,353),(726,350),(704,349),(672,355),(643,366)],
              'eye':[(661,387),(680,374),(704,365),(729,363),(740,370),(744,386),(740,408),(727,424),(702,426),(675,414),(657,399)]}}
        for part,polygons in features.items():
            fm=np.zeros_like(labels)
            if part in profiles.get(k,{}):
                cv2.fillPoly(fm,[np.array(profiles[k][part],np.int32)],1)
            else:
                for pts in polygons:
                    cv2.fillConvexPoly(fm,cv2.convexHull(np.rint(lm[pts,:2]).astype(np.int32)),1)
            fm=cv2.dilate(fm,np.ones((5,5),np.uint8)).astype(bool)
            labels[fm]=regions.index(part);guard[fm]=regions.index(part)+1
        all_features[k]={};feature_runs[k]={}
        for z in features:
            raw=delta&(guard==regions.index(z)+1)
            all_features[k][z]=int(raw.sum())
            if raw.any():feature_runs[k][z]=runs(raw)
        counts[k]={};coords[k]={}
        im=new[:,:,::-1].copy()
        tiny=cv2.resize(im,(290,290))
        code=np.zeros_like(labels)
        for z,name in enumerate(regions):
            m=changed&(labels==z);code[m]=z+1
            counts[k][name]=int(m.sum())
            if m.any():
                coords[k][name]=runs(m)
                im[m]=colors[z]
                dots=cv2.dilate(m.astype(np.uint8),np.ones((7,7),np.uint8))
                tiny[cv2.resize(dots,(290,290),interpolation=cv2.INTER_AREA)>0]=colors[z]
        assert sum(counts[k].values())==int(changed.sum())
        cv2.imwrite(str(out/(k+'_ids.png')),code)
        Image.fromarray(im).save(out/(k+'_overlay.png'))
        tile=Image.new('RGB',(300,327),'white');tile.paste(Image.fromarray(tiny),(5,27))
        ImageDraw.Draw(tile).text((8,5),k.replace('head_','').replace('_',' '),fill='#1b3232',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15));tiles.append(tile)
    Path(f'{tag}_features_unmasked.json').write_text(json.dumps(dict(counts=all_features,runs=feature_runs),separators=(',',':'))+'\n')
    Path(f'{tag}_regions.json').write_text(json.dumps(counts,indent=1)+'\n')
    Path(f'{tag}_pixel_runs.json').write_text(json.dumps(dict(format='zero-based [y,x_start,x_end] inclusive',views=coords),separators=(',',':'))+'\n')
    page=Image.new('RGB',(7*300,2*327+100),'white');draw=ImageDraw.Draw(page)
    draw.text((12,8),'Changed pixels in the face mask   /   '+tag,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25),fill='#263a3a')
    for i,(name,col) in enumerate(zip(regions[:7],colors)):
        x=14+i*250
        draw.rectangle((x,58,x+17,75),fill=col)
        draw.text((x+23,55),('interior / features' if name=='other_interior' else name.replace('_',' ')),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17),fill='#253333')
    for i,tile in enumerate(tiles):page.paste(tile,(i%7*300,98+i//7*327))
    page.save('view/'+tag+'_face_overlay.png')
    print(tag,{name:sum(r[name] for r in counts.values()) for name in regions})
if __name__=='__main__':audit(*sys.argv[1:3])
