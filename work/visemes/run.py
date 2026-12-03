import json,subprocess,re,os,sys
from concurrent.futures import ThreadPoolExecutor
R='/home/jade/opt/rhubarb-lip-sync/rhubarb'; V='work/visemes'
L=json.load(open('work/aligned_refined.json'))
def singer(l):
    if l['kind']=='chant' or l['id'] in (12,32): return 'gang' if l['kind']=='chant' else 'jade+gang'
    return 'jade'
def job(l):
    i=l['id']; t0=max(0,l['start']-0.15); t1=l['end']+0.15
    w=f'{V}/wav/line{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{t0:.3f}','-to',f'{t1:.3f}','-i','work/demucs/htdemucs_ft/song/vocals.wav','-ac','1','-ar','16000','-c:a','pcm_s16le',w],check=True)
    o=f'{V}/out/line{i:02d}.json'
    cmd=[R,'-f','json','--extendedShapes','GHX','-o',o,'-q']
    if l['lang']=='en':
        d=f'{V}/dlg/line{i:02d}.txt'; open(d,'w').write(re.sub(r'[()]','',l['align_text']))
        cmd+=['-r','pocketSphinx','-d',d]
    else: cmd+=['-r','phonetic']
    cmd.append(w)
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode: print('FAIL',i,p.stderr[-300:]); return None
    c=json.load(open(o))['mouthCues']
    return dict(line_id=i,t0=l['start'],t1=l['end'],lang=l['lang'],singer=singer(l),text=l['text'],kind=l['kind'],
        cues=[dict(t=round(x['start']+t0,3),shape=x['value']) for x in c]+[dict(t=round(c[-1]['end']+t0,3),shape='X')])
with ThreadPoolExecutor(6) as ex: r=[x for x in ex.map(job,L) if x]
json.dump(dict(source='work/demucs/htdemucs_ft/song/vocals.wav',rhubarb='1.14.0',lines=r),open(f'{V}/visemes_song.json','w'),ensure_ascii=False,indent=1)
print(len(r),sum(x['lang']=='en' for x in r),sum(x['lang']=='zh' for x in r))
