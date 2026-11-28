# charlie_hair_trim: three shorter hatless hair lengths for Charlie (T1/T2/T3), 2026-11-27
Brief: Jade "not that poofy, just a little longer than Ricky's" -> T1 ~3cm, T2 ~5cm, T3 ~7cm; fix headband fringe, black sideburn
blocks, nape seam, grey tone. Selectable length (cfg/flag) in Godot + engine; default unchanged; backup charlie.glb.pre_trim.bak.
Stills per variant both runtimes + page sections. No publish/commit. Don't touch walk_weight dirs.
Scratchpad: /tmp/claude-1000/-home-jade-Documents-vibesong/a4c80563-f87c-4c35-b652-69cb66aec94c/scratchpad/h (prev agent) + t/ (mine)

## Log
- start: read charlie_hair.md, hair_hatless.py, anime sheet, Godot h2 sheet (current = big poofy curls).
- design (prototype scratchpad t/trim.py, run.sh VAR tag, zoom.sh): per variant a new mesh hair_hatless_<T> =
  (a) scalp shell: copy of every body face the runtimes drop while hatless (cap + faces touching the new hide list: ring, shards,
  ALL old hair incl. front fringe down to brow_z 1.477, temples, nape 1.348-1.42, ear-top shards), non-seam verts relaxed (membrane)
  + projected onto a skull superellipsoid (c 0,.01,1.484; r .100/.117f/.102b/.094, n 2.6); same weights as body (cap->Head);
  painted vertex colours: skin / painted short hair above a hairline curve hl(az) + streak noise in bake, painted brows, seam
  verts keep body texture. (b) curls: the existing poofy graft G (hair texels only) cut at cut(az)+noise, radially compressed toward
  the shell: h' = T(1-exp(-H/T)) + 0.7*detail (H = smoothed thickness), tucked at cut. Joined, one 2048 texture.
- a7 T2 looks right (Eevee). Next: T1/T3, fold into hair_hatless.py (mode trim), export 3 extra nodes.
- 14:00 coordinator: real photos inputs/rna_band2/3.png (Charlie = grey flat cap): short close-cropped dark-brown, ears + short
  sideburns exposed, short nape -> T1 = photo match (tlen 1.0 cm), T2 = slightly longer (1.6 cm, sides above ears), T3 = short curls (2.6 cm).
- 14:30 MERGED into tools/hair_hatless.py (trim section, build() -> TRIMS; cfg hatless_hair {"trims": [T1,T2,T3]}); rig.py export
  selects TRIMS. EXPORTED charlie.glb (46 MB; default hair_hatless node identical: 52075 v / 5800 hide). Backups *.pre_trim.bak
  (hair_hatless.py, rig.py, cfg/charlie.json, characters/charlie.glb, engine assets/cast_gltf/charlie.glb, hero.gd, cast_gltf_guitar.js, render.js).
  Wired: Godot hero.gd `--hair T1` (exact node name; others hidden); engine ?hairlen=T1 (render.js --hairlen) in cast_gltf_guitar.js.
  Engine asset: only charlie.glb copied + MANIFEST line (not full sync.sh: other agents' assets untouched).
  NEXT: Godot + engine stills per variant, pages.
- 14:35 nape hide extended to the collar (nape_lo 1.330, non-shirt texels); brim-merge tried (merge=0.0015: worse lines in Eevee) -> off.
  Re-exported + engine asset copied (md5 65d2.. -> see MANIFEST). Default hair_hatless node unchanged.
- 14:50 DONE. Stills: Godot bakeoff/godot/out/trim/sheet_T{1,2,3}.png (+ T?/ raw, shots.sh with GARGS="--hair T?"), head clips
  out/trim/clips/head_{def,T1,T2,T3}.mp4 (84.4-86.0, head:charlie:q34:0.8). Engine engine/out/dev/engine_gltf/trim/sheet_T?.png
  (closeup.mjs --bone HeadTop_End --local 1 --dist 32, q gltf=v3&hairlen=T?; show still via render.js --stills ... --hairlen T?).
  Pages: bakeoff_local VER 2026-11-27bk5 (trim section: abswitch clips + still toggle), bakeoff_engine_local VER 2026-11-27eg5
  (eg4 assets hard-linked to eg5 names; still toggle). Sections live in <page>/trim_section.html (@@VER@@), inserted by both
  make_page.py at write time (backups *.pre_trim.bak, index.html.pre_trim.bak). Spend $0 (no fal). Not committed/published.
  Weak: painted sides/back flat in extreme close-up; faint line where curls end over painted sides; scan brows blocky; small dark
  marks at ear rims; collar edge jagged (shirt scan); forehead faint crease in Blender previews (not seen in Godot); glb 24->46 MB
  (3 extra 2048 PNG textures); r10 voxel cast untouched; mesh QA covers body node only.
