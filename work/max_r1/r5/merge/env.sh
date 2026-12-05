# source r5/merge/env.sh : r5 merge switches (lead). Each block = one branch; comment out to drop it.
export NOSE5=1 NOSE5UV=$PWD/build/nz_alar.npz NOSE5INNER=$PWD/build/nz_inner2.npz NOSE5PAINT='frontw=2 med=7 facen=1 fsg=9'
export MOUTH5=1 OCOFF=0.004 OCDIL=22 MO_ARGS="inner=0 cdeep=0.03 ocard=1"
export EAR5=1 ER_UJ=1 EAROFF=0.0045
export FACET5=1
export LIP5=1 LPBAG=$PWD/build/lp_bag3.npz LPSW=150,88,65 LP_SNAP="sw=1 swy=1.419"
export EARX5=1 EXLOBE_ARGS="lift=0.009 cut=0.55 sig=0.005"
