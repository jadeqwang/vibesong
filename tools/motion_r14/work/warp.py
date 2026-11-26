# replicate walkMix.js beatWarp (monotone cubic Fritsch-Carlson) from the logged knots; dtau/dt over the jump
import numpy as np, json, sys
def monotone(K):
    K = np.array(K, float); n = len(K); d = np.diff(K[:, 1]) / np.diff(K[:, 0]); m = np.zeros(n); m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
    for i in range(n - 1):
        if d[i] == 0: m[i] = m[i + 1] = 0; continue
        a, b = m[i] / d[i], m[i + 1] / d[i]; s = a * a + b * b
        if s > 9: tt = 3 / np.sqrt(s); m[i] = tt * a * d[i]; m[i + 1] = tt * b * d[i]
    def f(x):
        i = np.clip(np.searchsorted(K[:, 0], x) - 1, 0, n - 2); h = K[i + 1, 0] - K[i, 0]; t = (x - K[i, 0]) / h
        return (2*t**3-3*t**2+1)*K[i,1]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*K[i+1,1]+(t**3-t**2)*h*m[i+1]
    return f
B = 81.47 + 0.41125 * np.arange(14)
def bt(x): return B[np.argmin(abs(B - x))]
VAR = {
 'mix_jade': [(82.044, 0), (bt(82.29), .17), (bt(82.71), .75), (bt(83.12), 1.29), (bt(83.53), 1.79), (bt(84.35), 2.54), (bt(84.76), 3.00), (bt(85.17), 3.58), (bt(86.00), 4.33), (bt(86.41), 4.92), (bt(86.82), 5.46)],
}
if __name__ == '__main__':
    K = VAR['mix_jade']; K.append((K[-1][0] + 1, K[-1][1] + 1)); f = monotone(K)
    t = np.arange(82.0, 86.6, 1 / 240); tau = f(t); r = np.gradient(tau, t)
    for a, b, lab in [(2.04, 2.50, 'D flight (take tau)'), (1.80, 2.04, 'D crouch'), (2.50, 2.62, 'landing'), (2.62, 3.7, 'spins')]:
        m = (tau >= a) & (tau <= b); print(f'{lab:22s} tau {a}-{b}: song {t[m][0]:.3f}-{t[m][-1]:.3f}, mean rate {(b - a) / (t[m][-1] - t[m][0]):.3f}, rate range {r[m].min():.2f}-{r[m].max():.2f}, g factor (mean rate^2) {((b - a) / (t[m][-1] - t[m][0]))**2:.2f}')
    np.save('/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work/warp_mix_jade.npy', np.c_[t, tau, r])
