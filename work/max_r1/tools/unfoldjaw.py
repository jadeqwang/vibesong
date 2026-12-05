# unfoldjaw.py TAG : r4. unfold.py on the jaw zone (behind the jaw angles + under the chin) for all 7 neutral views incl. profiles; appends to TAG_unfold.npy (texfill)
import os, sys, runpy
os.environ.update(UNFOLDZ='jaw', UNFOLDVIEWS='head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r,head_q34_low,head_q34_high', UNFOLDAPPEND='1')
sys.argv = ['unfold.py', sys.argv[1]]; runpy.run_path('/home/jade/Documents/vibesong/work/max_r1/tools/unfold.py', run_name='__main__')
