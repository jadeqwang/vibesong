# mkjudge.py RUN LETTER=TAG ... : blind judge sets for several versions in one run -> out/RUN/LETTER/pNN.jpg (+ heads.jpg) and out/RUN_key_LETTER_TAG.json (never show keys to the judge). Needs go.sh output (out/TAG_z_*).
import sys, os, shutil, subprocess, json, cv2, numpy as np
H3 = '/home/jade/Documents/vibesong/work/jade_r15/hair3'; run = sys.argv[1]
for n, a in enumerate(sys.argv[2:]):
    L, T = a.split('='); subprocess.run([sys.executable, f'{H3}/judge_pairs.py', T, str(71 + 13 * n)], check=True)
    O = f'{H3}/out/{run}/{L}'; os.makedirs(O, exist_ok=True)
    for f in sorted(os.listdir(f'{H3}/out/judge_{T}')): shutil.copy(f'{H3}/out/judge_{T}/{f}', O)
    shutil.copy(f'{H3}/out/judge_{T}_key.json', f'{H3}/out/{run}_key_{L}_{T}.json')
    hs = [cv2.resize(cv2.imread(f'{H3}/out/{T}_r/{v}.png')[40:760, 150:870], (480, 480), interpolation=cv2.INTER_AREA) for v in ('head_front', 'head_q34_l', 'head_profile_l', 'head_profile_r')]
    cv2.imwrite(f'{O}/heads.jpg', np.hstack(hs), [cv2.IMWRITE_JPEG_QUALITY, 90])
print('judge sets ->', f'{H3}/out/{run}')
