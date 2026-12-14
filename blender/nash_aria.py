# НАШИЯТ КУРОРТ „CRESCENDO“ (13.12.2026; по ARIA, без имена и лога): две извити стъклени плочи (183 и 160 м) гръб в гръб, с обратни дъги, в сребристо-синьо;
#   стъклен подиум и вход към булеварда (+Z).   ./vegas2.sh aria
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('aria', seed=2009, grub=.2, metal=.25); b, l = B(), B()
for q in (b, l):
    d = q is b; n = 10 if d else 3
    teren(q, d, (-220.0, 220.0, -220.0, 200.0), 172.0)
    for c, R, a0, a1, H, cell in (((-40.0, 140.0), 190, -PI / 2 - .34, -PI / 2 + .40, 183, 'stuklo_a'), ((40.0, -215.0), 190, PI / 2 - .38, PI / 2 + .30, 160, 'stuklo_a2')):
        C = plocha_dyga(c, R, a0, a1, 24, n); ys = [0.0] + list(range(12, int(H - 4), 12)) + [H - 4]
        loft(q, lambda y, C=C: C, ys, cell, 12, W=24); loft(q, lambda y, C=C: C, [H - 4, H], 'krona', 4, W=24); krov_lenta(q, C, H, 'pokriv')
    r = (-180.0, 180.0, 0.0, 90.0); [stena(q, r, sd, 0, 20, 'podium2', 1, 1, 30, 20, sluch=False) for sd in ALL]; pokriv(q, r, 20, 'pokriv', 30 if d else None)
    if d: kutia(b, (-40.0, 40.0, 90.0, 110.0), 0, 10, 'vhod', 'pokriv'); r2 = (-100.0, -50.0, 100.0, 140.0); prosto(b, r2, .02, .8, 'bial'); pokriv(b, r2, .6, 'voda'); palmi(b, -210, 210, 160, 16, ((-50, 50),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((60, 100, 540), (0, 90, -40), 30, 1400, 900), 'blizo': ((140, 40, 220), (0, 90, -20), 30, 900, 1200), 'bok': ((460, 160, -60), (0, 80, -40), 32, 1400, 800), 'otgore': ((-300, 400, -300), (0, 60, -40), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'blizo'], None, sila=1.1)
