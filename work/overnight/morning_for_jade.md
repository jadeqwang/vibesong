# Morning notes for Jade (2026-12-09)

## Open questions (Jade's calls)
1. Max guitar eyes: model has crisp cartoon eyeliner, drawing is soft painted. Keep or soften? (judge, Max r3)
2. Jade's 1420 MHz badge: drawing views disagree (outer edge in front, centred in profile, readable from back). Current fit is front-first (front 30x50 vs 30x48, centred within 3 px; profile 12.5 px forward; back only a sliver). Keep front-first, or slide rearward (better profile/back, front goes toward sleeve edge)? Back readability also needs the back hair not to cover it. (judge, Jade j6)
3. DECIDED 12-09 (allow hair/skin edge px; interior strict). Charlie head gate: Opus's held-back head oc5c has the best profile silhouette (outline IoU .873 vs .845 adopted oc5k; rear-most x 191 vs 193 drawn; cap slope 14.4 vs 9.9 deg, drawing 23.5) but changes 1,212 px inside the protected face mask, all at the hair/skin edge (temple, ear, jaw outline; eyes/nose/mouth untouched). Should the face gate allow hair-edge pixels like these, or stay strict (0 px)? Files: work/charlie_r1/tmp/opus_c5/head/build/oc5c.glb, head/view/heads_oc5c.jpg, head/view/facediff_oc5c.jpg. (judge, Charlie c5)
   Update after Astra c6: two more held-back head trials hit the same gate. ac62 (16 new rear curls) won the back view from both readers but changed 120 px at earlobes/jaw/neck; ac61 (cap tilt) won 5-3, slope 16.2 deg vs 23.5 drawn, but 300 px changed. Charlie's head work is paused until you decide the gate. Sheet: work/charlie_r1/tmp/astra_c6/ac_jade_sheet.jpg (drawing vs held-back ac62).
4. Max picking hand: after porting the smaller standing hands to the guitar build (am60), the picking hand projects 61 px vs 72 drawn in front (am59 was 67) and 56 vs 78 in 3/4. Readers still preferred am60 (2 wins, 2 ties), on wrist angle and cuff. Fine as is, or lengthen the picking hand only? (judge, Max r5)
5. Max sleeve tops: still puffy/inboard (front cap 46 px vs 26 drawn). Five tries lost over rounds 3-5 (stripes hook near the underarm). Fable is trying a different construction overnight (max-r6); if that loses too, this is left for your eye. (judge, Max r5)
   Update: Fable's fm60 (separate sleeve panel, straight stripes, clean seam at 28 deg) tied 11-11: won both 3/4 close-ups (no kink/flap/hooks, drawn cap widths), lost the front close-up (seam reads as a strong diagonal, shoulders squarer). Fable: the real gap is the shoulder dome/armpit shape, not the seam. Your call: take fm60 as is, keep om42a, or ask for a shoulder/armpit reshape. Files: work/max_r1/FABLE_MAX6_REPORT.md, tmp/fable_max6/build/fm60.glb (+ fm60g guitar), blind plates tmp/fable_max6/blind/fm60.

6. Jade's 3D bun: seven turns overnight (a Opus, b Astra, c Opus, d Astra, e Opus, f Astra, g Opus). Recommended: **bun f** (Astra) - round messy ball attached to the crown, hair swept up into it, numbers within ~2% of v5 in profile and front mound, v5-thick pencils crossing inside the knot with tips exiting below (your pencil note). Readers: f beat e 10-4, beat g 8-2; still slightly prefer b's smoother profile and d's front crest. **bun g** = f polished (no crown spike, no crown-to-bun dip, clean strand texture, taller front mound .063 vs .048) - lost to f at sheet size but cleaner up close. Pick f or g (or say what's off). Both carry the new jacket (patch + chest fix). Known open: right-profile blue cap low; pencil colour order differs from the right-profile painting (the two v5 profiles disagree); pencil grip in animation untested.
   Sheets: assets/concepts/jade_turn_r2_bun/3d_f/sheet.jpg, 3d_g/sheet.jpg (also 3d_b..3d_e).

## To do when tracks settle
- (done in bun d-g) Apply Jade body tags to the winning bun build: work/jade_r15/tmp/astra_j6/combine.sh <bun.glb> <out.glb> aj60 aj61 (+ aj62 feet?).
- New Jade body candidate: work/jade_r15/tmp/astra_j6/build/aj6_core_j1c.glb (5-3 over oj_core_j1c; chest smudge fixed 6-0).

## Sheets
- Max r5: work/max_r1/tmp/astra_max5/am_jade_sheet.jpg (om42a standing, am60 guitar)
- Jade body j6: work/jade_r15/tmp/astra_j6/aj_jade_sheet.jpg
- Charlie c5: work/charlie_r1/tmp/opus_c5/oc_jade_sheet.jpg

## Jade's decisions, 2026-12-09 (queued for next session; do NOT start until then)

- **Q2 Jade 1420 MHz sleeve patch:** centre it as seen from the PROFILE view (not front-first). Next Jade-body round re-places the badge to the profile centre.
- **Q6 Jade bun:** f over g. f looks pretty good from the front. Next: Astra round on bun f to improve it from ALL angles (profile, 3/4, back, high) while keeping the front read.
- **Max shirt:** Astra round to make Max's shirt look the way you would expect a real shirt to look (sleeves, shoulder, armpit, folds). Downloading a ready-made shirt/garment model (licence-checked, credited, e.g. Sketchfab CC0/CC-BY, Poly Haven, Quaternius) is approved and encouraged. Supersedes the open sleeve question (Q5).
- **Max eyes:** Astra round to make Max's eyes look more balanced (left/right symmetry in size, shape, placement). Covers Q1 (eyeliner) in spirit; keep head gates.
- Still open from the morning list: Q3 (Charlie face-edge gate), Q4 (Max picking hand length).

## Results of the 12-09 rounds (afternoon)
- Badge (j7, aj70): profile-centred = drawing; front/3/4 slide to sleeve edge; back now readable "20 Hz". On all Jade builds incl. bun j.
- Bun: h (Astra) -> i (Opus) -> j (Astra). **Recommended: bun j** (assets/concepts/jade_turn_r2_bun/3d_j/sheet.jpg; work/jade_bun/3d_astra_j/build/oj_core_j1c_bun3d_j_aj7.glb). Open: nape jagged lower edge, b still preferred in profiles for rounder outer coil; pencil retention in animation untested.
- Max eyes (r8, am80): balanced, readers 9-0-15. Kept.
- Max shirt (r7, am70): real-shirt refit, caps = drawn width, readers tied 12-12; collar V deeper than drawn. **Open Q7: new shirt (with V fix) or old shirt?** Combined builds: work/max_r1/tmp/astra_max7/build/eyes_am70.glb / eyes_am70g.glb (new shirt + new eyes); old shirt + new eyes: tmp/astra_max8/build/am80.glb / am80g.glb.
- Still open: Q3 (Charlie face-edge gate), Q4 (Max picking hand).
