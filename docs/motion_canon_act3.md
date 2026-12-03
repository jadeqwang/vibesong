# Motion canon for the smooth cast, act 3 (86.385–123.35)

Written 2026-12-02 by the motion-design agent. Log: `engine/checkpoints/motion_canon_act3.md`.
Review page: `docs/pages/motion_canon_local/` (open decisions only). Test bench: `bakeoff/motion_canon/`. Cost so far: $0.

Jade asked: the smooth bodies differ from the voxel figures, so how should they move? Which mocap, how much natural walking
and how much dance-walking, and should each character have a canonical walk that we carry across scenes?

## 1. Short answer

1. **Yes: give each character one canonical locomotion set and reuse it in every scene.** A set is an idle, a walk, a run, and
   the blends between them. Later it can add a turn-in-place, a start/stop and a carry-walk. This is how games make a playable
   character recognisable: Link, Kratos and the Hi-Fi Rush cast each own one locomotion set across the whole game, and their
   personality lives in it. Story actions are layered on top of the set and never replace it. Examples: Jade's slashes and
   poke, Charlie's throw and hat tip, Max's plug-in and chords, the tripod carry.
2. **Natural gait, locked to the beat, is the default. Dance-walks only where the music is the scene.** Every heel strike
   lands on a beat (one walk step every 2 beats, one run step every beat), but the gait itself is real mocap. The feet feel
   musical with no choreography. Dance-walks are kept for:
   - the whistle-hook trio walk 81.4–86.4 (already approved, keep it),
   - the stage entrance 107.15–110.41 (on a stage, performing *is* natural: Jade's card-05 rule),
   - the victory and recruit beats 119–123.35.

   The Talos rooms (86.4–107.15) are puzzle traversal. There the r5 thesis is legibility: walking has to read as going
   somewhere for a reason.
3. **Tempo.** Act 3 runs at ~146 BPM (beat 0.411 s; `analysis/timing.json` beat_grid).
   - **Walk: a heel strike every 2 beats (73 steps/min, the half-time trap pulse).** Natural walks run 81–103 steps/min, so the
     clips play at 0.75–0.85× speed. That reads as an unhurried swagger, which suits arriving and exploring.
   - **Run: a strike on every beat (146 steps/min).** Natural runs in the library are 122–164 steps/min, so the speed factor
     is 0.9–1.1×. Runs fit the grid almost for free.
   - **Walking on every beat is not recommended.** It needs 1.6× speed and reads sped-up and comic (see card 4).
4. **Recommended canonical sets** (all free 100STYLE mocap, CC BY 4.0):

   | character | idle | walk | run | why |
   |---|---|---|---|---|
   | **Jade** | Strutting | Strutting | Strutting | Lead singer: slightly leaned back, confident, free arm swing, so the pencils ride naturally in her hands. Alternatives: Elated (springier, big arms) or Neutral. |
   | **Max** | Proud | Proud | Proud | Straight back, measured, a slight march: the steady RUN guy. His arms are mostly the guitar's (right hand rests on the body, as Jade decided), so the legs and torso carry his personality. Alternatives: Heavyset (more weight) or Neutral. |
   | **Charlie** | HandsInPockets | HandsInPockets | Neutral | Laid-back cap guy (SHIP). His hands come out of his pockets only to act (hat tip, throw, point, button press), so each hand gesture becomes an event. Nobody runs with hands in pockets, hence the Neutral run. Needs a small fix: pocket-contact IK, because the hands now hover in front of his thighs. Alternatives: SwingShoulders (swagger) or Neutral. |

   Each set is one data file (`bakeoff/motion_canon/sets/<hero>_rec.json`). Scenes only say which state plays on which beats.

## 2. The sources (all free; licences checked)

| source | licence | what we use it for | status |
|---|---|---|---|
| **100STYLE** (Mason, Starke, Komura 2022, Zenodo 8127870) | CC BY 4.0 (verified 2026-11-28 in playthru `motion/catalog.example.json`). Credit: "100STYLE dataset – Ian Mason (CC BY 4.0)" | 100 walking styles, each with **ID** (idle), **FW** (walk), **FR** (run), plus BW/SW/BR/SR/TR1, all in one capture setup and skeleton. So a whole canonical set comes from one style, and states can mix styles without a body change. 60 fps BVH, no fingers. | Already in the credits for the 82–86 walk (Monk_FW). Downloaded for this round by HTTP range (playthru `zipget.py`): 10 styles × FW/FR/ID in `~/.cache/playthru/mocap/100style_r3/` (outside git). |
| **CMU Graphics Lab mocap** | Free for all uses, including commercial products; no resale of the raw data. Acknowledgement requested. | Gait QA calibration today. Candidate source for a real **sprint** (100STYLE runs are slow, 1.4–2.1 m/s, because the capture room is small) and for jumps / vaults. | Subjects 07/08/35 catalogued. Sprint and jump trials still need picking and verifying. |
| **Quaternius Universal Animation Library** | CC0 (`engine/assets/mocap/ual/LICENSE_UAL.txt`) | Game-style one-offs the engine already uses: Interact, PickUp, Push, Throw, Yes (nod), carry_walk, crouch_walk, climb_1m, jump start/loop/land, dance, talk. Good for verse-2 actions (plug, pick up the tripod, nod). | On disk as glb clips. Needs a glb → take converter in playthru (not built). |
| Our own GVHMR takes from reference videos | Ours | Jade's knee-lift dance-walk and tuck jump (81.4–86.4). For one-off specials such as the vault flip, a GVHMR take from a reference clip beats any library. | Exists (`engine/out/dev/walk_mix/takes`). |
| Mixamo | Adobe account terms; raw files may not be redistributed | Not needed. | Avoid. |
| Bandai Namco, LaFAN1, AMASS/HumanML3D | Non-commercial | – | Not usable. |

## 3. Beat by beat (who does what, which motion drives it, and why)

Legend: **idle / walk / run** = the character's canonical states. *layer* = an upper-body or hand action on top (playthru
`take_layer.py` today, an AnimationTree mask later). *special* = a one-off clip or keyed move with its own physics: jump, glide,
vault, flip.

### Drop, 86.385–94.204 (energy 9, chant-drop; the band are game characters entering a level)

| time | Jade | Max | Charlie | why |
|---|---|---|---|---|
| 86.385–86.83 A1 | Last walk step lands on beat 205 (86.408), then idle. The three slashes 86.63 / 86.87 / 87.10 are a *layer* (keyed engine poses, kept) on planted legs. | Walk, arriving on beat 206 (86.819 = the A1→A1F cut), then idle. Right hand rests on the strat. | Walk, arriving on beat 206, then idle (hands in pockets). Acoustic slung on his back. | Game convention: arrive and stop on a downbeat. The slash reads better from planted legs than from the shuffle the voxel dump has. |
| 86.83–87.84 A1F | Idle; slash settles 87.43–87.86. | Idle. | Idle. | The freeze on the stop 87.26–87.81 wants stillness: the idle's breathing only. |
| 87.84–89.0 | Walk (half-time) to the GLAM spot by the amp; idle at 89.5. | Run: push-off at 87.85, first strike on beat 209; stop at the amp ~89.0. Plug-in = hand-IK *layer*. | Run to the lip 87.85–88.15; throw = *layer*; jump 88.3 (*special*: ballistic). | Purposeful traversal = natural gait. Max and Charlie run because the music hits on 88.05. |
| 88.3–88.86 | – | – | Glide on the hat parachute (*special*: keyed parachute pose + glide arc), land on the plate on the 88.86 accent, then idle. | A one-off verb, not locomotion. |
| 89.69–91.335 | Idle, glances at Max (look-at *layer*). | Idle legs + playing *layer* (one held chord shape, strum; fretting hand static is fine). | Idle on the plate. | Subtext idles: no gesturing. |
| 92.02–94.2 | **Run** across the bridge (on every beat), painting as she runs (*layer*). | Run after her from 93.76. | Steps off the plate (2 walk steps), hat tip = *layer* at 93.85. | The run is the payoff. Strikes on every beat make it musical with no dance. |
| 93.0–94.23 | dance.s1 video insert: no 3D. | | | |

### Verse 2, 94.204–107.15 (energy 6, the groove returns; exploring)

| time | Jade | Max | Charlie | why |
|---|---|---|---|---|
| 94.2–96.7 Room 2 | Vault flip 94.42–94.89 (*special*), then walk to the cog and poke = *layer* (press with the pencil). | Run then hop onto the lift (*special*, heavy), ride, jump off. | Cap throw (*layer*), bounce on the cap (*special*), catch. | One physical verb per hero per room (r5 rule 2). The verbs are specials; travel between them is the canonical set. |
| 96.7–100.1 | **Walk** (half-time) to the gate. | Walk **while playing** (walk legs + chord *layer*: the 82–86 recipe). | Walk. | The groove section. A half-time walk here is the "cool walk" moment. |
| 100.1–101.0 'because' | Idle at the gate. | Tests the `e` with one foot (*special* step), then walks through. | Duck under the letters (additive *layer*: chest/head down) inside his walk. | |
| 101.0–104.8 Room B | Idle → pick up the tripod (UAL PickUp *special*) → **carry-walk** (walk legs + two-hand carry *layer*) → plant it. First person 103.58–104.80: no body. | Walk to the amp, plug-in *layer*, playing idle. | Points at the plate (*layer*), walks to it, holds it. | |
| 104.8–107.15 | Idle with a hand on the tripod → **run** across 105.75. | Run across 105.8. | Hat out of the hat + place (*layers*), tip, then run across 106.25. | |

### Stage / encounter, 107.15–110.41 (世界 是我的舞台)

All three **land on the stage** (*special*), then take a **stage idle**. Jade: sing idle with subtext and one shift (eyes), no
word-by-word gestures. Max and Charlie: playing idles (weight-shift legs + guitar *layer*). This is the one place in act 3 where
**on-beat dance** belongs: a performer's bounce on the half-time pulse, and the bugs' glitch dance on 舞台. Recommendation: the
canonical idle plus a procedural "groove" layer (pelvis dip on every beat, 2–3 cm, head nod), not a choreographed dance clip.

### Rap / battle, 110.41–118.66 (turn-based RPG)

JRPG convention: every party member has a **battle idle** loop (a ready, bouncy stance), **steps out** to act, does the move, and
**steps back**. Map that onto the canon:
- Battle idle = canonical idle + the groove layer (on the beat).
- Step out / back = 2 canonical walk steps, or a hop.
- Techs and keyed poses keep their timing as *layers*: Jade's rap nods / arm pump / drum / draw, Charlie's throw / pull /
  shield / jump, Max's chord / sustain.
- Jade's rap stays an upper-body layer over planted legs, so the smooth body does not look robotic.

### Victory and recruit, 119.02–123.35
- Flood Jade holds the giant pencil with both hands (hold *layer*) over the idle.
- Max: victory pose (*layer*).
- Charlie jumps on the beats (celebration: dance is right here).
- Recruit: Charlie **runs** to the button and back (canonical run); Jade sings with hops.

## 4. Root motion and foot locking on the new proportions

- **The root comes from the feet, never from a path.** Each gait state is one seamless stride, looped with its own root
  motion (stride vector per cycle). The r14 lesson ("root moved without foot push" caused the pops and sinks) is built in.
  retarget.py scales the stride by the leg-length ratio s:

  | | Jade | Max | Charlie |
  |---|---|---|---|
  | s (vs the 100STYLE actor's 0.87 m legs) | 0.849 | 0.864 | 0.787 |

  So a smaller character covers less ground at the same cadence, and nothing slides.
- **Speeds are slower than the engine's.** At these cadences the cast walks at ~0.6–0.9 m/s and runs at ~1.3–1.7 m/s. The
  engine's UAL jog / run were 2.8 / 4.6 m/s.
  - Blocking must be planned in strides: count the beats to the mark and pick the state. Fine-tune with ±10 % stride scaling
    (make_take's footprint pass) or by adding a beat.
  - Where the engine had someone sprint far in one bar (Max 87.84 → amp 89.0, the bridge runs), either the marks move closer
    or we add a **sprint** state from CMU (longer stride, still one strike per beat).
- **Feet:** retarget contact locks plus the Godot v8 blended foot lock. QA on the candidates: feet worst 3.4–10.7 cm. Most of
  that comes from walk↔run crossfades; for scale, real mocap walks score 4.6–6.6 on the same check. Pops 0, angles pass.
  - Crossfades are phase-synced: the same foot strikes on the boundary beat on both sides, as in a game blend space.
  - Still to do: a 2-step start/stop (from 100STYLE TR1 or StartStop) instead of a crossfade from idle; per-foot ground
    height for terraces / lips (playthru gap 4).
- **Hands:** the canonical arms are kept only where the hands are free. Instruments and props take hands by IK layers:
  - Max's right hand rests on the strat body (the instrument's strum grip with no strum signal; his left arm is the mocap's).
  - Charlie's hands-in-pockets need pocket targets: a hand IK layer pinning each palm to a pocket point on the jeans.
  - Jade's pencils follow her hands (the hand-grip layer is owned by the appearance work).

## 5. What lives where

| playthru (public, reusable) | vibesong (project data) |
|---|---|
| `motion/loco_compose.py` (NEW): locomotion SET + beat SEQUENCE → one take in song time. Auto-finds the best seamless stride per state; strikes on the beat grid; synced root-continuous crossfades; per-state heading; fractional-beat starts. | `bakeoff/motion_canon/sets/<hero>_rec.json`: **the character canon** (which style per state). Reused by every scene and by future MVs with these characters. |
| `motion/take_layer.py` (NEW): layer part of one take (e.g. an engine-dumped keyed action) over another, relative to Spine1, with eased windows. | Per-scene sequences (`drop/seq_<hero>.json`): states, beats, headings. Action layers come from the engine dumps or from keyed poses. |
| Catalog: add the 100STYLE ID/FR clips used here and the CMU sprint once picked; `credits.py` lists them at picture lock. | `bakeoff/common/motion_picks.json`: add the picks once Jade chooses. |
| Next: a real-time **locomotion controller** for Godot (AnimationTree state machine + synced BlendSpace1D over the same cycles, root motion from the cycle). Interactive games and future MVs then get the same canon with no offline bake. A glb → take converter for UAL clips. A procedural groove layer. | |

`tools/scan.py` has not been run yet on the two new playthru files (coordinator: run it before committing playthru).

## 6. Effort to apply across act 3

About 4–5 agent-days on top of the smooth-cast port, partly replacing that plan's per-segment motion work:
- drop rest: 1 d
- verse 2: 1.5 d (carry-walk, specials)
- stage / battle idles + groove layer: 1 d
- pocket IK, start/stop, sprint: 0.5–1 d

All $0. The engine dumps stay the source for keyed actions (slash, throw, chord); the canon replaces only their legs and roots.

## 7. Questions only Jade can answer (cards on the page)
1. Jade's canonical walk: Strutting (rec), Elated or Neutral?
2. Max's: Proud (rec), Heavyset or Neutral?
3. Charlie's: HandsInPockets walk + Neutral run (rec), SwingShoulders or Neutral?
4. Walk tempo: a strike every 2 beats (rec), or every beat (a quick strut)? And is one dance-walk moment in the Talos rooms wanted (e.g. Skip for Jade's paint run)?
5. The first stretch of the drop (86.385–88.033): the current dumped-voxel motion, or the canonical sets (arrive on the beat, planted slash)?

## 8. Test clips (540p, with the song; on the page)
- Candidate sets on a plain checker floor. All use the same side-3/4 follow camera and the same sequence (94.204–105.6: idle 1 bar,
  walk 2, run 2, walk 1, stop): `bakeoff/motion_canon/out/r_<hero>_<style>/bench.mp4`.
  - Jade: strutting / elated / neutral, plus strutting_onbeat and skip for the tempo card.
  - Max: proud / heavyset / neutral.
  - Charlie: rec / handsinpockets / swingshoulders / neutral.
- Drop first stretch 86.4–88.033, current (dumped voxel) vs canonical, both with the current appearance (hair down + pencils):
  - native drop shot: `out/drop_{cur,rec}.mp4`
  - close-up on the floor: `out/rb2_drop_{cur,rec}/front.mp4`
- Rebuild: `tools/build_cand.sh` + `tools/render_cand.sh` per candidate; `drop/build_drop.py` + `drop/render_all.sh`; then
  `tools/make_page.py`.
