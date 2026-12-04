"""Skeleton compatibility: new stationery glbs vs the proxy glbs (and the dbb anim glbs' skeletons). Plain python + numpy.
   .venv/bin/python bakeoff/common/bugs/stationery/build/check_skeleton.py  -> out/skeleton_check.json"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import glbio
ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BUGS = os.path.dirname(ST); ROOT = os.path.abspath(os.path.join(BUGS, '../../..'))
def skel(path):
    g = glbio.load(path); W, par = glbio.world(g); N = g['nodes']; sk = g['skins'][0]
    names = [N[j]['name'] for j in sk['joints']]
    ibm = glbio.acc(g, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1) if 'inverseBindMatrices' in sk else None
    loc = {N[j]['name']: (np.array(N[j].get('translation', [0, 0, 0])), np.array(N[j].get('rotation', [0, 0, 0, 1])), np.array(N[j].get('scale', [1, 1, 1]))) for j in sk['joints']}
    parent = {N[j]['name']: (N[par[j]]['name'] if j in par else None) for j in sk['joints']}
    world = {n: W[n] for n in names}
    root = [N[i]['name'] for i in g['scenes'][0]['nodes']]
    return dict(names=names, ibm=dict(zip(names, ibm)) if ibm is not None else {}, loc=loc, parent=parent, world=world, root=root)
def compare(a, b):
    A, B = skel(a), skel(b); r = {}
    r['same_joint_set'] = set(A['names']) == set(B['names']); r['same_joint_order'] = A['names'] == B['names']
    r['n_joints'] = [len(A['names']), len(B['names'])]
    common = [n for n in A['names'] if n in B['names']]
    r['same_parents'] = all(A['parent'][n] == B['parent'][n] for n in common)
    r['max_world_pos_diff_m'] = float(max(np.abs(A['world'][n][:3, 3] - B['world'][n][:3, 3]).max() for n in common))
    r['max_world_rot_diff'] = float(max(np.abs(A['world'][n][:3, :3] - B['world'][n][:3, :3]).max() for n in common))
    def qd(q1, q2): return float(min(np.abs(q1 - q2).max(), np.abs(q1 + q2).max()))
    r['max_local_t_diff'] = float(max(np.abs(A['loc'][n][0] - B['loc'][n][0]).max() for n in common))
    r['max_local_q_diff'] = float(max(qd(A['loc'][n][1], B['loc'][n][1]) for n in common))
    r['max_local_s_diff'] = float(max(np.abs(A['loc'][n][2] - B['loc'][n][2]).max() for n in common))
    if A['ibm'] and B['ibm']: r['max_inverse_bind_diff'] = float(max(np.abs(A['ibm'][n] - B['ibm'][n]).max() for n in common))
    r['roots'] = [A['root'], B['root']]
    r['PASS'] = bool(r['same_joint_set'] and r['same_parents'] and r['max_world_pos_diff_m'] < 1e-4 and r['max_world_rot_diff'] < 1e-4
                     and r['max_local_q_diff'] < 1e-4 and r.get('max_inverse_bind_diff', 0) < 1e-4)
    return r
pairs = {'pin': 'ladybug', 'clip': 'beetle', 'nib': 'moth', 'link': 'caterpillar', 'bulb': 'firefly'}
out = {}
for new, px in pairs.items():
    for suf in ('', '_drawer'):
        f = os.path.join(ST, new + suf + '.glb')
        out[new + suf + ' vs ' + px] = compare(f, os.path.join(BUGS, px + '.glb'))
        out[new + suf + ' vs anim dbb_%s_ab' % px] = compare(f, os.path.join(ROOT, 'bakeoff/act3_cast/anim/dbb_%s_ab.glb' % px))
for t in ('1', '2', '3', '4', 'drawer'):
    out['link_seg_%s vs caterpillar_seg' % t] = compare(os.path.join(ST, 'link_seg_%s.glb' % t), os.path.join(BUGS, 'caterpillar_seg.glb'))
allpass = all(v['PASS'] for v in out.values())
json.dump(dict(all_pass=allpass, pairs=out), open(os.path.join(ST, 'out', 'skeleton_check.json'), 'w'), indent=1)
for k, v in out.items():
    print('%-44s %s joints %s pos %.2e rotW %.2e q %.2e ibm %.2e order %s roots %s' % (k, 'PASS' if v['PASS'] else 'FAIL', v['n_joints'], v['max_world_pos_diff_m'],
          v['max_world_rot_diff'], v['max_local_q_diff'], v.get('max_inverse_bind_diff', -1), v['same_joint_order'], v['roots']))
print('ALL PASS' if allpass else 'SOME FAIL')
