"""verify_glb.py a.glb ... : print skin joints, neutral_bone presence, mesh bounds (glTF Y-up), primitives, weights sets."""
import sys, json, struct, numpy as np
REQ = ['Hips','Spine','Spine1','Spine2','Neck','Head','HeadTop_End'] + [s+n for s in ('Left','Right') for n in
       ('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase','Toe_End')]
for fn in sys.argv[1:]:
    b = open(fn, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); bin0 = 20 + n + 8
    names = [nd.get('name') for nd in J['nodes']]
    skins = J.get('skins', [])
    joints = [names[j] for j in skins[0]['joints']] if skins else []
    acc = J['accessors']
    mn = np.min([acc[p['attributes']['POSITION']]['min'] for m in J['meshes'] for p in m['primitives']], 0)
    mx = np.max([acc[p['attributes']['POSITION']]['max'] for m in J['meshes'] for p in m['primitives']], 0)
    nprim = sum(len(m['primitives']) for m in J['meshes'])
    print(fn.split('/')[-1], 'meshes', len(J['meshes']), 'prims', nprim, 'skins', len(skins), 'joints', len(joints),
          'neutral_bone' in names and 'NEUTRAL_BONE_PRESENT' or 'no neutral_bone',
          'missing', [r for r in REQ if r not in joints], 'bounds min', np.round(mn, 3), 'max', np.round(mx, 3), 'height', round(mx[1] - mn[1], 4))
    print('   springs', [j for j in joints if j.startswith('Spring_')], 'fingers', sum('Hand' in j and j[-1].isdigit() for j in joints))
