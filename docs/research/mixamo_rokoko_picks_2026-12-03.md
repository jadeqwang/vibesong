# Mixamo + Rokoko picks (2026-12-03, mixamo/rokoko download agent)

Jade's decision (2026-12-03): free mocap only; Jade signed up for Mixamo and Rokoko. This round downloads a hand-picked free set for the
band and the stationery bugs, to be retargeted by the free-mocap round-2 agent (not retargeted here). $0 spent. Nothing committed.

- Files: `bakeoff/free_mocap/dl/mixamo/batch1/<slug>.fbx` (gitignored: `dl/` added to `bakeoff/free_mocap/.gitignore`).
- Manifest: `bakeoff/free_mocap/dl/manifest.json` (per clip: Mixamo name + description, search URL, settings, frames, seconds, use, why).
- Checkpoint log: `engine/checkpoints/mixamo_rokoko.md`.

## Counts

| category | Mixamo | Rokoko |
|---|---|---|
| Jade party dances | 8 | 0 |
| Charlie cool dances | 4 | 0 |
| group unison | 5 | 0 |
| victory dance-walks / jump | 3 | 0 |
| bugs (comic, robot/popping/tutting, timid, trip/stumble/slip + recover) | 9 | 0 |
| guitar | 2 | 0 |
| object interactions | 11 | 0 |
| **total** | **42** | **0** |

## Settings (Mixamo)
Character X Bot (Mixamo default skeleton, `mixamorig:` bones). Download: FBX Binary (.fbx), Without Skin, 30 fps, keyframe reduction
none. All clip sliders left at defaults, full trim. "In Place" left OFF on every clip that offers it (strut walk, happy walk, holding
walk). Durations below are read from each FBX AnimationStack (LocalStart/LocalStop, parsed as data, nothing executed); guitar_playing = 143 frames matches the Mixamo UI.

## Picks

### Jade: party dances (8)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| jade_raise_the_roof.fbx | Hip Hop Dancing: Female Hip Hop 'Raise The Roof' Dancing | 4.1 s | Jade party dance option | Big readable arms-up party move, female performer, energetic. |
| jade_around_the_world.fbx | Jazz Dancing: Female Jazz Dancing 'Around The World' (non-loop) | 2.73 s | Jade party dance option | Showy jazz arm circles, fun at stage distance. |
| jade_running_man.fbx | Dancing Running Man: Dancing The Running Man | 10.83 s | Jade (or group) party dance option | Classic recognisable party step, steady on-beat. |
| jade_shimmy.fbx | Hip Hop Dancing: Hip Hop Dancing Shimmy | 11.97 s | Jade party dance option | Shoulder shimmy, bouncy, works in mid shots. |
| jade_northern_soul.fbx | Northern Soul Dance: Basic Northern Soul Step | 16.07 s | Jade party dance option | Retro footwork step; pairs with Max's Charleston era vibe. |
| jade_samba_funky_pocoto.fbx | Samba Dancing: Samba Funky Pocoto Variation 1 | 27.87 s | Jade party dance option (long take) | Long energetic take; lots of usable windows. |
| jade_house_dance_v2.fbx | House Dancing: House Dance Variation Two | 26.17 s | Jade party dance option | Club/house footwork, high energy. |
| jade_rockette_kick.fbx | Jazz Dancing: Female Jazz Dancing 'Rockette Kick' | 5.43 s | Jade party dance / finale kick line with bugs | Kick line reads instantly; doubles as a unison finale. |

### Charlie: cool dances (4)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| charlie_just_listening.fbx | Hip Hop Dancing: Hip Hop Just Listening Dancing Variation | 18.57 s | Charlie: cool minimal groove (hands near hips, swap to pockets) | Low-effort head-nod groove matches hands-in-pockets cool. |
| charlie_side_to_side.fbx | Hip Hop Dancing: Hip Hop Dancing Side To Side | 13.63 s | Charlie dance option | Relaxed side-to-side two-step; arms easy to pin to pockets. |
| charlie_slide_hiphop.fbx | Slide Hip Hop Dance: Slide Hip Hop Dance Variation One | 17.3 s | Charlie dance option | Smooth slides, cool rather than showy. |
| charlie_moonwalk_hiphop.fbx | Hip Hop Dancing: Hip Hop Dance Moonwalk | 17.23 s | Charlie signature move option | A moonwalk is a cool, upper-body-quiet move. |

### Group unison (5)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| group_silly_twist.fbx | Silly Dancing: Silly Dancing The Twist | 5.43 s | Group unison / bugs in sync | Simple, symmetric, everyone can do it in sync. |
| group_shim_sham_v1.fbx | Swing Dancing: Swing Dance Shim Sham Variation 1 | 24.7 s | Group unison line dance (swing era matches Max's Charleston) | The Shim Sham is literally a unison line dance. |
| group_maraschino_step.fbx | Dancing Maraschino Step: Dancing The Maraschino Step | 3.23 s | Group unison | Novelty step, cheerful, simple. |
| group_shopping_cart.fbx | Shopping Cart Dance: Shopping Cart Silly Dance | 15.93 s | Group unison (comic) | Comic party move readable on small bug bodies. |
| group_hokey_pokey.fbx | Hokey Pokey: Doing The Hokey Pokey | 11.67 s | Group unison / bugs learning the steps | Call-and-response feel suits 'bugs get in sync'. |

### Victory dance-walks / jumps (3)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| victory_strut_walk.fbx | Strut Walking: Male Strut Walk (In Place OFF) | 1.43 s | Victory dance-walk (Max proud strut) | Proud swagger walk with root motion. |
| victory_joyful_jump.fbx | Joyful Jump: Ecstatic Jumping With Both Legs And Arms | 1.87 s | Victory jump / battle win beat | Big celebratory jump. |
| victory_happy_walk.fbx | Happy Walk: Happy Walking Forward (In Place OFF) | 1.1 s | Victory dance-walk (Jade / bugs) | Bouncy happy walk with root motion. |

### Bugs: comic / robot / off-beat / trip + recover (9)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| bug_cabbage_patch.fbx | Silly Dancing: Silly Dancing The Cabbage Patch | 3.83 s | Bug dance (clumsy/comic) | Goofy, loopy arms; great off-beat start. |
| bug_robot_hiphop.fbx | Robot Hip Hop Dance: Robot Hip Hop Dance Variation One | 15.43 s | Bug dance: robot/popping (binder-clip beetle?) | Mechanical robot moves fit stationery bugs. |
| bug_tut_hiphop.fbx | Tut Hip Hop Dance: Tut Hip Hop Dance Variation One | 16.93 s | Bug dance: tutting (paper-clip caterpillar angles?) | Angular arm geometry reads on thin bodies. |
| bug_locking_hiphop.fbx | Locking Hip Hop Dance: Locking Hip Hop Dance Variation Two | 17.0 s | Bug dance: popping/locking freezes | Hits and freezes = easy to place on/off beat. |
| bug_chicken_dance.fbx | Chicken Dance: Doing The Chicken Dance | 4.77 s | Bug dance (comic, wing flaps for moth/firefly) | Flapping arms = wings. |
| bug_timid_dancing.fbx | Hip Hop Dancing: Timid Dancing | 13.03 s | Bug off-beat start (shy, unsure) | Hesitant, small dance: the 'not in sync yet' state. |
| bug_trip_forward_walk.fbx | Tripping: Tripping Forward While Walking | 2.77 s | Bug trip + recover | Trip mid-walk and catch balance. |
| bug_jog_stumble.fbx | Jogging Stumble: Brief Stumble While Jogging | 1.17 s | Bug stumble + recover (short) | Short stumble that recovers into motion. |
| bug_edge_slip_recover.fbx | Edge Slip: Slipping Off An Edge Then Regaining Balance | 2.47 s | Bug slips at desk edge, recovers | Arm-windmill balance recovery, comic. |

### Guitar (2)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| guitar_playing.fbx | Guitar Playing: Playing A Guitar | 4.77 s | Max: rock-guitar body for verse/FUNCTIONS look test (commercial-safe alternative to GVHMR pc_cb_dip) | Only Mixamo electric-style guitar take: crouched, bobbing rock stance, both arms in guitar position. Hands/strum need IK layer. |
| guitar_playing_bass.fbx | Guitar Playing: Playing The Bass Guitar | 6.23 s | Max or Charlie: standing guitar groove alt; Charlie acoustic idle-play | Upright, steadier stance than the rock take; good base for Charlie's acoustic or a calmer Max. |

### Object interactions (11)

| file (dl/mixamo/batch1/) | Mixamo name: description | dur | intended use | why |
|---|---|---|---|---|
| obj_put_down.fbx | Putting Down: Putting Down An Object | 10.33 s | Tripod set-down (alt to CMU 69_70 squat glitch) | Clean bend-and-place; compare legs at the bottom vs CMU. |
| obj_lift_heavy.fbx | Lifting Object: Lifting A Heavy Object With Both Hands | 11.5 s | Tripod pick-up (both hands) | Two-hand lift for a tall object. |
| obj_holding_walk.fbx | Holding Walk: Holding An Object While Walking (In Place OFF) | 1.37 s | Tripod carry walk | Carry walk to splice between lift and set-down. |
| obj_button_push.fbx | Button Pushing: Pushing A Button With The Right Hand | 3.23 s | Jade's poke at the cog / any button press | Single clean right-hand press. |
| obj_typing_seated.fbx | Typing: Sitting At A Computer And Typing | 16.47 s | Typing (seated only; CMU 79_85 is standing) | Only Mixamo typing take; seated. |
| obj_vault_one_hand.fbx | Jumping: Male Jumping Over An Obstacle With 1 Hand Planted | 1.17 s | Jade vault (CMU has no hand-plant vault) | Real hand-plant vault: fills the CMU gap. |
| obj_throw_standing.fbx | Throw: Throwing An Object From A Standard Pose | 2.2 s | Charlie cap throw | Standing throw from neutral pose. |
| obj_catch_pop_fly.fbx | Baseball Catcher: Baseball Catcher Pop Fly | 9.17 s | Catch (overhead) - pair with throw | Overhead catch; trim the crouch start if needed. |
| obj_landing_from_jump.fbx | Landing: Landing From Jump | 2.1 s | Glide landing | Clean land into stand. |
| obj_hard_landing.fbx | Hard Landing: Mid-Air Falling To A Hard Landing (non game-blend) | 2.5 s | Glide landing (heavier) / trampoline dismount | Falling idle into a heavy landing. |
| obj_jump_in_place.fbx | Jump: Jumping In Place | 2.17 s | Trampoline bounce (loop the airborne part) | Simple vertical jump; loopable. |

## Standouts and gaps
- **Guitar:** Mixamo has exactly two guitar takes ("Guitar Playing": rock crouch, and the bass version). They are generic air-guitar
  style bodies, not a wind-up power-chord hit, but they are commercially licensed: the first commercial-safe guitar body we have while
  GVHMR permission is pending. Strum arm and fretting hand still need the layer + hand IK.
- **Vault:** "Jumping: Male Jumping Over An Obstacle With 1 Hand Planted" is a real hand-plant vault: fills the CMU gap (CMU 127_25 has
  no hand plant). Mixamo also has a 2-hands-planted version and "Vault Over Box And Hide" if this one is wrong.
- **Tripod:** "Putting Down An Object" + "Lifting A Heavy Object With Both Hands" + "Holding An Object While Walking" give a splice-able
  lift/carry/set-down chain to compare against CMU 69_70 (the squat glitch). No single Mixamo take does carry + set-down.
- **Bugs:** robot / tut / locking give the mechanical stationery feel; Timid Dancing is the off-beat "not in sync yet" state; three
  trip/stumble/slip + recover takes for the comic beat.
- **Not found on Mixamo:** plug-in / insert (no clip; the CMU 62_24 bolt take stays), standing typing (only seated "Typing"),
  trampoline (only generic jumps; "Jumping In Place" + "Joyful Jump"). Catch is a baseball pop-fly catch (overhead), not a small toss.
- Skipped on purpose: famous named choreographies (Thriller, Gangnam Style, YMCA, Macarena) to avoid recognisable-choreography issues
  in a commercial video; breakdance floorwork (not party dance).
- More Mixamo party options if Jade wants them: Booty Hip Hop, Step Hip Hop, Wave Hip Hop (x3), Snake Hip Hop, Swing Charleston
  "Crazy Legs" / Variation 2 (Max alt to Fancy Charleston), Shuffling, Hip Hop "Kick Step", "Body Wave", "Slide Step", Boogaloo,
  Salsa / Samba variants, Can Can.

## Rokoko: nothing downloaded (needs Jade)
Every free Rokoko pack page checked (e.g. "Rokoko mocap: 6 free dance animations", https://www.rokoko.com/resources/rokoko-mocap-6-free-dance-animations
: 6 dance takes, FBX, Mixamo skeleton, 30 fps, fingers included; and "Club venue: Dancing, DJs and other club mocap") opens an
"Access your free resource" form even when logged in: first/last name, email, company size, main 3D tool, and a single checkbox
"By registering I consent to receiving email marketing and agree to the privacy policy". I may not enter personal data or accept
marketing consent/terms, so I closed the form unsubmitted. The Motion Library's free assets ("100 free mocap assets", SuperAlloy's
50) are only browsable inside the Rokoko Studio desktop app (an install), which I also may not do.
**For Jade:** either fill that form once on the 6-free-dance page (the dance pack is the most useful; the club pack has dancers too)
and drop the zips in `~/Downloads` for me / the next agent, or install Rokoko Studio and pull Motion Library freebies.

## Licence terms (quoted from the sites, read 2026-12-03)
Our use: renders of retargeted motion in a commercial music video (YouTube/Twitter), renders used as guides for video models
(Veo/Seedance), no ML training.

**Mixamo** (Adobe community Mixamo FAQ, https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400):
- "available for free, with no licensing or royalty fees, for unlimited commercial or non commercial use"; YES list includes "Movies/Videos".
- "really the only thing you can't do is distribute the raw character and animation files" (team members on the project may share them).
- "The only research application Mixamo content can't be used in is training machine-learning models."
- Credit: "you're certainly welcome to, but are not required to give credit".
Adobe helpx Mixamo FAQ (https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html): "You can use both characters and animations royalty
free for personal, commercial, and non-profit projects including: ... Create films."
**AI/ML flag:** Adobe General Terms of Use s.17 (https://www.adobe.com/legal/terms.html), (C): you must not "use the Services or Software,
or any content, data, output, or other information received or derived from the Services or Software, to directly or indirectly create,
train, test, or otherwise improve any machine learning algorithms or artificial intelligence system". Summary box: "Our products are meant
to support creativity and productivity, not to create AI training datasets." Verdict: using renders as *guides/conditioning* for a video
model is not training, so **OK for our use**; residual risk = "indirectly ... improve" if a video-model provider trains on uploaded
inputs. Mitigation: use providers/settings that do not train on customer inputs; never put raw Mixamo files or motion data in a dataset.
Keep the FBX files inside the team (gitignored, never published).

**Rokoko** (Terms of Use, https://www.rokoko.com/terms-of-use , section 5 "Rokoko Assets"), for when Jade gets the packs:
- 5.1 "The license to each Rokoko Asset is limited to the period in which you have an Account." (keep the account alive)
- 5.3 "copies of the Rokoko Assets may be made when the Rokoko Assets have been integrated as part of digital media productions.
  Unless expressly provided for in the license terms of the specific Rokoko Asset, you may not reproduce, distribute, sublicense, rent,
  lease or lend any Rokoko Asset"
- 5.4 (**AI/ML flag**) "You may not use any assets obtained or provided under this agreement for the purpose of developing, training,
  or enhancing machine learning and/or AI models or algorithms, whether for commercial or non-commercial purposes, without the explicit
  written consent of the Company." Training-only: guide renders OK.
- Pack pages: the 6-free-dance page says they can be used "in any animation, VFX, game, 3D art etc project you want, from passion
  project to commercial use".
