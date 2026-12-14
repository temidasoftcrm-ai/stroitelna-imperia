# Атлас за ms_largo = общият атлас на Ларгото (nash_atlas_largo.py), записан под това име. python3 nash_atlas_ms_largo.py
import os, subprocess, sys
d = os.path.dirname(os.path.abspath(__file__)); subprocess.run([sys.executable, os.path.join(d, 'nash_atlas_largo.py'), 'ms_largo'], check=True, cwd=d)
