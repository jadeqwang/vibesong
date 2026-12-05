# sc.py TAG.. : compact table: head IoU / hair IoU per view + approx profile cover
import sys, json, subprocess
ab={'head_front':'fr','head_q34_l':'ql','head_q34_r':'qr','head_profile_l':'pl','head_profile_r':'pr','head_q34_high':'hi','head_q34_low':'lo','head_high_front':'hf','head_back':'bk'}
for T in sys.argv[1:]:
    s=json.load(open(f'out/{T}_sil.json'))
    print(f'{T:10s} head '+' '.join(f'{ab[v]} {s[v]["head"]:.3f}' for v in ab))
    print(f'{"":10s} hair '+' '.join(f'{ab[v]} {s[v]["hair"]:.3f}' for v in ab))
