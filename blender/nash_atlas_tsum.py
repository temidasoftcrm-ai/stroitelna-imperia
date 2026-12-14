# Атлас за tsum = общият атлас на Ларгото (nash_atlas_largo.py), записан под това име. python3 nash_atlas_tsum.py
import os, subprocess, sys
d = os.path.dirname(os.path.abspath(__file__)); subprocess.run([sys.executable, os.path.join(d, 'nash_atlas_largo.py'), 'tsum'], check=True, cwd=d)
