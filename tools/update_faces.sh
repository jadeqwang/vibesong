#!/bin/bash
# Refresh docs/pages/faces_local (a file:// page, no server) with the newest metric renders per character.
cd "$(dirname "$0")/.." || exit 1
P=docs/pages/faces_local; mkdir -p $P/img
V="head_front head_q34_l head_q34_r head_profile_l head_profile_r head_q34_high head_q34_low head_front_blink"
JS="window.FACES=["
for spec in "jade:Jade:work/jade_r15/metric/out:assets/concepts/jade_turn_r2" "max:Max:work/max_r1/metric/out:assets/concepts/max_turn_r1" "charlie:Charlie:work/charlie_r1/metric/out:assets/concepts/charlie_turn_r1"; do
  IFS=: read c name out ref <<<"$spec"
  pin=$(cat docs/pages/faces_local/pin_$c.txt 2>/dev/null)   # optional pinned tag (final build of the last round)
  if [ -n "$pin" ] && [ -f $out/$pin/head_front.png ]; then f=$out/$pin/head_front.png; else f=$(ls -t $out/*/head_front.png 2>/dev/null | head -1); fi
  [ -z "$f" ] && continue
  d=$(dirname "$f"); tag=$(basename "$d"); when=$(date -r "$f" '+%b %d %H:%M')
  for v in $V; do
    [ -f $P/img/${c}_ref_$v.jpg ] || ffmpeg -v error -y -i $ref/$v.png -q:v 3 $P/img/${c}_ref_$v.jpg
    [ -f $d/$v.png ] && ffmpeg -v error -y -i $d/$v.png -q:v 3 $P/img/${c}_ren_$v.jpg
  done
  JS="$JS{id:'$c',ref:'$c',name:'$name',tag:'$tag',when:'$when'},"
  # optional preview: docs/pages/faces_local/preview_<char>.txt = "TAG|label" (unshipped build shown next to the shipped one)
  if [ -f $P/preview_$c.txt ]; then
    IFS='|' read ptag plabel < $P/preview_$c.txt
    pd=$out/$ptag
    if [ -f $pd/head_front.png ]; then
      pwhen=$(date -r $pd/head_front.png '+%b %d %H:%M')
      for v in $V; do [ -f $pd/$v.png ] && ffmpeg -v error -y -i $pd/$v.png -q:v 3 $P/img/${c}_preview_ren_$v.jpg; done
      JS="$JS{id:'${c}_preview',ref:'$c',name:'$name: PREVIEW, not shipped',tag:'$ptag',when:'$pwhen',note:'$plabel'},"
    fi
  fi
done
# Jade bun variant (concept turnaround, not modelled yet): r2 drawing | bun v2 drawing
B=assets/concepts/jade_turn_r2_bun; BJS="window.BUN=["
for v in head_front head_q34_l head_q34_r head_profile_l head_profile_r head_back head_high_front; do
  [ -f $B/$v.png ] || continue
  ffmpeg -v error -y -i $B/$v.png -vf scale=640:-2 -q:v 3 $P/img/bun_$v.jpg
  ffmpeg -v error -y -i assets/concepts/jade_turn_r2/$v.png -vf scale=640:-2 -q:v 3 $P/img/bun_r2_$v.jpg
  BJS="$BJS'$v',"
done
JS="$JS];$BJS"
echo "$JS];window.FACES_UPDATED='$(date '+%b %d %H:%M')';" > $P/faces.js
cat $P/faces.js
