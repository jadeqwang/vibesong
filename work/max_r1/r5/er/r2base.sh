#!/bin/bash
# r2base.sh TAG "viewpaint args" : round-2 recipe on the m4 fit (eye region m38 + extra viewpaint args)
export EYEHOLEERODE=4 LIDYMAX=0.006 LIDNEAR=0.06 NOCLEAN=1 EYEHOLE=mp EYEAUTH=1 IRISSCALE=1.0 IRISGAIN=1.0 SCLGAIN=1.0 GEO="eyepush lidfit gazefit lidwrap $XGEO" EYEDZ=-0.002 EYEREACH=5 CARDVIEWS=head_front,head_q34_l,head_q34_r
cd /home/jade/Documents/vibesong/work/max_r1; ./r5/er/r2.sh $1 m4 "$2"
