# (k8) merge the extended look snapshot (glob.k8 / glob.fin8, tools/dump_frames.mjs) of a fresh export (default world_k8) into an existing
# export (default world) WITHOUT replacing it: three.js uuids differ between engine sessions, so the other agents' maps/bursts/indices
# stay valid. Checks that every old glob key is identical per frame first (the engine is deterministic), then rewrites
# tracks.json + frames.json glob entries (tmp file + rename). python3 tools/merge_k8_glob.py [src] [dst]
import json, sys, os
S = sys.argv[1] if len(sys.argv) > 1 else 'world_k8'; D = sys.argv[2] if len(sys.argv) > 2 else 'world'
for fn, get in (('tracks.json', lambda d: d['glob']), ('frames.json', lambda d: [f['glob'] for f in d['frames']])):
    s = json.load(open(f'{S}/{fn}')); d = json.load(open(f'{D}/{fn}')); gs, gd = get(s), get(d)
    assert len(gs) == len(gd), (fn, len(gs), len(gd)); bad = 0
    for a, b in zip(gs, gd):
        for k in b:
            if k in ('k8', 'fin8'): continue
            if json.dumps(a.get(k), sort_keys=True) != json.dumps(b[k], sort_keys=True): bad += 1; print(fn, 'differs', k, str(a.get(k))[:120], str(b[k])[:120]) if bad < 6 else None
        b['k8'] = a.get('k8'); b['fin8'] = a.get('fin8')
    tmp = f'{D}/{fn}.tmp'; json.dump(d, open(tmp, 'w')); os.replace(tmp, f'{D}/{fn}')
    print(fn, 'merged', len(gd), 'frames; old-key mismatches', bad)
