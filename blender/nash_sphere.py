# НАШАТА LED СФЕРА „THE ORB“ (13.12.2026; по Sphere, без имена и лога): пресечена сфера Ø157 м, висока 112 м, цялата покрита с LED екран
#   (НАШ рисунък в атласа — денем приглушен, нощем свети), бетонен цокъл, вход и табела „THE ORB“ към булеварда (+Z).   ./vegas2.sh sphere
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('sphere', seed=2023, grub=.35, metal=.1); b, l = B(), B()
R, YC = 78.5, 112.0 - 78.5; C = (0.0, -10.0)
a0 = math.asin(-(YC - 4) / R)      # сферата започва над цокъла (4 м)
for q in (b, l):
    d = q is b; n = 36 if d else 12; m = 14 if d else 6
    teren(q, d, (-200.0, 200.0, -200.0, 200.0), 172.0)
    konus(q, R * math.cos(a0) + 2, 0, R * math.cos(a0), 4, n, 'beton', 0, 6, C)
    prof = [(R * math.cos(a0 + (PI / 2 - a0) * k / m), YC + R * math.sin(a0 + (PI / 2 - a0) * k / m)) for k in range(m + 1)]; prof[-1] = (.05, YC + R)
    vyrt(q, C, prof, n, 'led', 1, rot=PI / 2, v=(.02, 1.0))
    if d:
        r = (-30.0, 30.0, 55.0, 80.0); kutia(b, r, 0, 10, 'panel', 'pokriv'); kutia(b, (-14.0, 14.0, 80.0, 86.0), 0, 6, 'vhod', 'pokriv')
        lice(b, [(-20.0, 10.5, 80.3), (20.0, 10.5, 80.3), (20.0, 17, 80.3), (-20.0, 17, 80.3)], 'tabela', (0, 80.3), (1, 0), 40, 10.5, 6.5); kutia(b, (-21.0, 21.0, 79.0, 80.2), 10, 17.5, 'beton', 'beton')
        palmi(b, -190, 190, 160, 16, ((-30, 30),))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((40, 60, 400), (0, 50, 0), 32, 1400, 900), 'blizo': ((-120, 20, 160), (0, 50, 0), 30, 1400, 900), 'zad': ((-300, 80, -300), (0, 50, 0), 32, 1400, 900), 'otgore': ((-260, 300, -260), (0, 30, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'blizo', 'zad'], None, sila=1.2)
