#!/bin/bash
# fit.sh TAG [key=val...] : run tools/fit.py under the GPU lock, log to log/fit_TAG.log
cd /home/jade/Documents/vibesong/work/jade_r15
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/fit.py "$@" 2>&1 | grep --line-buffered -v -E "^W0|^I0|^INFO|^WARNING|^E0|^===|third_party" > log/fit_$1.log
echo EXIT >> log/fit_$1.log
