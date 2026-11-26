# First-half (0-86.4 s) hero strip inventory for the PixelLab rebuild (2026-11-24)
Source: code walk of main show order (cold_open 0-4.19, paint_run_ship -6.755, char_select -11.02 (baked still, no Actor),
press_start -13.82, kaizo -41.03, chorus -77.76, turn 2D -80.815, 3D whip chain to ~81.8). Durations +-0.2 s per segment.
Old strips all face RIGHT; facing -1 mirrors. NO back view strip is drawn in the first half -> only east (+west where a
scene faces left; guitars/patch are handed) is generated. Jade hair-DOWN strips need the HairDown state.

| pri | old strip | hero | ~s | facings | frames (old) / meaning scenes rely on | pose |
|---|---|---|---|---|---|---|
| 1 | jade_run_hairdown | jade (down) | 22.3 | R (L brief) | 2 @10fps; ALSO f0 = rising / f1 = falling for every hair-down jump | run, a pencil in each hand |
| 2 | max_run | max | 18.2 | R/L | 6 @12 (chorus uses 0-3) | run with guitar |
| 3 | charlie_run | charlie | 16.2 | R/L | 6 @12 | run, guitar on back |
| 4 | jade_sing | jade (down) | 15.5 | R | 2 @4; f0 mostly | wide stance, pencil as mic, mouth open, other arm out |
| 5 | charlie_idle | charlie | 11.8 | R/L | 2 @3 | idle |
| 6 | max_idle | max | 11.0 | R/L | 2 @3 | idle |
| 7 | charlie_jam | charlie | 10.7 | R | 3: 0 up / 1 nod / 2 stomp | grooving in place, guitar on back |
| 8 | max_strum | max | 10.2 | L (huddle) / R (launch) | 5: 0 up / 1 hit / 2 ring / 3 windmill arm up / 4 slam | strumming |
| 9 | charlie_jump | charlie | 8.0 | R | 2: 0 rise / 1 fall | jump |
| 10 | jade_drum | jade (down) | 7.2 | R | 2: 0 sticks down (hit) / 1 sticks up | pencils as drumsticks |
| 11 | max_jump | max | 6.7 | R/L | 2: 0 rise / 1 fall | jump with guitar |
| 12 | max_sustain | max | 4.6 | R | 2 @4-8 (sound arcs baked in old) | leaning back, guitar neck up, holding a note |
| 13 | jade_draw_rainbow | jade (down) | 4.4 | L / R | 1 (rainbow arc baked in old) | lunge, arm extended up-forward with pencil |
| 14 | jade_read | jade (down) | 3.8 | R | 2 @2; f0 | holding an open page |
| 15 | charlie_parachute_carry | charlie | 3.7 | R | 3 loop; hat as parachute canopy, boots = grab points | PROP-HEAVY (see below) |
| 16 | jade_run | jade (up) | 3.2 | R | 6 @12 | run |
| 17 | charlie_read | charlie | 3.1 | R | 2; f0 | holding an open page |
| 18 | jade_dangle | jade (down) | 2.9 | R (mirrored in chain) | 2; f1 mostly; anchor = gripping fist | hanging by one raised hand |
| 19 | charlie_hat_throw | charlie | 2.6 | R/L | 2: 0 wind-up (cap in hand behind) / 1 release (arm forward, bare head? cap gone) | throw |
| 20 | max_power_chord | max | 2.6 | R/L | 2: 0 wind-up / 1 blast (muzzle flash baked in old) | low lunge, guitar aimed forward |
| 21 | max_dangle | max | 2.4 | R | 2; f0; anchor = fist | hanging by one hand, guitar in the other |
| 22 | max_read | max | 2.1 | R | 2; f0 | holding an open page |
| 23 | jade_jump | jade (up) | 2.1 | R | 2: 0 rise / 1 fall | jump |
| 24 | jade_draw_graphite | jade (down) | 1.5 (+4.27 baked still in char_select) | R | 1 | reaching forward with the pink-cap pencil |
| 25 | charlie_hat_pull | charlie | 1.3 | R/L | 3: reach into cap / pull / hold new cap up | kneeling with cap |
| 26 | jade_victory | jade (up) | 1.25 | R | 1 | both fists up |
| 27 | max_dangle_play | max | 1.2 | R | 2; anchor = strap top | hanging from guitar strap, playing |
| 28 | charlie_hat_shield | charlie | 0.84 | R | 3 @6 | crouch, cap held over head |
| 29 | jade_idle | jade (up) | 0.46 | R/L | 2 | idle |
| 30 | charlie_hang (stand-in for charlie_dangle) | charlie | 0.45 | R | f0 | hanging by both hands (rim silhouette only) |
| 31 | jade_twin_draw | jade | 0.39 | L | 4: 0 hands at bun / 1-3 pencils out, hair falls | transition |
| 32 | charlie_hat_trampoline | charlie | 0.22 | R | f0 | kneeling, cap flipped on ground |
| 33 | jade_erase | jade (down) | 0.2 | R | 3 | rubbing with flipped pencil |

Never drawn in 0-86.4 s (skip): all *_back*, max_victory, jade_hang/max_hang, jade_bun_pull, charlie_hat_parachute, unused _hi.
Prop strips (hat boomerang, trampoline, parachute props) are not hero strips: keep old.

Geometry the engine keys to old strips (engine agent): dangle anchors = gripping fist (manifest gives explicit anchors);
max_power_chord muzzle ~(+30,+22) old px from feet; hat throw hand ~(+10..12,+30..34); Jade run_hairdown pencil tip (+14,+3);
draw_rainbow stroke tip 20 px ahead of feet; read page at (+10,+20). New art is 2 texels per old px.

Plan / budget: v3 custom animations (~1-2 gens per direction at 88 px) rather than templates (templates redraw the
character off-model: lost headphones/pencils). Priorities 1-29 targeted; 30-33 (<0.5 s each) last / left on old-strip fallback.
