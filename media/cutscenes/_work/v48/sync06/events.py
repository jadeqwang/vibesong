"""v48_sync06: per-syllable residuals. For each vocal event (song time, kind) find the take's matching mouth extreme (lip gap max for an
open vowel, min for a closure) within +-0.20 s of where the take's constant best lag puts it; residual = found - expected (frames @30)."""
import numpy as np, json, sys
S0 = 142.90
EV = [("I", 143.41, "max"), ("just", 143.83, "max"), ("ask", 144.28, "max"), ("m(y)", 144.535, "min"), ("my", 144.70, "max"), ("s(elf)", 144.91, "min"),
      ("elf", 145.14, "max"), ("f", 145.31, "min"), ("what", 145.46, "max"), ("it", 145.70, "max"), ("is", 145.96, "max"), ("that", 146.77, "max"),
      ("I", 147.18, "max")]
def load(n):
    t, g, w = np.load(f"{sys.argv[1]}/{n}.npy"); ok = ~np.isnan(g); return t, np.interp(t, t[ok], g[ok])
out = {}
for n, lag in [("v47", float(sys.argv[2])), ("b3", float(sys.argv[3]))]:
    t, g = load(n); g = g / g.max(); rows = []
    for name, st, kind in EV:
        ce = st - S0 + lag
        m = (t >= ce - .20) & (t <= ce + .20)
        if m.sum() < 3 or ce > t[-1]: rows.append((name, None, None)); continue
        idx = np.where(m)[0]; k = idx[np.argmax(g[idx])] if kind == "max" else idx[np.argmin(g[idx])]
        rows.append((name, round((t[k] - ce) * 30, 1), round(float(g[k]), 2)))
    out[n] = {"lag": lag, "rows": rows}
    print(n, f"lag {lag:+.3f}", " ".join(f"{a}:{b:+.1f}({c})" if b is not None else f"{a}:-" for a, b, c in rows))
json.dump(out, open(f"{sys.argv[1]}/events.json", "w"))
