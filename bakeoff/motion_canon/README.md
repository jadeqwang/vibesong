# bakeoff/motion_canon: canonical locomotion sets for the smooth cast (act 3), test bench

Design: docs/motion_canon_act3.md. Log: engine/checkpoints/motion_canon_act3.md. Page: docs/pages/motion_canon_local/.
- sets/<hero>_<style>.json, sets/<hero>_rec.json: playthru-loco-set-v1 (100STYLE ID/FW/FR in ~/.cache/playthru/mocap/100style_r3, CC BY 4.0).
- seq_demo.json: bench sequence (idle, walk, run, walk, idle from 94.204). drop/seq_<hero>.json: drop 86.385-88.033.
- tools/build_cand.sh <cand> <hero> <set> [seq] [render]: loco_compose -> retarget -> configs -> headless dump + playthru QA.
- tools/render_cand.sh <cand>: 960x540 bench render with the song (takes the GPU lock; Godot via tools/godotw.sh, corner position).
- drop/build_drop.py: recommended motion for the drop first stretch (+ Jade's slashes layered from the engine dump) -> drop/cast/.
  drop/cur_cast + cur_anim: frozen copy of the current dumped-voxel cast. drop/render_drop.sh <tag> <cast dir RELATIVE to godot_native>.
- tools/make_page.py [version]: page (media = hard links, gitignored).
Generated (not for git): takes/, anim/, out/, godot/.godot.
