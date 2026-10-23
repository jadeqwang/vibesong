"""v48_acting r4 diagnosis: syllable map of the vocal stem vs the take's mouth over the WHOLE take; wide cross-correlation + DTW slope.
   sylmap.py NAME TAKE S0 CROP INSTALLED_LAG CARD_IN CARD_OUT"""
import sys, glob, json, numpy as np, cv2, mediapipe as mp, scipy.io.wavfile as wf
from scipy.signal import find_peaks
name, take, s0, crop, lag_inst, cin, cout = sys.argv[1], glob.glob(sys.argv[2])[0], float(sys.argv[3]), [float(v) for v in sys.argv[4].split(',')], float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
cap = cv2.VideoCapture(take); fps = cap.get(cv2.CAP_PROP_FPS)
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3); g = []
while True:
    ok, f = cap.read()
    if not ok: break
    h, w = f.shape[:2]; f = f[int(crop[1]*h):int(crop[3]*h), int(crop[0]*w):int(crop[2]*w)]; h, w = f.shape[:2]
    r = fm.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: g.append(np.nan); continue
    L = r.multi_face_landmarks[0].landmark; P = lambda i: np.array([L[i].x*w, L[i].y*h])
    g.append(np.linalg.norm(P(13)-P(14)) / np.linalg.norm(P(10)-P(152)))
g = np.array(g); tc = np.arange(len(g)) / fps; ok = ~np.isnan(g); g = np.interp(tc, tc[ok], g[ok])
sr, x = wf.read("work/demucs/htdemucs_ft/song/vocals.wav"); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
hop = 0.02; ts = np.arange(s0 - 1.5, s0 + len(g)/fps + 1.5, hop)
env = np.array([np.sqrt((x[int(t*sr):int((t+0.04)*sr)]**2).mean()) for t in ts]); env = np.log10(env + 50)
env = (env - env.min()) / (np.ptp(env) + 1e-9)
mo = np.interp(np.arange(0, len(g)/fps, hop), tc, g); mo = (mo - mo.min()) / (np.ptp(mo) + 1e-9)
tm = np.arange(len(mo)) * hop            # clip time
# wide xcorr: clip t = song t - s0 + lag  ->  mouth(clip t) vs env(song t = clip t + s0 - lag)
def score(lag):
    st = tm + s0 - lag; e = np.interp(st, ts, env); a, b = mo - mo.mean(), e - e.mean(); return float((a*b).sum() / np.sqrt((a*a).sum()*(b*b).sum()))
lags = np.arange(-1.5, 1.51, 0.02); sc = [score(l) for l in lags]; best = lags[int(np.argmax(sc))]
top = sorted(zip(sc, lags), reverse=True)[:1]
# DTW (stem song time over the take's span +-1.5 s) -> path slope = tempo ratio
E = np.interp(np.arange(s0 - 1.0, s0 + len(g)/fps + 1.0, hop), ts, env); te = np.arange(len(E))*hop + s0 - 1.0
D = np.abs(mo[:, None] - E[None, :]); n, m = D.shape; C = np.full((n+1, m+1), np.inf); C[0, :] = 0   # free start on the stem axis
for i in range(1, n+1):
    for j in range(1, m+1): C[i, j] = D[i-1, j-1] + min(C[i-1, j-1], C[i-1, j] + .02, C[i, j-1] + .02)
j = int(np.argmin(C[n, 1:])) + 1; i = n; path = []
while i > 0 and j > 0:
    path.append((i-1, j-1)); k = np.argmin([C[i-1, j-1], C[i-1, j], C[i, j-1]])
    i, j = (i-1, j-1) if k == 0 else ((i-1, j) if k == 1 else (i, j-1))
path = np.array(path[::-1]); ct = tm[path[:, 0]]; st = te[path[:, 1]]
sel = (st > cin - 0.3) & (st < cout + 0.3); A = np.polyfit(st[sel], ct[sel], 1)   # clip t = a*song t + b over the card
slope = A[0]; lag_dtw_mid = float(np.polyval(A, (cin+cout)/2) - ((cin+cout)/2 - s0))
# syllable nuclei: stem env peaks inside the take span vs mouth-open peaks
pe, _ = find_peaks(np.interp(np.arange(s0, s0+len(g)/fps, hop), ts, env), prominence=0.12, distance=6)
pm, _ = find_peaks(mo, prominence=0.15, distance=5)
print(json.dumps(dict(card=name, installed_lag=lag_inst, xcorr_best=round(float(best), 2), xcorr_r=round(max(sc), 2),
      xcorr_at_installed=round(score(lag_inst), 2), dtw_slope=round(float(slope), 3), dtw_lag_mid=round(lag_dtw_mid, 2),
      stem_nuclei_song=[round(s0 + p*hop, 2) for p in pe], mouth_peaks_clip=[round(p*hop, 2) for p in pm])))
np.save(f"media/cutscenes/_work/v48/r4/{name}_curves.npy", dict(tm=tm, mo=mo, ts=ts, env=env), allow_pickle=True)
