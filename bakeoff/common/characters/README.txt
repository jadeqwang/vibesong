bakeoff/common/characters -- rigged heroes for the Godot bake-off (2026-11-26, assets agent)

FILES
  jade.glb, max.glb, charlie.glb   one skinned mesh each (Hunyuan3D textures, 4096 px, embedded), one skin, no animation
  check/<hero>_contact.png         rest front/side/back + dominant-bone maps; test pose (L arm overhead, R arm bent + finger curl,
                                   L hip 70 deg / knee 95, R knee 50) + right-hand close-up
  ../props/strat.glb, acoustic.glb guitar props with empties (see props note below); ../props/check/guitars.png

UNITS / FRAME   metres, +Y up, character faces +Z, character LEFT = +X, feet on y=0, rest = neutral A-pose (Max, Charlie) /
                arms-down relaxed pose (Jade).
HEIGHTS (full bbox incl. cap / pencils, as the engine heights are): Jade 1.600, Max 1.6257, Charlie 1.5936
                (= 1.60 x cast_r10 meta.height ratio: max 70.76/69.64, charlie 69.36/69.64).

BONES (Mixamo names, no prefix)
  Hips > Spine > Spine1 > Spine2 > Neck > Head > HeadTop_End
  Spine2 > Left/RightShoulder > Arm > ForeArm > Hand > Hand{Thumb,Index,Middle,Ring,Pinky}{1,2,3}
  Hips > Left/RightUpLeg > Leg > Foot > ToeBase > Toe_End
  Spring chains (children of Head):
    Jade:    Spring_Bun1 > Spring_Bun2 (bun; the pencils are rigid on Bun2), Spring_HairL1 > L2, Spring_HairR1 > R2 (face-side locks)
    Max:     Spring_HairTop1
    Charlie: Spring_Cap1 (whole cap, rigid), Spring_HairBack1 > Spring_HairBack2
  Every vertex is weighted (no glTF 'neutral_bone'); max 4 influences.

SOURCE / CREDITS (all generated for this project, no third-party assets)
  Max, Charlie: A-pose front images made with fal nano-banana/edit from the r10 cast renders (engine/out/review/chars3d_r7/r10/*),
    then fal Hunyuan3D v3.1 pro image-to-3D (raw in bakeoff/common/_raw/, untrusted). No guitar/strap in the body.
  Jade: the r9 source mesh of the r10 cast (gen3d/raw/jp_mv/hy31_mv4j_s7, Hunyuan3D v3.1 from the paper drawings); its texture
    was repainted where the approved r10d voxel paint differs from the raw voxelisation (canon: no back stripe, one chest dot,
    left-only 1420 patch, RARE EARTH back, eye whites, brows, strand) -> tools/texfix_jade.py. The mangled Hunyuan pencils were
    removed and rebuilt as geometry: two yellow pencils crossing in an X through the bun, caps up, PINK on her right (-X),
    BLUE on her left (+X).
  Guitars: modelled procedurally in Blender (tools/guitar.py), real dimensions.

HOW (tools in bakeoff/common/tools/, configs in tools/cfg/<hero>.json)
  prep.py (scale, centre, decimate to 120k tris) -> rig.py: rough landmarks refined to mesh cross-section centres, fingers from a
  PCA of the hand; Blender heat weights computed on a 6 mm voxel-remesh proxy (scaled x20), transferred to the textured mesh;
  cleaned: side lock, arm = voxel-connected component below a cut across the upper arm (minus a separating cylinder where
  Hunyuan fused sleeve and torso), arm verts carry only arm-chain weights past the cut, body verts carry no arm weights, arm bones
  never medial of the shoulder joint, faces bridging fused arm/body contact deleted, spring regions by masks, 3 smoothing passes,
  top-4. check.py renders the contact sheets from the EXPORTED glb.

KNOWN WEAKNESSES
  - Faces/bodies of Max and Charlie are NEW Hunyuan generations from an image edit of the r10 renders: same outfit, colours and
    general look, but the faces are not the r10 (Meshy-retextured) faces; Max's head reads a bit small, Charlie's tee boxier.
  - Jade keeps the approved r9/r10 face and outfit, but her rest pose has the hands resting on the cargo pockets (fused in the
    mesh): the hand/pocket contact faces were cut; since 2026-11-26 (godot_fix_thigh) prep.py welds before decimating and
    tools/fill_cuts.py closes every cut hole (0 open boundaries; patches use material 'patch'), and and her fingers
    are a fused mitten (finger bones exist but curl poorly). A fully A-posed Jade was generated too (_raw/bakeoff_3d/jade_hy31)
    but its face lost the likeness (blank dark eyes), so it is not used.
  - Shoulders under extreme raises (>100 deg) stretch; small holes in the T-shirt/shirt side where sleeve and torso were fused.
  - Hunyuan fingers are partly fused; grips will read as mitten-like at close range.
  - A few tiny loose specks on Charlie's jeans.

2026-11-26 godot_fix_guitar: max.glb / charlie.glb rebuilt with the welded prep.py + rig.py "fill_cuts": true (side/elbow cut
holes and UV-seam cracks closed: mesh QA holes 3038/3032 -> 0/0). Old files: *.glb.pre_guitar.bak; anims rebaked (old in
../anim/_bak_pre_guitar/). Fingers are still a thumb + fused finger block (curls fine with the guitar poses; not split per finger).

2026-11-27 charlie_hair: charlie.glb has a second skinned mesh `hair_hatless` (curly hatless hair grafted from a hatless
Hunyuan3D head, tools/hair_hatless.py, cfg "hatless_hair"; run by rig.py or standalone on _work/charlie/rig.blend). Runtimes hide
it while the cap is on and, while it is off, hide the body faces listed in its node extras `hide_body_verts` plus the cap faces.
The body node (first skinned node), skeleton and anims are unchanged (byte-identical body data). Old file: charlie.glb.pre_hair.bak.

2026-11-27 jade_wings: jade.glb rebuilt with cfg "wings" {apex_dz 0.05, smooth_extra 30} (rig.py): Jade's "bat wings" (skinned
jacket membrane from the upper arm to the waist when the arms lift) came from the fused armpit: above the old cut there was no
inner-sleeve wall, sleeve and torso joined at a front and a back crease. Now split along the crease plane up to armpit_z+0.05 and
filled (fill_cuts), stray arm/torso verts fixed by neighbour majority, unweighted verts copy the nearest same-side weights,
30 extra smoothing passes over the shoulder band (not across the slit). Head/face weights + texture unchanged. Skinned strand
edges 250 -> 4. Old file: jade.glb.pre_wings.bak (+ anim/_bak_pre_wings/, _work/jade/*.pre_wings.*, tools/rig.py.pre_wings.bak).
2026-11-27 charlie_hair_p13: extra node hair_hatless_P13 (2013 interview-photo cut: nano-banana-pro views -> hy31 4-view graft, uncompressed; natural texel-painted brows, rebuilt forehead). Godot --hair P13, engine --hairlen P13. Other nodes byte-identical; old file charlie.glb.pre_p13.bak.
2026-11-27 v6 (P13c + mc_wings): charlie.glb: P13c is the default hatless hair (hair_hatless_P13 with edge_clean: ear/quiff/forehead
fleck/cheek fixes, darker tone, matte skin: shell_matte, shell faces get a 2nd material <node>_skin); old file charlie.glb.pre_p13c.bak. max.glb / charlie.glb rebuilt
with cfg "wings" (rig.py; same fix as jade_wings plus med_x = no arm weights medial of the shoulder, upleg_zmax = no leg weights high
on the back). Max {apex_dz 0.03, smooth_extra 40, med_x 0.04, upleg_zmax 1.0}: apex 0.07 left a blue fill flap in the back armpit
when the arm is forward, 0.03 has none (a plain unstriped light-blue armpit patch is still visible very close up). Charlie
{apex_dz 0.09, smooth_extra 50, plane_in 0.035, med_x 0.045, upleg_zmax 1.0}. Clip strands max 99 -> 19 (2 jacket, 17 pre-existing
crotch) / charlie 34 -> 1. Old files *.glb.pre_wings_mc.bak (+ cfg/*.pre_wings_mc.bak, tools/rig.py.pre_wings_mc.bak); anims rebaked.
Engine copies: engine/assets/cast_gltf/max_w.glb / charlie_w.glb, used by ?gltf=v6 (render.js --gltf v6); strap code
engine/src/core/heromodels/cast_gltf_strap.js (--strap v2). Review: docs/pages/bakeoff_engine_local (page 2026-11-27eg10).
2026-12-02 jade_down (unit JADE, engine/checkpoints/native_drop_a2_jade.md): jade_down.glb = Jade with her hair DOWN for act 3 after
the drop (canon: bun with pencils OR loose hair with the pencils in hand, never both). Built by bakeoff/act3_jade/tools/make_down.py
(+ act3_jade/jade_down.json) from _work/jade/rig.blend: bun + bun pencils deleted (bun hole closed, material bun_patch), the loose
hair grafted from the existing hair-down Hunyuan3D scan gen3d/raw/ja_mv/hy31_mv4j (face ICP, hair-colour matched, trimmed to mid
back, sheared onto her back), second skinned mesh `hair_down` with 3 new spring chains Spring_HairBack{L,C,R}{1,2}. The 61 jade.glb
joints are identical (TRS + inverse binds): jade.glb clips play unchanged. jade.glb itself is untouched (used before the drop).
Hand-held pencils: ../props/pencil.glb (nodes pencil_blue / pencil_pink, act3_jade/tools/make_pencil.py), held by the playthru
hand_prop layer (act3_jade/jade_cast_fragment.json).
