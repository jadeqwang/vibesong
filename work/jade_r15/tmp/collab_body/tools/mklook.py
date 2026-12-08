# my look = pin look + per-material entries for the new materials (JadeSkinPaintBody: every face-UV-keyed paint effect OFF; garments).
# usage: mklook.py OUT.json [extra.json ...]   (extra files are merged on top: {"<material>": {...}})
import json, sys
L = json.load(open('/home/jade/Documents/vibesong/work/jade_r15/build/jade_r15_look.json'))
OFF = 'aj_lid aj_socket c29_amount c29_edge e29_amount e30_amt e32_amt e32l_amt ear_amount edge_amount f30_lw grain_amount grain_iso j28_amount j33_amt k30_amount k32_amt lb28_amount lid_amount m29b_amount m29_cav neck_amount o24_lipopen o26_rim o28_flank o29_amount o33_amt o33c_amt p30_amount p33_amt pj_amount pm pore_amount sheen_amount sl28_amount'.split()
L['JadeSkinPaintBody'] = {k: 0.0 for k in OFF}
for f in sys.argv[2:]:
    for k, v in json.load(open(f)).items(): L.setdefault(k, {}).update(v)
json.dump(L, open(sys.argv[1], 'w'), indent=1)
