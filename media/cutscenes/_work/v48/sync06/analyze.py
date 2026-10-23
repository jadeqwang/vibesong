import numpy as np, re, sys, scipy.io.wavfile as wf
S0 = 142.90
src = open("tools/cutscenes/pb_tmplsync.py").read()
SEG = eval(re.search(r"SEG = (\{.*?\})\[card\]", src, re.S).group(1))["06"]
# extend template with "that I need" from the stem/lyrics (not in SEG): that 146.56-147.0 open .7, I 147.01-147.35 open .8, n 147.36-147.42 .2, need 147.42-147.9 .6
SEG = SEG + [(146.56, 146.98, .7), (147.01, 147.34, .8), (147.36, 147.42, .2), (147.44, 147.9, .6)]
def tmpl(ts):
    v = np.full(len(ts), .05)
    for s, e, o in SEG: v[(ts >= s) & (ts <= e)] = o
    return v
def load(n):
    t, g, w = np.load(f"media/cutscenes/_work/v48/sync06/{n}.npy"); g = np.interp(t, t[~np.isnan(g)], g[~np.isnan(g)]); return t, g
for n in ["v47", "b3"]:
    t, g = load(n); g = (g - g.min()) / (np.ptp(g) + 1e-9)
    res = []
    for lag in np.arange(-1.5, 1.5, 1/48):
        st = t + S0 - lag; m = (st > 143.2) & (st < 147.9)
        if m.sum() < 40: continue
        tv = tmpl(st[m]); r = np.corrcoef(g[m], tv)[0, 1]; res.append((r, lag))
    res.sort(reverse=True); print(n, "best lags (r, lag = take_t - (song_t - S0) ... clip t = song t - S0 + lag):", [(round(r,3), round(l,3)) for r, l in res[:6]])
