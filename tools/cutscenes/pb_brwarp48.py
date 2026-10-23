"""v4.8 (unit v48_acting r5): bridge card take v48_br_sd25_t2 time-warped so 画 lands on the vocal. The take is on time through 笔 (lag 0)
and again from 我 on (rounded 我 / 回, wide 答 all at lag 0), but it holds the second 一 too long and opens 画 ~0.38 s late.
lag(t) = A * bump(t): raised-cosine rise T1 -> T2, hold to T3, raised-cosine fall to T4 (source speed = 1 + dlag/dt stays within 0.30 .. 2.2).
clip t = song t - S0 + lag(t); in-between frames by DIS optical flow (as tools/cutscenes/pb_warp47.py). Card geometry = pb_brslot48.py.
    $CV tools/cutscenes/pb_brwarp48.py UP.mp4 S0 OUT.mp4 [A=0.38] [T1=126.45] [T2=126.95] [T3=127.15] [T4=128.0]"""
import sys, subprocess, math, numpy as np, cv2
ROOT = "/home/jade/Documents/vibesong/"
FF = ROOT + ".venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
BG = ROOT + "media/cutscenes/jade_sing_bridge_1/fallback_card_480p_portrait_adv0.10_v11_up_bg.png"
T0, N = 125.769, 72

def decode(path):
    c = cv2.VideoCapture(path); F = []
    while True:
        ok, x = c.read()
        if not ok: break
        F.append(x)
    return F

def lag(t, A, t1, t2, t3, t4):
    if t <= t1 or t >= t4: return 0.0
    if t < t2: x = (t - t1) / (t2 - t1); return A * (1 - math.cos(math.pi * x)) / 2
    if t <= t3: return A
    x = (t - t3) / (t4 - t3); return A * (1 + math.cos(math.pi * x)) / 2

def flow_interp(A, B, a):
    s = 0.5; ga = cv2.cvtColor(cv2.resize(A, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(B, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fab = cv2.resize(dis.calc(ga, gb, None), (A.shape[1], A.shape[0])) / s
    fba = cv2.resize(dis.calc(gb, ga, None), (A.shape[1], A.shape[0])) / s
    h, w = A.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wa = cv2.remap(A, gx + a * fba[..., 0], gy + a * fba[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(B, gx + (1 - a) * fab[..., 0], gy + (1 - a) * fab[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip((1 - a) * wa.astype(np.float32) + a * wb.astype(np.float32) + 0.5, 0, 255).astype(np.uint8)

def main():
    up, s0, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    A, t1, t2, t3, t4 = [float(v) for v in sys.argv[4:9]] if len(sys.argv) > 8 else (0.38, 126.45, 126.95, 127.15, 128.0)
    F = decode(up); fps = 24.0; bg = cv2.imread(BG)
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    sp = []
    for k in range(N):
        t = T0 + k / 30; c = t - s0 + lag(t, A, t1, t2, t3, t4); f = max(0.0, c * fps); i = int(f); a = f - i
        i = min(i, len(F) - 1); j = min(i + 1, len(F) - 1)
        im = F[i] if a < 0.02 or i == j else (F[j] if a > 0.98 else flow_interp(F[i], F[j], a))
        card = bg.copy(); card[100:980, 712:1208] = cv2.resize(im, (496, 880), interpolation=cv2.INTER_LANCZOS4)
        p.stdin.write(card.tobytes()); sp.append(round(c, 3))
    p.stdin.close(); p.wait()
    d = np.diff(sp) * 30; print(out, N, "frames; source speed min %.2f max %.2f" % (d.min(), d.max()))

if __name__ == "__main__":
    main()
