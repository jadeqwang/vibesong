# geo_undereye.py TAG : geoclean.py TAG zones=undereye (GEO step wrapper)
import sys, subprocess
subprocess.run([sys.executable, "/home/jade/Documents/vibesong/work/max_r1/tools/geoclean.py", sys.argv[1], "zones=undereye"], check=True)
