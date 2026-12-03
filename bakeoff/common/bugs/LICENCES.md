# Bug dancer proxies: credits and licences

## Skeleton donor: Quaternius, "Universal Base Characters" (Standard, free tier). CC0 1.0
- Verified 2026-12-03 on quaternius.com itself: https://quaternius.com/packs/universalbasecharacters.html lists
  "License: CC0" (link to https://creativecommons.org/publicdomain/zero/1.0/) and "Free to use in personal, educational and commercial
  projects. (CC0 License)". The page's Download button routes to the official itch.io store page of the same author
  (https://quaternius.itch.io/universal-base-characters, linked from quaternius.com), "Name your own price", minimum $0,
  which also states "(CC0 License)", "Creative Commons Zero v1.0 Universal" and "No generative AI was used".
- Downloaded at $0 without an account (itch.io "no thanks, just take me to the downloads" flow): file
  `Universal Base Characters[Standard].zip` (128,968,391 bytes). Its own `License_Standard.txt` says:
  "License: CC0 1.0 Universal (CC0 1.0) Public Domain Dedication https://creativecommons.org/publicdomain/zero/1.0/ ... Models by @Quaternius".
  Kept (gitignored) in bakeoff/common/bugs/_raw/ubc_dl/.
- NOT used: any Sketchfab copy (tagged noai), Mixamo, the paid Source tier.
- What was taken: the humanoid skeleton of Superhero_Male_FullBody (hierarchy, the finger layout of the hand) with its UE bone names
  renamed to the Mixamo names our cast uses (pelvis->Hips, spine_01/02/03->Spine/Spine1/Spine2, neck_01->Neck, clavicle->Shoulder,
  upperarm->Arm, lowerarm->ForeArm, hand->Hand, thumb/index/middle/ring/pinky_01-03 -> Hand<Finger>1-3, thigh->UpLeg, calf->Leg,
  foot->Foot, ball->ToeBase, ball_leaf->Toe_End). Joint positions were re-proportioned to the locked bug proportions
  (docs/art_direction_half2_world.md 4.3); no donor mesh, texture or hair is used.
- Credit (courtesy, CC0 does not require it): "Skeleton base: Universal Base Characters by Quaternius (CC0)".

## Bodies, eyes, materials: made for this project
- Script-built in Blender 4.5 from rounded primitives (bakeoff/common/bugs/build/build_bugs.py), designed after the project's own
  sprite canon (assets/concepts/half2_r1/bugs_d1_sprite_canon.png) and the engine voxel bugs (engine/src/core/creatures/bugs.js).
  No third-party geometry or textures.

## Test motion (verification only, not shipped in the glbs)
- CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), converted take bakeoff/free_mocap/takes/cmu_141_12.take.json:
  free for all uses including commercial; credit as a courtesy ("The data used in this project was obtained from mocap.cs.cmu.edu.
  The database was created with funding from NSF EIA-0196217."). See engine/checkpoints/free_mocap.md.
