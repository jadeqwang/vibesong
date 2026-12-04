# fm2 MAX fork: Max's plug tip -> amp jack (cm) from act3_cast_dump --props_out dumps (same tip rule as act3_cast/tools/v2_contacts.py:
# tip = palm_Right + palm dir * 0.09 m).   .venv/bin/python fm2_max_contacts.py <dump base without _drop/_rb.props.json>...
import json, sys, numpy as np
VS = '/home/jade/Documents/vibesong/bakeoff'
JACK = {'drop': (np.array([671.426018, 37.0, 7.884345]) / 44.375, 89.69),
        'rb': (np.array(json.load(open(f'{VS}/act3_cast/cast/tm_drop_max.json'))['_v2']['plug']['jack_m']), 101.28)}
for b in sys.argv[1:]:
    for w, (jack, tp) in JACK.items():
        try: PS = json.load(open(f'{b}_{w}.props.json'))
        except FileNotFoundError: continue
        T = np.array(PS['t']); P = np.array(PS['c']['max']['palm_Right'], float); tip = P[:, :3] + P[:, 3:6] * 0.09
        d = np.linalg.norm(tip - jack, axis=1) * 100; k = int(np.argmin(abs(T - tp)))
        print(f'{b.split("/")[-1]} {w}: tip->jack @{tp} {d[k]:.1f} cm, min {d.min():.1f} cm @{T[np.argmin(d)]:.3f}')
