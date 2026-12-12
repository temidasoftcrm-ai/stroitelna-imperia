# НАШИЯТ ХРАМ „СВ. ВАСИЛИЙ БЛАЖЕНИ“ (11.12.2026) вместо assets/heavy/lm/stbasil.glb: 44 × 45 м, шатрата 65 м, осем параклиса с различни луковици, галерия, две покрити стълби към +Z.
#   ./uni.sh vasiliy
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('vasiliy', seed=1561, grub=.65); b, l = B(), B(); PI = math.pi; C0 = (0, -1)
def osm(q, c, R, y0, y1, cell, n=8, v=(0, 1)): konus(q, R, y0, R, y1, n, cell, PI / n, n, c, v)
def pyrsten(q, c, R, y, h, iz, cell, reps=2, n=8): konus(q, R, y, R + iz, y + h * .4, n, 'kap', PI / n, n, c); konus(q, R + iz, y + h * .4, R + iz, y + h, n, cell, PI / n, reps, c); konus(q, R + iz, y + h, R * .9, y + h + .25, n, 'pokriv', PI / n, n, c)
def luk(q, c, R, y, h, cell, reps, tw, kr=3.0):
    d = q is b; kupol(q, c, R, y, h, 20 if d else 8, cell, reps if d else 2, LUK if d else LUK[::3], tw=tw if d else tw * .5)
    if d: konus(b, .22, y + h - .2, .22, y + h + .3, 6, 'zl', 0, 1, c); konus(b, .42, y + h + .1, .0, y + h + .9, 6, 'zl', 0, 1, c); kryst(b, c, y + h + .5, kr, 'zl', .10)
# ---- основата: аркада, галерия, зелените покриви
OS = lambda R, kx=1.0, kz=1.0: [(C0[0] + R * kx * x, C0[1] + R * kz * z) for x, z in ((-.46, 1), (.46, 1), (1, .46), (1, -.46), (.46, -1), (-.46, -1), (-1, -.46), (-1, .46))]
def poya(q, pts, y0, y1, cell, tile, p1=None, v=(0, 1)):       # пояс по осмоъгълника с цели оси
    m = len(pts); p1 = p1 or pts
    for i in range(m):
        A_, B_, C_, D_ = pts[i], pts[(i + 1) % m], p1[(i + 1) % m], p1[i]; n = max(1, round(math.dist(A_, B_) / tile)) if q is b or cell in ('arkada', 'galeria') else 1; f = lambda p, r, t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
        for k in range(n): a, c, e, g = f(A_, B_, k / n), f(A_, B_, (k + 1) / n), f(D_, C_, (k + 1) / n), f(D_, C_, k / n); q.q([(a[0], y0, a[1]), (c[0], y0, c[1]), (e[0], y1, e[1]), (g[0], y1, g[1])], cell, 0, 1, *v)
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c
    E = OS(19.5); poya(q, E, .3, 6.0, 'arkada', 7.2); poya(q, OS(19.8), 5.7, 6.5, 'friz', 8); plocha(q, OS(19.8), 6.5, 'ploch')
    G_ = OS(18.6); poya(q, G_, 6.5, 10.8, 'galeria', 7.0); poya(q, OS(19.0), 10.5, 11.2, 'friz', 8); poya(q, OS(19.6), 11.1, 14.0, 'pokriv', 7, OS(13.5)); plocha(q, OS(13.5), 14.0, 'pokriv')
    # дясното крило (ризницата) и задният параклис
    for r, y1, yr in (((12, 23, -17, -3), 8.6, 12.4), ((-12, 2, -24.5, -16), 8.0, 11.2)):
        for sd in ALL: stena(q, r, sd, .3, y1, 'galeria', 4, 1, 2.8, y1 - .3, sluch=False)
        pr(q, r, .25, y1 - .7, .25, y1 + .1, 'friz', N(8, None)); dvuskat(q, (r[0] - .7, r[1] + .7, r[2] - .7, r[3] + .7), y1, yr, 'z' if r[1] - r[0] < r[3] - r[2] else 'x', 'pokriv', N(6, 40), None, (3.5, 3.5))
    # двете покрити стълби с шатри към +Z
    for s in (-1, 1):
        x = s * 14.5; r = (x - 3.2, x + 3.2, 13.5, 21.5); arkada(q, r, '+z', .3, 7.2, [(3.2, 1.7, 3.6, .3)], 'tuhla', 6.4, N(10, 5), 1.0, 'kap', 'vrata')
        for sd in ('+x', '-x'): stena(q, r, sd, .3, 7.2, 'arkada', 2, 1, 4, 6.9, sluch=False)
        pr(q, r, .2, 6.5, .2, 7.4, 'friz', N(6.4, None)); konus(q, 5.4, 7.3, 0, 14.5, 4, 'pokriv', PI / 4, 4, (x, 17.5)); d and (arhivolt(b, r, '+z', 3.2, 3.6, 1.7, 2.2, .25, 10, 'kap'), [konus(b, .55, .3, .55, 6.5, 8, 'kap', 0, 2, (x + t, 21.6)) for t in (-2.9, 2.9)], kryst(b, (x, 17.5), 14.2, 1.8, 'zl', .1))
        u = s * 9; r2 = (*sorted((s * 4.4, s * 11.3)), 15.5, 20.0); stena(q, r2, '+z', .3, 6.6, 'arkada', 2, 1, 3.5, 6.3, sluch=False); dvuskat(q, (r2[0] - .2, r2[1] + .2, 15, 20.6), 6.6, 9.2, 'x', 'pokriv', N(4, 20), 'tuhla'); prosto(q, r2, .3, 6.6, 'tuhla', ('-x' if s > 0 else '+x',))
# ---- параклисите: (x, z, радиус, пета на барабана, връх на барабана, радиус на луковицата, височина, клетка, повторения, усукване)
BIG = [(0, 12.6, 3.9, 25.5, 29.5, 4.6, 8.4, 'k_rz', 3, 0), (13.2, -1, 3.9, 27, 31, 4.7, 8.8, 'k_zb', 4, .9), (0, -14.6, 3.9, 26, 30, 4.6, 8.4, 'k_zb', 4, -1.0), (-13.2, -1, 3.9, 27.5, 31.5, 4.6, 8.6, 'k_sb', 4, .25)]
SM = [(9.6, 8.8, 2.8, 19.6, 22.6, 3.3, 6.2, 'k_zh', 3, 0), (-9.6, 8.8, 2.8, 19.0, 22, 3.2, 6.0, 'k_zh', 3, .5), (9.6, -10.8, 2.8, 19.6, 22.6, 3.2, 6.0, 'k_tb', 3, 0), (-9.6, -10.8, 2.8, 19.0, 22, 3.2, 6.0, 'k_cb', 3, -.8)]
for q in (b, l):
    d = q is b
    for big, L_ in ((True, BIG), (False, SM)):
        for x, z, R, yb, yt, RL, HL, ce, rp, tw in L_:
            c = (x, z); y0 = 11.0; n = 8 if d else 6
            if big: osm(q, c, R * 1.12, y0, 19.8, 'kula'); pyrsten(q, c, R * 1.12, 19.4, 1.1, .3, 'poyas'); konus(q, R * 1.1, 20.6, R * .66, yb - 1.6, 8, 'pokriv', PI / 8, 8, c)
            else: osm(q, c, R * 1.1, y0, 15.6, 'golyama', v=(0, .72)); pyrsten(q, c, R * 1.1, 15.2, .9, .25, 'poyas'); konus(q, R * 1.08, 16.2, R * .68, yb - .8, 8, 'pokriv', PI / 8, 8, c)
            if d:
                kokosh(b, c, R * 1.06, 8, 20.6 if big else 16.2, R * .84, R * .62, 'koko', 0, R * .12); kokosh(b, c, R * .90, 8, (20.6 if big else 16.2) + R * .52, R * .66, R * .5, 'koko', PI / 8, R * .1)
            osm(q, c, R * .66, yb - 2.4, yt, 'kula', 8); pyrsten(q, c, R * .66, yt - .5, .8, .22, 'friz'); luk(q, c, RL, yt + .3, HL, ce, rp, tw, 3.6 if big else 2.6)
# ---- средната шатра
c = C0
for q in (b, l):
    osm(q, c, 6.6, 12, 25, 'golyama'); pyrsten(q, c, 6.6, 24.6, 1.4, .4, 'poyas'); konus(q, 6.5, 26, 4.5, 30.2, 8, 'pokriv', PI / 8, 8, c); osm(q, c, 4.6, 28.4, 35.4, 'kula'); pyrsten(q, c, 4.6, 35, 1.1, .35, 'friz'); konus(q, 4.7, 36, 1.35, 51, 8, 'shatra', PI / 8, 8, c); pyrsten(q, c, 1.35, 50.8, .7, .35, 'friz'); osm(q, c, 1.25, 51.4, 54.2, 'kula', v=(.2, 1)); pyrsten(q, c, 1.25, 54, .6, .3, 'kap'); luk(q, c, 2.1, 54.8, 4.6, 'zlato', 2, 0, 5.2)
for k, (R, y, w_, h_, rt) in enumerate(((6.5, 26.0, 4.5, 3.0, 0), (5.7, 28.2, 3.7, 2.5, PI / 8))): kokosh(b, c, R, 8, y, w_, h_, 'koko', rt, .9)
kokosh(b, c, 4.75, 8, 36.2, 3.2, 2.2, 'koko', 0, .6)
for k in range(8): a = k * PI / 4; luk(b, (c[0] + 3.7 * math.cos(a), c[1] + 3.7 * math.sin(a)), .55, 37.6, 1.3, 'zlato', 1, 0, .9) if k % 2 == 0 else None
# камбанарията отзад вдясно, площад, стълби
for q in (b, l):
    c = (16.5, -19.5); osm(q, c, 2.9, .3, 11, 'golyama'); pyrsten(q, c, 2.9, 10.6, .9, .3, 'poyas'); osm(q, c, 2.3, 11.6, 16.5, 'kula'); pyrsten(q, c, 2.3, 16.2, .8, .3, 'friz'); konus(q, 2.7, 17, .5, 25, 8, 'shatra', PI / 8, 8, c); luk(q, c, .8, 25, 1.9, 'zlato', 1, 0, 1.8)
    r = (-27, 27, -28, 26); prosto(q, r, 0, .3, 'kap'); pokriv(q, r, .3, 'ploch', 9 if q is b else None)
for q in (b, l): q.q([(-1.7, 1.4, 18.75), (1.7, 1.4, 18.75), (1.7, 5.4, 18.75), (-1.7, 5.4, 18.75)], 'vrata')
rebro(b, (-5, 5, 10, 18.6), '+z', 2.9, 7.1, 5.3, 5.9, .5, 'kap', 'kap'); [rebro(b, (-5, 5, 10, 18.6), '+z', a, a + .45, 1.4, 5.3, .4, 'kap', 'kap') for a in (2.9, 6.65)]
for k in range(4): kutia(b, (-4.4 - .0, 4.4, 17.5, 23.4 - k * .9), .3 + k * .28, .58 + k * .28, 'stap', 'kap')
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((56, 40, 92), (0, 28, 0), 34, 900, 1100), 'zad': ((-66, 46, -84), (0, 28, 0), 34, 900, 1100), 'kupoli': ((26, 40, 44), (0, 33, 2), 28, 900, 1100), 'vhod': ((13, 7, 46), (0, 13, 8), 26, 900, 1100), 'otgore': ((30, 92, 50), (0, 22, 0), 36, 900, 1100)}
    snimki(o0, o1, V, ['cyala', 'kupoli'], ('stbasil', 65 / 1.898, .952 * 65 / 1.898, ['cyala']), sila=1.15, nebe=.8)
