from measure import *
def extra(tag,folder,control):
    shots=json.loads((HERE/f'build/{tag}_views.json').read_text());out={}
    fit=stance(np.loadtxt(HERE/'build/ac9x_fit.txt'))
    newgl=HERE/f'build/{tag}.glb'
    lower=lambda p:{k:v for k,v in p.items() if not any(s in k for s in ['Arm','Hand'])}
    assert all(lower(s['pose'])==lower(shots[0]['pose']) for s in shots)
    tt=json.loads((HERE/f'build/{tag}_turn.json').read_text())
    assert all(s['pose']==tt[0]['pose'] for s in tt)
    for i in range(4):
        sh=shots[i];r=ref[i];l={}
        for name,path,ss,p in [('oc7',GLB,views[i],views[i]['pose']),('ac9',newgl,sh,sh['pose'])]:
            d=glbpose.load(str(path),meshes=['boots_work','suit04_jeans'])
            jean=d['meshes']['suit04_jeans'][0];v=jean['V']
            # Cloth landmark on centre inseam, bottommost vertex in a 12 mm band.
            ids=np.flatnonzero(abs(v[:,0])<.006);ci=ids[np.argmin(v[ids,1])]
            posed=glbpose.posed(d,p)
            j=next(v for n,_,v,f in posed if n=='suit04_jeans')
            pp=glbpose.joint_pos(d,p);foots=next(v for n,_,v,f in posed if n=='boots_work')
            l[name]=dict(seam=proj(j[ci],ss).round(1).tolist(),seam_v=ci.item(),ankles=[pp[s+'Foot'].round(5).tolist() for s in sides],
                knees=[round(float(bend(pp,s)),2) for s in sides],ground=[round(float(foots[d['meshes']['boots_work'][0]['V'][:,0]*z>0,1].min()),7) for z in [-1,1]])
        B=data['meshes']['boots_work'][0]
        for nm,p,c in [('oc7_bind_oc7_cam',{},views[i]),('orig_length_common_oc7_cam',fit,views[i]),('orig_length_common_ac9_cam',fit,sh)]:
            pts=next(v for n,_,v,f in glbpose.posed(data,p) if n=='boots_work')
            l[nm]=round(float(proj(pts,c)[:,1].max()),1)
        old=C7/'body/r_oc75';base=HERE/control;new=HERE/folder
        # Per-view topmost silhouette of the shirt, including both participants.
        oldm=loadmask(old,i);newm=loadmask(new,i)
        # Locate true collar; ID speckles on the face above row 210 are filtered in class_id().
        y0=min(np.where(oldm==2)[0].min(),np.where(newm==2)[0].min())
        l['collar_row']=int(y0);l['pixels']={}
        for suff in ['','id_']:
            images=[cv2.imread(str(k/f'{suff}xcc_body_p{i}.png')) for k in [old,base,new]]
            changed=lambda a,b:int((a[:y0]!=b[:y0]).any(2).sum())
            l['pixels'][suff or 'beauty']=[changed(images[0],images[2]),changed(images[1],images[2])]
        out[NAMES[i]]=l
    (HERE/f'build/{tag}_audit.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':extra(*sys.argv[1:])
