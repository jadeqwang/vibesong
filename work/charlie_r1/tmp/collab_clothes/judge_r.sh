#!/bin/bash
# renders the judge set (4 panels + 8-yaw turntable) for the pin and xcc12 (xcc)
cd "$(dirname "$0")"
./rend.sh ../../build/p29x1.glb xcc_shots_judge.json r_judge_pin
./rend.sh build/xcc12.glb xcc_shots_judge.json r_judge_xcc12 look_xcc_h.json
