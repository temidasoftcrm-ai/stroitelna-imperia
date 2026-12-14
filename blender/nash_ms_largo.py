# НАШЕТО ЛАРГО (12.12.2026, София) — Министерският съвет за ансамбъла (170 м, аркади, полуколони, зелен меден покрив); самостоятелният ministerski v1 е отделен и заключен. Лице към +Z. Геометрията е в largo_zgradi.py, атласът — nash_atlas_largo.py.
#   ./uni.sh ms_largo
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('ms_largo', seed=1956, grub=.8); b, l = B(), B()
for q in (b, l): krilo(q, q is b, 0)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV: snimki(o0, o1, {'cyala': ((90, 45, 175), (0, 14, 0), 32, 1400, 800), 'blizo': ((35, 7, 48), (10, 11, 12), 30, 1200, 800), 'otgore': ((-150, 130, -150), (0, 8, 0), 30, 1400, 800)}, ['cyala', 'blizo'], None, sila=1.1)
