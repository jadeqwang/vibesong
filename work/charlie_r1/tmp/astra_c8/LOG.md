# Charlie c8 head
- Read the C5/C6 reports, local logs, three requested skills and character canon. Work starts on oc5u. C5 profile, C6 cap tilt and sixteen C6 rear locks are available. C6 warns of five remote profile body pixels when a new draw primitive is appended.
- Setup correction: the first setup invocation followed C6's script-local cd and refreshed its existing setup files/links. Re-ran from an owned copy in c8. No C6 character geometry or renders were edited.
- ac8a integrated oc5c, reseated the 16 ac62 locks and applied the ac61 tilt about the rear band. Profile outline .8744, slope 21.0°, rear x 194. Back width 128 and nape 20.2. The rear edge shows scalp. Exact FCL triangle contacts peak at 425. Quantified 167/262/102/0 torso-and-lower differences in the four turns. Same-session oc5u control exactly reproduces archived oc5u. Prior ac61 produced 177/252/110/0 under the same test. Checking shadow caster bounds and solving cap clearance.
- ac8b closed the visible rear-band scalp gap and retained 131 px of back width, with profile rear x 193. Corrective seating eliminated neutral ringlet contacts but the scalp and a temple morph still collided during motion (max 83). Shadow-disabled diagnostic isolates the below-collar differences to dynamic lighting: four zero counts in that diagnostic. Production gates still use the original lighting.
- ac8c is the third sculpt. Corrective fitting now includes camera-specific morphs and curl springs. Exact triangle test passes 76/76 states with 0 contacts. Two independent blind readers have the side-swapped 14-panel packets. No additional aesthetic sculpt after this tag.
- Both blind readers finished and identified all four controls. Across the eleven comparisons with oc5u: 19 wins, 2 losses, 1 tie. Both preferred oc5c to c8 in the separately judged profile. Finished modeling under the stop rule.
- Matched canonical portrait replays use separate Godot processes for neutral and expressions. Archived oc5u reproduces byte-for-byte in the 14 decoded portraits; combining shot lists had introduced expression differences, so the final audit uses the split replay. New head: 24,629 changed face-mask pixels, including 233 in the conservative brow guard and 12 other strict pixels. All portrait pixels below collar unchanged. Four stock-lit body turns have 120/207/90/0 below-collar changes. Hold the candidate.
- Ran combine.py successfully on the actual c7 final in c8's folder; verified all 272,834,775 original non-head buffer bytes on each source, as well as original body/rig/material records. Generated the four-view Jade sheet and native face overlay maps. The original 7-pixel dark speck is absent in the new rear turn.
- Corrected the guard labels after inspecting the profile at native resolution. The automated profile brow landmarks fell on the eyelid. Traced the visible profile eye (including crease) and brow separately, then audited features outside the canonical mask as well. Final canonical split is 24,380 allowed hair-edge pixels and 249 strict pixels: 13 eye, 224 brow, 12 other interior. All-image feature guards record 13 eye and 399 brow pixels. Nose and mouth 0. This supersedes the earlier provisional feature split.
- Tested the separate HatOff stow morph. The cap is clear in the 76 seated-cap ROM samples. During cap stow it intersects at weights .5, .75 and 1 (417, 573, 214 triangle contacts). The source also intersects, but this remains a failure in c8. Actual c7 review merge rendered 168/192/70/0 below-collar pixels against c7.

## Rebuild and review

Run from this folder. `bash setup.sh` prepares the local no-focus viewer and canonical links. `source env.sh` selects the Charlie venv and c8-local caches. To regenerate the final delta and GLB:

```bash
uv pip install --python "$P" --cache-dir "$TMPDIR/uv" --target "$TMPDIR/fcl" --no-deps python-fcl==0.7.0.11
"$P" scripts/build_head.py
"$P" combine.py build/oc5u.glb build/ac8_final.glb
"$P" scripts/rom.py ac8_final
./turn.sh ac8_final
./gates.sh ac8_final
```

The material diagnostics use scripts/shotlists.py and the two ac8 ID shaders. The final review-mesh geometry and the ac8c tag are identical. Both the final split replay and the trial received 39/39 + 39/39. Each native mask overlay colors the exact changed pixels. Ranges in the coordinate files are zero-based and inclusive.
- Native turnaround skin masks add 147/111/23/94 changed hair-contact pixels, all enumerated separately. Verified every final report link, all four control payloads, every coordinate run sum, and the five delivered review-image files. Final and both earlier trial scorers completed at 39/39 on each pass.
