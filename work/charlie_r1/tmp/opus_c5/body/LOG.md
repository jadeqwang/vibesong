Tue Dec  8 11:50:43 PM CST 2026 oc51 pose-only toe-in, oc52 j45 (pose+upper height .906+jeans -11mm), oc53 j0345; gates running
Tue Dec  8 11:53:31 PM CST 2026 checked: ac4z turnaround poses are per-view (14 limb bones differ between all view pairs) -> per-view toe-in consistent. rerunning gate oc52
Tue Dec  8 11:56:20 PM CST 2026 oc52 gate: portraits 0/13, ROM 0x8, boot pairs 0/12 (fixed broken romshots symlink; gate_pairs.sh = pair step only)
Tue Dec  8 11:59:07 PM CST 2026 oc53 gate: boot_pair_hits 0 12 {"rest_T": 0, "apose_drawing": 0, "arms_down": 0, "arms_up45": 0, "reach_fwd": 0, "stride": 0, "sit": 0, "guitar_approx": 0}
Wed Dec  9 12:01:05 AM CST 2026 oc51 gate: boot_pair_hits 0 12; oc51/52/53 all portraits 0, ROM 0, pairs 0; base pairs 0/12
Wed Dec  9 12:01:28 AM CST 2026 verified: oc52 boots moved 8452/9600 verts (max 15mm, height 196->181mm), foot yaw 5-9deg toe-in; ROM montage tmp/rom52.jpg sane; lace px front 1779->1748, q34 2258->2042
Wed Dec  9 12:02:24 AM CST 2026 built oc54 = oc52 + tee front hem drop [8,20,4,55,15]; rendered
Wed Dec  9 12:04:59 AM CST 2026 oc54 gate: portraits 0, ROM sit=2 FAIL, pairs 0; hem front 501 q34 506; hem edge MAE sum 10.27->10.56. trying oc55 (6mm)
Wed Dec  9 12:07:20 AM CST 2026 oc55 (6mm) ROM sit=2 FAIL -> hem gap skipped
Wed Dec  9 12:07:22 AM CST 2026 wrote view/s_final.png (drawing|ac4z|oc52|oc53). DONE: best oc52, alt oc53; hem skipped (ROM sit 2px)
