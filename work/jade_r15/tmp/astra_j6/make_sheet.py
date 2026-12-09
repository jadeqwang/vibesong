"""Produce the Opus two-row, eight-panel sheet with the shipped J6 stack."""
from panels import *
import os
tag='aj6_core_j1c'
def link(p,q):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True);p.symlink_to(os.path.relpath(q,p.parent))
for t,rd,masks in [('base','base','base_mask'),(tag,tag,'chroma_'+tag)]:
    link(HERE/'audit/out'/t/'body',HERE/'audit'/rd)
    if t=='base':link(HERE/'audit/chroma_base',HERE/'audit/base_mask')
    else:
        for view in C.views:link(HERE/'audit'/masks/(view+'.png'),HERE/'audit'/rd/('mask_'+view+'.png'))
os.chdir(HERE)
C.main(tag,'base')
