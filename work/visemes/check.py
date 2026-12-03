import json,numpy as np,subprocess,re
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.io import wavfile
V=json.load(open('work/visemes/visemes_song.json'))['lines']
AL={l['id']:l for l in json.load(open('work/aligned_refined.json'))}
on=np.load('work/vocal_onsets.npy')
sr,y=wavfile.read('work/visemes/wav/line01.wav')
def seg(i,t0,t1):
    p=f'work/visemes/wav/line{i:02d}.wav'; sr,y=wavfile.read(p); return sr,y.astype(float)/32768
def shape_at(cues,t):
    s='X'
    for c in cues:
        if c['t']<=t: s=c['shape']
    return s
def opens(cues):  # onset of a closed->open transition
    o=[];prev='X'
    for c in cues:
        if prev in 'AX' and c['shape'] not in 'AX': o.append(c['t'])
        prev=c['shape']
    return np.array(o)
res={}
for l in V:
    i=l['line_id']; c=l['cues']; o=opens(c); a,b=l['t0']-.1,l['t1']+.1
    vo=on[(on>=a)&(on<=b)]
    if len(o)==0 or len(vo)==0: continue
    # per vocal onset: nearest rhubarb open onset (signed)
    d=np.array([o[np.argmin(abs(o-t))]-t for t in vo])
    # closed shapes on consonants
    cl=[]
    if l['lang']=='en':
        for w in AL[i]['words']:
            if re.match(r"\W*[mbp]",w['w'],re.I):
                cl.append(shape_at(c,w['start']+0.02) in 'AX' or shape_at(c,w['start']-0.03) in 'AX')
    res[i]=(l['lang'],len(vo),len(o),float(np.median(abs(d))),float(np.median(d)),float(np.mean(abs(d)<0.1)),cl)
    print(i,l['lang'],'vo',len(vo),'rh_open',len(o),'med|err| %.3f med %.3f within100ms %.2f'%res[i][3:6],'mbp closed',cl)
for lang in('en','zh'):
    r=[v for v in res.values() if v[0]==lang]
    print(lang,'median of med|err|',np.median([v[3] for v in r]),'mean within100',np.mean([v[5] for v in r]),
      'mbp closed',sum(sum(v[6]) for v in r),'/',sum(len(v[6]) for v in r))
# X / A share + X on pauses: X time with high stem energy
for lang in('en','zh'):
    tot=0;xt=0;xloud=0
    for l in V:
        if l['lang']!=lang: continue
        i=l['line_id']; sr,y=seg(i,0,0); t0=max(0,AL[i]['start']-0.15)
        for c,n in zip(l['cues'],l['cues'][1:]):
            d=n['t']-c['t']; tot+=d
            if c['shape']in'XA':
                xt+=d
                s=y[int((c['t']-t0)*sr):int((n['t']-t0)*sr)]
                if len(s)>0 and 20*np.log10(np.sqrt(np.mean(s**2))+1e-9)>-35: xloud+=d
    print(lang,'closed(X/A) share of time %.2f, of which loud(>-35dBFS) %.2f'%(xt/tot,xloud/max(xt,1e-9)))
col={'A':'#888','B':'#6a9','C':'#4a7','D':'#2a5','E':'#c84','F':'#c4a','G':'#48c','H':'#84c','X':'#ccc'}
for i in (4,10,11,6,21,26):
    l=[x for x in V if x['line_id']==i][0]; sr,y=seg(i,0,0); t0=max(0,AL[i]['start']-0.15)
    t=t0+np.arange(len(y))/sr
    fig,ax=plt.subplots(2,1,figsize=(11,3.2),sharex=True,gridspec_kw={'height_ratios':[3,1]})
    ax[0].plot(t,y,lw=.4,c='k'); 
    for w in AL[i]['words']: ax[0].axvline(w['start'],c='r',lw=.5,ls=':')
    for x in on[(on>=t0)&(on<=t[-1])]: ax[0].axvline(x,c='b',lw=.8)
    ax[0].set_title(f"line {i} [{l['lang']}] {l['text']}  (blue=vocal onsets, red dotted=word starts)",fontsize=8)
    cs=l['cues']
    for c,n in zip(cs,cs[1:]):
        ax[1].axvspan(c['t'],n['t'],color=col[c['shape']]); ax[1].text((c['t']+n['t'])/2,.5,c['shape'],ha='center',va='center',fontsize=7)
    ax[1].set_yticks([]); plt.tight_layout(); plt.savefig(f'work/visemes/check/line{i:02d}_{l["lang"]}.png',dpi=90); plt.close()
