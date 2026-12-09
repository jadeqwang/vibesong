"""v5 | b | c | d | X rows for views -> OUT.jpg. usage: cmp.py RENDER_DIR OUT.jpg [views...]"""
import sys, cv2, numpy as np
rd, out = sys.argv[1:3]; views = sys.argv[3:] or ['head_front','head_profile_l','head_profile_r','head_back','head_q34_l','head_q34_r']
V5='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2_bun/v5'
src=[V5,'../3d_astra/renders/final','../3d_opus/renders/c','../3d_astra_d/renders/d',rd]
rows=[np.hstack([cv2.resize(cv2.imread(f'{s}/{v}.png')[60:960,100:924],(330,362)) for s in src]) for v in views]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
