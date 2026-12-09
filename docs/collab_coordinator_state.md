# COLLAB coordinator state (Opus session started 2026-12-07 ~00:00)

Account note (Jade 00:45): 5-hour usage reset at 04:30. If this session hits its limit, resume after 04:30 from this file.

## Agents launched (background subagents of this session; if gone, check their STATUS/GLITCHES files)
| Work | Model | Folder | Tag | Progress file |
|---|---|---|---|---|
| Max ear junctions | Opus | work/max_r1/tmp/collab_ear | xm* | GLITCHES.md |
| Charlie ear junctions (both ears) | Fable | work/charlie_r1/tmp/collab_ear | xc* | GLITCHES.md |
| Max clothes phase 1 | Opus | work/max_r1/tmp/collab_clothes | xmc* | STATUS.md |
| Charlie clothes phase 1 | Opus | work/charlie_r1/tmp/collab_clothes | xcc* | STATUS.md |

Briefs: docs/briefs/ears_collab_2026-12-07.md, docs/briefs/clothes_collab_2026-12-07.md.
Jade's ear direction: orbit every angle, fix glitches where the ear joins face/hair/neck first, NOT the ear interior.
GPU: other Claude has priority; all GPU calls go through tools/collab/gpu_yield.sh.
Clothes stop at the approval gate (callout sheet + art questions + library licences).

## To do when agents report
- Fill docs/pages/clothes_approve_local/index.html (open decisions only, newest on top; cache-bust ?v=N; version label) and open it in the browser.
- Relay ear candidates + tallies; hand to coordinator, never deliver.
- Commit text only, push fast-forward.

## Log
- 00:05 claimed ears; 00:20 claimed clothes; 00:40 placeholder approvals page opened.
- Max clothes phase 1 DONE (callout b, questions M1-M8 on approvals page v1). Waiting for Jade. Bust issue (M7) needs coordinator if (a).
- Charlie clothes phase 1 DONE (callout v1, questions C1-C9 on approvals page v2). Waiting for Jade. C8 collar overlap needs coordinator.
- Charlie ears DONE: candidate xc09 (whole head 39-1-5, 2x 27-0-19, 39/39, +.0016 max). Recipe in checkpoint COLLAB line. Coordinator to deliver; re-run xc_apply.py on top of Astra fringe glb if that lands first.
- Max ears round 1: candidate xm06 (2x ear crops 21-1-8, whole head 2-1-27 = changes too small to see at head scale, 39/39, LPIPS improves). Sent back for round 2 (L130 cap block, A9 card tone, A3 card pop, A5 probe). For coordinator: A6 floating skin specks at yaw +-10 (~1 m from head, eye/lash card?), A10 far profile brow card visible from behind at 120 deg (fade has no upper yaw limit).
- Max ears round 2: xm09 = visible whole-head win (11-2-11, crops 19-0-11, 39/39, no LPIPS rise). L130 fixed, A5 (paint) fixed. A9 needs hair geometry, A3 card-fade patch rejected (double ear). Round 3 launched: A4 lobe card strip.
- Max ears round 3 DONE: xm10 replaces xm09 (vs xm09: whole head 11-0-13, crops 22-4-4; 39/39; profile_l .0793, profile_r .0702, no rises). Recipe work/max_r1/tmp/collab_ear/recipe.sh. Remaining (A8 lock ends, K1 concha, A3 pop, K2 hair behind ear) need hair/geometry: stopped. Both ear candidates (xc09, xm10) await coordinator delivery.
- 04:37 reset check: all 4 agents had finished normally before the limit; none to resume. Approvals page v5 complete. Waiting for Jade's answers (M1-M8, C1-C9); ear candidates xc09/xm10 with coordinator.

## Jade's decisions 2026-12-07 (morning)
- "yes to both. give Max a male body, and put Charlie's shirt where you're expecting."
  - M7: Max gets a MALE torso (option a). Built as a COLLAB candidate on the current pin (r24x1), below-neck only, head pixels identical (39/39, all head LPIPS identical); hand back to the Max lead/coordinator for delivery (Astra w10 is on Max eyes on r24x1: no eye/head region edits).
  - C8: Charlie's real tee neckband covers the painted neck collar exactly; no head repaint; 39 cells untouched.
  - The remaining questions (M1-M6, M8, C1-C7, C9) were not answered one by one; going ahead with the page's recommendations (both callouts approved as refs). Jade can override any of them.
- Current pins: Max r24x1 (includes xm10 ears via r20x1), Charlie p29x1 (includes xc09 ears).
- Clothes phase 2 launched (resumed both clothes agents).
- Max clothes: xmc5 male torso (head identical) + xmc11 garments first pass. Hidden under-cloth tris approved by coordinator (me). Garment round 2 sent. G1 guitar source asked to Jade (Sketchfab login).
- Jade asked for a real male body, not an edited female one. Max clothes agent told to transplant a clean default MPFB male (gender 1.0, Max's height) below the neck by vertex index; fallback is Charlie's below-neck body. xmc5 superseded.
- Max body: xmc31 = clean MPFB male (w.36 m.50) transplanted below neck; head identical (orbit audit pending in GPU queue). Agent refitting garments onto xmc31. Page v8.
- Jade: shoulders look weird; wants standard references for head-body connection. Research agent launched -> work/body_refs/REPORT.md (shoulder cause per character + CC0/CC-BY stylised reference figures + numeric standard + base-body recommendation).
- Jade: head/shoulders not centred on the body. Max clothes agent told to overlay + fix the body placement under the fixed head; research agent measures all three characters.
- Body research done (work/body_refs/REPORT.md): shared Jade r12 skeleton squeezes male bodies -> inverted shoulder fold (epaulette), chest 5 cm forward (neck off-centre), shoulders 25-35% narrow. Max agent prototyping own-skeleton MPFB male body (candidate). Asked Jade B1 (own skeleton per character) + B2 (download Blender Studio refs Snow/Rain/Jay). Page v9.
- Charlie clothes xcc14 milestone: garments win 10/10 vs proxy; C8 accepted by me (only tee px at crop edge); viewer hide patch kept as patch; paused pending B1; Sketchfab downloads asked (D1). Page v10.
- Charlie clothes paused (waiting B1 + D1). Login-free fallbacks all low-poly (work/charlie_r1/tmp/collab_clothes/fallback_assets.md); use only if Jade can't download.
- Max xmc42: MPFB male on own rig, head seam lower neck; folds 96->0, neck centred, shoulders standard; face identical 39/39 (neck rows move slightly by design). Rest pose now A-pose; pose dicts convert via male/xmc_posefix.py. Sent: trim arm length + bideltoid to ~1.9-1.95 hh, then refit. Page v11.
- Jade: Max's neck too long; attach head the normal way. Cause: head fixed in space, neck stretched ~5 cm down to MPFB shoulders (5.6 cm low). Agent told: body defines the neck, raise the body under the head to the drawing's shoulder/sternal-notch height, MPFB's natural neck, height via proportion sliders.
- Max xmc45: body raised 3.5 cm under fixed head, MPFB natural neck (front 4.5 cm vs drawing 4.8), shoulders on drawing. Cells 37/39 (q34 lpips .0604/.0607 from neck in frame) -> told: no masking, fix seam texture first, re-score; neck width to ~0.60. Page v12.
- Jade APPROVED B1 (own skeleton per character): Max continuing (xmc45 line); Charlie agent told to rebuild body same way (MPFB own rig, head on natural neck, shoulders within 1 cm), then refit. Jade is creating a Sketchfab account (D1 pending).
- Max xmc50: seam fix, 39/39 back, neck 0.59. But visible jagged ring + profile ledge at neck base and body-vs-neck tone step; open collar shows it -> sent back to clean + tone-match before refit.
- Max xmc54: clean neck join (own ramp skin texture, monotonic loft), 39/39. Told: lighten body tone to face's lit peach; refit underway. Page v14.
- Charlie xcc_b12: MPFB own rig, shoulders within 1 cm all views, bust gone, 0 folds, face identical 39/39. Garment refit running. Page v15.
- Jade: neck join should be a rigid DOCKING (match head neck ring to body neck loop, same size/shape), no notch. Both agents told: rigid ICP/Procrustes dock of body+skeleton, short loft only. If Opus fails -> hand to Astra or Fable (Jade approved).
- Page split: approvals = open decisions only (D1, B2); FYI pictures on docs/pages/clothes_progress_local (newest only).
- Max dock: rigid xmc57 trades profile stack (chest 12 mm back) for join; both xmc55/57 still show ring/crease + tone band. Sent: keep torso, pivot body neck at its base to meet head ring, radial taper, wider tone feather; else Fable/Astra.
- Max neck: Opus pivot attempt xmc58 worse; handed to FABLE agent (neck_fable/, tags xmn*): retopo bridge between head ring and MPFB neck base with projected texture. Max Opus agent continues non-neck garment items on xmc56; collar waits for Fable neck.
- Jade approved B2 fetch: research agent fetching Snow/Rain/Jay into work/body_refs/dl/ (autoexec off) + measuring vs xmc55 and Charlie b*. D1: Jade's browser Claude downloading the 3 Sketchfab models to ~/Downloads (glTF); I move them when listed.
- Charlie dock xcc_dq: neck shape/length match, shoulders within 1 cm, 0 folds; head 36/39 from proxy paint on longer neck + jagged paint edge. Told: bake own neck texture blending into head paint, trapezius 33->22-25 deg.
- B2 done: refs measured (REPORT.md s6). Max neck within ref range; Charlie neck lean 17 deg -> straighten to drawing. Shoulders 10-15% narrow + necks 2-3 cm short vs standard: drawings win (not escalated). Progress page v2.
- Fable xmn6: Max neck join clean by eye (MPFB own neck docked to head ring, MaxNeckTop strip, normals carried). Body prim byte-identical. Proof/judges pending. Watch: small kink in shoulder outline near neck base in front view. Progress page v3.
- Max xmc61: library shoe (poly.pizza CC-BY 3.0), cuffs/hem fixed, cream; head 37/39 from shirt in q34 crop. Sent: stripe density (~11 across chest), matte shirt, slimmer fit, muted jeans, shoe definition; keep 39/39 bar.
- Fable DONE: xmn10 Max neck (39/39, judges 16/16 vs xmc55, 0 folds, kink fixed; faint nape grain line sub-perceptual). Max Opus agent redressing onto xmn10 + collar. Fable learnings relayed to Charlie agent. Progress page v4.
- Charlie xcc_dnb: neck baked texture, torn edge gone, 39/39, lean 22.5 vs drawing 27.4, trapezius at drawing. Approved as base; refit onto dnb running. Progress page v5.
- D1 DONE: Strat, WorkBoot, Yamaha F310 all CC-BY-4.0, copied+unzipped into dl/ folders; agents told. Max xmc68 dressed on xmn10 (37/39 from deep lapel V) -> build drawn collar shallow V. D2 asked: Sketchfab White Sneakers for Max. Page v19.
- Handoff notes written: docs/handoff_collab_2026-12-07.md
- Max: all dressed builds fail q34 head cells (cloth in crop; higher collar worse). Decision: head proof for garments = face/neck-skin pixels identical + 39/39 with cloth masked; unmasked reported. Noted in handoff.
- Max xmc70: drawn collar on xmn10; garment proof passes (masked 39/39, px-identical above collar). Fixes sent: far collar leaf flips up, jeans too wide at hem. Usage limit hit ~evening; agents resumed after reset. Progress page v6.
- D2 DONE: White Sneakers CC-BY-4.0 into dl/sneakers; Max agent told. Approvals page v20: no open decisions. Handoff notes refreshed (in-flight section).

## Session 2026-12-07 late (new coordinator session)
- Jade: "charlie's body could just be the same as Max's body, and Max's head and body could be better aligned where the head meets the body."
- Seen on xmc70 sheet: Max's head sits forward of the torso in profile/q34 (neck leans forward more than the drawing).
- Launched: FABLE (Max stack fix, new xmn* candidate, then redress with the xmc70 chain; writes "## FIXED BODY FOR CHARLIE" in neck_fable/STATUS.md) and OPUS (Charlie gets MaxBody under p29x1 head, uniform scale only, Charlie skin tone, redress tee/jeans/WorkBoots, rebase onto Fable's fixed body when ready).
- Superseded: Charlie's own MPFB body xcc_dnb (kept as fallback).
- Max xmc84/xmg2: collar flat, jeans straight, White Sneakers, guitar on (990 mm, open C, Rapier strap), 39/39 unmasked. Next: navy strap, clean sneakers, decimate guitar, judges. Progress v7.
- Max xmc87/xmg3: judges prefer xmc70 3-1 (flat collar vanishes at full size); xmg3 6/10 vs body_guitar. Sent: collar roll+buttons, shirttail, guitar lower, wood, strum hand, lace decal. Head textures = 59 MB of 72 MB; noted for head coordinator.
- Fable DONE: xmn20 (bare) / xmn20c (dressed, xmc84T garments). Cause: fixed head rests ~5 deg chin-down; body pitched 5 deg under it about the neck ring. Side view gap behind drawing: shoulder 2.3->1.0, chest 1.7->0.5, ribs 1.4->0.05 cm. 39/39 bare + dressed (masked and unmasked), 0 px above neck. Judges vs xmc84 invalid (position bias). Delivery needs -5 deg root rotation or tilted body cams (xmn_tiltshots.py). Collar top ~2.5 cm high still. Progress page v8. Charlie agent rebases onto it.
- Max xmc90 beats xmc70 4:0 (new candidate). xmg4 5/10 (arms). Next round approved + arm notes; Fable fallback for guitar arms if xmg5 <=6/10.
- 23:03 Jade launched fresh Astra on Max's body (tmux astra-body, work/max_r1/astra_body.sh, brief astra_body_prompt.txt, folder work/max_r1/tmp/astra_body, tags ab*, report work/max_r1/ASTRA_BODY_REPORT.md). Charlie agent resumed onto xmn20.
- Charlie xcc19 = p29x1 head on Max's MPFB body (scale .9286, upright, 2 cm fwd; Charlie nod only 1.75 deg so no tilt), Charlie skin, tee/jeans/WorkBoots, 39/39 bare+dressed. Flaws: ragged sleeve ends, tee waist pinched, neck 'necklace' line, teal speck. Sent back. Progress page v9.
- Astra DONE Max ab07c (silhouette overlap f/q34/prof/back .791/.778/.915/.821 vs .715/.727/.718/.730; 39/39 bare+dressed; blind packs judge/cedar, judge/maple unjudged). Open: unstriped blue shirt side panels, deep V, narrow sloping shoulders. Jade: let Opus finish Charlie (no Astra on Charlie yet). Page v10.
- Astra round 2 launched (tmux astra-body2, resume session 01a25409, brief work/max_r1/astra_body2_prompt.txt): shirt side stripes, V depth, shoulders + NEW head/hair shape (Jade allowed; separate tags, 39 cells as regression check).
- Charlie xcc25 (sleeves hemmed, straight tee, necklace + speck fixed, 177 px above collar = collar edge, no hair). Open: back mottling, boots pale/chunky, knock-kneed legs. Sent back. Page v11. Jade full-body render agent launched (work/jade_r15/tmp/fullbody_r38).
- Jade full-body render r38x1: work/jade_r15/tmp/fullbody_r38 (T-pose, skin torso to hips, no legs, no headphones, balloon sleeves, blobby pants, legs 4-6% short). Page v12.
- 2026-12-07 night: Jade asleep; goal = every character as close to the turnaround as possible; Astra OK, Fable for creative calls, Sketchfab downloads via Chrome by coordinator. Launched Opus Jade body lead (work/jade_r15/tmp/collab_body, tags xjb*). Charlie Opus continuing (boots/back mottle/legs/guitar). Astra Max round 2 running (tmux astra-body2).
- 00:20 Downloads for Jade body: 3 poly.pizza headphones via direct static GLB (dl/hp_*). Sketchfab Stylised Shoe stuck as 'Unconfirmed' crdownload in ~/Downloads behind a Chrome prompt -> Jade to confirm/discard in morning; agent pointed to Max's White Sneakers.
- Astra round 2 DONE: ab2lmc (body ab2bbc + hair ab2lhc separable). Stripes round sides, collar matches, shoulders front/back match, crown locks up+back; 39/39 all modes; judges prefer both. Hair mask still oversized (+45 px crown front). Page v13. Fable asked for round-3 priorities.
- Fable art direction on ab2lmc: hair mass too tall/wide/spiky (soft dome), fringe to brows, no profile visor, light jaw/chin rounding, shirt stripe count/saturation + hem V, one 3/4 shoulder pass. Astra round 3 launched (tmux astra-body3, ab3*).
- Jade xjb05 first dressed (IoU mean .807; head 0 px changed, 39/39 queued). Sent fixes: sleeves, crop top edges, pant texture, pockets, headphones in profile, chunky sneakers later. DECISION for Jade: hair length hides back decal. Page v14.
- Jade xjb08 (top wraps, straps continuous, pockets, skin hidden under cloth, ROM ok); sent: pants rebuild from body if needed, matte short mock neck, jacket epaulettes/collar/zip, chunky shoes. Page v15.
- 2026-12-08 01:15 Max xmc95 (39/39, judges 2:2 split by position bias), xmc97 intended candidate (audit stopped: low RAM; 20 GB hog = another team's jb_pantstex.py xjb, not ours). Told: rerun when >=10 GB free; xmg5 pending.
- 2026-12-08 01:24 xmc97 lost 3:1 to xmc90; xmg5 6/10 -> guitar arms to Fable (a6bcdeb). Opus: xmc90 collar by standard method (library/pattern+cloth), sleeve chevron, jeans patches. Progress v8.
- 2026-12-08 01:52 Max collar R1 (pattern band+leaf, Blender cloth settle, no 3rd-party asset): reads as real point collar in previews. Told to integrate (tex, Godot, audit, judges vs xmc90, sheet).
- 2026-12-08 02:08 Max xmc105 (real collar) beats xmc90 3:1, 39/39 -> candidate. Next: back leaf, narrow points, stripe tearing. Progress v9.
- 2026-12-08 10:15 RESTART after disk-full crash (~02:19). Documents now bind-mounted from /data (4 TB), repo intact. Astra round 3 DONE: ab3nmc (compact crown, stripes count/colour, 3/4 collar+shoulders; jaw unchanged; profile crown 39 px low, fringe blunt). Page v16.
  Stopped mid-work (subagents gone; resume from STATUS):
  - Jade body (Opus) collab_body: xjb08 done; was building xjb09 (jb_pants3.py parametric pants, mock neck, jacket trims, chunky shoes).
  - Charlie (Opus) charlie_r1/tmp/collab_clothes: xcc28 WIP (boots refit, straight legs, sleeve HEM_T .125); no sheet since xcc25.
  - Max collar (Opus) max_r1/tmp/collab_clothes: xmc105 candidate; xmc106-108 built 02:14-02:18 (back leaf / points / stripes), audit of xmc108 cut off.
  - Max guitar arms (Fable) guitar_fable: xmgf10 judged 6.5/6; xmgf11 (clean cuff edge) render queued, not done.
- 10:30 Jade: "yes" -> resumed all four: Jade body (Opus, xjb09), Charlie (Opus, xcc28), Max collar (Opus, xmc106-108 + adopt Astra shirt findings), Max guitar (Fable, xmgf11). Fresh Astra on Max HAIR launched (tmux astra-hair, ah*, from ab3nmc). Fresh Astra on JADE queued: start after astra-hair exits AND xjb09 lands; brief from xjb09 sheet; J1 hair length off limits.
- 10:40 Jade: one-Astra-at-a-time rule dropped (bigger plan). Jade Astra now starts as soon as xjb09 lands.
- Fable xmgf12 guitar (cuff fixed, 6.5/6.5, 39/39). Sent: guitar lower, less head tilt, longer rolled sleeves, relaxed shoulders. Page v17.
- Jade xjb09 (IoU .806, 39/39, clean pants/mock neck/trims). Opus Jade told to stop garment edits + write HANDOFF. FRESH Astra on Jade launched (tmux astra-jade, aj*). Page v18.
- Opus Jade done + stopped: xjb09 beats xjb08 3:1 (profile prefers xjb08: strap fragments, sole pad). ROM: pants 2.8% inside in crouch (wide legs through thighs at 70 deg). HANDOFF TO ASTRA in collab_body/STATUS.md.
- Astra Max hair DONE: ah10 (crown up+back, tapered fringe, front width matches; readers prefer it in all views; 39/39). Profile crown still 35 px low -> Astra hair round 2 (tmux astra-hair2, resume session). Page v19.
- Astra Jade DONE: aj06 (pockets/buckles, continuous straps, open collar, laced shoes, crouch clean; readers prefer in all views; 39/39). J1 rec from Astra: shorten centre back to shoulder line, keep sides. Astra Jade round 2 launched (tmux astra-jade2): jacket volume, wrists, hems, back collar flags. Pages v20 / approvals v22.
- Astra Jade round 2 DONE: aj11 (flat jacket, wrists 310 px = drawn, hems within 7 px, back collar clean; readers prefer in all views; mean IoU ~.85). Round 3 launched (tmux astra-jade3): J1 hair PREVIEWS b/c (not adopted) + 3/4 pass. Page v21.
- Astra Max hair round 2: 14 single-shape trials, best profile lift 5 px; readers prefer ah10's front -> ah10 KEPT. Max hair done for now (profile crown ~35 px low = trade-off vs front balance). Page v22.
- Jade: doesn't like orange Stylised Shoe -> D3 dropped (not used). Asked: does hair swing reveal decal when running/dancing (7 Spring_Hair chains, SpringBoneSimulator3D tested only head turns); updo status = v3 2D bun turnaround (12-06) awaiting her OK as modelling ref, no 3D bun on new head yet.
- Jade: updo shots show the back anyway -> J1 only for hair-down shots. Hair-swing decal test launched (Opus, work/jade_r15/tmp/hair_motion, aj11 + springs, run/spin/dance). Updo: 12-07 feedback = pencils straight through bun on one 3D line, use v2a pencil positions, next bun session try Hunyuan3D. Approvals v24.
- Jade: bun 2D take v4 using the first pencil drawing (assets/sheets/refs/jade_bun_pencils.jpg = RW origin bun sheet) for face-framing locks + bun messiness. Opus agent launched (work/jade_bun/v4, assets/concepts/jade_turn_r2_bun/v4, bun page v4 section; Codex <=5 refs, no paid CF).
- Jade: bun refs = RW origin sheet (top left) + paper turnarounds for pencil placement + hairstyle (supersedes v2a). Relayed to bun v4 agent; memory updated.
- Astra Jade round 3: 3/4 trial split 1-1 -> aj11 stays. J1b/J1c previews (62% of circle visible: crop top pokes through jacket back = garment bug). Round 4 launched (tmux astra-jade4): aj12 = crop-top fix; J1 previews redone with tapered ends. Hair-swing agent told about the bug.
- Astra Jade round 4: aj12 = crop-top-through-jacket fixed (decal clean in 9 ROM poses, 39/39). J1 tapered previews: J1b 100%, J1c 99.6% decal; recommended J1c. Approvals v25 (J1 with options), progress v23.
- 12:5x gpu_yield.sh livelock: pgrep -f matched other waiters' pgreps / monitor loops -> Max collar, Charlie (x2), Fable guitar waiters stuck ~2 h; hair_motion 1/60 chunks. Fixed script (match process name ^Godot_v4), replaced atomically; old waiters still run old code (kill was blocked by permission classifier) -> watching whether they proceed.
- Opus Max xmc111 (R8 collar: low band + leaf at back, narrower points; beat xmc105 4:0). Told: fix shoulder stripe tearing (adopt Astra's stripe-phase mapping), write PORTABLE COLLAR section for merging onto Astra ah10c (body/shirt/hair). Merge pending.
- Fable guitar stopped at xmgf14 (6.5/6.5, plateau 3 rounds; guitar lower, less tilt, sleeves mid-forearm; open: pick hand, strap, fret fingers, cuffs, shoulders). FRESH Astra on guitar pose launched (tmux astra-guitar, work/max_r1/tmp/astra_guitar, ag*). Page v24.
- Opus Charlie xcc29 (boots refit, tee hem, seat, stance). Told to stop + write HANDOFF TO ASTRA. Fresh Astra Charlie brief ready (work/charlie_r1/astra_body.sh, ac*); launch after handoff. Page v25.
- Charlie handoff written (c0e1882); FRESH Astra on Charlie launched (tmux astra-charlie, ac*).
- Hair-swing RUN (aj12 current length): springs on, behind: median 35%, >=50% in 24% of frames; 3/4 back 9%; lettering ~100%; springs off 0%. Springs maybe too strong (45 deg). penetration.py invalid (pre-modifier poses). Spin/dance/J1b/J1c pending. Approvals v26.
- Opus Max: xmc111 proof 39/39; stripe fixes xmc113/114 lost 0:4 (stop). PORTABLE COLLAR written. Told: MERGE R8 collar onto Astra ah10c (tags xmm*), judge vs ah10c and xmc111.
- Hair-swing SPIN: behind median 8%, >=50% 15% of frames (springs off similar -> visibility from the turn). Approvals v27.
- 12-08 Max merge xmm8 (R8 collar on ah10c) LOST: ah10c wins 2:0 at figure scale (collar close-up 1:1). ah10c stays the single Max candidate; merge agent told to stop. (7e06e3d)
- Hair-swing DANCE (aj12, Northern Soul): springs on: behind median 3.5% (max 12%), 3/4 back median 9.8% (>=50% in 14% of frames); springs off ~0%. penetration.py fixed (post-spring bones via skeleton_updated); bones re-dump + J1b/J1c renders running (hair_motion/pen.log, render_j1b/j1c.log).
- 12-08 hair-swing springs-on numbers WITHDRAWN (spring reset bug every 15 frames); single-chunk re-render running (hair_motion/rerender.log). Approvals v29 says so. Springs-off results stand.
- 12-08 hair-swing CORRECTED (single chunk): current run behind median 32% (>=50% 17%), dance behind 3%; J1b/J1c ~100% behind in run/spin; dance behind J1c 82%. No visible poke-through. Approvals v30 table + media/jade_j1_swing.jpg. Note: J1b/J1c tips show a jagged white fringe.
- 12-08 Astra guitar round 2: ag14 = ag13 on ah10c, judges tie 7.35 vs 7.25, 39/39, strap clears collar 6.2 mm. Max guitar candidate = ag14. Progress v30.
- 12-08 Astra Charlie round 2: ac18 beats ac09 4:0 both readers; profile boot IoU .47->.84, sole at drawn row; relaxed hands; 39/39. Charlie candidate = ac18. Progress v31. Open (head region, not touched): back curls bushier/darker, profile cap high.
- 12-08 Jade: yes to bun v5 (fuller face-framing locks, messier back bun). Opus agent launched: work/jade_bun/v5, picks to assets/concepts/jade_turn_r2_bun/v5; face + v4 pencils pixel-locked.
- 12-08 15:33 Jade: fresh Astra on Max (tmux astra-max2; 3/4 guitar eyes read blank white, shoulders like drawing, guitar round). Brief work/max_r1/astra_max2_prompt.txt, log astra_max2.log, marker ASTRA_MAX2_EXIT.
- 12-08 15:35 Claude-in-tmux works (headless `claude -p --model opus --permission-mode auto`, test passed). Jade: let tmux Claudes improve Charlie and Jade. tmux claude-charlie (from ac18, work/charlie_r1/tmp/opus_c3, report OPUS_C3_REPORT.md) and claude-jade (from aj12, work/jade_r15/tmp/opus_j5, report OPUS_J5_REPORT.md; J1 length untouched; white fringe fix allowed). Briefs/logs in work/claude_tmux_test/, markers CLAUDE_CHARLIE_EXIT / CLAUDE_JADE_EXIT.
- 12-08 bun v5 done (dba0796): fuller face-framing locks (+40-70% vs v4 front/3/4, ~10-20% under origin; level in profile), messier back bun; face/jacket/pencils = v4 pixels (0 changed). On docs/pages/jade_bun_local (v5 section). Next after Jade's OK: 3D updo (Hunyuan3D per 12-07 note).
- 12-08 claude-jade (tmux Opus) done: oj_core = aj12 + hands/cuff/1420 patch/shoes (readers 5-1 shoes, 2-0 cuff; pockets lost 2-5, dropped). White fringe = jacket band through thin tips, no cast shadows in viewer (fix shadows in production). Progress v32, approvals v31. Jade candidate = oj_core (j1b/j1c variants built).
- 12-08 claude-charlie (tmux Opus) done: oc02 = ac18 + shoulders (tee no longer floats), lighter soles (8/8), cap back droop (4-0-2; 0 face px). Progress v33. Charlie candidate = oc02.
- 12-08 Astra Max2 done: am31 standing (shoulder spans within 1 px; sleeve shape mixed, readers preferred ah10c sleeve at 3/4), am32 guitar (irises back, readers prefer front+3/4), 39/39. 3/4 eye close-up still has beige wedge + jagged edges: resumed Astra for eye-only pass (astra_max2b, marker ASTRA_MAX2B_EXIT). Progress v34.
- 12-08 Astra eye pass done: am49 (guitar) fixes 3/4 beige wedge + jagged rim (overlapping lid/socket surfaces); readers prefer am49 over am32 front + 3/4; standing 39/39 pixel-identical. Max candidates: am31 standing, am49 guitar. Leftovers: puffy sleeve tops, stray line at far eye corner (front), eyes slightly round. Progress v35.
- 12-08 Jade chose J1c. Jade candidate = oj_core_j1c. Approvals: no open decisions. Progress v36. Memory updated.
- 12-08 Jade: yes to 3D updo via Hunyuan3D from bun v5 (pencils per origin/paper). Opus agent launched: work/jade_bun/3d, sheet assets/concepts/jade_turn_r2_bun/3d/sheet.jpg, fal cap ~$15.
- 12-08 3D bun a done (bdb7fad): Hunyuan3D mv4 ($1.90 fal), hair fitted on oj_core_j1c, Poly Haven CC0 pencils (straight, caps up, Rapier ok). Gaps: bun sits low/back (no mound over crown in front, tiny in 3/4), pencils ~15% smaller + caps level with hair top, narrow X in profile (11 vs 41 deg), locks thinner in front/3/4; head scorer 32/39 (locks cross the hair-down face mask; 0 uncovered face px changed). Sheet sent to Jade.

## 2026-12-08 bun relay (Jade: "do a second pass ... let Astra take a turn and then Opus take a turn")
- Astra "3D bun b" launched in tmux astra-bunb: brief work/jade_bun/astra_bun3d_b_prompt.txt, log work/jade_bun/astra_bun3d_b.log (marker ^ASTRA_BUNB_EXIT N$), workdir work/jade_bun/3d_astra, sheet -> assets/concepts/jade_turn_r2_bun/3d_b/. Fixes asked: bun up/forward, pencils larger/caps above hair, wider profile X, fuller locks. fal budget $5.
- Next: when Astra exits, review, then Opus (claude -p in tmux) "3D bun c" from the better of a/b, using Astra's "Notes for Opus".
- Astra bun b done (ab7afe5): front mound .049 (v5 .048), profile X 41 deg, 14-0 blind over a; 3/4 bun still small, head scorer 30/39 unmasked. Sheet sent to Jade.
- Opus "3D bun c" launched in tmux opus-bunc: brief work/jade_bun/opus_bun3d_c_prompt.txt, log work/jade_bun/opus_bun3d_c.log (marker ^OPUS_BUNC_EXIT N$), workdir work/jade_bun/3d_opus, sheet -> assets/concepts/jade_turn_r2_bun/3d_c/.
- 22:53 Jade: "pencil thickness and placement in the bun could also use some work. go ahead and work on it thru the night". Opus bun c relaunched with pencil item 0 (old log opus_bun3d_c_aborted.log).
- Overnight also launched: Astra Max round 3 (tmux astra-max3, brief work/max_r1/astra_max3_prompt.txt, marker ASTRA_MAX3_EXIT, folder tmp/astra_max3, tags am5x, from am31/am49) and Astra Charlie (tmux astra-c4, brief work/charlie_r1/astra_c4_prompt.txt, marker ASTRA_C4_EXIT, folder tmp/astra_c4, tags ac4x, from oc02).
- Overnight plan: after bun c -> Astra bun d (alternate), after each Max/Charlie round -> next model's turn on the remaining gaps. Update progress page + push notify on limits.
- 23:0x Jade: 1420 MHz patch more centred + drawing-sized; strange shadow by blue chest dot. Astra Jade body round launched: tmux astra-j6, brief work/jade_r15/astra_j6_prompt.txt, marker ASTRA_J6_EXIT, folder tmp/astra_j6, tags aj6x, from oj_core_j1c. Tags must be re-appliable onto bun builds.
- 23:1x Jade (going to bed): after each round finishes, coordinator or a fresh agent makes a judgement call on who (Astra/Fable/Opus) does the next round and what needs work, then launches it. Morning: newest sheets for all three + summary.
- 23:3x relay judge MAX: Astra round 3 done (4882f40): am50s standing (shoulder outline, wins 6-1-1), am59 guitar (lids, far-corner line gone, stance 119.5 vs 115.5 px drawn; 4-0), 39/39. Still off: armhole seam/cap panel far inboard (front cap 46 vs 26 px, playing 61 vs 34; Astra's seam cuts bent stripes and lost), open collar V deeper than drawn, hands large/forearms thin, profile head forward. Astra stalled on seam -> alternate.
- Opus Max round 4 launched: tmux max-r4, brief work/max_r1/opus_max4_prompt.txt, log work/max_r1/opus_max4.log (marker ^OPUS_MAX4_EXIT N$), folder tmp/opus_max4, tags om4x, from am50s/am59. Report OPUS_MAX4_REPORT.md, sheet tmp/opus_max4/om_jade_sheet.jpg.
- relay judge JADE BODY: Astra j6 done (fc2782f): aj60 sleeve badge (front 30x50 vs 30x48 drawn, centre within 3 px; q34 40x48 vs 36x49; readers 6-2, lost q34 twice), aj61 chest line (zipper-side contrast 39 -> 3 vs 4.3 drawn; 6-0; smudge visibly gone), aj62 shoes (profile toe 79 -> 101 = drawn), whole figure 5-3 vs oj_core_j1c, 39/39, 0 px above collar. Jade candidate = aj6_core_j1c (work/jade_r15/tmp/astra_j6/build). Jacket tags aj60 aj61 re-apply onto bun builds via tmp/astra_j6/combine.sh.
- NOT launched (needs Jade's taste call): the drawing's four views place the badge inconsistently (across-sleeve .75 front / .49 profile / visible text at back); one badge on a round sleeve can't hit all, current fit favours front (profile 12.5 px forward, back only 11x37 rim vs 24x47, and J1c back hair covers it). Open Q for Jade: keep front-first, or slide badge rearward (profile centred, front slides to sleeve edge)? Pockets lost twice (Opus 2-5, Astra 0-6): leave unless Jade asks.
- 23:39 relay judge CHARLIE: Astra c4 done: ac4z (ac4y body + ac4f rear-curl tint) beats oc02 8-0 in all four views; front sole error 4.76->1.2 px, profile tee/jeans rear edge 9.6/9.5->1.0/0.7 px, 3/4 hem 7.3->2.4, reach proxy 43->0, back curl L* 7.6->9.8 (11.3 drawn), 39/39, 0 face px. Still off: profile/back head silhouette (curls bulge behind, cap tipped back, flat mushroom under cap in back, bare nape), front boots 12,218 vs 9,715 px^2 and splayed, front hem 6 px high.
- Opus Charlie round c5 launched (alternate after Astra): tmux charlie-r5, brief work/charlie_r1/opus_c5_prompt.txt, log work/charlie_r1/opus_c5.log (marker ^OPUS_C5_EXIT N$), folder tmp/opus_c5, tags oc5x, from ac4z. Report OPUS_C5_REPORT.md, sheet tmp/opus_c5/oc_jade_sheet.jpg.
- 23:55 Opus c5 ended early (claude -p kills bg subagents 10 min after final reply). Fix: CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 in launchers + house rule 'never end turn with bg work'. Relaunched as charlie-r5b (opus_c5b_prompt.txt, log opus_c5b.log, marker OPUS_C5B_EXIT). max-r4/opus-bunc may hit the same; relaunch-resume if so.
