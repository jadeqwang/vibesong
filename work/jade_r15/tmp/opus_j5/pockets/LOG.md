15:39 start oj_pk; baseline renders aj12
15:42 pants_pk.py/webbing_pk.py copies reproduce garm npz+png bit-exact
15:47 pants_pk.py parameterised (PK json); defaults still bit-exact; make_oj_pk.py splice verified (v0 == aj12 pos/normals)
15:54 v1 (flatter, ww-.01): overshoot thigh 11.2->6.4 calf 9.9->3.9 px, IoU front .8685->.8811 back .8313->.842, but pockets low-contrast and front-view thigh pocket narrowed 47->28px (bad). v3 = orig front edge, back-narrowed, sink, darker crisp seams, flap shadow
15:55 ROM aj12 baseline: pants inside rest0 crouch0 twist25 53 lean15 190; webbing 0 all
16:03 v3: overshoot thigh 1.8 calf 0.1 (front), IoU f .8845 q .8188 p .8785 b .8477, crisp up; strap kink at thigh-pocket bottom (webbing bridge z not following new z0) -> v4 bridge param + stronger edge highlights
16:05 v4: overshoot ~1px, crisp f .66/.68 (drawing .50/.47), strap kink persists = leg cloth poking through bridge (pockets no longer hold it off) -> v5 webbing clearance + twill weave/grain (hf std drawing 1.48/1.56 vs aj12 .98/.65 front/back)
16:07 v5: kink fixed, weave hf front 1.69 back 1.28 (drawing 1.48/1.56, aj12 .98/.65). Geometric dims show back-edge narrowing lost back-view visibility and z1 .750 overshoots drawing top (537) -> v6 thigh back to aj12 width, z .455-.742; calf front edge narrowed; clear .003
16:10 v6 chosen provisionally (ROM same as aj12 except lean15 190->4); but strap wavy from clearance -> v7 smooth max-envelope clearance, sinkm .05
16:12 FINAL oj_pk = v7 (straight strap). delivered build/oj_pk.glb, POCKETS.md
