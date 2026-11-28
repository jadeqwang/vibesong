# charlie_hair_p13: hatless hair P13 from the 2013 interview photo (inputs/charlie_youtube_interview.png), 2026-11-27
Brief: new length option P13 (Godot --hair P13, engine --hairlen P13), T1-T3 + curls kept; fix brows (lighter natural), hairline seam,
ear-rim marks. Route: nano-banana edit (photo as hair ref) -> Hunyuan3D v3.1 -> graft; test hair/head models if promising. fal cap $5.
Backup charlie.glb.pre_p13.bak; engine: copy charlie.glb + MANIFEST line only. Pages: trim_section.html both. No publish/commit.
Scratchpad: /tmp/claude-1000/-home-jade-Documents-vibesong/a4c80563-f87c-4c35-b652-69cb66aec94c/scratchpad/p (mine)

## Log
- start: photo read: dark brown, straight/slightly wavy, top ~6 cm tousled, swept up+back and to his right with lift over the forehead,
  a few strands forward; sides shorter swept back, hair touches the top/back of the ear; back fuller, tapered to the nape; brows dark
  medium straight natural.
- 15:45 guides: scratchpad p/rend.py renders charlie.glb (T1 node) front/back/left/right (p/src_*.png); photo crop p/photo_crop.png.
  nano-banana-PRO edit: _raw/bakeoff_img/charlie_p13_front_nbp (2 imgs $0.30; images_1 picked: side-swept quiff, natural brows),
  charlie_p13_{back,left,right}_nbp ($0.15 each, inputs: view render + front pick + photo). Very consistent set.
  hy31 pro running: charlie_p13_fb_hy31 (front+back) and charlie_p13_4v_hy31 (front/back/left/right) $0.375 each. Ledger before me 25.183.
- 16:00 hy31 done: 4v (front/back/left/right) picked over fb (better sides; both good). No other 3D model tried: hy31 already matches.
- 16:10-16:50 hair_hatless.py (backup .pre_p13.bak; cfg .pre_p13.bak; charlie.glb.pre_p13.bak): VAR['P13'] with own src
  (build() grafts it like the default, then build_trim), compress=False, cover paint (_cover: scalp dark only under hair),
  browfix/earfix/temple repaint boxes (TRIM_FIX: geometry kept), forehead_fit (radial fit + relax + harmonic field) + shell
  custom normals reset (the scan's custom normals carried the brim fold creases!), skin_diffuse (body seam colours diffused),
  _brow_tex (texel-painted brows from a position bake). Preview loop: p/run.sh tag (HAIR_TRIMS=P13 env), p/zoom.sh tag.
  p8 = good. cfg trims += P13. NEXT: export, engine copy, stills.
- 16:10 EXPORTED charlie.glb (54.6 MB; body/default/T1-T3 nodes byte-identical to pre_p13, checked by scratchpad p/glbhash.py) + engine
  assets/cast_gltf/charlie.glb (+MANIFEST line; backup charlie.glb.pre_p13.bak there). Comments: hero.gd, render.js, cast_gltf_guitar.js.
  Stills: Godot bakeoff/godot/out/trim/sheet_P13.png (+P13/), clip out/trim/clips/head_P13.mp4; engine out/dev/engine_gltf/trim/sheet_P13.png
  (closeup dirs rotated for v4: front 1,0.08,0 q34 .7,.1,-.7 side 0,.05,-1 back -1,.08,0). NEXT: pages.
- 16:20 DONE. Pages: bakeoff_local VER 2026-11-27bk6 (trim_section.html: P13 clip + stills buttons, default P13; trim_sheet_P13.png,
  trim_head_P13.mp4), bakeoff_engine_local VER 2026-11-27eg8 (eg7 assets hard-linked to eg8; trim_sheet_P13_eg8.png; make_page.py
  tuple += P13, backup .pre_p13.bak). Both checked in headless Chrome (no errors). Backups index.html/trim_section.html .pre_p13.bak.
  Spend fal $1.50 (nbp 0.30+3x0.15, hy31 2x0.375); ledger 26.683. Not committed/published.
  Weak: ragged hair edge round the ears + ear tops poke through; small dark fleck on forehead (strand tip); a few spiky quiff tips;
  scan's speckled cheek patch in front of the ear (pre-existing); hair slightly lighter/warmer than the photo in Godot.
