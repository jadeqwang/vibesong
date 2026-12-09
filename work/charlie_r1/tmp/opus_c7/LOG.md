Wed Dec  9 03:25:58 PM CST 2026 c7 start: reading c5 pipeline (body scripts bf/make/meas/sheet, gate.sh)
Wed Dec  9 03:28:12 PM CST 2026 setup: body pipeline copied to opus_c7/body (scripts/m7.py, armprof.py). oc5u measures in body/view/m_oc5u.json, arm_oc5u.json
 arms: front/back perpendicular width profile matches drawing within ~1px (upper 42/42); hand bin8 wider 29 vs 19-21 (front/back); q34 near arm upper 31-39 vs 36-44 (4-5px thin)
 legs front: lower legs flare: r80 width L 72 vs 61, outer edges 97/298 vs 106/291; r95 outL 90 vs 104. q34: mid legs shifted left ~12-15px (outL r65 84 vs 102)
 tee hem front 496 vs 502, q34 505 vs 502
Wed Dec  9 03:30:06 PM CST 2026 FINDING: turnaround leg poses have hyperextended knees: front L bend 36deg knee 11cm BEHIND hip-ankle line; back L/R 30/26deg backward; front R/q34 forward 28-43deg; profile straight. feet raised .10-.14 vs .079 (leg-length vs camera). Plan: refit per-view leg pose, forward-only knees, foot global orientation kept, silhouette jeans+boots rows>=600
Wed Dec  9 03:31:50 PM CST 2026 oc71 (leg refit leg_a0+leg_a13, oc5u geometry): front sil .881->.895 boot .834->.868 area 9877; q34 sil .775->.906 jean .731->.897; back sil .877->.899 boot .846->.833. skin in legs 0.
Wed Dec  9 03:35:27 PM CST 2026 oc72 taper .88 (overshoot ankle), oc73 knee-centred taper .87->.98 (geom), oc74 = oc73 geom + leg_b refit all 4 views WB30
Wed Dec  9 03:36:36 PM CST 2026 hands: finger-curl fit (handfit.py) gains IoU +.005 only; model hand area within -7% of drawing, tips match -> hands NOT confirmed, skipped. trying q34 arm twist
Wed Dec  9 03:36:51 PM CST 2026 arms: q34 arm pose fit +.019 skin IoU only (1deg); front/back/profile widths already match -> arm item not confirmed, skipped. next: hem
Wed Dec  9 03:37:39 PM CST 2026 hem: profile hem front 504/502 back 495/496 => hem geometry right; front-view 10px high vs q34 5px low/back 4px low = cross-view inconsistency, not geometric. profile torso: chest 121 vs 112 (model deeper), belly front 4-5px behind drawing rows 380-480. try tee belly push-out
Wed Dec  9 03:38:11 PM CST 2026 oc75 = oc74 + tee belly push 8mm (y<1.05, ramp to 1.13): profile tee IoU .796->.811, front edge matches; q34 tee .902->.900
Wed Dec  9 03:40:58 PM CST 2026 oc75 gates: portraits 0px (13, whole image vs oc5u), ROM 0x8, pairs 0/12. final=oc75 -> build/oc7_final.glb. running head scorer (head/gates.sh oc7f)
Wed Dec  9 03:45:24 PM CST 2026 blind1: oc75 6-0-8 vs oc5u (r1 5-0-2 but r1 FAILED control; r2 1-0-6 control ok). running blind2
Wed Dec  9 03:46:37 PM CST 2026 blind2: oc75 16-0-0, controls 2/2. combined 22-0-8, controls 3/4 (r1 failed control). making sheet
Wed Dec  9 03:47:19 PM CST 2026 report written, committing text files
