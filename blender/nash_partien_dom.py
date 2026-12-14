# НАШЕТО ЛАРГО (12.12.2026, София) — Партийният дом (днес Народното събрание): 6 колони в голям ордер, кулата с две нива и шпил (без звезда). Лице към +Z. Геометрията е в largo_zgradi.py, атласът — nash_atlas_largo.py.
#   ./uni.sh partien_dom
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('partien_dom', seed=1956, grub=.8); b, l = B(), B()
for q in (b, l): partien(q, q is b)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV: snimki(o0, o1, {'cyala': ((60, 45, 185), (0, 24, 10), 32, 1400, 800), 'lice': ((0, 6, 95), (0, 30, 15), 30, 1000, 1000), 'kula': ((30, 50, 70), (0, 48, 8), 35, 1000, 1000), 'otgore': ((-140, 130, -150), (0, 12, 0), 30, 1400, 800)}, ['cyala', 'lice'], None, sila=1.1)
