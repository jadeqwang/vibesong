# Astra C6
- Read c5 report, logs, skills and Charlie canon. Inspected the oc5u sheet before editing. Rear curls flare sideways at the rim and the lower hair edge is too level. Cap profile in drawing slopes substantially more than model. Preserve oc5u face, rig, and turnaround setup.
- ac60: individual hooked clump sculpt on original ringlets. Back exposed skin under the rim; width 139 unchanged, bare-neck rows 19.6. Canonical face proof 802 px across 14 views. Held back.
- ac61: independent rigid -7° rotation around front brim, with a tuck of upper rear hair. Side hair still penetrates the cap in the turnaround. Checking portraits.
- ac62: independent topology approach, sixteen tapered skinned curls fitted to traced back-view curl arcs. Sampled hair-only albedo, weights from the existing rear groom. All original surfaces intact. Running proofs and blind comparisons.
- Fresh birch/elm side-swapped judge packets and both controls completed. ac62 won both back comparisons and lost both profile comparisons. Face gate failed 120 px. ac61 failed 300 px. Per stop rule, end modeling here. No boot tag. Complete canonical scores, motion checks, evidence and report. Sheet will identify ac62 as a held-back trial.
- Archived every changed protected pixel as (x,y) against oc5u and lossless maps of all above-collar differences. Measured the four views, inspected all ac61 portraits, and verified the ac62 GLB preserves all original binary buffer bytes and mesh/material/rig data. The requested sheet uses the c5 layout and is labeled held back.

## Reproduction

Run from this folder. `bash setup.sh` prepares local viewer and baseline links. Run `source env.sh` in the same shell. The environment variable P points to the Charlie venv.

```bash
for t in ac60 ac61; do PYTHONPATH=.:../opus_c5/head/scripts "$P" scripts/sculpt.py "$t"; done
PYTHONPATH=.:../astra_c4 "$P" scripts/regroom.py
./probe.sh ac60 ac61 ac62
for t in ac60 ac61 ac62; do ./gates.sh "$t" && ./motion.sh "$t"; done
PYTHONPATH=.:../opus_c5/head/scripts "$P" scripts/measure.py oc5u ac60 ac61 ac62
PYTHONPATH=. "$P" ../opus_c5/judge/pack.py spec.json judge 290617
"$P" scripts/diffmap.py ac60 ac61 ac62
PYTHONPATH=.:../astra_c4 "$P" scripts/sheet.py ac62
```
- Final gates completed for all three C6 trials. Each scored 39/39 unmasked and masked, 0 visible proxy pixels in every one of eight ROM poses, and 0/12 Jolt pairs. Strict face-proof totals were 802, 300, and 120. Verified report links and four-pair sheet dimensions. Retain oc5u.
