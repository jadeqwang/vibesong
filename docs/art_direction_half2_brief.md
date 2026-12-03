# Build brief: second half (80.8 s to the end)

Fable 5.2, 2026-12-03. Reasoning, full idea list, critique and ranking: `docs/art_direction_half2_fable.md`.
Status: **CURRENT PLAN, updated 2026-12-03 after Jade's answers on concepts-r1 (round 2).** Section 0 lists what is DECIDED and
what is still OPEN; where older text below disagrees with section 0, section 0 wins. Items marked ⚠ changed something she had
approved earlier; those in the decided list are now approved. Times are song seconds; measured cues in `game_design_half2_r5.md` and `v47_boss_design.md` win over `script.md`.

## 0. Decided / open (2026-12-03)

**DECIDED by Jade** (logged in `docs/decisions.md`):

| # | Decision | Where specified |
|---|---|---|
| D1 | Battle 110.4-123.2 is a **dance battle scored as SYNC** with two menu bookends ("for now") | Section 9 |
| D2 | Bugs are **desk-drawer stationery** at real scale (the band are a few cm tall on the page; bugs waist-high) | World doc 10 |
| D3 | Eraser is **"kept everything"**: sleepy block, grime of ghost drawings, stamps them back, pink underneath. Implied to be Charlie's from 2011, **no date or lettering on it** | World doc 10.4 |
| D4 | **Drawn look** (paper, pencil line, hatching, coloured pencil): yes, tested in engine on one room first (another agent builds the test) | World doc 5.4, 9.6 |
| D5 | **Every action (playing, dancing, solving) visibly completes the world** ("vibecoded into completion") | Section 10; world doc 9 |
| D6 | **One night**: afternoon → sunset → blue hour → night → sunrise → morning | Section 2 |
| D7 | **The turn** is one shot: the black void falls like a stage flat, the world pops up | Section 3, priority 8 |
| D8 | **Bridge**: Charlie's handwriting pressed into the blank page, as a handwriting-style rendering | Section 3, priority 6 |
| D9 | **Voxels**: removed near the cast, kept far (far = unreached land in the completion system) | World doc 2, 9.2 |
| D10 | **CC BY models** are fine, with credits in `docs/credits_models.md` | World doc 5 |

**OPEN** (cards on `docs/pages/concepts_half2_local`, or questions in section 8):

| # | Question | My pick |
|---|---|---|
| O1 | Stationery cast: these five designs, names and the shared limb kit? | Yes (world doc 10.2) |
| O2 | Software-bug identities merged into the stationery (off-by-one, loop, null, overflow, flaky)? | Yes, shown as physical faults, never as text |
| O3 | The crowd: the rest of the jam room's string of lights instead of a firefly swarm? | Yes |
| O4 | Completion rules: puzzles raise the world, music cleans the lines, dance brings colour? | Yes |
| O5 | Stationery and Eraser as real materials against the drawn world (not drawn themselves)? | Yes |
| O6 | Desk objects as architecture: how much (books and stage only, or more)? | Edges only |
| O7-O12 | Performance capture (Jade; Charlie and Max), a real 2011 artefact, paper cards to engine, save-as-new, graphite ghosts | Section 8 |

## 1. Vision

The level ran out because the song was never finished. The 3D world is the unwritten part of Charlie's 2011 notebook: a draft in
graphite and cream paper that opens like a pop-up book at the drop, and the three of them stay up all night finishing it, from
late afternoon to sunrise. Nothing in it advances unless one of them does something on a beat: solving raises the world off the
page, music cleans the sketch into a drawing, dance brings colour and life. Nobody is defeated: a bug becomes a friend when it
is in time with everyone else (a dance battle scored as SYNC against five stationery bugs out of the same 2011 desk drawer, in front of a crowd of string
lights that really synchronises), and the Eraser
becomes a friend when it is asked for help. In the erased world Jade shades the blank page with the side of her pencil and finds the
impression of Charlie's handwriting, on the line "I think about stuff I read". The sun rises on 画, all nine dance the chorus in one
shot, and the book closes onto the sketchbook page we started on, saved as a new file beside the 2011 one.

**The audience reaction we are building for (Jade, 2026-12-03): "Wow, I didn't realise AI art could be this good."** Every priority
below was chosen because it shows something viewers assume generative video cannot do, and every shot must pass the tell audit in
section 6.

## 2. Colour script (one night)

| Section | Time | Light | Palette |
|---|---|---|---|
| Turn + drop 1 | 80.8-94.2 | Low afternoon sun ahead-right, long shadows | Cream paper, graphite, cobalt sea, clear sky; heroes the only other colour |
| Verse 2 rooms | 94.2-107.15 | Lower, amber | Plus hero-coded puzzle colour: Max cyan, Charlie amber, Jade orange/rainbow. Coloured area under a quarter of the frame |
| Stage | 107.15-110.4 | Sun on the horizon behind the stage; real spot beams | Amber to rose |
| Dance battle | 110.4-119.0 | Sunset to blue hour; lit by the firefly crowd and spots | Indigo, violet, gold points |
| Flood | 119.0-123.2 | Blue hour; the colour wave is emissive | Every colour, first time |
| Erasure + bridge | 123.2-135.6 | Night; pale blank-paper ground, indigo sky, fireflies overhead, one firefly as key | Paper white-blue, graphite, a few colour shards |
| Lock | 135.6-139.4 | Grey first light; **sun breaks the horizon on the 139.395 slam** | 画 in full colour |
| Final chorus | 139.4-161.7 | Dawn to gold morning | Full colour, warm |
| Build | 161.7-173.4 | Clear morning | Full colour, hard contrast |
| Drop 2 | 174.4-187 | Morning from the air | As approved |
| Outro | 186.7-207 | Lamp and string lights | Warm paper |

Rules: one key and one cool fill per shot. Sky at least a third of exteriors. At most three columns in frame. Raise black point and
contrast (the Godot frames sit in mid-grey haze). Progress is toward screen right and toward the sun; the Eraser always enters from
screen left, as in the 2D half.

## 3. Beat by beat

| Time | Music | Picture | Status |
|---|---|---|---|
| 79.87-80.805 | Silence | Sprites frozen at the top of the 出发 ramp. The camera slides sideways for the first time: the sprites are thin cards, the void is a flat black board, warm light leaks round its edge. `LV1 → LV2` hit 100% on the last hit; the HUD goes with the board. | New ⚠ (replaces the tile shatter) |
| 80.805 | Drop | The board falls backward like a stage flat and lands as the causeway. Same move continues behind the heroes; they thicken card → voxel → smooth in ~6 frames and land with weight. | New ⚠ |
| 81.4-86.4 | Whistle hook | Still the same shot. Trio walk (approved dance-walk); colonnades and cypresses hinge up from flat ahead of them, one per whistle note / accent. Rainbow 出发 stands behind. Jade flicks the first cypresses into colour. | Keep blocking + motion; add unfold, relight |
| 86.4-94.2 | FIXTURES / FUNCTIONS | Room A as approved in Godot. Add: held wide of the goal first; cyan beam, amber plate, door lamps count on beats; glance-nod before each co-op action; firefly on the receiver blinking off-beat (trying to join in). | Keep; legibility pass |
| 94.2-107.15 | Verse 2 | Climb, `because` gate, Room B as approved. Same legibility pass. Bugs play as wanting in (moth drawn to the beam, beetle enjoying the gear). Charlie is the one who notices the ladybug on his cap. | Keep; legibility pass |
| 107.15-110.41 | 世界 是我的舞台 | Onto the amphitheatre stage at sunset, sun behind. Seats full of fireflies blinking at random. Three stutter stops = three spotlights. Five upright bugs take the far side as a rival crew. In-engine shot of Jade singing, once the face is ready. | Stage built; add crowd; card → engine later |
| 110.41-113.8 | 不用背语法 我只说出想法 | Bugs' round: each does its glitch as a dance move, off the beat. Ratings pop: `OFF BEAT` `LOOP` `MISS`. `SYNC` meter low. Jade walks through them rapping, curious. | New ⚠ (replaces JRPG turns) |
| 113.82-116.9 | 一句话 屏幕上就开出花 | Band's answer: each hero copies one bug's move and puts it on the beat (Max the firefly's off-beats, Charlie the beetle's spin, Jade the moth). `PERFECT`. Flowers open on the floor under landed steps. Patches of the crowd start pulsing together. | New ⚠ |
| 116.88-119.0 | Bug 也不怕 就当草稿再画 | All together; the caterpillar trips the line. Nobody laughs. Jade helps it up (it resolves from glitch-voxel to smooth). The last beat rewinds, visibly; they do it again and it lands. | New ⚠ |
| 119.02-121.4 | Fixtures 打底 functions 上色 | Eight in formation, the stroke dance in unison. On the downbeat the whole crowd flashes at once, `SYNC 100%`, and the k09 wave launches from under their feet, glowing in the blue hour. Bugs resolve as it passes. | Wave approved; new cause |
| 121.4-123.2 | Accent, tail | `The BUGS want to join your band.  ▶ YES`. Charlie, hat tip. Roster 3 → 8. | Simplified from approved recruit |
| 123.18-129.3 | Bridge couplet 1, drums out 124.5 | Night. The Eraser rises screen left, huge, erases graphite only; colour skins hang; the crowd lifts off overhead. It sheds crumbs and shrinks with every rub. Jade sings in close-up, in engine, lit by one firefly; Charlie and Max listen. | New staging of approved rule; card → engine |
| 129.36-133.1 | Couplet 2, half-time; Max's held note from 129.6 | The firefly's raking light shows grooves in the blank page. Jade shades with the side of the graphite pencil; Max's note spreads the shading as a ring. White lines appear: the erased world, and giant handwriting. The Eraser, now small, charges through it leaving white trails (the 凵). | New ⚠ (replaces spiral braid / roll call) |
| 133.1-135.6 | Triplet roll | Charlie recognises his handwriting; he and Jade look at each other. Moth or hat-trampoline lifts Jade to the vantage. | New |
| 135.60-137.03 | "I think about stuff I read" | From above she reads it: *the fixtures and the functions*, in his hand. | New |
| 137.03-139.395 | Band cut, lone hit 138.595, slam | The lock, one move, no cut (approved). Colour skins + white trails + grooves align into 画; the sun breaks the horizon on the slam. | Keep; add sunrise |
| 139.4-143.4 | Chorus | Colour pours down the strokes; dawn. The Eraser, hero-sized, worn, sits in its crumbs and stares. | Keep; small Eraser ⚠ |
| 143.48-149.2 | "what it is that I need?" | Jade redraws a column, gets a line wrong, offers the Eraser the mistake, waits. `> you are my friend` types on the held "need?". It erases one line, carefully. It flushes pink and resolves. In-engine two-shot. | Prompt kept; new action; card → engine |
| 149.22-154.2 | "the fixtures and the functions" | Rebuild as a relay: Jade draws and colours, the Eraser tidies, beetle rolls a drum, caterpillar spans the one gap. | Restage |
| 154.26-160.8 | "And everything goes from there", gang vocal | **One crane-and-orbit shot.** Nine in formation on the rebuilt stage, gold morning, the full stroke dance with each friend's move for a count. Firefly crowd as a lightstick ocean in phase. Ends high and wide. (Optional: three graphite ghosts of 2011 at the back.) | New ⚠ (replaces the overhead platform shots) |
| 160.8-173.4 | Build | All nine run the 出发 ramp, the world unfolding ahead on 8ths. `LV2 → LV3` sticks at 99%; the Eraser rubs out the 99. Flash-recap on the dense 8ths. No bug cart. | Mostly keep; cart out ⚠ |
| 173.41-187 | Silence, drop 2 | As approved. Morning light. The half's landmarks visible on the 画 from the air. At the end of the dive the land folds flat into a page. | Keep; two additions |
| 186.7-207 | Outro | As approved. Add `OVERWRITE 2011?  ▶ SAVE AS NEW` and two save slots before `SAVE COMPLETE`. Silent hold detail: one firefly blinking on the song's tempo. | Keep; two additions |

## 4. Priorities, in build order

Each line says why it serves the "AI art can do this?" goal.

0. **World-completion system (D5) on the drawn-look shader (D4)**: the room test on Room A 86.4-94.2 (world doc 9.6), then rolled
   out section by section. This now carries the look of the whole half, so it goes first; item 1 is tuned on top of it. Gate: the
   89.95 chord ring in motion plus a held frame at 90.4 showing SKETCH, FIXTURE and FUNCTION in one view.
1. **Light and colour pass on what is already in Godot (81.4-112.4)**, plus hero colour coding and the lock-before-tools wides.
   Cheap, no new assets, and nothing reads as crafted in flat light. Gate: side-by-side stills against k07 / k08b.
2. **The crowd of lights with real synchronisation** (instanced, coupled oscillators locked to the beat grid; as fairy-light strings
   along the seats if O3 is approved, otherwise fireflies). A crowd where every member
   follows a rule is something viewers have not seen from AI. It serves 107-161 and the last frame.
3. **Jade's face: Faceit head (already queued) + one capture session of her singing the song + gaze targets and blinks on all three.**
   Intention behind the eyes is the single biggest "not generated" signal. Gate: one in-engine close-up of the 123-129 couplet.
4. **Dance battle as dance (110.4-123.2)** (DECIDED, build started): upright humanoid-rig bugs (stationery bodies swap in on the same
   skeleton when modelled; world doc 10.3), rating pops and SYNC meter, four phrases, k09 wave caused by
   the unison. First pass with library dance mocap to prove staging; then the stroke dance. Eight bodies in unison is the classic
   thing AI video fails at.
5. **The stroke dance** (four counts, 一 笔 一 画), ideally performed by Jade and captured. Used at 119, 154 and on the chant shouts.
   A human-authored, copyable hook.
6. **Bridge as the next page (123.2-149.2)**: shrinking Eraser, groove and shading shader, the handwriting, the lock with sunrise, the
   asked-for-help befriending. Persistent readable text and an exact one-viewpoint alignment are both "cannot be generated" moments,
   and this is the frame story's payoff.
7. **Gang vocal one-take (154.26-160.8).** Reuses 2, 4 and 5. The share shot.
8. **The turn as one shot (79.87-86.4)**: sideways slide, falling flat, pop-up unfold. An unbroken shot through a dimension change
   with the same three people on both sides. Later in the order only because the current turn works and items 1-7 are needed first.
9. **Endings**: book folds flat, save-as-new, firefly in the hold. Half a day.
10. If time: draft-world dressing (construction lines, margin notes), Charlie and Max's own captures, the nine-runner build, landmarks
    in the aerial, graphite ghosts.

Dependencies: 4 needs the bug rigs; 7 needs 4 and 5; 3 gates the three card-to-engine swaps; 6 and 7 are in sections not yet ported,
so they replace porting work.

## 5. Keep / cut

**Keep:** the approved Godot blocking, motion canon and props for 81.4-112.4; the 出发 monument; the 绽 sky character; Room A and
Room B; hats out of the hat; colour is hard to erase; the k09 wave; the 画 lock as one move; `> you are my friend`; the 99% gag;
drop 2 in full; the outro, captions and dedication; the subtitle system; all Jade character canon (hair down, graphite right,
blue left, drummer grip).

**Cut (the battle items are decided by D1; the turn by D7; the rest still ⚠ pending Jade):** the JRPG command menus, nested-menu gag, `> let's dance`, techs and ♥ meters; the `BUG → FEATURE`
cards and the five object morphs (wheel, lamp, glider, bridge, button); the bug cart; the paper/code split screen at 2:04; the
light-spiral braid and roll call (129-135); the tower-sized pink Eraser; the overhead platform shots for the gang vocal; and, once
the faces pass, the paper cards at 1:48 and 2:24. The tile-shatter turn if item 8 is approved.

## 6. Tell audit (blocks any shot)

- Same place = same set: props, art and architecture identical to the previous shot there.
- No morphing texture, logo, patch or text. Handwriting is one canonical image.
- Hands in contact with instruments and pencils; feet planted; no sliding.
- Eyes aimed at a named target; blinks present.
- No single-frame pops (elbows, toes, hats).
- Generated footage (paper cards, drop-2 photoreal, outro spread) passes frame by frame or is replaced by an engine shot.
- Jade's character checked against `jade-character-rules.md` at 2-4x crop.

## 7. Risks

- **Dance mocap licences.** Jade's rule is free-only for now and the licence must allow renders used as video-model guides. I have
  not verified any dance pack. Capturing Jade herself avoids the question for the hook, but free single-camera body capture tools
  need their own licence check (several depend on body models with non-commercial terms).
- **Upright bugs are new models** (five small humanoid rigs). The existing voxel bugs can stand in for the off-beat phase only.
- **Face-shape drift** in the Faceit route (known). The close-up gate in priority 3 is where to catch it.
- **Scope.** If only three things happen: 1, 2 and 6.

## 8. Open questions for Jade

Answered and moved to section 0: battle (D1), one night (D6), the turn (D7), handwriting as a rendering (D8), mock stills (done,
two rounds). Still open:

1. **Stationery cast, identities, string-light crowd, completion rules, real materials, desk architecture** (O1-O6): cards on the
   concepts page, round 2.
2. **Will you perform?** (a) Sing the song once to a camera for the face capture (iPhone with Face ID, or a webcam?). (b) Would you
   make up and dance the four-count stroke move and a two-bar phrase for body capture?
3. **Charlie and Max:** would they each record ten minutes on a webcam, playing and reacting, to drive their characters' faces?
4. **A real 2011 artefact?** D8 settles a handwriting-style rendering. If a real lyric sheet or notebook page exists, tracing it
   would still be better; is Charlie all right with either?
5. **The Eraser at hero size**: waist-to-chest on the band after it wears down (drawn that way in the round-2 stills). Confirm.
6. **Paper cards in the 3D half:** once faces hold a close-up, may the 1:48 and 2:24 cards become in-engine shots?
7. **Save as new** (`2011` and `2026` slots side by side) before `SAVE COMPLETE`: yes?
8. **Graphite ghosts of the 2011 trio** in the gang vocal: want a still, or leave it out?

## 9. Battle decision (Fable, 2026-12-03, on Jade's ask: which is more entertaining to watch?)

**Recommendation: the dance battle scored as SYNC, with two menu frames kept as bookends.**

The menu battle's case, fairly: JRPG windows dropping into a 3D world is a real nostalgia hit, the jokes are good (no FIGHT
command, the nested syntax menu, "The BUGS look at you longingly"), and much of it exists. But those jokes are *read*, and the rap
runs about ten syllables a second under two lines of subtitle. In 12.8 s a first-time viewer gets five turns, techs and five
conversion cards while the heroes stand in a row. It rewards pausing, not watching. Nobody shares a menu.

Dance wins on every viewer test: bodies moving on a trap beat read instantly; `OFF BEAT` → `PERFECT` needs no gaming knowledge;
the trip-and-rewind performs "就当草稿再画"; the crowd flashing in sync launches the flood on "上色". Eight bodies in clean unison is
also the strongest "AI can do this?" shot in the half, and the same assets pay for the gang vocal at 154.

**Hybrid (better than either):** open with one window for one bar at 110.4: `FIGHT` greyed out, cursor lands on `DANCE`. Close with
the recruit window at 121.4. That keeps the best gamer joke and the pacifist rule in two readable frames, and sets up the
struck-through `FIGHT` at the Eraser.

**Cost (my rough estimates):** finishing the menu port is about 2-4 agent-days; the world/fx dumps for 112.47-119.02 are done and the
units are on hold. The dance battle is about 8-12 agent-days: five upright bug rigs, rating pops, crowd shader, choreography. The
stage world dump, spotlights, cast, groove layer and flood all carry over; the bug/feature fx and battle-UI overlay ports do not.
Main risk: the free-mocap agent found AIST++/Motorica unusable, so dance comes from Mixamo/CMU/ACCAD/Rokoko-free or from Jade
performing. Fallback if rigs slip: existing voxel bugs bouncing procedurally, heroes on mocap.

## 10. World completion ("vibecoded into completion", D5)

Full spec, event types and the Room A cue table: `docs/art_direction_half2_world.md` section 9. Summary for builders:

- Two values on every surface: **f (fixture, graphite structure)** and **g (function, colour and life)**. Looks: BLANK (flat
  pop-up pieces on paper) → SKETCH (standing, wobbly construction lines) → FIXTURE (clean pencil drawing with hatching) →
  FUNCTION (coloured pencil, things work) → LIVE (finished, moving).
- **Puzzles raise the world** (BLANK → SKETCH, a pop-up wave). **Music cleans the lines** (SKETCH → FIXTURE in a ring from the
  instrument). **Dance brings colour and life** (g, in footprints; the patch grows with SYNC until it is the flood). Jade's two
  pencils do the same by hand, one object at a time; Charlie's hat finishes one object outright.
- The Eraser lowers f only. Colour without structure is the floating skins of the erased world. Its stamps put f back.
- Reading rule: the cause is a body on a beat, a front leaves that body in the hero's colour, and the world never advances off
  screen.
- Ramp: blank at the turn; a finished corridor behind them through verse 2; the amphitheatre drawn clean by the band at 107;
  colour from the battle; flood at blue hour; f wiped in the erasure; rebuilt by stamp and pencil; **LIVE everywhere at sunrise
  in the gang vocal**; in the build the world completes ahead of them.
