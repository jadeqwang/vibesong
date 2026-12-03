# (a2) native-object map for another act3.drop oracle export (engine/checkpoints/native_drop_a2_world.md): the half-2 native objects
# (rooma, k8ground) carry oracle_drop / oracle_uuid for bakeoff/drop_oracle/world only; for another export (world_a2 = 88.0667-94.2,
# new three.js uuids) native_main takes --native_map FILE = {native id: [manifest index, uuid]} (checked against the loaded manifest).
#   rooma: the source export's index (rooma dump oracle_drop) -> the destination's via tools/oracle_map.py (src export -> dst export),
#          + the later-shot objects the source never exported, by signature in the destination (path, kind, ntri0, material type)
#   k8ground: tools/k8ground_map.py --world <dst> --map <file>
# usage: python3 tools/native_map_drop.py <src export> <dst export> <src->dst map json> <rooma dump json> <k8g map json> <out json>
import json, sys
src, dst, smap, rdump, k8m, out = sys.argv[1:7]
A = json.load(open(src + '/manifest.json')); B = json.load(open(dst + '/manifest.json'))
M = {int(k): v for k, v in json.load(open(smap)).items()}
R = json.load(open(rdump))['objs']
res = {}; used = set()
for o in R:
    k = o.get('oracle_drop', -1)
    if k is not None and k >= 0 and k in M:
        j = M[k]; res[o['id']] = [j, B['objs'][j]['uuid']]; used.add(j)
mapped_src = set(M.values())
def free(pred):
    return [j for j, O in enumerate(B['objs']) if j not in used and j not in mapped_src and pred(O, B['mats'][O['mats'][0]])]
def take(ids, cands, what):
    if len(cands) < len(ids): print('WARN', what, 'want', len(ids), 'found', len(cands)); return
    for i, j in zip(ids, cands): res[i] = [j, B['objs'][j]['uuid']]; used.add(j)
P = 'prebattle/talos_r4/'
sig = lambda path, kind, ntri, typ: (lambda O, Mt: O['path'] == path and O['kind'] == kind and O['ntri0'] == ntri and Mt['type'] == typ)
missing = [o['id'] for o in R if o['id'] not in res]
if 'rooma_conduit' in missing: take(['rooma_conduit'], free(sig(P + 'Mesh', 'inst', 12, 'MeshBasicMaterial')), 'conduit')
if 'rooma_strut_bar' in missing: take(['rooma_strut_bar'], free(sig(P + 'Group/Group/Group/Mesh', 'mesh', 12, 'MeshStandardMaterial')), 'strut_bar')
take(['rooma_recv_pulse'], free(sig(P + 'Group/Group/Mesh', 'mesh', 96, 'MeshBasicMaterial')), 'recv_pulse')
take(['rooma_strut_pulse'], free(sig(P + 'Group/Group/Group/Group/Mesh', 'mesh', 96, 'MeshBasicMaterial')), 'strut_pulse')
take(['rooma_carve_fixtures'], free(lambda O, Mt: 'carved_FIXTURES/' in O['path']), 'carve FIXTURES')
take(['rooma_carve_functions'], free(lambda O, Mt: 'carved_FUNCTIONS/' in O['path']), 'carve FUNCTIONS')
take(['rooma_cable%d' % k for k in range(14)], free(sig(P + 'Group/Mesh', 'mesh', 24, 'MeshStandardMaterial')), 'cable')
take(['rooma_string%d' % k for k in range(4)], free(sig(P + 'Mesh', 'mesh', 20, 'MeshStandardMaterial')), 'strings')
take(['k8beam'], free(lambda O, Mt: O['path'] == 'k08b_ground/Mesh' and O['kind'] == 'mesh'), 'k08b sunbeam (k8beam_w)')
res.update({k: v for k, v in json.load(open(k8m)).items()})
json.dump(res, open(out, 'w'), indent=0)
left = [o['id'] for o in R if o['id'] not in res]
print('native map', out, ':', len(res), 'objects; rooma unmapped (not in this export):', len(left), left[:8], '...')
