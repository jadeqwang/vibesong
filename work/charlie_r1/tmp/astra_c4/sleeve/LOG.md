# ac43 sleeve
Inspecting the oc02 forward-reach proxy and the drawing before editing geometry. All candidate output is private to this folder.

Oc02 fresh ROM reproduces the four reach patches (16, 15, 10 and 2 px) and the single raised-arm pixel. Other poses have zero. The drawing shows a stitched near sleeve rim with a dark inner lip. Ray sampling places the leaks on both upper arms and in the axillae. First trial adds an inward seam allowance at the two real open sleeve loops.

The facing alone left one anterior shoulder patch (16 px). A whole-sleeve rebinding test worsened reach to 62 px, although it cleared the raised-arm pixel. With the original binding, a smooth 9 mm anterior / 4 mm shoulder-cap allowance plus the facing got reach to 1 px and cleared all seven other poses. Jolt missed 203 of 2,071 reach rays against 200 before. Testing an additional 3 mm confined to the same anterior area, and a local weight transfer as an alternative.

Separately, the drawing's near cuff has a visible stitch ridge 10 px inward from the skin boundary in all four views. Oc02's cloth has nearly flat luminance at that point. The independent ac47 albedo test sews the ridge around the two cuff loops, leaving the original geometry and other materials intact.

The 12 mm forward clearance still left one reach pixel. A more local change to the sleeve's existing arm weights cleared the reach completely in the three-shot test and retained zero raised-arm pixels. This became ac43: the allowance peaks at 2 mm forward and 4 mm at the crown, 607 original positions moved at most 3.82 mm, and 451 original vertex weight vectors changed. The sewn facing adds 960 triangles. The byte-identical build script is sleeve/ac43.py plus facing.py. The full ROM and Jolt are running on this selected build.

Selected ac43 full ROM: reach 43→0, arms_up45 1→0, other six stay at zero. Jolt independently finds 200→197 missed reach rays, 174→172 arms-up, 243→244 arms-down; the other five and all leg counts are identical. An expanded inward cuff depth and 12 mm anterior expansion each still had one pixel. The original sleeve source and the candidate build compare byte-identically to the winning ROM trial. The frozen high-resolution natural reach is close_oc02/reach_cuffs.png vs final_ac43/reach_cuffs.png.

ac47's 12,866 edited tee albedo texels restore most of the measured 3/4 contrast (local L* ridge above ±4 rows: 2.39 drawing, −0.09 oc02, 1.73 new). The profile contrast remains weak (2.37/.58/.62); front is 2.59/.11/1.77 and back 3.52/.30/1.80. New cuff texture and coverage are independent candidates against oc02. Blind verdict and final delivery are coordinated by Astra.
