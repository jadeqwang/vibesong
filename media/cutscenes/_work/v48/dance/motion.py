# per-frame motion of the centre figure (frame diff, central third), prints the curve's local minima after peaks = "hit-and-hold" moments
import subprocess, numpy as np, sys
FF="/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
for p in sys.argv[1:]:
    raw=subprocess.run([FF,"-v","error","-i",p,"-vf","scale=213:120,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    v=np.frombuffer(raw,np.uint8).reshape(-1,120,213).astype(np.float32)[:, :, 71:142]
    m=np.abs(np.diff(v,axis=0)).mean((1,2)); m=np.convolve(m,np.ones(3)/3,'same')
    # stops: frames where motion drops below 35% of the preceding 4-frame max
    stops=[i for i in range(4,len(m)-1) if m[i]<0.35*m[i-4:i].max() and m[i-4:i].max()>1.2 and m[i]<=m[i-1]]
    st=[]; 
    for s in stops:
        if not st or s-st[-1]>3: st.append(s)
    print(p.split('/')[-1][:22], "fps24 stops at clip s:", [round((s+1)/24,2) for s in st], " mean motion", round(m.mean(),2))
