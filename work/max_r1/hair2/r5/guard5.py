# r5/guard5.py TAG : rasterised whole-head silhouettes (CPU) of TAG in every view -> out/r5_guard_TAG.npz (gen5 bkguardf= reads it)
import sys; sys.argv_ = sys.argv; sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0]); sys.argv = sys.argv_
T = sys.argv[1]; np.savez_compressed(f'{HD}/out/r5_guard_{T}.npz', **{v: idmap(T, v) > 0 for v in VALL}); print('guard', T)
