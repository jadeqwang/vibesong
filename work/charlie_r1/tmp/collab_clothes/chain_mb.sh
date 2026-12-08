#!/bin/bash
# Dress a docked body tag with the dnbw chain (crew tee on the drawn neckline, jeans, WorkBoot). CPU only.
# usage: chain_mb.sh TAG RIG.npz   (build/xcc_TAG.glb from xcc_rigbody dock=1 uvres=2) -> build/xcc_TAGw.glb, look_TAG.json, masks_TAG/
set -e; cd "$(dirname "$0")"; T=$1; RIG=$2; P=../../.venv/bin/python; G=${GT:-$T}
# PART2=1: skip body prep + part 1 (reuse gf_T_*, neckline_T); GT=garment tag suffix; NOUT=neck opening push mm (2.5)
if [ -z "$PART2" ]; then
$P dock/renamebake.py build/xcc_$T.glb build/xcc_${T}R.glb; cp build/xcc_${T}_base.npz build/xcc_${T}R_base.npz
# part 1 (chain_dnb1): cams/rom posefixed, fitall_b, gfit
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb male/cam2_shots_old.json male/cam2_shots_$T.json >/dev/null
$P male/xcc_posematch.py ../../build/p29x1.glb male/cam2_shots_old.json build/xcc_$T.glb male/cam2_shots_$T.json male/cam2_shots_$T.json
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb male/rom_old.json male/rom_$T.json >/dev/null
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb xcc_shots_jc.json male/shots_jc_$T.json >/dev/null
$P male/xcc_posematch.py ../../build/p29x1.glb xcc_shots_jc.json build/xcc_$T.glb male/shots_jc_$T.json male/shots_jc_$T.json | tail -1
$P -c "
import json; c=json.load(open('xcc_cam2.json')); s=json.load(open('male/cam2_shots_$T.json'))
for r,x in zip(c,s): r['shot']=x
json.dump(c,open('male/xcc_cam2_$T.json','w'),indent=1)"
export XCC_BODY=build/xcc_$T.glb XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
$P fitall_b.py ${T}a build/xcc_$T.glb $RIG | head -1
N="nice -n 10 $P"
$N gfit.py garments_${T}a.npz suit04_tee 2 gf_${T}_tee.npz hem sleeve > gf_${T}_tee.log 2>&1 &
$N gfit.py garments_${T}a.npz suit04_jeans 3 gf_${T}_jeans.npz hem > gf_${T}_jeans.log 2>&1 &
$N gfit.py garments_${T}a.npz boots_toigo 4 gf_${T}_boots.npz affine > gf_${T}_boots.log 2>&1 &
wait; tail -qn1 gf_${T}_tee.log gf_${T}_jeans.log gf_${T}_boots.log
$P dock/neckline.py build/xcc_$T.glb male/xcc_cam2_$T.json neckline_$T.npz 2>&1 | grep -E "NECKLINE|loop y"
fi
export XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
# part 2 (chain_dnb2 + dnbe/dnbw steps)
export XCC_BODY=build/xcc_${T}R.glb
$P applyfit.py garments_${T}a.npz garments_${G}b.npz suit04_tee=gf_${T}_tee.npz suit04_jeans=gf_${T}_jeans.npz boots_toigo=gf_${T}_boots.npz | tail -n 1
$P neckfit_d.py garments_${G}b.npz garments_${G}c.npz neckline_$T.npz ${NOUT:-2.5} | tail -n 1
$P subdiv.py garments_${G}c.npz garments_${G}f0.npz suit04_tee:2:40 suit04_jeans:1:6 | tail -n 1
$P sleevext.py garments_${G}f0.npz garments_${G}f.npz | tail -n 2
$P taper.py garments_${G}f.npz garments_${G}g.npz 0.016 0.0 0.06 | tail -n 1
$P drape.py garments_${G}g.npz garments_${G}i.npz suit04_tee:150:0.5:0.004:1500 | tail -n 1
$P projtex.py garments_${G}i.npz suit04_tee 2 tex/tee_${G}p5.png 2048 --others suit04_jeans,boots_toigo --hp 1.5 | tail -n 1
$P projtex.py garments_${G}i.npz suit04_jeans 3 tex/jeans_${G}p3.png 2048 --others suit04_tee,boots_toigo --hp 3 | tail -n 1
$P texclamp.py tex/tee_${G}p5.png tex/tee_${G}p6.png 0.88 1.25 | tail -n 1
$P texclamp.py tex/jeans_${G}p3.png tex/jeans_${G}p6.png 0.7 1.35 | tail -n 1
$P -I boots/fitboot.py garments_${G}i.npz garments_${G}w.npz tex/boots_work_${G}.png | tail -n 1
$P hemfix.py garments_${G}w.npz tex/tee_${G}p6.png tex/tee_${G}p7.png | tail -n 1
$P boots/jeansover.py garments_${G}w.npz garments_${G}w2.npz | tail -n 1
$P -c "
import json;s=json.load(open('spec_dnbw.json')); t=json.dumps(s).replace('tex/tee_dnbp7.png','tex/tee_${G}p7.png').replace('tex/jeans_dnbp6.png','tex/jeans_${G}p6.png').replace('tex/boots_work.png','tex/boots_work_${G}.png')
open('spec_${G}w.json','w').write(json.dumps(json.loads(t),indent=1))"
grep -c "${G}p\|work_${G}" spec_${G}w.json
$P dress.py garments_${G}w2.npz spec_${G}w.json build/xcc_${T}R.glb build/xcc_${G}w.glb | tail -n 1
$P dock/napefix.py build/xcc_${G}w.glb build/xcc_${G}w.glb neckline_$T.npz | tail -n 1; cp build/xcc_${T}_base.npz build/xcc_${G}w_base.npz
XCC_CMARGIN=6 $P hidemask_b.py garments_${G}w2.npz spec_${G}w.json masks_$G 2>&1 | grep -v covered | tail -n 3
$P -c "
import json;L=json.load(open('look_dnbm.json'))
for k in L['xcc_hide']:
  if L['xcc_hide'][k]!='all': L['xcc_hide'][k]=L['xcc_hide'][k].replace('masks_dnbm/','masks_$G/')
json.dump(L,open('look_$G.json','w'),indent=1)"
echo CHAIN_DONE $T
