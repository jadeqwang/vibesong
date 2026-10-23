import numpy as np, re, scipy.io.wavfile as wf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EV=[("I",143.41,"max"),("just",143.83,"max"),("ask",144.28,"max"),("m",144.535,"min"),("my",144.70,"max"),("s",144.91,"low"),("elf",145.14,"max"),("f",145.31,"min"),("what",145.46,"max"),("it",145.70,"max"),("is",145.96,"max")]
src=open("tools/cutscenes/pb_tmplsync.py").read(); SEG=eval(re.search(r"SEG = (\{.*?\})\[card\]",src,re.S).group(1))["06"]
sr,x=wf.read("work/demucs/htdemucs_ft/song/vocals.wav"); x=x.astype(float); x=x.mean(1) if x.ndim>1 else x
A,B=143.25,146.25; ts=np.arange(A,B,.01); rms=np.array([np.sqrt((x[int(t*sr):int(t*sr)+int(.03*sr)]**2).mean()) for t in ts]); rms=20*np.log10(rms/32768+1e-9); env=np.clip((rms+50)/30,0,1)
rows=[("v4.7 card (live in v4.7)","slot47"),("B3 at +0.34 s (best constant for the vowels)","slot034"),("B3 at +0.933 s (live now, 'fit' on the m)","slotfit")]
fig,ax=plt.subplots(3,1,figsize=(15,9),sharex=True)
for a,(title,n) in zip(ax,rows):
    t,g,w=np.load(f"media/cutscenes/_work/v48/sync06/{n}.npy"); ok=~np.isnan(g); g=np.interp(t,t[ok],g[ok]); g=g/g.max(); st=143.40+t
    a.fill_between(ts,0,env,color="#ddd",label="vocal loudness")
    for s,e,v in SEG: a.plot([s,e],[v,v],color="tab:orange",lw=3,alpha=.7)
    a.plot(st,g,color="tab:blue",lw=1.6,marker=".",ms=4,label="mouth opening (lip gap)")
    for name,s,k in EV:
        m=(st>=s-.2)&(st<=s+.2); idx=np.where(m)[0]; j=idx[np.argmax(g[idx])] if k=="max" else idx[np.argmin(g[idx])]; r=(st[j]-s)*30
        col="tab:green" if abs(r)<=1.5 and (k!="min" or g[j]<.1) else ("tab:red" if abs(r)>=3.5 or (k=="min" and g[j]>=.1) else "tab:olive")
        a.axvline(s,color="k",lw=.6,alpha=.4); a.plot([st[j]],[g[j]],"o",color=col,ms=7)
        lab=f"{name}\n{r:+.0f}f" + ("" if k!="min" or g[j]<.1 else "\nno close")
        a.text(s,1.07,lab,ha="center",va="bottom",fontsize=8,color=col)
    a.set_ylim(0,1.45); a.set_title(title,loc="left",fontsize=11); a.grid(alpha=.2)
ax[0].legend(loc="upper right",fontsize=8); ax[-1].set_xlabel("song time (s); dots = the take's matching mouth event, label = its offset in frames @30 (green within 1 frame, red 4+ or a missing lip closure)")
plt.tight_layout(); plt.savefig("engine/out/review/v48/v48_sync06/sync_plot.png",dpi=80); print("ok")
