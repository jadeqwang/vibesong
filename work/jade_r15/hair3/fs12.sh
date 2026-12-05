#!/bin/bash
# fs12.sh TAG ... : one line per tag from out/face12_TAG.log: lpips front q34_l q34_r profile_l profile_r high low hf blink | cover front..profile_r
cd /home/jade/Documents/vibesong/work/jade_r15/hair3
for t in "$@"; do echo "$t $(grep -E '^head_' out/face12_$t.log | sed -E 's/.*lpips ([0-9.]+).*/\1/' | tr '\n' ' ') | cover $(grep -E '^head_' out/face12_$t.log | head -5 | sed -E 's/.*cover ([0-9.]+).*/\1/' | tr '\n' ' ') | brows $(grep -E '^head_' out/face12_$t.log | head -3 | sed -E 's/.*brows +([0-9.]+).*/\1/' | tr '\n' ' ')"; done
