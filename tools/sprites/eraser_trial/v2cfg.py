# v2 picks (read by build.py when ERASER_VER=v2)
CHASE, CHASE_IDX, TRAVEL = 'chaseC', [1, 2, 3, 4, 5, 6, 7, 8], 1.0   # 1.0 = keep the generated motion as is
SKID_IDX, PEER_IDX, LEAP_IDX, HAPPY_IDX = [5, 7, 8], [4, 6], [4, 5, 8], [4, 6, 8]
FRONT_ADJ = -8   # rest-pose fist ends at x=232; lunge frames reach ~263
# chaseC/chaseD were generated on the left-aligned copy (object 59520f4d): its frames sit 10 px left of the main object's (ceca242e)
XSHIFT = dict(blink=-10, skid=-10, peer=-10, leap=-10, happy=-10)
LID_FRAC = 0.33
FPS = dict(leap=8)
