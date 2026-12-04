#!/bin/bash
# usage: sheetb.sh TAGDIR  -> renders shots_b.json of build/jade_r12_wip.glb and makes a comparison sheet with the refs
R=/home/jade/Documents/vibesong/work/jade_r12; M=/home/jade/Documents/vibesong/docs/pages/jade_char_local/media
$R/godot/render.sh $R/build/jade_r12_wip.glb $R/godot/shots_b.json $R/godot/out/$1
cd $R/godot/out/$1 && montage face_front.png face_q34.png smile.png sing.png $M/ref_h2_face_front.jpg $M/ref_anime_face_front.jpg $M/ref_pencil_face_front.jpg $M/ref_h2_face_q34.jpg -tile 4x2 -geometry 480x480+2+2 sheet.jpg
