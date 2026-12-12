# НАШАТА НОТР ДАМ (11.12.2026) вместо assets/heavy/lm/notredame.glb: 128 × 48 м, кулите 69 м с лице към −X, розети, аркбутани, абсида към +X, шпилът 96 м.
#   ./uni.sh notredame
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('notredame', seed=1163); b, l = B(), B(); PI = math.pi; AX = 44.0
def skat(q, x0, x1, z0, y0, z1, y1, cell='olovo', t=8):      # едностранен покрив по X за двете страни
    n = max(1, round((x1 - x0) / (t if q is b else 60)))
    for s in (-1, 1):
        for k in range(n): a, c = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; p = [(a, y0, s * z0), (c, y0, s * z0), (c, y1, s * z1), (a, y1, s * z1)]; q.q(p if s > 0 else [p[1], p[0], p[3], p[2]], cell)
def lenta(q, r, y, h, cell, o=0.3, tile=11, sides=ALL): pr(q, r, o, y, o, y + h, cell, tile if q is b else None, sides); pr(q, r, o, y + h, 0, y + h + .05, 'kap', None, sides); pr(q, r, 0, y - .3, o, y, 'kap', None, sides)
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c; kw = dict(rot=PI / 2, arc=.5)
    # трите ръста на кораба и хора
    for x0, x1, bn in ((-51, 3, 9), (17, AX, 4)):
        for (hz, y0, y1, ce) in ((21, 0, 10.5, 'nef'), (14, 10.5, 20.5, 'tribuna'), (7.2, 20.5, 34, 'gorni')):
            for sd in ('+z', '-z'): stena(q, (x0, x1, -hz, hz), sd, y0, y1, ce, 1, 1, (x1 - x0) / bn, y1 - y0, sluch=False)
        skat(q, x0, x1, 21.3, 10.5, 14, 13.4); skat(q, x0, x1, 14.3, 20.5, 7.2, 23.4)
    for y, hz in ((10.5, 21), (20.5, 14), (34, 7.2)):
        if d:
            for x0, x1 in ((-51, 3), (17, AX)): lenta(b, (x0, x1, -hz, hz), y, 1.1, 'balust', .25, 9, ('+z', '-z'))
    # абсидата
    for R, y0, y1, ce, m in ((21, 0, 10.5, 'nef', 11), (14, 10.5, 20.5, 'tribuna', 9), (7.2, 20.5, 34, 'gorni', 5)):
        n = m if d else 5; vyrt(q, (AX, 0), [(R, y0), (R, y1)], n, ce, n, **kw); d and vyrt(b, (AX, 0), [(R + .25, y1 - .2), (R + .25, y1 + 1.1)], n, 'balust', 3, **kw)
    vyrt(q, (AX, 0), [(21.3, 10.5), (14, 13.4)], N(11, 5), 'olovo', 1 if not d else 4, **kw); vyrt(q, (AX, 0), [(14.3, 20.5), (7.2, 23.4)], N(9, 5), 'olovo', 3 if d else 1, **kw); vyrt(q, (AX, 0), [(7.8, 34), (0, 44.5)], N(9, 5), 'olovo', 3 if d else 1, **kw)
    dvuskat(q, (-51, AX, -7.8, 7.8), 34, 44.5, 'x', 'olovo', N(8, 100))
    # трансептът
    tr = (3, 17, -24.5, 24.5)
    for sd in ('+x', '-x'): stena(q, tr, sd, 20.5, 34, 'gorni', 1, 1, 49 / 8, 13.5, sluch=False); q.q([P(tr, sd, 0, 0), P(tr, sd, 4, 0), P(tr, sd, 4, 20.5), P(tr, sd, 0, 20.5)], 'zid', 0, .3); q.q([P(tr, sd, 45, 0), P(tr, sd, 49, 0), P(tr, sd, 49, 20.5), P(tr, sd, 45, 20.5)], 'zid', 0, .3); d and q.q([P(tr, sd, 4, 10), P(tr, sd, 45, 10), P(tr, sd, 45, 20.5), P(tr, sd, 4, 20.5)], 'zid')
    dvuskat(q, (2.6, 17.4, -24.6, 24.6), 34, 44.5, 'z', 'olovo', N(8, 60), 'fronton')
    for sd in ('+z', '-z'):
        prosto(q, tr, 0, 34, 'zid', (sd,)); q.q([P(tr, sd, 2.5, 0, .15), P(tr, sd, 11.5, 0, .15), P(tr, sd, 11.5, 11, .15), P(tr, sd, 2.5, 11, .15)], 'portal'); q.q([P(tr, sd, .8, 12.6, .15), P(tr, sd, 13.2, 12.6, .15), P(tr, sd, 13.2, 17, .15), P(tr, sd, .8, 17, .15)], 'arkatura'); oko(q, tr, sd, 7, 24.6, 6.1, N(24, 10), 'rozeta', .15, 'kap' if d else None, .5)
    for s in (-1, 1):
        for x in (2.4, 17.6): pinakyl(q, (x, s * 24.6), 1.2, 0, 37, 44, 'kontra', 'kap')
    # западната фасада
    f = (-64, -50, -21, 21); fa = lambda a0, a1, y0, y1, ce, o=0.0, u=(0, 1): q.q([P(f, '-x', a0, y0, o), P(f, '-x', a1, y0, o), P(f, '-x', a1, y1, o), P(f, '-x', a0, y1, o)], ce, *u)
    for a0, a1 in ((1.2, 13.4), (14.6, 27.4), (28.6, 40.8)): fa(a0, a1, 0, 14.4, 'portal')
    for a0, a1 in ((1.2, 13.4), (28.6, 40.8)): fa(a0, a1, 18.4, 31.4, 'dvoen')
    fa(14.6, 27.4, 18.4, 31.4, 'zid'); oko(q, f, '-x', 21, 24.9, 5.6, N(28, 10), 'rozeta', .2, 'kap' if d else None, .55); fa(0, 42, 14.4, 18.4, 'zid'); [fa(k * 14, k * 14 + 14, 14.7, 18.1, 'krale', .35) for k in range(3)]; fa(0, 42, 31.4, 33, 'zid'); [fa(k * 14, k * 14 + 14, 33, 40.5, 'arkatura', .3) for k in range(3)]
    pr(q, f, .35, 14.4, .7, 14.8, 'kap', None, ('-x',)); pr(q, f, .7, 18.1, .2, 18.5, 'kap', None, ('-x',))
    for sd in ('+z', '-z', '+x'): prosto(q, f, 0, 40.5, 'zid', (sd,)); 
    for sd in ('+z', '-z'): q.q([P(f, sd, 1.5, 18.4, .1), P(f, sd, 12.5, 18.4, .1), P(f, sd, 12.5, 31.4, .1), P(f, sd, 1.5, 31.4, .1)], 'dvoen'); q.q([P(f, sd, 3, 2, .1), P(f, sd, 11, 2, .1), P(f, sd, 11, 13.4, .1), P(f, sd, 3, 13.4, .1)], 'nef')
    for y, ce, h in ((18.4, 'balust', 1.2), (31.5, 'friz', 1.4), (40.4, 'friz', .9), (41.3, 'balust', 1.3)): lenta(q, f, y, h, ce, .45, 10)
    pokriv(q, f, 40.6, 'olovo', N(8, None))
    for a in (0.6, 14, 28, 41.4):      # четирите контрафорса
        for y0, y1, w_, o in ((0, 14.4, 1.25, 2.6), (14.4, 31.5, 1.1, 1.9), (31.5, 40.4, .95, 1.4)): rebro(q, f, '-x', a - w_, a + w_, y0, y1, o, 'kontra', 'kap')
    # кулите
    for s in (-1, 1):
        t = (-63.4, -50.6, s * 14.4 - 6.2, s * 14.4 + 6.2); prosto(q, t, 40.6, 66, 'kula'); lenta(q, t, 65.4, 1.2, 'friz', .6, 6.2); lenta(q, t, 66.6, 1.5, 'balust', .6, 6.2); pokriv(q, t, 66.8, 'olovo')
        for x in (t[0], t[1]):
            for z in (t[2], t[3]): konus(q, 1.5, 40.6, 1.4, 66, N(8, 4), 'kontra', PI / N(8, 4), N(8, 4), (x, z)); d and pinakyl(b, (x, z), .55, 66, 69.2, 71.2, 'kap')
    # аркбутаните на кораба
    for x in [-45 + 6 * k for k in range(8)] + [17 + 27 / 4 * k for k in range(1, 5)]:
        for s in (-1, 1):
            pinakyl(q, (x, s * 21.4), 1.0, 0, 24, 31, 'kontra', 'kap')
            if d: kutia(b, (x - .8, x + .8, *sorted((s * 20.4, s * 24))), 0, 12, 'kontra', 'kap'); pinakyl(b, (x, s * 14.2), .55, 18, 24.5, 27.5, 'kap')
            for p in (((x, 20.6, s * 20.8), (x, 25.2, s * 14.6)), ((x, 25.2, s * 14.6), (x, 31, s * 7))) if d else (((x, 20.6, s * 20.8), (x, 31, s * 7)),): greda(q, *p, .65, 'kap', h=1.3)
            if d: greda(b, (x, 17.2, s * 20.8), (x, 21.6, s * 14.4), .5, 'kap', h=.9); b.q([(x + .33, 20.2, s * 20.6), (x + .33, 17.4, s * 20.6), (x + .33, 21.8, s * 14.4), (x + .33, 24.8, s * 14.4)][::1 if s < 0 else -1], 'kap') if False else None
    # аркбутаните на абсидата
    for k in range(1, 10) if d else range(2, 9, 3):
        a = PI / 2 - PI * k / 10; g = lambda R, y: (AX + R * math.cos(a), y, R * math.sin(a)); p = g(21.6, 0); konus(q, 1.35, 0, 1.2, 22, 4, 'kontra', a + PI / 4, 4, (p[0], p[2])); konus(q, 1.5, 22, 0, 28.5, 4, 'kap', a + PI / 4, 4, (p[0], p[2])); greda(q, g(21, 18.6), g(7.1, 31), .6, 'kap', h=1.2); d and greda(b, g(23.6, 8), g(21.4, 13), 1.2, 'kap', h=1.2)
    # шпилът над кръстовището
    c = (10, 0); n = N(8, 4); konus(q, 3.4, 41, 2.7, 46, n, 'olovo', PI / n, n, c); konus(q, 2.5, 46, 2.3, 53, n, 'igla', PI / n, n, c, (0, .5)); konus(q, 3.0, 53, 2.2, 54.4, n, 'olovo', PI / n, n, c); konus(q, 2.0, 54.4, 1.9, 60, n, 'igla', PI / n, n, c, (0, .5)); konus(q, 2.5, 60, 1.7, 61.2, n, 'olovo', PI / n, n, c); konus(q, 1.7, 61.2, .12, 92, n, 'igla', PI / n, n, c, (0, 1))
    if d:
        for k in range(8): a = PI / 8 + k * PI / 4; [pinakyl(b, (c[0] + R_i * math.cos(a), c[1] + R_i * math.sin(a)), .22, y0, y0 + 2.6, y0 + 5, 'olovo') for R_i, y0 in ((2.95, 52.6), (2.4, 59.6))]
        kryst(b, c, 91.6, 4.4, 'olovo', .14); konus(b, .5, 91, .5, 91.7, 6, 'patina', 0, 1, c)
        for s in (-1, 1):      # апостолите по четирите улами
            for k in range(3): u = 3.1 + k * 1.9; y = 46 - k * 2.2; [figura(b, (c[0] + sx * u, s * u), y - 1.2, 3.0, 'patina', 6, 0) for sx in (-1, 1)]
# билото, кръстът на абсидата, фигурите на галерията, стълбите
for x in range(-48, 44, 4):
    if abs(x - 10) > 4: b.t([(x - .5, 44.4, .05), (x + .5, 44.4, .05), (x, 45.6, .05)], 'olovo'); b.t([(x + .5, 44.4, -.05), (x - .5, 44.4, -.05), (x, 45.6, -.05)], 'olovo')
kryst(b, (AX, 0), 44, 5, 'olovo', os='z'); figura(b, (-64.6, 0), 19.6, 3.6, 'figura', 8, -PI / 2, krila=False); [figura(b, (-64.6, s * 2.2), 19.6, 3.0, 'figura', 8, -PI / 2, krila=True) for s in (-1, 1)]
for q in (b, l):
    r = (-84, 76, -33, 33); prosto(q, r, 0, .2, 'kap'); pokriv(q, r, .2, 'ploch', 14 if q is b else None)
for k in range(3): kutia(b, (-69 + k * .7, -64, -19, 19), .2, .42 + k * .2, 'kap', 'kap')
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((-146, 70, 150), (-2, 36, 0), 36, 1200, 900), 'lice': ((-168, 22, 12), (-60, 36, 0), 33, 1200, 900), 'absida': ((150, 66, 112), (8, 36, 0), 36, 1200, 900), 'arkbutani': ((-18, 26, 62), (0, 24, 10), 28, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('notredame', 128 / 1.919, .554 * 128 / 1.919, ['cyala', 'absida']), sila=1.15, nebe=.8)
