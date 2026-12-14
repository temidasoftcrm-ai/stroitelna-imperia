# НАШИЯТ КУРОРТ „METROPOLITAN“ (13.12.2026; по The Cosmopolitan, без имена и лога): две стъклени кули (184 м) с овални ъгли и бели извити балкони,
#   стъклен подиум, LED колона с НАШ рисунък и наш надпис „METROPOLITAN“ към булеварда (+Z).   ./vegas2.sh cosmopolitan
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('cosmopolitan', seed=2010, grub=.2, metal=.2); b, l = B(), B()
for q in (b, l):
    d = q is b; sg = 4 if d else 1
    teren(q, d, (-200.0, 200.0, -200.0, 200.0), 172.0)
    for c, H in (((-40.0, -40.0), 184), ((45.0, -70.0), 184)):
        K_ = kontur([(c[0] - 14, c[1] - 42), (c[0] + 14, c[1] - 42), (c[0] + 14, c[1] + 42), (c[0] - 14, c[1] + 42)], [10] * 4, [sg] * 4)
        lofty(q, K_, 0, H - 4, 'stuklo_b', 12, 24); lofty(q, K_, H - 4, H, 'krona', 4, 24); plocha(q, K_, H, 'pokriv')
        if d: K2 = kontur([(c[0] - 9, c[1] - 30), (c[0] + 9, c[1] - 30), (c[0] + 9, c[1] + 30), (c[0] - 9, c[1] + 30)], [6] * 4, [3] * 4); lofty(b, K2, H, H + 10, 'stuklo_b', 12, 24); plocha(b, K2, H + 10, 'pokriv')
    r = (-150.0, 150.0, -20.0, 80.0); [stena(q, r, sd, 0, 24, 'podium2', 1, 1, 30, 24, sluch=False) for sd in ALL]; pokriv(q, r, 24, 'pokriv', 30 if d else None)
    konus(q, 7, 0, 7, 60, 16 if d else 6, 'led', 0, 1, (110.0, 110.0)); plocha(q, krag(7, 16 if d else 6, (110.0, 110.0)), 60, 'pokriv')
    if d: kutia(b, (-30.0, 30.0, 80.0, 96.0), 0, 10, 'vhod', 'pokriv'); palmi(b, -190, 190, 160, 18, ((90, 130),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((60, 100, 520), (0, 90, -40), 30, 1400, 900), 'blizo': ((120, 30, 240), (40, 60, 40), 32, 900, 1200), 'bok': ((440, 160, -60), (0, 80, -40), 32, 1400, 800), 'otgore': ((-300, 380, -300), (0, 60, -40), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'blizo'], None, sila=1.1)
