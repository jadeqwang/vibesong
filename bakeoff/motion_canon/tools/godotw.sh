#!/usr/bin/env bash
# Godot wrapper for the motion_canon bench: never steal focus (corner position); PLAYTHRU_GODOT for playthru's render.sh
exec ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 "$@"
