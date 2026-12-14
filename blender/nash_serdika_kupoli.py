# НАШЕТО ЛАРГО (12.12.2026, София) — стъклените куполи над Сердика в каменна рамка, тревната площ, лехи и каменни пейки. Лице към +Z. Геометрията е в largo_zgradi.py, атласът — nash_atlas_largo.py.
#   ./uni.sh serdika_kupoli
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('serdika_kupoli', seed=1956, grub=.8); b, l = B(), B()
for q in (b, l): serdika(q, q is b)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV: snimki(o0, o1, {'cyala': ((60, 30, 110), (0, 2, 12), 32, 1400, 800), 'otgore': ((-80, 90, -90), (0, 0, 10), 30, 1400, 800)}, ['cyala'], None, sila=1.1)
