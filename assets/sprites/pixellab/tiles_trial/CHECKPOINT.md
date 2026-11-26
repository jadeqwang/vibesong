# PixelLab terrain tiles ART TRIAL (2026-11-24) — no engine changes
Scope: first half (0-86.4 s) 2D terrain. Budget cap 80 gens. Balance at start: 1919 left (81 used).
Folders: this dir (picks top level, raw in _work/, previews/); scripts tools/sprites/tiles_trial/.
Rules: no edits under engine/, no edits to existing assets, no commits, don't touch eraser_trial/.

## Step 1 baseline — DONE (0 gens)
- Frames (540p) _work/frames/f_{15,27,38,45,60,76}.png; game-pixel 320x180 box-downscales g_{15,27,60,76}.png.
- 38 s and 45 s have no ground (void). Act I mock frame = 27 s (hatched cap visible) or 15; Act II = 60 or 76.
- Baseline tiles: tools/sprites/tiles_trial/baseline.py (Python port of floorColumn/fixture/grass/dirt/brick) -> _work/baseline/, previews/baseline_tiles_x8.png.
- Note: in the master, Act II grass/dirt are greyed by the colour script (warm grey ~#6b6560 on black grid void).

## Step 2 generation — IN PROGRESS
(ids below)
Style refs uploaded (3-day expiry; list in _work/style/uploads.txt): floor_top16, floor_body16, fix0, grass0, dirt0, act1_crop64, act1b_crop64, act2_crop64.
Batch 1 submitted (23 gens if tiles_pro bills 10):
- SS-A sidescroller std 16px, cream brick + hatched cap, enhance off: 827bdd86-cca8-47a0-b287-ecad5bbb8074 (1)
- SS-B sidescroller std 16px, coloured-pencil dirt + grass, enhance off: c88e7ba1-e145-4b40-8bc0-da15348db44a (1)
- SS-C sidescroller std 16px, graphite bricks, enhance on: 1fd22dab-5b2d-41ca-abe3-4c95e6ee2785 (1)
- TP-A tiles_pro style mode (3 baseline 16px refs, graphite palette), 16 numbered tiles: 394680e9-2c44-43a0-b439-c9558cff4dd3 (10)
- PR-A image_pro_from_style 64px x16 props (act1 crops as style, graphite palette): job 7e614dd5-79ff-4b5a-ab43-b5c8183190a9 (10)

## SCOPE UPDATE from coordinator (mid-run): target 32 px tiles per 16-unit world cell (640x360 grid, PixelLab heroes ~84 px).
Act I columns 32 texels wide, heights 120/168/180. Mockups: baseline frame NEAREST-upscaled to 640x360 (old tiles as 2x2 blocks) vs new 32 px tiles; use PixelLab hero rotations (jade_v2a, max_v2, charlie_v3) if easy.
Batch 1 (16 px) kept as a data point only; raw in _work/gen16/.
Batch 1 review (16 px sidescroller std, _work/gen16/_ss_sheet.png): all three drift to generic game art (rounded blobby platform lumps, soft shading). ssA cream brick closest; ssB lush generic grass; ssC plain grey stone. Data point only.
Batch 2 submitted, 32 px sidescroller std (1 gen each):
- SS32-A cream brick + hatched cap: 38e9eb91-cd38-4898-a2e9-8de16856d348
- SS32-B coloured-pencil soil + grass: 4172dd70-0c10-4369-8119-73f5a4c40f3f
- SS32-C graphite masonry + pencil grass tufts: 0033b9df-222e-4b73-a9ca-9eda98980112
Gens so far: 26 (3 + 10 TP-A + 10 PR-A + 3).
Batch 1/2 results:
- PR-A props (64 px x16, _work/props64/, sheet _sheet.png): EXCELLENT pencil-on-paper look, all 16 usable (column, arch, signpost, tree, lamp, crate, well, bush, fence, books, pencil, boulder, ruined wall, flag, cypress, milestone). image_pro_from_style holds the style.
- TP-A tiles_pro 16 px (_work/gen16/tpA): in palette, crude; brick ~= procedural. Data point.
- SS32-A/B/C (_work/gen32/ss*.png 128x128 wang sheets): A cream brick + grey cap usable-ish, B generic lush grass (off-style), C pencil masonry (nice fill, blobby edges).
Batch 3 submitted (30 gens) at 32 px, style refs = 32 px crops of PR-A props (style/st32_*.png):
- FS32-A from_style 32px x64, Act I brick/cap textures: job a96c21ec-5f14-47f6-95e9-aac35f987896 (10)
- FS32-B from_style 32px x64, Act II grass/soil/fixture/brick: job fe0adcb4-f727-443f-a3d9-3368796ff39c (10)
- TP32 tiles_pro style mode 32 px, 16 numbered tiles: d3115d66-9b94-41e1-879a-5ba38314dc93 (10)
Gens so far: 56. Plan: Act II colour versions derived free by ramp-mapping grey->green/brown in cleanup.
Next: download batch 3, pick, cleanup script (palette lock, seamless wrap, top-surface y), mockups at 640x360.
Batch 3 results (all downloaded to _work/gen32/{fsA,fsB,tp}/, sheets _fsA_sheet/_fsB_sheet/_tp_sheet.png):
- FS32-A: 64 Act I textures; strong pencil look; every tile has a 1 px dark frame (removed in cleanup). Bonus dressing tiles: arches c41-43/c48/c56, grates c44/c49-51, ruins c47/c55/c60, columns c61/c62.
- FS32-B: 64 Act II; soil with pebbles/roots lovely; grass reads weak (thin scribble line); fixture + brick blocks good.
- TP32: 16 tiles; best grass (t6-8), dark soil (t9-10), cap slabs are full 32 px rounded blocks, bricks t3-5 already seamless.
Step 3 cleanup: tools/sprites/tiles_trial/clean.py -> candA_fs/ (from_style picks) and candB_tp/ (tiles_pro picks): palette lock, deframe, grass top to y=0 + transparent sky, colour versions *_col.png (ramp map to engine greens/browns/orange), Act I columns floor{120,168,180}_{0,1,2}.png. Picks listed in CAND dict in clean.py.
Master grade for untagged art measured from frame 76: rgb = luma * (1.05, 0.99, 0.915).
Next: tools/sprites/tiles_trial/mock.py -> previews/ before/after sheets at 640x360 (Act I = 27 s, Act II = 76 s).
Gens so far: 56.
Step 4 mockups v1 built (tools/sprites/tiles_trial/mock.py -> previews/act{1,2}_before_after_cand{A_fs,B_tp,C_ss}.png, dressing_in_context.png).
Review: Act I A = fine bricks, thin cap (loses chunky cap blocks); Act I B = chunky cracked cap slabs (best match to the design) but smudge/crack body variants repeat visibly. Act II A = closest to current, clean hatching; Act II B = nice grass tufts, soil too dark/noisy and seams show. Props = clear win.
Next: candM_mix (caps B + plain brick; grass B + dirt A), Act I grade factor check, void props batch.
- PR-B from_style 64px x16 void props (graphite on black): job submitted (10) -> see id below. Gens so far: 66.
- PR-B void props: job da821d21-3e9a-45e8-a2be-5fe64821b29e (10) DONE -> _work/props64v/, picks props_void/*.png. All 16 usable.
- Props picks: props_paper/*.png (PR-A, 16), props_void/*.png (PR-B, 16).
- candM_mix/ added in clean.py (RECOMMENDED): caps tp t0-2 (top corners opened), body tp t3 (+ crack t4 / smudge t5 extras), floor fill shifted to paperLo, grass tp t6-8, dirt fsB c10/c9 (+ roots c17), brick fsB c25, fix fsB c26/c24, crate tp t14.

## DONE (2026-11-24). Gens used by this trial: 66 of 80 cap (receipts: 3 + 10 + 10 + 3 + 10 + 10 + 10 + 10).
Account balance 1919 -> 1771.75 over the same period, but the Eraser trial agent was spending concurrently, so the account delta is not this trial's cost.
Final sheets (previews/): act{1,2}_before_after_candM_mix.png (recommended), ..._candA_fs.png, ..._candB_tp.png, ..._candC_ss.png (sidescroller tool, raw, reject), dressing_in_context.png, props_paper_sheet.png, props_void_sheet.png, candM_tiles_x4.png, raw_*.png, *_640.png singles.
Verdict: Act I floor = better than procedural at 2x density (mix M). Act II ground = marginal (about the same; grass disappears under the grey grade). Props = clear win, biggest value. Sidescroller tileset tool = generic game art, reject. 16 px = no gain over procedural.
Known mock limits: Act I old heroes left in place (new heroes pasted to the right for scale); Act II old heroes erased by grid continuation (a few stray pixels on the amp); horizontal phase of Act II tiles arbitrary; 120-px columns never reach the 4th-row crack/smudge extras.
Rebuild: .venv/bin/python -I tools/sprites/tiles_trial/baseline.py; clean.py; mock.py. Nothing under engine/ touched, nothing committed.
