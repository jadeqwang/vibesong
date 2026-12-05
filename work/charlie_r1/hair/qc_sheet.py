from pathlib import Path
import cv2,numpy as np
HERE=Path(__file__).resolve().parent
REF=HERE.parents[2]/'assets/concepts/charlie_turn_r1'
names=['head_front','head_front_nocap','head_q34_l','head_q34_r','head_profile_l','head_profile_r','head_high_front']
def generate():
    rows=[]
    for n in names:
        p=HERE/'qc'/f'{n}.png'
        if not p.exists():continue
        a=cv2.imread(str(REF/(n+'.png')))[:700];b=cv2.imread(str(p))[:700]
        rows.append(np.hstack([cv2.resize(t,(350,239)) for t in [a,b]]))
    if rows: cv2.imwrite(str(HERE/'godot_qc.jpg'),np.vstack(rows))
if __name__=='__main__':generate()
