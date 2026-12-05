#!/bin/bash
# make_r4.sh : regenerate the adopted hair r4 (h4E1) on build/M4.blend -> hair.blend (= hair2 params + nape veto with ear exemption). Old: hair_r3.blend/look_r3.json (look.json unchanged).
cd /home/jade/Documents/vibesong/work/max_r1/hair2; export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
./r4/mk4.sh h4E1 napev=1 napedil=3 napeos=0 napez=1.455 napeearz=1.42 && cp out/h4E1_hair.blend hair.blend && echo "hair.blend updated (r4)"
