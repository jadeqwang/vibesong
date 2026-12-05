#!/bin/bash
# r5/lp/sc.sh TAG... : lpips per shot (9 neutral + 5 expr) from log/TAG.log
cd /home/jade/Documents/vibesong/work/max_r1
for t in "$@"; do printf "%-5s " $t; grep "^head_" log/$t.log | sed -E 's/.*lpips ([0-9.]+).*/\1/' | tr '\n' ' '; echo; done
