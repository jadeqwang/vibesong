"""Jade sheet in Astra's ac_jade_sheet layout: top = drawing | TAG per view; bottom = outlines drawing+ac18, drawing+TAG.
usage: oc_sheet.py TAG OUT.jpg"""
import sys;sys.path.insert(0,'.')
from pathlib import Path
import cv2
import ac_review as src
tag,out=sys.argv[1:3]
def pair(t,i):
    dr,_,new=src.read(t,i);old=cv2.imread(f'r_ac18/xcc_body_p{i}.png');return dr,old,new
s=Path('ac_review.py').read_text();body=s[s.index('def sheet('):s.index('def metrics(')]
body=body.replace("base/'r_xcc29id'","Path('r_ac18id')").replace('xcc29','ac18').replace("'ac_jade_sheet.jpg'",repr(out))
env=dict(vars(src));env['read']=pair;exec(body,env);env['sheet'](tag);print('wrote',out)
