# source r6/m/env.sh (after r5/merge/env.sh) : r6 mouth fork switches
export MOUTH6DIL=3 MOUTH6CLEAN='thr=9 dil=3 rad=8 box=0.445,0.555,0.505,0.565'
export EXPRYAW=head_q34_smile=0.36 EXPRCAMPRE=head_q34_smile EXPRLOCK='head_q34_smile:u_mouth-open,u_mouth-eversion'
# r6 merge env (after r5/merge/env.sh)
export SKIN6=1 SKIN6_ARGS='' GUTTER6=1 GUTTER6_ARGS=''   # r6 s (skin fork r6s6)
# NECK6 (r6s neckclean, NECK6=1 NECK6_ARGS='sig=12 gut=31') not adopted: A/B neck crops tied/split, LPIPS cost
# r6 x ear move (NOT on by default: profiles .097/.102 -> .072/.064 but 3/4 skin IoU .961/.960 fails the .97 bar): export EARX6=1 EARX6_ARGS="dz=-0.024 dzl=-0.026 dzr=-0.020 dyr=0.004 corrx=0.5 rout=0.045 rigid=0.012" EARX6DS="R=0.05 thr=0.93 dil=3"
