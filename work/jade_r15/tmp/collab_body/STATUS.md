# COLLAB body: Jade body + clothes rebuild (tags xjb*, this folder only)

Brief: coordinator message 2026-12-07 night (Jade approved: "rebuild her... as close to the turnaround as we possibly can").
Inputs (read-only): pin work/jade_r15/build/jade_r15.glb (= r38x1) + jade_r15_look.json; head shots build/r38x1_shots.json + r38x1_base.npz;
drawing assets/concepts/jade_turn_r2/body_turn.png; full-body cams work/jade_r15/tmp/fullbody_r38/align.json (front/q22/p90/back renders).
Method copied from Max/Fable (neck_fable/xmn_neck.py build(): NeckTop clipped head neck + MPFB body + Hermite strip + ramp texture) and
Charlie (neckexact f32 Neck chain, garments via mhclo on MPFB topology).

## Plan
1. jb_rig.py (CPU Blender): MPFB FEMALE + own mixamo rig + weights + faces/UVs (+ later clothes via mhclo) -> rig npz.
2. jb_rigbody.py: Jade Body prim keeps only head/neck tris (POSITION accessor untouched), JadeNeckTop + JadeBody (MPFB docked under the
   head's neck ring), body joints moved to the rig (Neck/Head/eyes/HeadTop/Spring_Hair keep global; f32-exact Neck), old garments removed.
3. render (isolated godot copy ./godot, gpu_yield) at fullbody cams; sheet; head proof (39/39, pixels above the neck).
4. clothes: jacket, crop top, cargo pants, sneakers, headphones (libraries), decals, physics check.

## Facts measured
- Drawn sole in model coords (align.json): front -0.073, profile -0.085, back -0.093 m (q34 -0.118 perspective) -> floor ~ -0.08 m
  (model floor 0 = feet 8 cm high, as found). Hair top drawn 1.645-1.647 vs model 1.648 (scale consistent).
- Head cams (r38x1_shots): front pitch -1.40, q34 -1.40/-1.27, profile roll +1.37/-2.37 -> head rest nod ~1.6 deg (Max 5.0, Charlie 1.75).

## Log
- 2026-12-07 night: start; read docs/skills; folder created.

- 12-07/08 night: jb_rig.py (MPFB female + mixamo + mhclo clothes) -> rig/xjb03c.npz; jb_rigbody.py docks MPFB under r38x1 head
  (zc=1.352 keep_dz=.005, scale 1.0617) -> build/xjb03.glb (bare), xjb03c.glb. CPU sheet IoU bare body vs clothed drawing f.55 q.50 p.44 b.53.
  Body material look: tools/mklook.py -> audit/look_b.json (face-UV paint effects OFF on JadeSkinPaintBody; fixes white shoulder patch).
- Pants: jb_pants.py (elvs_gored_elephant_pants CC-BY, slab-fit to drawn front/profile, hem break, iterated push_out clear .010 x3,
  profile rows occluded by sleeve/hair masked, snug waistband) -> garm/pants4.npz; z-buffer CPU preview tools/zprev.py view/_z4.jpg:
  no body poke-through in any view. Remaining: horizontal ripple (slab noise), pockets/straps/buckles, texture, weights to glb.

- 12-08 ~00:45: garments v1. Top jb_top.py (halter CC0, crop z 1.054) -> garm/top2.npz; jacket jb_jacket.py (fisherman sweater CC0: slab-fit
  to the drawn jacket mask (seg 'jacket' = hole-filled silhouette), profile front edge only (hair hides the drawn back), hem .983, cuff .795,
  open front cols 212-265 with straight snapped edges, 3.2 cm stand collar) -> garm/jacket3.npz. Pants -> garm/pants5.npz (UVs split per leg).
  Shoes: Max's White Sneakers 6k (dl/sneakers_max) via tools/jb_libshoe.py len .29 wid_s 1.45 ht_s 1.15 -> garm/shoes2g.npz, tex jb_shoetex.py.
  Headphones CreativeTrio CC0: jb_headphones.py kyb=1.5 tilt=-80 kxb=1.3 kx=0.9 -> Rapier settle jb_hpphys.py (phys/hp_phys.mjs, 95 convex
  pieces, 250 g): max move 4.1 mm, rot 1.3 deg, speed 0, 63 verts in cloth contact, 0 inside skin -> garm/hp2s.npz.
  Textures jb_bake.py (projection of the drawing, z-buffer visibility, facing^20; jacket palette-cleaned + procedural orange bands + canonical
  decals from decals.json at DRAWN size) -> tex/b6. Dress jb_dress.py -> build/xjb05.glb (feet hidden in shoes).
- xjb04 (no headphones) sheet view/xjb04_jade.jpg IoU (hole-filled drawing mask) f .840 q .739 p .787 b .812 mean .794.
  dressed vs bare head renders: changes only below row ~680 (collar/jacket), 0 px on head.
- Hair hides the back decal: in the back render 0 px of the blue dot are visible (model hair hangs to the waist; drawing's hair ends above it).
- Drawn decals are smaller than the costume spec: back dot 13.8 vs 19.7 cm, chest dot 2.4 vs 5.1 cm, patch 7.8 vs 10.9 cm (used drawn).

## Log 12-08
- xjb06/07: radial sleeves with cuffs, toptex ribbed knit + neck lift, clean pants tex v1, headphones raised (cz 1.32), Rapier ok.
  xjb07 IoU f .848 q .743 p .797 b .811 mean .799; head renders change only from row 666+ (collar/headphones). Reported to main.
- xjb08 (building): tools/straps.py (drawn strap bands -> garm/straps.json), tools/pdetail.py (bands + pocket rects, shared),
  jb_pantsdetail.py (pocket bulge 11 mm + flap, strap relief), jb_pantstex.py parametric (no projection), jacket front snap all verts,
  jb_shoetex layered sole (drawn 8/13/19 mm, scaled by sole_h/0.014; build uses 0.018).

## RESUME
- Build: `./build_dressed.sh TAG` then `./render.sh build/TAG.glb audit/body4.json audit/out/TAG/body audit/look_b.json` and
  `./render.sh build/TAG.glb audit/head_shots.json audit/proof/TAG audit/look_b.json`; sheet: tools/sheet.py audit/out/TAG/body TAG view/TAG_jade.jpg audit/TAG_sil.json
- Head diff vs audit/proof/xjb03 (expect changes only below row ~660).
- Next: xjb08 sheet + message main; score proof (NORENDER flock); ROM poses; judges (sonnet, both orders, vs prev); commit text.
- xjb08 done (sheet view/xjb08_jade.jpg, IoU mean .796, head 0 px; jb_top2 body-built crop top; jacket facing; straps merged;
  cover.py skin hiding; tools/rom.py -> audit/xjb08_rom*.json). Coordinator xjb09 list: pants from scratch (body/leg based, straight
  wide legs, soft vertical folds, hem stack, crisp pockets); matte short mock neck; jacket trims (epaulettes+button, stand-collar
  front tab+button, zip strips); greyer chunkier shoes. Working on jb_pants3.py (parametric superellipse leg tubes from drawn widths).

## Log 12-08 (resumed after the disk-full crash, new agent)
- jb_pantstex.py AO ray casting now chunked (3000 pts/call): the unchunked run was the 20 GB job. All CPU builds now run inside
  `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=2G` (RAM 30 GB shared). Mock neck: TOP_ARGS="neck=1.338" (was 1.35,
  just above the front collar 1.326; drawn black band only shows a few mm above the white collar/tab).
- xjb09 first pass (build_dressed2.sh: jb_shoe3 modelled sole 44 mm (black lug outsole + off-white midsole + groove), upper lifted 26 mm,
  grey mudguard/toe/heel overlays; jb_pantstex AO = point-cloud ray march (no trimesh rays; whole build < 3 GB); top neck 1.338):
  IoU f .847 q .764 p .816 b .816 mean .811. Seen: horizontal banding on the pants (drawn-edge noise: radius +-5 mm every ~4 cm),
  strap/buckle relief spikes, garment materials were on default film_soft (look keys are exact material names: JadeTop2Mat etc.) ->
  audit/look_b2.json adds matte JadeTop2Mat / JadePants2Mat / JadeJacket2Mat (garments only; head looks unchanged).
  Next pass: zsm=16 rows edge smoothing, strap 1.5 / buckle 3 mm soft relief, shoe upper x1.25 taller.
- xjb09 DONE (sheet view/xjb09_jade.jpg; renders use audit/look_b2.json): build = TOP_ARGS="neck=1.338" PANTS_ARGS="stack=0.008 sdec=0.06"
  DETAIL_ARGS="buck=0.0015" TRIM_ARGS="zip_w=0.008" ./build_dressed2.sh xjb09 (all under the 8 GB scope).
  IoU f .847 q .766 p .804 b .805 mean .806 (xjb08 .796). Head: pixel diff vs bare xjb03 only on garments/headphones (first changed
  row 684-727 of 1024, all cloth; audit/xjb09_headdiff.json); scored proof CELLS 39/39, head LPIPS identical to bare in all 9 shots.
  Still off: profile orange strap fragments over the lower pocket; jacket open-front edge ragged (white bits); shoe upper toe reads as a
  flat white blob (laces/panels missing); epaulettes barely read; hem stack weak; hair hides back decal (J1 open).
- ROM xjb09 (audit/xjb09_rom_hide.json, hide=1): pants 0.4 % inside at rest (worst 14.6 mm, waist), step 0.54 %, crouch 2.8 % (worst
  39.5 mm: wide legs through the thighs at 70 deg hip flexion, LBS), lean 0.7 %; top 4.4 % rest (worst 12.5 mm) unchanged by poses
  (+0.4 % arms forward); jacket 0.44 % rest, 1.13 % arms forward. Comparable to xjb08 except crouch (new pants).
- Judges jx09 (judge/jx09/verdicts.md): xjb09 beats xjb08 3:1 (profile view loses: strap fragments, sole reads as a pad).

## HANDOFF TO ASTRA (12-08, coordinator: Astra takes Jade from xjb09 in work/jade_r15/tmp/astra_body, tags aj*; this lead stops garment edits)
Candidate: build/xjb09.glb (render look audit/look_b2.json = look_b.json + matte JadeTop2Mat / JadePants2Mat / JadeJacket2Mat;
look keys are EXACT material names, so garments without a key fall back to default film_soft and look glossy).
Build chain (CPU only, from this folder; ALWAYS inside the memory cap, RAM 30 GB shared, keep each job < 8 GB):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=2G env TOP_ARGS="neck=1.338" PANTS_ARGS="stack=0.008 sdec=0.06" \
     DETAIL_ARGS="buck=0.0015" TRIM_ARGS="zip_w=0.008" ./build_dressed2.sh TAG        (~4 min, peak < 3 GB; SKIP_PANTS=1 reuses pants)
  steps: jb_pants3.py (parametric superellipse leg tubes from drawn widths, zsm=16 row smoothing, folds, hem stack) -> jb_pantsdetail.py
  (pockets/straps relief from tools/pdetail.py + garm/straps.json) -> jb_top2.py (crop top from body surface, neck=mock-neck top z) ->
  jb_jacket.py -> jb_shoe3.py (modelled 44 mm sole: black lug outsole + off-white midsole + groove; upper lifted 26 mm, x1.25 tall) ->
  jb_bake.py -> jb_pantstex.py (procedural navy twill x AO by point-cloud ray march; trimesh ray casting without embree = 8-20 GB, do
  not reintroduce) -> jb_toptex.py -> jb_shoetex.py (mud0 grey mudguard/toe/heel overlays) -> jb_trims.py (epaulettes+button, collar
  tab+button, zip tapes) -> jb_headphones.py + jb_hpphys.py (Rapier settle, 0 verts in skin) -> jb_dress.py (garments + sole, feet/
  covered skin hidden).
Render: ./render.sh build/TAG.glb audit/body4.json audit/out/TAG/body audit/look_b2.json (gpu_yield); sheet: tools/sheet.py
  audit/out/TAG/body TAG view/TAG_jade.jpg audit/TAG_sil.json. Head proof: ./render.sh build/TAG.glb audit/head_shots.json
  audit/proof/TAG audit/look_b2.json; NORENDER=1 tools/proof.py TAG build/TAG.glb audit/look_b2.json; tools/cells.py
  audit/proof/TAG/scores.json (xjb09: 39/39, LPIPS = bare); pixel diff vs audit/proof/xjb03 (xjb09: changes only on cloth, rows >= 684).
ROM: tools/rom.py rig/xjb03c.npz build/xjb03c_rigbody.json build/xjb03c_body.npz pants=.. top=.. jacket=.. hide=1 out=..
Judges: tools/jpack.py TAG_A TAG_B judge/DIR (drawing in the middle, both orders; per-view packs were less position-biased than the
  whole-body pack).
Known off (most visible first): (1) profile orange strap breaks into fragments over the lower cargo pocket (pdetail bands vs pocket
  walls); (2) shoe toe is a flat white blob, no laces / grey multi-panel upper (no CC dad-sneaker found; library_candidates.md);
  sole reads as a separate pad in profile; (3) jacket open-front edge ragged (white bits), jacket a bit puffy; epaulettes barely read;
  (4) pocket flaps / buckles crude; hem too long, stack weak; (5) pants crouch ROM 2.8 % (wide legs through thighs);
  (6) back decal hidden by the hair (J1 hair length open, untouched).
