# source r4env.sh : r4 chin/jaw settings (jawfit geometry + jaw/neck uv island + jawpaint). Source before r3base.sh, finish.sh, region.py, fit_expr.py, anything that builds UVs (fitlib.new_uvs).
export XGEO3=jawfit JAW_ZMAX=0.06 JAWUV=1 JAWUV_X=0.09 JAWUV_ZMIN=-0.02 JAWUV_NY=${JAWUV_NY:-0.3} JAWUV_YMAX=1.392 JAW_YMAX=1.385 JAWPAINTARGS='border=0.35' JAWSUB=1
