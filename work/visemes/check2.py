import json,numpy as np
from scipy.io import wavfile
V=json.load(open('work/visemes/visemes_song.json'))['lines']
AL={l['id']:l for l in json.load(open('work/aligned_refined.json'))}
on=np.load('work/vocal_onsets.npy')
for lang in('en','zh'):
    E=[];tot=0;xt=0;xl=0;n=0
    for l in V:
        if l['lang']!=lang: continue
        i=l['line_id'];c=[x['t'] for x in l['cues']]
        vo=on[(on>=l['t0'])&(on<=l['t1'])]
        E+= [min(abs(np.array(c)-t)) for t in vo]; n+=len(l['cues'])
        sr,y=wavfile.read(f'work/visemes/wav/line{i:02d}.wav');y=y/32768.;t0=max(0,AL[i]['start']-.15)
        hop=int(.02*sr);rms=np.array([np.sqrt(np.mean(y[k:k+hop]**2)) for k in range(0,len(y)-hop,hop)]);ref=np.percentile(rms,90)
        for a,b in zip(l['cues'],l['cues'][1:]):
            d=b['t']-a['t'];tot+=d
            if a['shape'] in 'XA':
                xt+=d;s=rms[int((a['t']-t0)/.02):int((b['t']-t0)/.02)+1]
                if len(s) and 20*np.log10(s.mean()/ref)>-12: xl+=d
    E=np.array(E);print(lang,'vocal onsets',len(E),'nearest-cue err median %.3f p75 %.3f within60ms %.2f within120ms %.2f'%(np.median(E),np.percentile(E,75),(E<.06).mean(),(E<.12).mean()),'cues/s %.1f'%(n/tot),'closed share %.2f, closed while loud(>-12dB re p90) %.2f'%(xt/tot,xl/xt))
