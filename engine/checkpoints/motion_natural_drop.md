# motion_natural_drop: make the drop's first stretch (86.385-88.033, smooth glTF band, Godot) move naturally. Started 2026-12-02 20:45.
Brief: Jade (mc1): "neither canonical nor current motion are good. current is slightly better. Can you find a way to make them more
natural?" Picks: Jade = Elated, Max = Proud (arm/strap: cast-fix unit), Charlie = TBD (upright: cast-fix unit). Natural walk, strike
every 2 beats; Skip only for the bridge paint run. $0, no commits, work in bakeoff/motion_canon/natural*/; card -> natural/page_card/.

## DIAGNOSIS (ranked by visual impact; numbers from natural/tools/diag.py + series.py on the takes, 86.4-88.033)
Shot facts: A1 86.385-86.83 (13 frames, trio from behind, full body, the only close locomotion), A1F 86.83-88.03 (wide; heroes
small at the right edge beside the rising FIXTURES slab; Jade's slashes 86.63/86.87/87.10 + settle; Max/Charlie push off ~87.85).
CUR = engine voxel skeleton dump retargeted (act3_cast/takes/drop_a1_*). REC = 100STYLE canonical sets (motion_canon/drop/takes).

1. CUR "running on a treadmill": the legs play the engine's UAL jog (swing foot 2.5-5.1 m/s = jog limb speed) while the hips travel
   only 0.24 m (Jade) / 0.51 (Max) / 0.67 (Charlie) in the whole 1.6 s, pelvis mean 0.4-0.7 m/s. The engine's MotionTrack path speed
   and the clip's speed are independent, and the foot lock then pins feet -> steps of 0.22-0.30 m at 163-267 steps/min (a real jog
   at that cadence steps 1.0-1.2 m). Reads as choppy, frantic shuffling.
2. LOCKSTEP: all three are the same clip at the same phase. CUR strikes: Jade 86.758/87.117/87.350, Max 86.792/87.158/87.383,
   Charlie 86.775/87.142/87.367 (within 35 ms, same foot). REC: all arrive on the same beat with the same walk->idle crossfade.
   Three people never step in unison unless marching: reads as puppets.
3. STOPS / STARTS WITHOUT PHYSICS: CUR decelerates 1.7 -> 0 m/s with spikes of 29 / 45 / 55 m/s^2 (3-5.6 g; a real stop is 3-5 m/s^2
   over 2-3 steps) and the body re-accelerates backwards (pelvis goes forward then 5-14 cm back). REC stops from 0.8 m/s in 0.1 s
   via a 0.3 s crossfade while the swing foot is mid-air -> the feet slide 17-32 cm into the idle stance (worst foot slide in either
   version); Max/Charlie go idle -> 2.5 m/s in 0.2 s (12 m/s^2) with no lean or counter-movement and feet sliding during the blend.
   No anticipation, no settle/overshoot of the torso.
4. POSTURE: CUR is crouched: knee flex 43-54 deg on average (standing 5-15), pelvis at 0.93-1.0 leg lengths (standing ~1.1), COM
   19 cm off the support foot on average (p90 41 cm): the voxel figures' leg-IK + pelvis-drop layer, carried onto longer smooth
   legs (s 1.05-1.2) -> the squat / knock-kneed look in the close-up. REC is the opposite: knees locked (4-12 deg) and a
   mannequin-still idle (pelvis 0.01 m/s, foot travel 0.2 cm over 1.5 s) because loco_compose picks the STILLEST idle window,
   which removes the breathing / sway / weight shifts that make a person look alive.
5. JADE'S SLASH LAYER: the dumped keyed upper body (relative to Spine1) on a different lower body: REC thorax-vs-pelvis twist range
   106 deg and the head tilts sideways (the dump's spine was leaning into a crouched lunge; on upright 100STYLE legs it tips over);
   CUR twist 42 deg with keyed snaps (up to 12,000 deg/s, despiked). Keyed poses, no follow-through, legs do not take part.
6. SLOW-MOTION GAIT (REC, and the rule for all act 3): "strike every 2 beats" = 73 steps/min. Strutting walks at 89 spm -> played at
   0.82x; Elated (Jade's pick) at 103 spm -> 0.71x. Slowing a gait by k slows its bounce too: apparent gravity = k^2 g = 0.67 g /
   0.50 g. Reads floaty / underwater, worst for springy styles like Elated.
7. ARMS NOT DRIVEN BY THE GAIT: arm-vs-opposite-leg correlation Jade CUR -0.76 (same-side swing, i.e. pacing), Max 0.26, Charlie 0.19
   (real walks ~+0.7..+0.9).
8. NO GAZE: nobody looks at the slab that rises in front of them (heads follow the torso); no reaction to the drop.
Secondary motion (hair/strap/guitar springs) exists in the Godot runtime for both versions: not a root cause here.
Why CUR still wins slightly: it has energy and asymmetry (lean, arms, the lunge), while REC is a calm walk + frozen stand on the drop.
(Item 7 correction 20:58: my arm-vs-leg metric is unreliable over stop/start windows (real 100STYLE decelerations score -0.98 too);
 dropped from the ranking. Ranking stands for 1-6 and 8.)

## FIX APPROACH (20:50-21:05)
- Root causes 1-4 are all "the motion was not captured as one human event": a jog clip on an unrelated path (CUR), or a looped stride
  crossfaded into the stillest idle (REC). Established fix = MOTION MATCHING over real captures: the 100STYLE takes contain real
  decelerations, standing idles and starts (e.g. Neutral_FR stop ~55 s, Proud_FR turn-and-go 58.8 s). New playthru tools:
  * motion/mm_search.py: offline motion matching. Query = pelvis-speed profile per segment (+ still/turn/forward constraints, rate
    band 0.9-1.1 so gravity stays right); pose-continuity term (feet/hands/head features) vs the previous segment, pose-matched
    junction inside the overlap + 0.25 s blend; optional orientation warping (steer); 100STYLE Frame_Cuts respected (frames outside
    the cut ranges are capture setup: the actor walks with T-pose arms - first try picked those, Charlie walked in a T-pose).
  * motion/take_gaze.py: head/neck/upper-spine look-at layer with lag, limits, and a pitch offset for characters that carry a
    retarget rest-pitch calibration (Charlie's cast-fix extras).
- Per hero: arrive (decelerate over 2-3 real steps) -> real ID idle (alive: sway, weight shift) -> real start (Max: turning start
  toward the amp; Charlie: start toward the lip). Staggered stops: Jade ~86.7, Charlie ~86.8, Max ~86.95 (no lockstep).
  Jade's slashes: only the ARMS from the engine dump, relative to her own thorax (no spine twist / head tilt from the dump).
  Gaze: all look at the rising slab (Room A BASE 812,250 eu = 18.3, 5.63 m; centre ~2 m up), then Max at the amp side, Charlie
  down at the lip before they go. Marks: standing hips = the master's hips at 87.5 (unchanged); the start marks at 86.4 move by
  whatever the real arrival needs (reported per candidate).
- Data: 100STYLE TR1 downloaded for Elated / Proud / Neutral / HandsInPockets (+ Frame_Cuts.csv, Dataset_List.csv) via zipget ->
  ~/.cache/playthru/mocap/100style_tr/ (CC BY 4.0, outside git). Finding: 100STYLE has many walk->stop events (turnarounds at the
  walls) but almost no RUN->full-stop events inside the cut ranges, so jog-in arrivals brake from ~1.4-1.6 m/s at best.
- Candidates: n1 = walk-in, n2 = brisk/jog-in (same idle/start logic). Scripts natural/scripts/<cand>_<hero>.json, build
  natural/tools/{mm_all.sh,build_nat.py,render_bench.sh,render_drop.sh}.
- 21:03 Jade's slash layer: retarget.py is Q-driven (each bone = the take's global rotation; P only for root/feet), and the dump's
  collars are synthetic -> layering collars twisted her shoulders 74-92 deg (QA Spine_twist FAIL). Final recipe: ARMS ONLY
  (shoulder/elbow/wrist) relative to Spine3, take_layer --fk (positions rebuilt from the base rest so P agrees with Q), then
  take_clear (radius 0.26 m) swings the upper arm out of the chest (max 40-43 deg). QA arm-torso WARN 0.055 m for 0.05 s (CUR 0.034).
- 21:06 playthru: README rows (mm_search, take_gaze, take_clear, take_layer --weight/--fk); catalog +4 100STYLE TR1 clips (sha256,
  schema OK); tools/scan.py: 0 findings. Not committed (coordinator).
- 21:08 natural/cast/cur = the frozen CURRENT motion with today's act3_cast appearance (same as candidates) for the comparison.

## CANDIDATES (21:10) - built by tools/mm_all.sh <c> + tools/build_nat.py <c>; renders tools/render_bench.sh / render_drop.sh
Picks (mm_search, 100STYLE inside Frame_Cuts):
- n1 "walk in": Jade Elated TR1@17.5 s (arrive) + Elated_ID@15.5 (idle); Max Proud_FR@55.0 (arrive) + Proud_ID@14.8 + Proud_FR@58.8
  (turn-and-go: a real turnaround start, ~-65..-100 deg toward the amp side); Charlie Neutral_FW@97.3 + Neutral_ID@24.0 + Neutral_TR1@14.7.
- n2 "brisk in": faster arrival query (2 m/s source); data only offers brakes from ~1.3-1.6 m/s: Jade Elated TR1@17.3, Max Proud TR1@40.8
  (+ FW stand@82.9, FR@58.8 start), Charlie Neutral FW@97.0 (no faster stop exists for Neutral).
- Last planted strike (stop): n1 Jade 86.72, Charlie 86.77, Max 86.87; n2 Jade 86.73, Charlie 86.90, Max 87.02 (+ a settle step 87.22).
  CUR: all three on 86.76-86.79 / 87.12-87.16 / 87.35-87.38 (lockstep).
- Blocking: standing marks = master's hips at 87.5 (unchanged). Hips at 86.4 (A1 start) vs master: n1 Jade 17.54,0.09 (master
  17.58,0.01), Max 16.79,-0.20 (16.86,-0.14), Charlie 17.09,0.65 (17.07,0.53); n2 Max starts 0.45 m further back (16.92,-0.55).
  So nothing really moved: the arrival is mostly before the cut; A1 sees the last 1-2 braking steps.
- At 88.03 (hand-off to A2): Max 16.47,0.13 moving 0.86 m/s (master 16.36,-0.02 and ~2 m/s); Charlie 17.15,1.00 at 0.94 m/s (master
  17.00,1.21). A real start reaches run speed in ~1 s, so the A2 port (88.05+) must keep accelerating them (or start the push-off
  earlier, ~87.3). Max's head turns toward the amp at 87.35 (anticipation) before his body goes.

## QA (Godot headless 120 Hz dump of the bench run -> playthru qa/run.py; charlie | jade | max)
| | feet worst slide cm | pops / hips acc30 | arm-torso m | leg-leg m | angles |
|---|---|---|---|---|---|
| CUR (today's appearance) | 0.08 / 0.9 / 0.05 | 0 / 44.9, 24.5, 33.8 | 0 / 0.034 W / 0 | 0.021 / 0.001 / 0.067 FAIL | PASS |
| REC (mc1) | 5.46 F / 3.28 W / 2.44 W | 0 / 13.0, 5.6, 18.5 | PASS | PASS | PASS |
| n1 | 3.54 W / 0.22 / 1.87 | 0 / 4.1, 10.8, 8.3 | 0 / 0.055 W (0.05 s) / 0 | PASS | PASS |
| n2 | 4.34 W / 0.48 / 1.15 | 0 / 3.8, 12.3, 7.8 | 0 / 0.053 W / 0 | PASS | PASS |
Take-level (diag.py, 86.4-88.033): peak pelvis acceleration CUR 29 / 45 / 55 m/s^2 (jade/max/charlie) -> n1 4.9 / 3.8 / 4.6,
n2 6.0 / 7.3 / 4.6; knee flex mean CUR 43-54 deg -> n1/n2 14-27 deg; pelvis height / leg CUR 1.00 -> 1.10-1.12 (upright).
Pre-foot-lock take slides of 10-20 cm sit in the 0.25 s junction blends into the idle (stance mismatch); the runtime foot lock
absorbs them (worst 4.3 cm, Charlie, WARN). Next step if wanted: the junction blend could lock planted feet in the take itself.

## WHAT GENERALIZES TO THE REST OF ACT 3
1. Never drive legs from a clip whose speed differs from the root: either the root comes from the mocap (mm_search / loco_compose)
   or the clip is picked for the path speed. The engine dump route (CUR) inherits the treadmill everywhere the master used UAL
   jog/run on MotionTrack paths (bridge runs, Room 2/B traversal).
2. Arrivals, stops, starts and turns = real captured transitions via mm_search (arrive -> idle -> start scripts), not crossfades.
   Real starts need ~1 s to reach run speed: plan push-offs ~0.5 s before the musical hit (anticipation), or accept a slower first beat.
3. Idles from real idle windows with sway (not the stillest window); stagger heroes by a few frames (no lockstep).
4. Keyed actions (slash, throw, chord) layer ARMS ONLY (take_layer --fk, relative to Spine3) + take_clear; torso stays the mocap's
   (retarget is Q-driven; synthetic dump collars twist the shoulders).
5. Gaze layer on every shot: look at what changes in the world and where you go next (head leads the body by ~0.2-0.3 s).
6. Walk tempo: "a strike every 2 beats" with a 90-103 spm source means 0.71-0.82x playback = 0.5-0.67 g apparent gravity (floaty,
   worst for Elated). Alternatives: lock only one strike per bar (natural cadence between), or pick slower-cadence source strides,
   or a step every beat for runs only. Needs Jade's call before the verse-2 walks are built.
7. Data gap: 100STYLE has walk->stop transitions but no clean RUN->full stop; for run arrivals (bridge, battle step-outs) pick CMU
   trials (free; catalogued subjects + sprint/stop trials to verify) before building.

## DELIVERABLE (21:35)
- Card for the mc2 page: bakeoff/motion_canon/natural/page_card/{card.json (make_page CARDS shape), card.html, card_Q.json, media/}
  media = hard links: nat_drop_{cur,n1,n2}.mp4 (native drop show camera, 86.4-88.033, song) + nat_close_{cur,n1,n2}.mp4 (bench front
  camera = rb2 close-up). Suggested: B (n2, brisk). "cur" = frozen current motion with today's appearance.
- Godot render logs: 0 script errors. Machine note: `pkill -f <pattern>` killed my own shell once (pattern in the command line);
  an orphan Godot of the killed batch was stopped by pid.
## OPEN QUESTIONS FOR JADE
1. A (walk in) or B (brisk in)? 2. OK that Max/Charlie leave at ~0.9 m/s at the 88.05 cut (real start) and the A2 port keeps them
accelerating, vs pushing off earlier (~87.3)? 3. Walk tempo rule for verse 2 (strike every 2 beats = slow-motion gait; one strike
per bar instead?). 4. Charlie's style is still Neutral here (TBD).
