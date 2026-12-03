# (db) write db/motion_sources_db1.json = the stage review cast's sources (cast_st2/motion_sources.json, the coordinator's frozen copy)
# + the dance battle entries per hero (paths relative to cast/, as make_cast.py expects). These entries are the HOOKS: to swap in a
# better take for one stretch, point its song / take at the new clip (same song_t0 convention) and rebuild.
#   st_t1      override, from 110.45 (hard): db idle  (bakeoff/motion_swap/takes/db_idle_<hero>.final.json, anim/db_idle_<hero>.glb)
#   db_dance_c added,    from 113.683 (hard): own CMU dance (takes/db_c_<hero>.json, anim/db_c_<hero>.glb; tools/db_dance.py)
#   db_dance_d added,    from 116.915 (hard): unison CMU 143_35 Macarena (takes/db_d_<hero>.json, anim/db_d_<hero>.glb)
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = os.environ.get('DB_BASE', f'{R}/cast_st2/motion_sources.json')
src = json.load(open(BASE))
for h in ('jade', 'max', 'charlie'):
    e = src.setdefault(h, {})
    T = json.load(open(f'{R}/../motion_swap/takes/db_idle_{h}.final.json'))
    e['st_t1'] = {'_db': 'idle (canonical 100STYLE ID + gaze; groove = runtime layer)', 'song': f'../../motion_swap/anim/db_idle_{h}.glb', 'song_t0': T['t0'],
                  'from': 110.45, 'blend_s': 0.001, 'take': f'../../motion_swap/takes/db_idle_{h}.final.json'}
    for k, sid, fr in (('c', 'db_dance_c', 113.65), ('d', 'db_dance_d', 116.885)):
        T = json.load(open(f'{R}/takes/db_{k}_{h}.json'))
        e[sid] = {'_db': json.load(open(f'{R}/out/db/db_{k}_{h}.report.json'))['cmu'], 'song': f'../anim/db_{k}_{h}.glb', 'song_t0': T['t0'],
                  'from': fr, 'blend_s': 0.001, 'take': f'../takes/db_{k}_{h}.json'}
os.makedirs(f'{R}/db', exist_ok=True); json.dump(src, open(f'{R}/db/motion_sources_db1.json', 'w'), indent=1)
print({h: sorted((round(v['from'], 3), k) for k, v in src[h].items() if v['from'] > 109) for h in src})
