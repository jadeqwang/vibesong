# head sub-task LOG (resumed worker)
- 23:53 resumed: rendering ac4zr baseline
- 23:55 ac4zr baseline rendered (0 px diff vs astra r_ac4z). oc5a built (apply fit_all.json), rendered, measured -> meas_oc5a.json. profile outline IoU .807->.857, rear_x 209->197 (drawn 193), cap slope 8.7->14.5 (23.5); back/front ~unchanged
- 23:56 oc5a SHOWS SKULL GAP under cap rim (back + profile): rear-hair z compression pushed hair inside skull (fit penalised cap-vs-skull only). Added Skull clamp (deform.py, param clamp=0.004 m) -> oc5b = fit_all + clamp; gap closed visually. view/heads_oc5b.jpg
- 00:00 fit2.py (Powell with clamp inside, hy0/hy1 free) -> p_oc5c.json (hy0 1.335 hy1 1.385 hz .494). oc5c built+rendered, meas_oc5c.json
- 00:00 oc5c looks clearly closer in profile (rounded tucked rear curls, cap tilt), back ~unchanged; zoom view/zoom_oc5c.jpg no skull showing. Wrote gates.sh + score_locked.sh (astra_c4 gates adapted; baseline ac4z). Running gates oc5c.
- 00:04 oc5c gates: FACEPROOF FAIL 1212 face px (606 profile_r temple hair edge; 20-76 elsewhere at hair/ear/neck edges; high_front cap edge). Scorer W15 resolved to astra_c4 via symlink -> copied ac_run15.py/ac_masked.py locally (removed the empty stray astra_c4/metric/out/oc5c dir it created). Next: skin-proximity protection weight on hair deformation.
- 00:08 oc5d (p_oc5c + prot [12mm,40mm] face z>-0.01/ears/neck<1.45): face px 784 (profile_r temple 395). Adding wider prot + cap front freeze -> oc5e
- 00:11 oc5e (wider prot + cap front freeze): face px 458 (profile_r 242). Adding hairfreeze z [-0.07,-0.04] (hair+cap forward of the ears untouched) -> oc5f
- 00:13 oc5f (+hairfreeze z<-0.04): profiles 0 face px; ~210 px left at jaw/neck edges behind ear in front/q34 (lower side curls). oc5g = + side-only low freeze yfreeze [1.45,1.48,|x| .03-.06]
- 00:15 oc5g: no real gain (q34 jaw-edge px come from rear-centre nape curls). oc5h = p_oc5f + yfreeze all-x [1.43,1.46] (gives up the lowered nape compression)
- 00:22 oc5h (all-low freeze): still ~135 face px at ear/jaw edges. Null test oc5nul (1 rear hair vertex moved 0.1 mm) -> 0 face px, so residual is real geometry (side/rear hair behind ears). Next: drop x-narrowing (sx=sxa=hx=1)
- 00:24 oc5i (no x-narrowing): ~125 face px. oc5j = oc5i + hairfreeze [-0.11,-0.08] (only the rear-most hair/cap deform)
- 00:26 oc5j: 76 face px, all at jaw line below earlobe in q34 views (nape hair). oc5k = oc5j + yfreeze [1.46,1.50]
- 00:29 oc5k: FACEPROOF 0 px in face (14 portraits), 108,971 px changed above collar elsewhere
- 00:29 oc5k turnaround measured (meas_oc5k.json): profile IoU .845 (ac4z .807, oc5c .873), rear_x 198 (193/209), slope 9.9. Refit under full protection next (fit2 -> oc5l)
- 00:31 oc5k turnaround: real skin unchanged; turn_face 'warm skin' hits (profile 1043, back 3354) are all on the beige cap (classifier false positive, see view/turnskin_oc5k.jpg). Refit under protection (fit_prot.json) was worse -> discarded. Scoring oc5k.
- DONE. oc5k: canonical 39/39 unmasked + 39/39 masked (ac4z 39/39); faceproof 0 face px in 13 portraits + neutral blink (108,945 px changed above collar, cap/rear hair only); turnaround: no real skin changed (cap false positives).
  oc5c (best silhouette: profile IoU .873, rear_x 191 vs 193 drawn, cap slope 14.4 vs 23.5) FAILS face proof: 1,212 face px (hair/skin edge at temple in profile_r 606, ear/jaw edges elsewhere). Not scored.
  Back view: no variant improved it (outline IoU .919-.921, width 138-139 vs 130, bare neck 21.6 vs 20.1). Lightening back curls not attempted.
