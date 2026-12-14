# НАШИЯТ 432 ПАРК АВЕНЮ (12.12.2026, Ню Йорк, част 10; 2015): 425,5 м, квадрат 28,5 × 28,5 м (отношение ~1:15), бял бетон с еднакви
#   квадратни прозорци 3 × 3 м — 6 на етаж по страна (ос 4,75 м), 90 нива по 4,73 м; на всеки ~14 нива открит двоен технически етаж (тъмна ивица),
#   най-горните 4 нива — открита корона. Отпред (Парк авеню, +Z) площад с дървета, отзад нисък подиум (4 етажа). Без надписи.   ./uni.sh park432
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('park432', seed=2015, grub=.5, metal=.0); b, l = B(), B()
HW, H, NL = 14.25, 425.5, 90; FH = H / NL; BAY = 2 * HW / 6; rT = R_(HW, HW)
TEHN = [16, 30, 44, 58, 72]                                         # долното ниво на всеки открит двоен етаж
def kula(q, d):
    y = lambda n: n * FH
    for sd in ALL:
        stena(q, rT, sd, 0, y(3), 'baza', 6, 3, BAY, FH, sluch=False)
        gr = [3] + [x for t in TEHN for x in (t, t + 2)] + [86]
        for a, c in zip(gr[::2], gr[1::2]): stena(q, rT, sd, y(a), y(c), 'fas', 6, 13, BAY, FH, sluch=True)
        for t in TEHN + [86, 88]: stena(q, rT, sd, y(t), y(t + 2), 'tehn', 6, 2, BAY, FH, sluch=False)
    pokriv(q, rT, H, 'krov')
    if d:
        bord(q, rT, H, 1.0, 'beton', .4)
        for sx in (-1, 1):
            for sz in (-1, 1): kutia(q, R_(.3, .3, sx * (HW - .5), sz * (HW - .5)), H + 1.0, H + 1.6, 'avia', 'avia')
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    kula(q, d)
    rp = (-30.0, 30.0, -62.0, -HW)                                  # подиумът отзад
    for sd in ('+z', '+x', '-x', '-z'): stena(q, rp, sd, 0, 18.0, 'podium', 8, 4, 7.5, 4.5, sluch=False)
    pokriv(q, rp, 18.0, 'krov', F(15, None)); d and bord(q, rp, 18.0, .6, 'beton', .3)
    pokriv(q, (-30.0, 30.0, -HW, 36.0), .1, 'plaza', F(8, None))
    pokriv(q, (-40.0, 40.0, 36.0, 42.0), .15, 'trotoar', F(6, None)); pokriv(q, (-40.0, 40.0, 42.0, 64.0), .02, 'asfalt', F(22, None))
    for s in (-1, 1): pokriv(q, (min(s * 30.0, s * 36.0), max(s * 30.0, s * 36.0), -62.0, 36.0), .15, 'trotoar', F(6, None))
    if d:
        for x in (-25.0, -18.0, 18.0, 25.0):
            for z in (-6.0, 4.0, 14.0, 24.0): dyrvo(q, x, z, random.uniform(7.5, 9.5), .1)
        for s in (-1, 1): kutia(q, (min(s * 3.0, s * 14.0), max(s * 3.0, s * 14.0), 18.0, 22.0), .1, .6, 'granit', 'granit')     # ниски каменни сандъци-пейки
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((160, 120, 480), (0, 212, 0), 40, 700, 1300), 'osnova': ((40, 8, 95), (0, 30, 0), 26, 900, 1300), 'varh': ((70, 380, 110), (0, 385, 0), 36, 900, 1300),
         'tehn': ((90, 150, 120), (0, 170, 0), 34, 900, 1300), 'otgore': ((250, 560, 300), (0, 250, 0), 30, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'osnova'], None, sila=1.1)
