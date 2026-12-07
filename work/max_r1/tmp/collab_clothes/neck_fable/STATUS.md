# neck_fable (Fable): Max neck dock, tags xmn*

## Approach (2026-12-07)
Findings (sections, xmn_sections.py): Max's head neck at the seam (z 1.36) is a VERTICAL tube (r 40-52 mm). The placed MPFB body (xmc55 placement) already
sits under it: throat 3 mm behind the tube front, nape 5-13 mm inside the tube back, trapezius meets the tube sides at z ~1.343. xmc55's notch/shelf came
from squeezing Max's OWN band verts (Max's old throat recedes 45 deg below the ring) and from MPFB's under-jaw flare at z 1.34-1.36.
Design (xmn_neck.py, called by xmn_rigbody.py bridge=1; xmn_rigbody.py = copy of male/xmc_rigbody.py):
- Body primitive: identical to xmc55 (untouched head tris only, same bbox).
- MaxNeckTop (new mesh, head texture 0, material JadeSkinPaintNeckTop): Max's own neck tris straddling z=zc, clipped at the plane -> clean planar loop C.
  cpush: C pushed out (front half, <=5 mm) to continue the Body ring straight down.
- MaxBody = placed MPFB mesh itself (own topology), radial smooth-union with the vertical extrusion of C (fillet k 8 mm, faded out 3.5-8.5 cm below),
  cut at z=zm, + new grid strip (Hermite per angle, 96 cols) from C to the cut loop. Own (theta, distance) ramp texture: row 0 = head atlas colours on C.
- Build: ./xmn_build.sh TAG [k=v...]  (params: zc zm fil f0 f1 cols rowh toptan nblend Df Ds Db fadepow grad gradlen cpush cpwin)
- Render: ./render.sh TAG build/TAG.glb audit/neck4.json  (gpu_yield + Opus's godot_xmc copy, read-only)

## Log
- xmn1: first build (zm 1.34): back/sides clean in section; front dent at the ring (Max recedes) + MPFB under-jaw bump.
- xmn2: cpush + zm 1.335: sections clean all round. Rendering neck4.
- xmn3: head normals carried across the seam (skin shader = texture x SH(normal)); fixed texture angle offset (u = (theta+pi)/2pi). Seam line gone.
- xmn4: thsig .15 (streaks down) -> faint hairline at the cut. xmn5: exact atlas colours on row 0 easing to angle-smoothed in 12 mm + hidden skirt
  behind the seam (Godot per-surface quantisation). xmn5 = clean by my eye at 2x (front, q34, profile, back). NEXT: head proof, shoulders, folds, judges, Jade sheet.
- cpush now backs off where it would fold a NeckTop sliver (max push 4.1 mm). xmn6 = xmn5 + that = CANDIDATE: ./xmn_build.sh xmn6 zm=1.335 thsig=0.02
  Body primitive byte-identical to xmc55 (indices, all attributes on used verts, bbox, IBMs). audit/xmn_folds.py (whole neck box, 3 meshes): new geometry 0 folds
  (6 flagged are in the fixed head under the chin, also in r24x1/xmc55). align3d: ear +4, neck_mid +4 (xmc55 -1; drawing +5/+5), shoulders unchanged (1.95 hh).
- Running: audit/proof_xmn6.log (scored -> maxdiff -> score -> cells), neck4 + rom renders. Then judges (xmc55 vs xmn6, neck4 views), Jade sheet.
- Judges j1 (4 fresh sonnet, packs judge/j1 pack_AB_* / pack_BA_*, xmc55 vs xmn6, 4 views): 4/4 overall xmn6, 16/16 views xmn6 (both orders agree).
  Absolute on xmn6: no ring/crease/step/shelf; 2 of 4 note a faint feathered tone arc in profile (near shoulder outline against the neck) and faint vertical streaks at the front.
- SHTOP xmn6 = xmc50/55 values (front -0.2/-0.4, q34 -1.0/+1.5, back +1.1/+0.9 cm): body below the neck is unchanged.
- Sheets: audit/xmn6_neck_jade.jpg (drawing + xmn6 only, for Jade), audit/xmn6_vs_xmc55_own.jpg (own).
## RESUME
Candidate = build/xmn6.glb. Pending: audit/proof_xmn6.log (CELLS, maxdiff), rom renders audit/out/xmn6/rom_x55. Then final report + commit text (git add -f, paths under neck_fable only).
- xmn6 head proof: CELLS 39/39. Coordinator spotted a flat kink in the shoulder outline (front/q34): REAL, mine: the planar cut at z 1.335 sliced the
  near-horizontal trapezius crest (flat plateau ~2 cm). Fix (xmn7): cut height by angle (front 1.335, sides/back 1.35: dzs/dzw), strip follows the real docked
  MPFB surface on sides/back (real=1), warp range up to zc+3 cm. Plateau gone (audit/xmn7_vs_xmc55_own.jpg).
- xmn7 = CANDIDATE: ./xmn_build.sh xmn7 zm=1.335 thsig=0.02 (all other params default). Body byte-identical to xmc55. Folds: new geometry 0 in rest + 21 ROM
  shots (6 flagged = fixed head under the chin, same in r24x1/xmc55). align3d ear +4 / neck_mid +4 (drawing +5/+5). SHTOP = xmc55 values. bideltoid 1.95 hh.
- Sheet for Jade: audit/xmn7_neck_jade.jpg (drawing + xmn7 only). Judges j2 (xmc55 vs xmn7) dispatched; proof log audit/proof_xmn7.log.
## RESUME
Pending: j2 tallies, audit/proof_xmn7.log CELLS, final report. Commit: git add -f text under neck_fable only.
