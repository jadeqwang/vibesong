# source r5/lp/env.sh (after r5/merge/env.sh) : r5 lp branch switches (closed-lip corners). Unset LIP5 = bit-identical to the merge.
# LPBAG = frozen mouth-bag polys seen through the culled lip folds: build/lp_bag3.npz = neutral 8 views of M2 (r5/lp/visinner.py, y < 1.426) + posed smile/q34_smile/blink + sing at |x|>15 mm (r5/lp/visinner_pose.py), minus nz_inner2;
# LP_SNAP sw=1 swy=1.419: bag polys at/below the parting sample the swatch, the cheek-side ones above snap to their nearest skin UVs.
export LIP5=1 LPBAG=$PWD/build/lp_bag3.npz LPSW=150,88,65 LP_SNAP="sw=1 swy=1.419"
