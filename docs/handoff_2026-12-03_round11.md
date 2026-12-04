# Handoff 2026-12-03 (round 11): art direction reset, dance battle rendered (not assembled), drawn look, free mocap, anime face

Read this first. It supersedes docs/handoff_2026-12-03_round10.md (keep that for machine rules, canon and pipeline detail; they still apply).
Both repos (vibesong, ~/Documents/playthru) committed and pushed. Spend this round: $0 (all image gen via gpt-image through Codex).
NOTHING IS RUNNING at handoff. Jade's decisions this round: bottom of docs/decisions.md (all logged with dates).

## Machine rules: unchanged from round 10 (GPU lock, flock, --position 7680,2160, venv, Blender path, no pkill -f of own pattern)
- The GPU lock queue got very congested (15+ waiters) with 5 agents. Batch renders inside one lock hold (free_mocap tools/batch_render.sh
  pattern) and keep at most 2 render-heavy agents at once.
- Agents' detached (nohup) renders outlive the agent: the coordinator must finish them (see dance battle below).
- playthru tools/scan.py blocks the project name in playthru files; keep playthru generic.

## New direction (Jade + Fable, all decided unless marked open)
- Art direction docs (Fable): docs/art_direction_half2_fable.md (ideas/critique/ranking), docs/art_direction_half2_brief.md (THE build
  brief; section 0 = decided/open list; section 9 = battle decision), docs/art_direction_half2_world.md (world/props/creatures; section 9 =
  "vibecoded into completion" system; section 10 = stationery bug cast).
- Audience goal: "Wow, I didn't realize AI art could be this good" (memory vibesong-project.md).
- Decided: dance battle scored as SYNC with two menu bookends (FIGHT greyed -> DANCE at 110.4; recruit window 121.4); bugs = DESK-DRAWER
  STATIONERY creatures (Pin, Clip, Nib, Link, Bulb; rhyme with rewind-take-two); Eraser = "kept everything" (implied Charlie's, no date);
  drawn paper/pencil look; one night afternoon -> morning; the turn as one shot (falling flat + pop-up); handwriting bridge; remove voxels
  near the cast; CC BY OK with credits.
- OPEN on concepts_half2_local (concepts-r2-2026-12-03, 7 cards): completion rules, the five bugs, faults without labels, crowd = jam-room
  string lights, real materials on drawn world, Eraser as drawn, desk objects as architecture (edges only).

## Open review pages (Jade's answers pending), newest first
| page | version | cards |
|--|--|--|
| face_quality_local | face-r4-paint-2026-12-03 | 4: route (A flat / B image-model paint [rec] / B+toon), tools, etc. |
| mocap_free_local | fm2-2026-12-03b | 12: Max power chord Mixamo [rec, shippable], poke adopt, vault keep flip, tripod knee fix (not shippable yet: FP camera hair frame 104.33, feet slide 105.0), dances (Jade rec Mixamo Raise The Roof; Charlie keep CMU Twist), Charlie cap/landing new, typing keep |
| drawn_look_local | drawn-r1-2026-12-03 | 3: direction, completion rules, pencil sky |
| concepts_half2_local | concepts-r2-2026-12-03 | 7 (above) |
| godot_drop_local | groove-2026-12-03 | 2: stage groove [keep], drop re-render [looks right]. Dance-battle card NOT added yet |

## Unit state
1. **Dance battle (110.47-119.0): RENDERED, NOT ASSEMBLED.** out/db1/db (main, 0 errors) + out/db1_notrip/db finished ("notrip done" in
   bakeoff/godot_native/out/bt_coord/render_db1.log). Battle agent handed back before assembly. Next (from bakeoff/godot_native):
   `OVL_REBUILD=1 ANCHORS=out/db/bug_anchors.json ANCHORS_NOTRIP=out/db/bug_anchors_notrip.json tools/db_assemble.sh db1 st2 ms_v2_2`
   -> out/db1/review/; then check (a) C2 115.3-116.87 shows the seats so the firefly crowd locking is visible (else re-aim C2 in
   builders/act3/db_bhv.gd, re-render DB_PARTS="world_bt:85:133"), (b) dusk reads as blue hour (else push db_bhv dusk ramp endpoints);
   then a new godot_drop_local version with a dance card (template out/bt_coord/page/make_page.py; suggested "first pass reads; carry on").
   Logs: engine/checkpoints/native_battle*.md (units W, FXB, FXP, CAST, OVL, RIG). Known: Max guitar 3 cm into forearm (Charleston), bug
   heads pitch down, bug second arm pair undriven, footstep flowers not done, crowd barely in frame in A/B. Bugs are proxies on one
   Quaternius UBC (CC0) humanoid skeleton: stationery redesign = later skin swap. Rokoko DoTheRobot + Mixamo robot/tut/locking converted
   (free_mocap takes/mx_*, rk_*) for the bugs if wanted. Dance swap path: db_dance.py DANCES table (non-CMU takes need a one-line change).
2. **Stage/drop**: st2 (groove layer, playthru character/groove.gd) + dr5 done; on page.
3. **Drawn look**: `--look drawn` on native_main, Room A only. Reusable shaders in playthru godot/addons/playthru/drawn/; glue
   bakeoff/godot_native/look/drawn/ (events_rooma.json, credits_draft.md). Issues: near walls blow out to blank paper, sky streaks, heavy
   ground stipple, band not drawn yet, no tuning pass. Log engine/checkpoints/drawn_look.md.
4. **Free mocap**: picks + licence verdicts docs/research/free_mocap_2026-12-03.md; Mixamo 42 clips + Rokoko 6 dances (raw in gitignored
   bakeoff/free_mocap/dl/, manifest copy specs/mixamo_manifest.json, notes docs/research/mixamo_rokoko_picks_2026-12-03.md). Tools:
   amc2skel/bvh2skel/fbx2skel, knee_in.py (tripod knee splay fix), batch_render.sh. Review casts act3_cast/cast_fm2_*. retarget.py knee/
   foot-pitch debt still unfixed. Logs engine/checkpoints/free_mocap*.md.
5. **Face route B**: MakeHuman-base head (bakeoff/face_mh, CC0, credited), Faceit 85 shapes, jaw re-hinged (tools/r4_jaw.py), lips closed,
   blink fixed. r4 paint routes A/B/B+toon in out/jade_r4 (rebuild.sh). Left: teeth through lip seam under toon, smile corner fold, small
   nostril/mouth flaps, gaze-left range, body/neck join, Godot test shot. The HAIR (jagged voxel-derived strands) is now the weakest part next
   to the clean face: likely next rebuild. Max/Charlie: NOT YET (Jade). Log engine/checkpoints/face_mh_wrap.md.

## Licences / external
- GVHMR is non-commercial: Jade emailed Prof. Zhou (ZJU) 2026-12-03; awaiting reply. Draft docs/research/gvhmr_permission_email.md.
  Until then GVHMR takes are look tests only; Max's power chord ships on Mixamo "Guitar Playing" instead. GVHMR rest22.json is SMPL-H
  derived: replace before any ship.
- Mixamo: commercial OK, no credit; Adobe bans ML training "directly or indirectly": use video providers that don't train on inputs; never
  commit raw FBX. Rokoko: media OK, training banned, licence lasts while Jade's account exists. CMU: acknowledgement line, no raw data in git.
- Jade has Mixamo + Rokoko accounts; access only via her logged-in Chrome (Claude in Chrome) or her own downloads; never her passwords.
- Credits to add at picture lock: CMU acknowledgement, KRCL uploader (if GVHMR take ships), 100STYLE CC BY 4.0, ACCAD CC BY 3.0 if used,
  CC BY models from Fable's picks, drawn credits_draft.md.

## How to receive Jade's decisions
Same as round 10: log under a dated heading in docs/decisions.md, update memory on canon/scope changes, commit; brief agents (Opus for build,
Fable for art direction) with read-first list, canon, machine rules, file/page ownership, $0 unless approved, no commits, timestamped
checkpoint, deliverable = 540p clips + open-decisions page version; commit + push both repos (playthru tools/scan.py first) when they report.
