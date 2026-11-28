# Exact (in-order, unculled) comparison of a native detail_w / compose_w dump with a full JS reference dump of
# buildDetail + buildCompose (a node run of engine/src/scenes/act3/world/{detail,compose}.js writing <ref>_<i>.pos/.nrm/.col/.idx
# per mesh in scene-traversal order). Complements geodiff.py (which only sees the shot-culled oracle).
#   .venv/bin/python tools/detail_cmp.py out/geo/<dump> <refprefix>
import json, sys, os, numpy as np
# oracle manifest index -> mesh index in the JS reference traversal (density 0..13, compose 14, ink 15..23, parapets 24, islands 25..34)
ORACLE2REF = {101: 0, 102: 1, 103: 2, 104: 3, 105: 4, 106: 5, 107: 6, 108: 7, 109: 8, 110: 9, 111: 10, 112: 12, 113: 13, 114: 14,
              115: 15, 116: 16, 117: 17, 118: 18, 119: 19, 120: 20, 121: 21, 122: 22,
              123: 26, 124: 27, 125: 28, 126: 29, 127: 30, 128: 31, 129: 32, 130: 33, 131: 34}
dump, ref = sys.argv[1], sys.argv[2]
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32):
    a, b = o['sec'][k]; return np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
for o in D['objs']:
    k = int(o.get('oracle', -1)); r = {'id': o['id'], 'oracle': k}
    if k not in ORACLE2REF: print(json.dumps(r)); continue
    f = '%s_%d' % (ref, ORACLE2REF[k])
    jp = np.fromfile(f + '.pos', np.float32); np_ = sec(o, 'pos')
    r['nv'] = [len(np_) // 3, len(jp) // 3]
    if len(jp) == len(np_):
        d = np.abs(jp - np_).reshape(-1, 3).max(1); r['pos_max'] = float(d.max()); r['pos_nbad'] = int((d > 0).sum())
        if (d > 0).any(): r['pos_first_bad'] = int(np.argmax(d > 0))
        jn = np.fromfile(f + '.nrm', np.float32); nn = sec(o, 'nrm')
        if o.get('nrm_i8'): jn = np.maximum(jn / 127.0, -1)
        if len(jn) == len(nn): r['nrm_max'] = float(np.abs(jn - nn).max())
        if os.path.exists(f + '.col'):
            jc = np.fromfile(f + '.col', np.float32); nc = sec(o, 'col')
            if len(jc) == len(nc): r['col_max'] = float(np.abs(jc - nc).max())
            else: r['col'] = 'len %d/%d' % (len(nc), len(jc))
        if os.path.exists(f + '.idx'):
            ji = np.fromfile(f + '.idx', np.uint32).astype(np.int64); ni = sec(o, 'idx', np.int32).astype(np.int64)
            r['idx_same'] = bool(len(ji) == len(ni) and (ji == ni).all())
    print(json.dumps(r))
