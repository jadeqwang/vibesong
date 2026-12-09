# Guitar hand landmarks

The measurements use the same 500 × 470 torso crops as the round-two comparison sheet. They are projected drawing pixels, rounded to the nearest pixel below. In each cell the order is drawing / am59 / am60.

| View | Picking hand | Picking forearm | Fretting hand | Fretting forearm |
|---|---|---|---|---|
| Front | 72 / 67 / 61 | 32 / 26 / 28 | 67 / 64 / 59 | 29 / 16 / 25 |
| Three-quarter | 78 / 61 / 56 | 32 / 25 / 27 | 58 / 64 / 58 | 19 / 27 / 29 |

Hand length runs from the wrist to the farthest visible fingertip in projection. Which digit gives that extremity depends on the curl. Both fretting views reach the thumb behind the neck. Drawing wrist centres are manually placed at the palm base. Drawing endpoints and widths have an estimated several pixels of landmark uncertainty. The model wrist is the projected hand joint. The tip comes from the outermost visible distal-phalanx vertex of the posed skin.

Forearm width is the exposed skin distance along a transect normal to the line from the distal cuff ring centre to the wrist, halfway along that line. Model rays hit the actual shirt, guitar and body triangles. A visible skin triangle belongs to the forearm when its mean forearm weight exceeds 0.5, excluding overlapping hand skin. The neck partially hides the drawn fretting forearm in both views, and the model palm also overlaps it front-on. Fretting widths therefore describe the length of visible skin at the station. The picking-side station shows both silhouette edges. The drawing cuff and wrist are manual landmarks and have greater uncertainty than the model joint centres.

The picking forearm becomes closer to the drawing in both views. The curled picking hand was already shorter in projection, and this change shortens it further. The fretting hand moves closer in three-quarter and further away in front. The two drawings show different projections of both grips.

Run `source env.sh && "$PY" measure_play.py am59 am60` for the numeric JSON in `audit/measure_play.json` and overlay in `audit/measure_play_landmarks.png`. The magenta lines show hand reach, cyan lines the exposed forearm width, and blue lines the cuff-to-wrist axes. Run `"$PY" measure_play_plates.py am60` for the counterbalanced full-figure and hands plates.
