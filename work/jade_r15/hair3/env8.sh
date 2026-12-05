# r8 env: source this before go.sh / diag2.sh (face build q4, main godot viewer, q4 look + hair3 look.json hair block)
H3=/home/jade/Documents/vibesong/work/jade_r15/hair3
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
export BASE=${BASE8:-q4}; export BASENPZ=$H3/out/base_$BASE.npz EARNPZ=$H3/out/ear_$BASE.npz SHJSON=$H3/../build/${BASE}_shots.json
export GD=$H3/../godot SWAP=swap8.py LOOK=${LOOK:-$H3/out/look8_$BASE.json}
