"""Predefined native playing-eye windows, transferred between orthographic cameras."""
import json
from pathlib import Path
import numpy as np
old=Path('../astra_max5')
# Left and right from the image. Calibrated on the unmodified eye sweep.
orbit={
 'eye_0_0':[(192,146,326,246),(390,149,507,242)],
 'eye_-16_0':[(234,151,357,240),(407,151,504,240)],
 'eye_-16_-12':[(239,135,362,210),(409,151,505,233)],
 'eye_-16_12':[(240,192,357,278),(410,163,506,249)],
 'eye_-35_0':[(323,193,399,243),(419,150,482,221)],
 'eye_-60_0':[(272,119,389,204),(346,153,420,236)],
 'eye_24_0':[(142,143,283,244),(338,148,488,244)],
 'eye_48_0':[(119,166,249,254),(321,154,467,243)],
 'eye_85_0':[(154,164,205,230),(281,121,452,215)]}
def basis(s):
    y,p=np.radians([s['yaw'],s['pitch']]);rt=np.array([np.cos(y),0,-np.sin(y)])
    z=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    return np.stack([rt,np.cross(z,rt)])
def project_boxes():
    eyes=json.load(open(old/'audit/am60_eyes.json'));match=json.load(open(old/'audit/am60_match.json'))
    out={}
    for s in match:
        src=next(i for i in eyes if i['yaw']==s['yaw'] and i['pitch']==s['pitch'])
        assert s.get('roll',0)==src.get('roll',0)==0
        # Godot KEEP_HEIGHT uses orthographic vertical span for landscape and portrait.
        ss=src['res'][1]/src['ortho'];st=s['res'][1]/s['ortho']
        offset=((np.array(src['target'])-s['target'])@basis(s).T)*[st,-st]
        def px(xy):return (np.array(xy)-np.array(src['res'])/2)*(st/ss)+np.array(s['res'])/2+offset
        out[s['name']]=[np.r_[np.floor(px(b[:2])-3),np.ceil(px(b[2:])+3)].astype(int).tolist() for b in orbit[src['name']]]
    return out
