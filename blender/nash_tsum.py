# НАШЕТО ЛАРГО (12.12.2026, София) — ЦУМ: витрини на партера, полуколони, стъклен покрив над атриума (без надписи и лога). Лице към +Z. Геометрията е в largo_zgradi.py, атласът — nash_atlas_largo.py.
#   ./uni.sh tsum
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('tsum', seed=1956, grub=.8); b, l = B(), B()
for q in (b, l): tsum(q, q is b)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV: snimki(o0, o1, {'cyala': ((70, 40, 120), (0, 12, 0), 32, 1400, 800), 'otgore': ((-100, 100, -110), (0, 8, 0), 30, 1400, 800)}, ['cyala'], None, sila=1.1)
