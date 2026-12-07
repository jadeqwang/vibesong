# Credits audit: which models' output is in the cut (Team D, 2026-10-15)

Method: every media file the show loads (`grep` of engine/src for /media/, /sprites/, VideoClip/FrameSeq/texture loads:
act4/paper.js + montage.js + act4/assets/*.jpg, act5 frames/stills/tex, assets/sprites via core/sprites.js), traced back
through media/genlog.jsonl, media/cutscenes/README.md, assets/sheets/NOTES.md and engine/checkpoints/teamD.md.
Inputs that never appear on screen themselves (first frames, concept keyframes, tests, rejected takes) are excluded.
Acts II–III load no model media (procedural + sprites only).

| Model (official name) | Shots that use its output | Approx. screen time |
|---|---|---|
| **Veo 3.1** (Veo 3.1 + Veo 3.1 Fast) | Act IV bridge 128.18–129.39: Charlie / Max play clips (`media/cutscenes/*_play_bridge_1`, Veo 3.1). Act V 176.6–183.87: top-down sweep (`act5_sweep2_a`, Veo 3.1 Fast). Outro 186.65–194.4: the living sketchbook spread (`act5_spreadR`, `act5_spreadF2`, Veo 3.1 Fast) | ~14 s |
| **GPT Image 2.5** | Every pixel / voxel hero sprite strip (Acts I–V: run, jump, abilities, hat props, backs, hang, bun pull; `assets/sprites`, gpt-image-2.5-sunburst per assets/sheets/NOTES.md); the paper Jade turnaround + expression sheets (`paper_jade_turnaround`, `paper_expr_jade`), whose crops are the Act IV montage / paper stills (`act4/assets/jade_laugh.jpg`, `jade_sing_*.jpg`) | most of the video (sprites on screen in nearly every scene) |
| **Nano Banana Pro** | Outro + last screen 186.65–207 (minus 194–198): the sketchbook spread (`spread_v1` + Charlie-alone left-page edit `left_v2`). Act V 180.21–183.30: the FIXTURES graphite redraw (`pencil_v4`). Paper sheet edits on screen in Act IV stills (lineup `lineup.jpg`, Charlie expressions, v9 brows) | ~22 s |
| **Seedance 2.0** | Act V 175.5–176.6: photoreal resolve under the subdivision wave (`act5_resolve2`); 183.87–186.65: the dive into 一 (`act5_dive2_sd`) | ~3.9 s |
| **Seedance 2.5** | Act IV bridge 125.769–128.180: Jade singing card (`fallback_card_480p_portrait_lag0.00.mp4` from `cut_jsing_centre_t2`) | ~2.4 s |

Excluded (not in the cut): OpenAI concept keyframes and nano-banana-pro concepts (keyframes/concepts), the photoreal aerial
stills (inputs to Seedance/Veo only), dive close-up last frames (Seedance inputs), rejected takes (sweep t1, sweep2_b,
dive_t1s, spreadF v1, left_v1, pencil v1–v3), Veo/Seedance tests in media/veo_tests.

**Credit line (Veo first, then by screen time):**
Animation: Opus 5.5 and a supporting cast of Veo 3.1, GPT Image 2.5, Nano Banana Pro, Seedance 2.0 and Seedance 2.5

**Motion sources (not models; no credit line required, recorded for licences):**
- Quaternius Universal Animation Library 1 + 2, Standard editions, CC0 1.0 (licence copy engine/assets/mocap/ual/LICENSE_UAL.txt): the 3D heroes' gaits and one-shots since round 4; v4.8 also layers its 'Dance' clip as the upper-body groove of the 1:23 dance-walk (engine/src/scenes/act3/turn.js WALK_V48).
- engine/src/core/motion/dance48.js (v4.8): procedural, hand-keyed on the measured beat grid; no third-party motion data.
- 100STYLE dataset (Ian Mason et al.), CC BY 4.0: act-3 canonical locomotion sets for the smooth glTF cast (2026-12-02). CREDIT REQUIRED: "100STYLE dataset – Ian Mason (CC BY 4.0)". Motion-swap unit 2026-12-03: Elated, Proud, HandsInPockets, Neutral, Skip (FW/FR/ID/TR1) across the drop + verse 2.

**Mesh sources:**
- MakeHuman base mesh hands (via MPFB), CC0: Jade's grafted hands on jade.glb / jade_down.glb (2026-12-02, bakeoff/common/tools/hand_graft.py).
- MakeHuman base mesh, eyes, teeth, tongue and shape targets (via MPFB2), CC0 1.0: base of Jade's rebuilt animatable head (bakeoff/face_mh, 2026-12-03; licence checked in base.obj / .mhclo headers, makehuman_system_assets.json, MakeHuman LICENSE.md; no credit required). MPFB2 (GPL-3) and Faceit (paid add-on) used as tools only.
- hinzka "52blendshapes-for-VRoid-face" VRoid_V110_Female_v1.1.3.vrm (github.com/hinzka/52blendshapes-for-VRoid-face): base head/body topology, skeleton and 125 face shape keys (ARKit 52 + VRoid visemes) of the r12 anime Jade (work/jade_r12, 2026-12-03). README grant: free personal + commercial use, modification, redistribution and sale of modified data, no credit or licence notice required (copy kept at work/jade_r12/dl/hinzka/README.md). The file is a VRoid Studio export, so pixiv's VRoid Studio terms sit underneath (commercial use + editing in other software allowed per vroid.com/en/studio/guidelines; NOT verified first-hand: site returned 403 to the research agent). All textures, hair and outfit on Jade are our own.
- Poly Haven "Book Encyclopedia Set 01" (book_encyclopedia_set_01, polyhaven.com/a/book_encyclopedia_set_01), CC0: shape of the giant SYNTAX and MANUAL books (volume book01 rescaled to 2.55 x 14.45 x 20.4 m; own textures discarded; cloth from Poly Haven rough_linen, CC0) (bakeoff/common/desk, 2026-12-03).
- MakeHuman base mesh, high-poly eyes, teeth, tongue, modelling and expression-unit targets, Mixamo-named rig (via MPFB2), CC0 1.0: head and skin body of the r13 Jade (work/jade_r13_mh, 2026-12-04). Hair is our own procedural mesh; the hair assets downloaded for study in work/jade_r13_mh/dl (punkduck alpha7 long CC-BY, Elvs hazel hair CC-BY, culturalibre hair_01 CC0) are NOT used in any build. Outfit and skeleton are r12's.
- Tencent Hunyuan3D v3.1 Pro (multi-view image-to-3D, run on fal.ai, 2026-12-04): generated head shape, skin colour and hair shell of the r13d Jade from our own approved turnaround drawings (assets/concepts/jade_turn_r2); output used under the fal / Hunyuan3D service terms (check commercial terms before release). Trial outputs from Tripo and Rodin Gen-2 were compared and not used (work/jade_r13_mh/d/gen).
- Blender Studio "Human Base Meshes" bundle v1.4.1, asset "Jaw - Stylized" (Julien Kaspar), CC0 (licence field of the asset metadata in human_base_meshes_bundle.blend; download.blender.org/demo/asset-bundles/human-base-meshes/, listed on blender.org/download/demo-files): teeth, gums and tongue of the r22 Jade head (work/jade_r15/tools/mouth23_lib.py, 2026-12-05; scaled x0.66 to her drawn tooth band, tongue x0.5; copy in work/jade_r15/dl/blender_hbm, not committed). No credit required; replaces the MakeHuman teeth/tongue in the open-mouth build.
- Blender Studio "Human Base Meshes" bundle v1.4.1, asset "GEO-head_sculpting_realistic" (Blender Studio, CC0, same bundle and source as above): ear relief (helix, antihelix, concha) of the Charlie r1 head, by registering his existing ear vertices onto the library ear (work/charlie_r1/tmp/o7e/earlib_fit.py, copy of Jade r23 tools/earlib25_fit.py, 2026-12-05; only the high-frequency relief is kept, outline and position stay his). No credit required.
- MakeHuman system asset "male_casualsuit03" (via MPFB2), CC0 1.0 ("explicitly released as CC0 in september 2020", header of male_casualsuit03.mhmat; copyright Data Collection AB / Joel Palmius / Jonas Hauquier): shirt and jeans mesh + UV layout of Max's clothes candidates (work/max_r1/tmp/collab_clothes/garm, xmc6+, 2026-12-07). Stripes, colours and denim recolour are ours (garm/xmc_tex.py); source AO/denim shading reused. No credit required.
- punkduck "tennis shoes" (punkduck_tennis_shoes, MakeHuman community asset pack shoes02, files.makehumancommunity.org/asset_packs/shoes02/shoes02_ccby.zip), CC BY 3.0 (header of punkduck_tennis_shoes.mhclo: "author punkduck, license CC BY 3.0"): Max's sneakers in the clothes candidates (xmc6+, 2026-12-07); socks dropped, all prints/logos painted out, recoloured cream. CREDIT REQUIRED: "Tennis shoes by punkduck (MakeHuman community), CC BY 3.0".
