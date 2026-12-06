# Astra queue (hard-for-Opus items, one at a time)

Jade 2026-12-06 14:05: Astra's usage resets at 14:19. Give Astra ONE item from this list at a time, the next one only after the previous session ends (exit marker in its log). Leads append new too-hard items here (below "Queued"), with what Opus tried and the start build.
Scope (approved full access): Charlie anything; Max EYES; Jade EYES. Anything else goes under "Needs Jade's approval".
While Astra works on an item, no Opus lead touches that region of that character.

## Running
- 19:21 (next reset 19:20): CHARLIE sing mouth corners, work/charlie_r1/astra_w_mouth.sh, log work/charlie_r1/astra.log, marker ASTRA_MOUTH_EXIT.
- JADE EYES region free (r32 eye fork done 2026-12-06 14:16): notch and lining-line items NOT fixed (untouched by the fork; r32e2 only repaints the socket-lining uv block a flat sclera tone at yaw 66-84 / lid-skin past 84 and the near eyeball past 84, look-only e32l_*/e32_amt). Start build r32x1, or r32e2 / the merged tag if the lead names one (Queued item 4).

## Queued (top = next)
1. (DONE 14:40, see Done) MAX EYES: far-side nose-bridge soft/translucent patch at yaw -55/-68 on aw2f / r11a (the r11 judges' next eye-surround tell). Astra's own aw2f work; resume Max eyes session. Start build r11a. Launcher work/max_r1/astra_w4.sh.
2. (LAUNCHING 19:21) CHARLIE: sing mouth corners. Opus cover 12 lost 3 times (p12m19 1-5, p12m23 1-5, p12m27 0-6: dark card reads as a patch outside the lip line, or stripes). Needs real corner topology with an inner-lip rim rolling in as the jaw opens. Start from Charlie's current pin.
3. CHARLIE: eye jump ~1 cm at the 65-66 deg hand-over (drawing vs 3D eye position). Cover 15 too-hard list.
4. JADE EYES: temporal notch / stepped Body lid edge at the upper-outer corner of the opening, yaw 77-83 (cards-off probe: Body geometry); faint line at the lining/eyeball boundary. Only after the r32 eye fork has finished with that region. UPDATE r32 lead 2026-12-06 14:50: region FREE; start build = Jade's delivered r32x3 (build/jade_r15.glb + build/jade_r15_look.json; work/jade_r15/tmp/r32_lead/recipe.sh). Opus tried this round: r32e1 (near eyeball lid-skin past 84 + yaw 70-80 socket-wall texel gain; judges 15/32 x2, 0 won 1 lost R_y080) and r32e2 (socket-lining uv block flat sclera tone 66-84 / lid skin past 84; stacked pack 13/24 + 15/24, 4 won 3/1 lost at R_y083 p0/p+15/p-15): neither touches the notch, which is Body lid geometry. Also open in the same region: pale socket-wall flap + dark iris bracket of the side card at yaw 95-100. Tools/probes: work/jade_r15/tmp/r32_eye (cards.jpg cards-off probe, dense2.json orbit, mkpack32s.py stacked pack maker). Judge with A/B both orders, discard >70 % one side.
5. CHARLIE: right-ear flap geometry (no tragus), back-of-ear seam. Cover 14 too-hard list.

## Needs Jade's approval (outside Astra's approved scope)
- MAX: profile chin 4-5 mm high, nose tip ~3 mm low, upper-lip border ~6 mm high vs drawings (drawings conflict; yaw-driven profile shape keys + viewer driver); throat-corner rounding (topology); profile ala/nostril slit.
- JADE: hair over the drawn brow in profile; R sideburn block; nostril wing crease; drawn brow length.
- JADE (r32 lead 14:50): R TEMPLE HAIR BLOCK over the ear top in head_profile_r. The drawing drapes dark hair over the top-front of the R ear, but the ear position ruling plus this round's judged ear tuck keep the ear clear; three glb patches tore into shards (r32 hair wave 3: templeblock.py, sideburn widen, addlock.py). Needs a new opaque lock modelled in the hair .blend AND Jade's call on whether hair may cover the ear top. Costs profile_r LPIPS ~.005 today.
- JADE (r32 lead): profile lips shape / R chin bottom (1 % ren-only skin) need geometry that shows in front views; three look-only lip-colour candidates were invisible or lost.

## Done
- 14:20-14:40 Astra w3 (Max eyes, far-side bridge patch): candidate aw3i (tmp/astra_w3/rebuild.sh r11a TAG), 39/39, report work/max_r1/ASTRA_W3_REPORT.md. Usage limit hit 14:40 (reset 19:20). Handed to Max r12 lead to judge with fresh Opus + fold in.
