#!/usr/bin/env bash
# Godot bake-off render: show + trio cams 81.4-86.4 at 30 fps via Movie Maker (windowed on $DISPLAY), muxed with the song.
# (godot_v6) HEADLESS= (empty) runs the 120 Hz dump windowed: needed for strap QA rows / --strap v2 (skin bake needs a renderer)
# usage: render.sh [tag]   -> out/<tag>/{show,trio}.mp4 ; plus headless 120 Hz pose dump out/<tag>/godot.pose.json
set -e
cd "$(dirname "$0")"; TAG=${1:-v1}; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
O=out/$TAG; mkdir -p $O
# (v7) GARGS unset -> preset ${PRESET:-v7} from presets.json (GARGS="" = bare flags); --strap v2 needs a windowed dump -> HEADLESS= implied
if [ -z "${GARGS+x}" ]; then GARGS=$(python3 -c "import json,sys; print(json.load(open('presets.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v7}"); echo "preset ${PRESET:-v7}: $GARGS"; fi
if [ -z "${HEADLESS+x}" ] && [[ " $GARGS " == *" --strap v2 "* ]]; then HEADLESS=; fi
for CAM in ${CAMS:-show trio}; do
  rm -rf $O/fr_$CAM; mkdir -p $O/fr_$CAM
  $G --path . --write-movie $O/fr_$CAM/f.png --fixed-fps 30 -- --cam $CAM --from 81.4 --to 86.4 --preroll 0.2 --look ${LOOK:-plain} ${GARGS:-} > $O/render_$CAM.log 2>&1
  # drop the 6 pre-roll frames (shadow/spring warm-up), 150 frames = 81.4-86.4
  ffmpeg -loglevel error -y -start_number 6 -framerate 30 -i $O/fr_$CAM/f%08d.png -ss 81.4 -t 5.0 -i "$SONG" -map 0:v -map 1:a \
    -frames:v 150 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest $O/$CAM.mp4
  echo "$CAM done"
done
$G ${HEADLESS---headless} --path . --fixed-fps 120 -- --fps 120 --cam show --from 81.4 --to 86.38 --preroll 0.2 --dump out/$TAG/godot.pose.json --surf_every 4 ${GARGS:-} > $O/dump.log 2>&1
echo "dump done"
