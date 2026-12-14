# НАШЕТО ЛАРГО (12.12.2026, София) — Президентството (южното крило, симетрично на МС): гранитен партер, полуколони, часовник на западния павилион. Лице към +Z. Геометрията е в largo_zgradi.py, атласът — nash_atlas_largo.py.
#   ./uni.sh prezidentstvo
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('prezidentstvo', seed=1956, grub=.8); b, l = B(), B()
for q in (b, l): krilo(q, q is b, 1)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV: snimki(o0, o1, {'cyala': ((110, 45, 160), (10, 14, 0), 32, 1400, 800), 'chasovnik': ((95, 18, 50), (78, 21, 16), 35, 1000, 1000), 'otgore': ((-150, 130, -150), (0, 8, 0), 30, 1400, 800)}, ['cyala', 'chasovnik'], None, sila=1.1)
