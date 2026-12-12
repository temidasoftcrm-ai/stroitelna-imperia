# НАШАТА КАТЕДРАЛА „СВ. ПАТРИК“, НЮ ЙОРК (11.12.2026) вместо assets/heavy/lm/stpatrick2.glb: 122 × 53 м, двата шпила 100 м с лице към +Z, розета, трансепт, параклис отзад.
#   ./uni.sh patrick
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('patrick', seed=1879); b, l = B(), B(); PI = math.pi
def lenta(q, r, y, h, cell, o=.3, tile=9, sides=ALL): pr(q, r, 0, y - .3, o, y, 'kap', None, sides); pr(q, r, o, y, o, y + h, cell, tile if q is b else None, sides); pr(q, r, o, y + h, 0, y + h + .05, 'kap', None, sides)
def skat(q, z0, z1, x0, y0, x1, y1, t=8):
    n = max(1, round((z1 - z0) / (t if q is b else 90)))
    for s in (-1, 1):
        for k in range(n): a, c = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; p = [(s * x0, y0, c), (s * x0, y0, a), (s * x1, y1, a), (s * x1, y1, c)]; q.q(p if s > 0 else [p[1], p[0], p[3], p[2]], 'olovo')
ZF, ZC = 58.0, -44.0
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c
    for z0, z1, bn in ((-4, 46, 8), (ZC, -18, 4)):
        for hx, y0, y1, ce in ((15, 0, 15, 'nef'), (7.8, 15, 31, 'gorni')):
            for sd in ('+x', '-x'): stena(q, (-hx, hx, z0, z1), sd, y0, y1, ce, 1, 1, (z1 - z0) / bn, y1 - y0, sluch=False)
        skat(q, z0, z1, 15.3, 15, 7.8, 19.6)
        if d: [lenta(b, (-hx, hx, z0, z1), y, 1.2, 'balust', .25, 8, ('+x', '-x')) for hx, y in ((15, 14.9), (7.8, 31))]
        for k in range(bn + 1):
            z = z0 + (z1 - z0) * k / bn
            for s in (-1, 1):
                pinakyl(q, (s * 15.6, z), .85, 0, 18, 24, 'kontra', 'kap'); d and (kutia(b, (*sorted((s * 15.4, s * 17.6)), z - .7, z + .7), 0, 9, 'kontra', 'kap'), pinakyl(b, (s * 8.1, z), .5, 20, 33.5, 37, 'kap'), greda(b, (s * 15.2, 18, z), (s * 8.2, 24.5, z), .5, 'kap', h=.9))
    dvuskat(q, (-8.2, 8.2, ZC, 56), 31, 42, 'z', 'olovo', N(8, 120), 'fronton')
    # задната стена, параклисът
    r = (-15, 15, ZC, 0); q.q([P(r, '-z', 0, 0), P(r, '-z', 30, 0), P(r, '-z', 30, 15), P(r, '-z', 0, 15)], 'zid'); r = (-7.8, 7.8, ZC, 0); q.q([P(r, '-z', 0, 15), P(r, '-z', 15.6, 15), P(r, '-z', 15.6, 31), P(r, '-z', 0, 31)], 'dvoen')
    for s in (-1, 1): q.t([(s * 15.2, 15, ZC), (s * 7.8, 15, ZC), (s * 7.8, 19.6, ZC)][::1 if s > 0 else -1], 'zid')
    r = (-6.5, 6.5, -55, ZC); [stena(q, r, sd, 0, 17, 'gorni', 1, 1, 5.5, 17, sluch=False) for sd in ('+x', '-x')]; vyrt(q, (0, -55), [(6.5, 0), (6.5, 17)], 5, 'gorni', 5, rot=0, arc=.5); dvuskat(q, (-6.9, 6.9, -55, ZC), 17, 25, 'z', 'olovo', N(6, 20)); vyrt(q, (0, -55), [(6.9, 17), (0, 25)], 5, 'olovo', 5, rot=0, arc=.5)
    if d: [pinakyl(b, (6.8 * math.cos(-PI * k / 5), -55 + 6.8 * math.sin(-PI * k / 5)), .5, 0, 19, 22.5, 'kontra', 'kap') for k in range(6)]
    # трансептът
    t = (-24, 24, -18, -4)
    for sd in ('+z', '-z'): L = 48; [q.q([P(t, sd, a, y0), P(t, sd, c, y0), P(t, sd, c, y1), P(t, sd, a, y1)], ce) for a, c in ((0, 9), (39, 48)) for y0, y1, ce in ((0, 15, 'nef'), (15, 31, 'gorni'))]; q.q([P(t, sd, 9, 15), P(t, sd, 39, 15), P(t, sd, 39, 31), P(t, sd, 9, 31)], 'zid')
    dvuskat(q, (-24.3, 24.3, -18.4, -3.6), 31, 42, 'x', 'olovo', N(8, 60), 'fronton')
    for sd in ('+x', '-x'): prosto(q, t, 0, 31, 'zid', (sd,)); q.q([P(t, sd, 2.4, 0, .15), P(t, sd, 11.6, 0, .15), P(t, sd, 11.6, 11.5, .15), P(t, sd, 2.4, 11.5, .15)], 'portal'); q.q([P(t, sd, 1.6, 13.4, .15), P(t, sd, 12.4, 13.4, .15), P(t, sd, 12.4, 29.6, .15), P(t, sd, 1.6, 29.6, .15)], 'dvoen')
    for s in (-1, 1):
        for z in (-18.2, -3.8): pinakyl(q, (s * 24.2, z), 1.2, 0, 35, 43, 'kontra', 'kap')
    # ---- лицето +Z: средата
    f = (-8, 8, 44, ZF); q.q([(-8, 0, ZF), (8, 0, ZF), (8, 31, ZF), (-8, 31, ZF)], 'zid'); e = lambda x0, x1, y0, y1, ce, o=.15: q.q([(x0, y0, ZF + o), (x1, y0, ZF + o), (x1, y1, ZF + o), (x0, y1, ZF + o)], ce)
    q.q([(-6.4, 0, ZF + 1.6), (6.4, 0, ZF + 1.6), (6.4, 14.6, ZF + 1.6), (-6.4, 14.6, ZF + 1.6)], 'portal'); [q.q(p, 'kap') for p in ([(6.4, 0, ZF + 1.6), (6.4, 0, ZF), (6.4, 14.6, ZF), (6.4, 14.6, ZF + 1.6)], [(-6.4, 0, ZF), (-6.4, 0, ZF + 1.6), (-6.4, 14.6, ZF + 1.6), (-6.4, 14.6, ZF)])]; q.t([(-6.4, 14.6, ZF + 1.6), (6.4, 14.6, ZF + 1.6), (0, 20.5, ZF + 1.6)], 'fronton'); [q.q(p, 'olovo', 0, .4) for p in ([(6.4, 14.6, ZF + 1.6), (6.4, 14.6, ZF), (0, 20.5, ZF), (0, 20.5, ZF + 1.6)], [(-6.4, 14.6, ZF), (-6.4, 14.6, ZF + 1.6), (0, 20.5, ZF + 1.6), (0, 20.5, ZF)])]
    oko(q, f, '+z', 8, 25.2, 4.9, N(28, 10), 'rozeta', .2, 'kap' if d else None, .6); e(-7.6, 7.6, 31, 35, 'krale', .0); pr(q, f, .35, 30.8, .35, 31.3, 'kap', None, ('+z',)); pr(q, f, 0, 34.8, .4, 35.2, 'kap', None, ('+z',)); q.t([(-8, 35, ZF), (8, 35, ZF), (0, 47, ZF)], 'fronton'); [q.q(p, 'olovo', 0, .6) for p in ([(8, 35, ZF), (8, 35, 50), (0, 47, 50), (0, 47, ZF)], [(-8, 35, 50), (-8, 35, ZF), (0, 47, ZF), (0, 47, 50)])]
    if d: kryst(b, (0, ZF - .3), 46.6, 3.6, 'kap'); [greda(b, (s * 8.2, 35, ZF + .2), (0, 47.3, ZF + .2), .6, 'kap') for s in (-1, 1)]
    # кулите и шпиловете
    for s in (-1, 1):
        x = s * 14.2; t = (x - 6.2, x + 6.2, ZF - 12.4, ZF); tp = (x - 4.4, x + 4.4)
        prosto(q, t, 0, 31, 'zid'); 
        for sd in ALL:
            P_ = lambda a, c, y0, y1, ce, o=.15: q.q([P(t, sd, a, y0, o), P(t, sd, c, y0, o), P(t, sd, c, y1, o), P(t, sd, a, y1, o)], ce)
            if sd == '+z': P_(1.9, 10.5, 0, 12.4, 'portal', .5)
            elif not (sd == '-z'): P_(1.9, 10.5, 1.5, 13, 'nef')
            P_(1.6, 10.8, 15.6, 29.8, 'dvoen'); P_(1.2, 11.2, 31.2, 46.4, 'kula', .05)
        prosto(q, t, 31, 47, 'zid')
        for y, ce, h in ((13.6, 'friz', 1.2), (30.2, 'friz', 1.0), (46.4, 'friz', .9), (47.3, 'balust', 1.4)): lenta(q, t, y, h, ce, .4, 6.2)
        pokriv(q, t, 47.2, 'olovo')
        for cx in (t[0], t[1]):
            for cz in (t[2], t[3]): konus(q, 1.45, 0, 1.2, 47, N(8, 4), 'kontra', PI / N(8, 4), N(8, 4), (cx, cz)); pinakyl(q, (cx, cz), .95, 47, 54, 62, 'kontra', 'kap')
        c = (x, ZF - 6.2); konus(q, 5.3, 47.2, 5.0, 60, 8, 'osmo', PI / 8, 8, c); konus(q, 5.0, 60, 5.7, 60.8, 8, 'friz', PI / 8, 8, c); konus(q, 5.7, 60.8, 4.7, 61, 8, 'kap', PI / 8, 8, c)
        ys = [(4.75, 61), (2.95, 76), (1.35, 89), (.25, 97.5)] if d else [(4.75, 61), (.25, 97.5)]; [konus(q, r0, y0, r1, y1, 8, 'shpil', PI / 8, 8, c) for (r0, y0), (r1, y1) in zip(ys, ys[1:])]
        if d:
            kokosh(b, c, 5.2, 8, 60.8, 3.6, 5.0, 'kap', 0, .9, s=2); [pinakyl(b, (c[0] + 5.3 * math.cos(PI / 8 + k * PI / 4), c[1] + 5.3 * math.sin(PI / 8 + k * PI / 4)), .34, 58, 62.6, 66, 'kap') for k in range(8)]; konus(b, .7, 96.6, .7, 97.4, 6, 'kap', 0, 1, c); kryst(b, c, 97.2, 3.6, 'kap', .14)
    r = (-30, 30, -66, 68); prosto(q, r, 0, .15, 'kap'); pokriv(q, r, .15, 'ploch', 14 if d else None); [kutia(q, (*sorted((s * 19, s * 28)), z0, z1), .15, .7, 'kap', 'treva') for s in (-1, 1) for z0, z1 in ((0, 42), (-62, -24))]
for k in range(4): kutia(b, (-21 + k * .4, 21 - k * .4, ZF, ZF + 5.2 - k * .8), .15, .4 + k * .25, 'kap', 'kap', ('+z', '+x', '-x'))
for s in (-1, 1):
    for z in (5, 14, 23, 32, 40, -30, -40, -50, -59): h = random.uniform(6, 9); x = s * 24; konus(b, .3, .7, .22, h * .35, 5, 'kontra', 0, 1, (x, z)); konus(b, h * .12, h * .3, h * .33, h * .6, 7, 'dyrvo', z, 2, (x, z)); kupol(b, (x, z), h * .33, h * .6, h * .4, 7, 'dyrvo', 2, SFERA[::2], rot=z)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((150, 72, 190), (0, 40, 4), 34, 900, 1100), 'zad': ((-150, 84, -170), (0, 38, 0), 36, 900, 1100), 'lice': ((10, 12, 150), (0, 47, 50), 36, 900, 1100), 'rozeta': ((20, 24, 100), (0, 24, 56), 40, 900, 1100), 'shpil': ((46, 72, 110), (4, 66, 52), 46, 900, 1100)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('stpatrick2', 100 / 1.431, .71 * 100 / 1.431, ['cyala']), sila=1.15, nebe=.75)
