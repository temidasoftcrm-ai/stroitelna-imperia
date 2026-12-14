# Атлас за serdika_kupoli = общият атлас на Ларгото (nash_atlas_largo.py), записан под това име. python3 nash_atlas_serdika_kupoli.py
import os, subprocess, sys
d = os.path.dirname(os.path.abspath(__file__)); subprocess.run([sys.executable, os.path.join(d, 'nash_atlas_largo.py'), 'serdika_kupoli'], check=True, cwd=d)
