# Jade J7 · Profile-centred sleeve badge

**aj70 matches the drawing’s profile badge at (231, 322), 43 × 51 px, centred .49 across the sleeve.** Both blind readers chose it in profile and back. Both chose aj60 in front and three-quarter. The build keeps Jade’s profile-centred decision and carries aj61 and aj62 forward. [Drawing and aj70 sheet with badge close-ups](tmp/astra_j7/aj_jade_sheet.jpg) · [J1c GLB](tmp/astra_j7/build/aj7_core_j1c.glb) · [Bun F GLB](tmp/astra_j7/build/oj_core_j1c_bun3d_f_aj7.glb)

## Registered badge measurements

Each entry gives **(centre x, centre y) · width × height · position across the sleeve**. Measurements use the same 448 × 1024 registered panels as j6. The drawing boxes trace the visible outer rim to about 1–2 px. Render boxes use a matched blank-ink render, the j6 difference threshold and its 5 × 5 closing operation. Across-sleeve position runs from the visible screen-left edge to the screen-right edge at badge-centre height. The drawn back rim extends a few pixels past the sleeve’s traced left edge. [Drawing](../../assets/concepts/jade_turn_r2/body_turn.png) · [aj60 and drawing boxes](tmp/astra_j6/audit/patch.json) · [aj60 and drawing sleeve edges](tmp/astra_j6/audit/sleeve_position.json) · [aj70 measurements](tmp/astra_j7/audit/patch.json)

| View | Drawing | aj60 | aj70 | Blind votes, aj70–aj60 |
|---|---|---|---|---|
| Profile | (231, 322) · 43 × 51 · .49 | (218.5, 323) · 44 × 49 · .35 | **(231, 322) · 43 × 51 · .49** | **2–0** |
| Front | (334.5, 322.5) · 30 × 48 · .75 | (337.5, 322.5) · 30 × 50 · .77 | (343, 321) · 19 × 49 · .89 | 0–2 |
| Three-quarter | (323.5, 321) · 36 × 49 · .72 | (320.5, 317.5) · 40 × 48 · .68 | (327.5, 316) · 26 × 51 · .83 | 0–2 |
| Back | (110.5, 331) · 24 × 47 · .11 | (102, 322) · 11 × 37 · .07 | (105, 320) · 19 × 51 · .15 | **2–0** |

In profile the full “1420 MHz” faces the camera. From the back the trailing “20” and “Hz” are visible. The back badge is still 5 px narrower and 11 px higher than drawn. Estimated visible source-art area went from **16.7% to 51.1%** in back, **83.3% to 48.9%** in front, and **85.7% to 52.3%** in three-quarter. Profile held at **100%**. These percentages weight the artwork before camera foreshortening. [aj60 facing](tmp/astra_j6/audit/facing.json) · [aj70 facing](tmp/astra_j7/audit/facing.json)

**J1c hair-cover share in back was 0% (0/603 projected badge pixels).** With hair hidden, the outer hull of the visible print covered 603 registered pixels. An independent hair-material ID render placed the nearest hair 5.83 px outside that hull. Matched four-camera runs with hair on and off returned exactly the same 446 above-threshold ink pixels. The sleeve turning away from the back camera clips the leading characters. [Hair coverage audit](tmp/astra_j7/audit/hair_cover.json)

Two fresh readers each saw four shuffled comparisons and one control, with the drawing in the middle. Each real comparison swapped sides between readers. The control flanks were byte-identical after PNG decoding and both readers called a tie. They preferred aj70’s more central profile oval and visible rear lettering, and aj60’s fuller oval with more print in the front and three-quarter views. Total **4 aj70 / 4 aj60 / 0 ties**, excluding controls. [Per-card choices](tmp/astra_j7/audit/readers.json)

## Sleeve fit and transfer

Two placement trials were used. Moving only the ink put the first at (231, 322.5), 43 × 50, .528 across the original x=193–265 sleeve. In the kept trial the sleeve eases rearward at its front and back contours by up to 3.8 and 7.6 mm respectively, tapering into the cap and forearm. At badge height those edges now match the drawing’s x=195–269. A single projection of the original costume artwork onto the sleeve supplies every camera view. [First trial](tmp/astra_j7/audit/trial1.json) · [Placement and merge code](tmp/astra_j7/badge.py)

The 142 sampled upper-arm skin vertices had at least **3.76 mm** clearance at rest. Each of the six j6 poses tested 2,234 sleeve vertices. **Zero penetrations** were found, including on a repeat with the 1 mm tolerance reduced to zero. This samples the rest, abducted arms, forward arms, bent elbows, trunk twist and side-lean poses. Continuous motion and hair swing were untested. [Rest clearance](tmp/astra_j7/audit/rest_clearance.txt) · [j6 ROM test on aj70](tmp/astra_j7/audit/sleeve_rom.json) · [Zero-tolerance repeat](tmp/astra_j7/audit/strict_rom.json)

## Head gates

| Build and comparison | Unmasked | Garment-masked | Hair/pencil-masked | Changed above collar |
|---|---:|---:|---:|---:|
| Hair-down aj70 vs j6 start | 39/39 | 39/39 | — | 0 px in all 9 shots |
| First hair-down trial vs j6 start | 39/39 | 39/39 | — | 0 px in all 9 shots |
| Stock F bun | 32/39 | 32/39 | 39/39 | Reference |
| F bun with aj70, aj61 and aj62 vs stock F | **32/39** | **32/39** | **39/39** | 0 px in all 9 shots |

The F bun misses the requested 39/39 unmasked and garment-masked gates against the canonical hair-down references. The stock and transferred bun miss the same seven cells in both modes. Those are perceptual distance and skin colour difference in front and both three-quarter shots, plus the right three-quarter landmark cell. The bun team’s separate hair/pencil mask gives 39/39 on both. On the main build the first head-frame change was at row 918, below the row-700 collar guard. The four registered body views likewise changed zero above-collar pixels. [Canonical results and failed cells](tmp/astra_j7/audit/gates.json) · [Pixel differences by camera](tmp/astra_j7/audit/pixel_gates.json) · [Bun F baseline](../jade_bun/3d_astra_f/ASTRA_BUN_F_REPORT.md)

## Rebuild

Applying the three tags directly to the pinned body reproduced every active accessor, embedded image and node of the delivered build made from the j6 start. Reapplying the tags to the delivery produced byte-identical GLB output. Against a matched aj60+aj61+aj62 build, only the jacket positions, normals and base-colour image changed on each hairstyle. The bun comparison included all 322 accessors. In matched four-view renders the delivered bun and hair-down badge boxes were pixel-identical in profile, front and back. Three-quarter differed in 34 of 1,326 box pixels. [Bun render comparison](tmp/astra_j7/audit/bun_badge.json) [Transfer checks and hashes](tmp/astra_j7/audit/stack.json) · [Checkpoint log](tmp/astra_j7/LOG.md)

Run from the repository root. To upgrade an existing j6 stack, pass its GLB as the input and select aj70. For a stock pin or the stock F bun, select all three tags.

```bash
J7=work/jade_r15/tmp/astra_j7
"$J7/combine.sh" work/jade_r15/tmp/opus_j5/build/oj_core_j1c.glb \
  "$J7/build/aj7_core_j1c.glb" aj70 aj61 aj62
"$J7/combine.sh" work/jade_bun/3d_astra_f/build/oj_core_j1c_bun3d_f.glb \
  "$J7/build/oj_core_j1c_bun3d_f_aj7.glb" aj70 aj61 aj62
```
