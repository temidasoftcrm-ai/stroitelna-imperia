# НАШАТА ПОЖАРНА Hook & Ladder 8 (12.12.2026, Ню Йорк, Трайбека, 1903): тясна ъглова сграда 8 × 24 м, партер 6 м рустиран гранит с голямата червена порта (+Z),
#   три тухлени етажа с варовикови рамки, метален корниз на 17 м; страната към Varick (+X) с прозорци и врата, калканите (−X, −Z) — гладка тухла. Без нищо от филма.
#   ./uni.sh pozharna_ny
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('pozharna_ny', seed=1903, grub=.8); b, l = B(), B()
X, Z = 4.0, 12.0; r = (-X, X, -Z, Z); H0, H1, HK = 6.2, 16.8, 17.8
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # партерът: лице с портата, страна с прозорци и врата, калкани
    stena(q, r, '+z', 0, H0, 'partr_lice', 1, 1, 8, H0, sluch=False); [stena(q, r, '+x', 0, H0, c_, 1, 1, 3, H0, sluch=False, a0=a0, a1=a1) for c_, a0, a1 in (('partr_strana', 0, 9), ('partr_vrata', 9, 12), ('partr_strana', 12, 24))]
    stena(q, r, '-x', 0, H1, 'zid', 1, 1, 4, 4, sluch=False) if not d else None; stena(q, r, '-z', 0, H1, 'zid', 1, 1, 4, 4, sluch=False) if not d else None
    # пояс над партера
    S2 = ('+z', '+x'); pr(q, r, .18, H0, .18, H0 + .4, 'kamyk', F(4, None), S2); pr(q, r, .18, H0 + .4, 0, H0 + .4, 'kamyk', None, S2); pr(q, r, 0, H0, .18, H0, 'kamyk', None, S2)
    # горните етажи
    stena(q, r, '+z', H0 + .4, H1, 'gore_lice', 1, 1, 8, H1 - H0 - .4, sluch=False); stena(q, r, '+x', H0 + .4, H1, 'gore_strana', 2, 1, 3, H1 - H0 - .4, sluch=False)
    if d:
        stena(b, r, '+z', H0, H0 + .4, 'kamyk', 1, 1, 8, .4, sluch=False); stena(b, r, '+x', H0, H0 + .4, 'kamyk', 1, 1, 3, .4, sluch=False)
        for sd in ('-x', '-z'): stena(b, r, sd, 0, H1, 'zid', 1, 1, 4, 4.2, sluch=False)
    # корниз, атика с каменен похлупак
    korniz(q, r, H1, HK, F(.75, .6), 'korniz', 'kamyk', F(8, 40))
    if d:
        rr = (-X + .1, X - .1, -Z + .1, Z - .1); prosto(b, rr, HK, HK + .6, 'zid'); pr(b, rr, 0, HK + .6, .12, HK + .6, 'kamyk'); pr(b, rr, .12, HK + .6, .12, HK + .78, 'kamyk'); pr(b, rr, .12, HK + .78, -.3, HK + .78, 'kamyk')
        prosto(b, (-X + .4, X - .4, -Z + .4, Z - .4), HK + .78, HK - .2, 'zid', off=0); pokriv(b, (-X + .4, X - .4, -Z + .4, Z - .4), HK - .2, 'pokriv', 4)
        # каменен балкон над портата (на втория етаж)
        kutia(b, (-3.3, 3.3, Z, Z + .7), H0 + .4, H0 + .62, 'kamyk', 'kamyk', ('+z', '+x', '-x'), dolu='kamyk'); prosto(b, (-3.2, 3.2, Z + .05, Z + .62), H0 + .62, H0 + 1.5, 'balkon', ('+z', '+x', '-x'))
        kutia(b, (-3.3, 3.3, Z + .02, Z + .7), H0 + 1.5, H0 + 1.62, 'kamyk', 'kamyk', ('+z', '+x', '-x'))
        # конзоли под балкона, пиластри-рамка около портата
        for x in (-3.1, 3.1): kutia(b, (x - .16, x + .16, Z, Z + .6), H0 - .7, H0 + .4, 'kamyk', 'kamyk', ('+z', '+x', '-x'), dolu='kamyk')
        # кулички на покрива: стълбищна шахта и комини, водна кула не (няма на оригинала)
        kutia(b, (-3.0, -.6, -9.5, -5.5), HK - .2, HK + 2.6, 'zid', 'pokriv'); [kutia(b, (x - .4, x + .4, -11.4, -10.6), HK - .2, HK + 1.8, 'zid', 'kamyk') for x in (-2.6, 2.6)]
        kutia(b, (1.0, 2.6, 2.0, 4.0), HK - .2, HK + .7, 'kamyk', 'pokriv')
    else: pokriv(q, r, HK, 'pokriv')
    # тротоар пред портата и покрай Varick (бордюр 15 см)
    for rt in ((-X - 1.0, X + 3.5, Z, Z + 4.0), (X, X + 3.5, -Z - 1.0, Z)): prosto(q, rt, 0, .15, 'trotoar', ('+z', '+x', '-x', '-z')); pokriv(q, rt, .15, 'trotoar', F(2, None))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((30, 18, 46), (0, 8, 2), 35, 1200, 900), 'lice': ((-3, 4, 30), (0, 8.5, 0), 30, 1200, 900), 'otgore': ((-38, 52, 50), (0, 6, 0), 32, 1200, 900), 'strana': ((40, 10, -18), (0, 8, 0), 32, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
