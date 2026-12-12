# НАШАТА АЙФЕЛОВА КУЛА (11.12.2026) вместо Meshy assets/heavy/lm/eiffel.glb: 330 м, основа 125 м, 3 площадки. Истински греди по ръбовете + прозрачна решетка
# (материалът е двустранен, alphaTest 0,4).  blender -b --factory-startup --python nash_ayfel.py -- [--render]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uni_geo as U
from uni_geo import *
U.nachalo('ayfel', alfa=True, dvustr=True, seed=89, grub=0.6, metal=0.1); b, l = B(), B()
def ip(T_, y):
    for (a, va), (c, vc) in zip(T_, T_[1:]):
        if y <= c: return va + (vc - va) * (y - a) / (c - a)
    return T_[-1][1]
RO = [(0, 62.5), (15, 53.6), (30, 46.0), (45, 39.4), (57, 34.8), (75, 28.6), (95, 23.2), (115, 18.8), (135, 15.4), (160, 12.2), (188, 9.5), (220, 7.5), (250, 6.0), (276, 5.0)]
RI = [(0, 37.5), (15, 33.0), (30, 28.0), (45, 22.8), (57, 19.3), (75, 15.8), (95, 12.2), (115, 8.9), (135, 6.1), (160, 3.0), (182, 0.9), (188, 0.4)]
ro, ri = lambda y: ip(RO, y), lambda y: ip(RI, y)
def krak(q, Y, w, sx, sz, det):
    """Крак: 4 ръбови греди + решетъчни стени по нивата Y."""
    ug = lambda y: [(sx * ro(y), y, sz * ro(y)), (sx * ri(y), y, sz * ro(y)), (sx * ri(y), y, sz * ri(y)), (sx * ro(y), y, sz * ri(y))]
    for k, (y0, y1) in enumerate(zip(Y, Y[1:])):
        A_, C = ug(y0), ug(y1)
        for i in range(4):
            j = (i + 1) % 4; q.q([A_[i], A_[j], C[j], C[i]], 'resh')
            if det:
                greda(b, A_[i], C[i], w, 'greda', v=(0, 1)); greda(b, C[i], C[j], w * 0.6, 'greda')
                greda(b, A_[i], C[j], w * 0.42, 'greda'); greda(b, A_[j], C[i], w * 0.42, 'greda')
N1 = [3.5, 15.5, 28, 40.5, 52.5]; N2 = [58, 71, 84.5, 98, 111]; N3 = [117, 131, 145, 159.5, 174, 188]; N4 = [188, 199, 210, 221, 232, 243, 253.5, 263, 271]
for sx in (1, -1):
    for sz in (1, -1):
        krak(b, N1, 1.7, sx, sz, True); krak(b, N2, 1.25, sx, sz, True); krak(b, N3, 0.85, sx, sz, True); [krak(l, n, 1, sx, sz, False) for n in (N1[::2], N2[::2], N3[::5])]
        for (x, z) in ((ro(0), ro(0)), (ri(0), ro(0)), (ri(0), ri(0)), (ro(0), ri(0))):      # каменните стъпки
            cx, cz = sx * (x - 1.2 if x > 45 else x + 1.2), sz * (z - 1.2 if z > 45 else z + 1.2); r0, r1 = R_(4.2, 4.2, cx, cz), R_(2.4, 2.4, sx * (ro(4) - 1 if x > 45 else ri(4) + 1), sz * (ro(4) - 1 if z > 45 else ri(4) + 1))
            prosto(b, r0, 0, 2.2, 'kamak'); [b.q([P(r0, sd, 0, 2.2), P(r0, sd, 8.4, 2.2), P(r1, sd, 4.8, 5.2), P(r1, sd, 0, 5.2)], 'kamak') for sd in ALL]; pokriv(b, r1, 5.2, 'kamak')
        c = (ro(0) + ri(0)) / 2; rr = R_(14.2, 14.2, sx * c, sz * c); bord(b, rr, 0, 1.6, 'kamak', 1.0); kutia(l, R_(14, 14, sx * c, sz * c), 0, 2.4, 'kamak', 'kamak'); kutia(b, R_(5, 5, sx * c, sz * c), 0, 4.6, 'pavil', 'tamen')
# горната част: една тръба, две пана на страна
for q, NN, det in ((b, N4, True), (l, N4[::4], False)):
    for y0, y1 in zip(NN, NN[1:]):
        r0, r1 = R_(ro(y0), ro(y0)), R_(ro(y1), ro(y1))
        for sd in ALL:
            a, c = 2 * ro(y0), 2 * ro(y1); [q.q([P(r0, sd, a * u / 2, y0), P(r0, sd, a * (u + 1) / 2, y0), P(r1, sd, c * (u + 1) / 2, y1), P(r1, sd, c * u / 2, y1)], 'resh2') for u in (0, 1)]
            if det: greda(b, P(r0, sd, 0, y0), P(r1, sd, 0, y1), 0.8, 'greda'); greda(b, P(r0, sd, a / 2, y0), P(r1, sd, c / 2, y1), 0.45, 'greda'); greda(b, P(r1, sd, 0, y1), P(r1, sd, c, y1), 0.5, 'greda')
# дъгите между краката под първата площадка (наклонени с лицето)
for q, n in ((b, 22), (l, 8)):
    Th = [math.radians(8 + 164 * k / n) for k in range(n + 1)]
    for sd in ALL:
        def pt(th, e, off): x, y = (35.0 + e) * math.cos(th), 6.0 + (39.0 + e) * math.sin(th); z = ro(y) + off; d = {'+z': (x, z), '-z': (-x, -z), '+x': (z, -x), '-x': (-z, x)}[sd]; return (d[0], y, d[1])
        for k, (t0, t1) in enumerate(zip(Th, Th[1:])):
            u0, u1 = (k % 4) / 4, (k % 4 + 1) / 4
            for off in ((0.0, -3.0) if q is b else (0.0,)): q.q([pt(t0, 0, off), pt(t1, 0, off), pt(t1, 3.6, off), pt(t0, 3.6, off)], 'friz', u0, u1)
            if q is b: b.q([pt(t0, 0, 0), pt(t1, 0, 0), pt(t1, 0, -3), pt(t0, 0, -3)], 'greda', 0, 1, 0, 0.2); b.q([pt(t0, 3.6, 0), pt(t1, 3.6, 0), pt(t1, 3.6, -3), pt(t0, 3.6, -3)], 'greda', 0, 1, 0, 0.2)
        for off in ((0, -3.2) if q is b else (0,)):       # хоризонталната ферма под площадката
            m = 4 if q is b else 1; w = ri(50); r = R_(ro(50) + off, ro(50) + off); L = 2 * (ro(50) + off); [q.q([P(r, sd, L / 2 - w + 2 * w * i / m, 47.6), P(r, sd, L / 2 - w + 2 * w * (i + 1) / m, 47.6), P(r, sd, L / 2 - w + 2 * w * (i + 1) / m, 52.6), P(r, sd, L / 2 - w + 2 * w * i / m, 52.6)], 'resh3') for i in range(m)]
def ploshtadka(h, y0, y1, dupka, reps, og=1.4, kon=1.5):
    """Площадка: обърнат скосен балкон, под с отвор в средата, парапет."""
    for q in (b, l):
        r0, r1 = R_(h - kon, h - kon), R_(h, h); n = reps if q is b else max(1, reps // 2)
        for sd in ALL:
            for i in range(n): L0, L1 = 2 * (h - kon), 2 * h; q.q([P(r0, sd, L0 * i / n, y0), P(r0, sd, L0 * (i + 1) / n, y0), P(r1, sd, L1 * (i + 1) / n, y1), P(r1, sd, L1 * i / n, y1)], 'balkon')
        for y in (y1, y0 + 0.4):
            hh = h if y == y1 else h - kon
            for x0, x1, z0, z1 in ((-hh, hh, dupka, hh), (-hh, hh, -hh, -dupka), (dupka, hh, -dupka, dupka), (-hh, -dupka, -dupka, dupka)): q.q([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], 'pod')
    for sd in ALL:
        for i in range(reps): r = R_(h - 0.15, h - 0.15); L = 2 * h - 0.3; b.q([P(r, sd, L * i / reps, y1), P(r, sd, L * (i + 1) / reps, y1), P(r, sd, L * (i + 1) / reps, y1 + og), P(r, sd, L * i / reps, y1 + og)], 'ograda')
    prosto(b, R_(dupka, dupka), y1, y1 + og, 'ograda')
ploshtadka(36.6, 52.6, 57.6, 12.5, 5, 1.6, 1.4); ploshtadka(20.6, 111.2, 115.8, 4.2, 3, 1.6, 1.2)
for sx, sz in ((0, 1), (0, -1), (1, 0), (-1, 0)):      # павилионите на първата и втората площадка
    for q in (b, l): kutia(q, R_(12.5 if sx == 0 else 5.0, 5.0 if sx == 0 else 12.5, sx * 28.5, sz * 28.5), 57.6, 62.4, 'pavil', 'kapak')
    kutia(b, R_(5.2 if sx == 0 else 2.2, 2.2 if sx == 0 else 5.2, sx * 15.4, sz * 15.4), 115.8, 119.2, 'pavil', 'kapak')
bord(b, R_(18.2, 18.2), 119.6, 0.5, 'greda', 1.6)
[greda(b, (sx * 18, 115.8, sz * 18), (sx * 17.6, 119.8, sz * 17.6), 0.4, 'greda') for sx in (1, -1) for sz in (1, -1)]
# третата площадка, кабината, кулата-фенер и антената
def skos(q, h0, y0, h1, y1, cell):
    r0, r1 = R_(h0, h0), R_(h1, h1); [q.q([P(r0, sd, 0, y0), P(r0, sd, 2 * h0, y0), P(r1, sd, 2 * h1, y1), P(r1, sd, 0, y1)], cell) for sd in ALL]
for q in (b, l):
    skos(q, ro(271), 270.5, 8.4, 275.6, 'balkon'); kutia(q, R_(8.4, 8.4), 275.6, 279.6, 'kabina', 'pod'); skos(q, 6.4, 279.6, 5.6, 284.2, 'kabina'); pokriv(q, R_(5.6, 5.6), 284.2, 'kapak')
prosto(b, R_(8.2, 8.2), 279.6, 282.4, 'resh3'); bord(b, R_(8.4, 8.4), 279.3, 0.5, 'greda', 0.4, 0.3)
for sx in (1, -1):
    for sz in (1, -1): greda(b, (sx * 4.6, 284.2, sz * 4.6), (sx * 1.6, 293.0, sz * 1.6), 0.6, 'greda')
for q, n in ((b, 14), (l, 6)): konus(q, 2.6, 284.2, 2.5, 291.4, n, 'kabina', 0, 2); konus(q, 3.1, 291.4, 3.1, 292.2, n, 'kapak'); konus(q, 3.1, 292.2, 2.2, 295.0, n, 'kapak'); konus(q, 2.2, 295.0, 0.8, 297.0, n, 'kapak')
y = 297.0
for r0, h in ((0.75, 9), (0.5, 10), (0.3, 8), (0.14, 6)): konus(b, r0, y, r0 * 0.9, y + h, 6, 'greda'); y += h
konus(l, 0.8, 297, 0.1, 330, 3, 'greda')
for yy, r in ((299, 1.6), (302, 1.6), (305, 1.5), (309, 1.2), (313, 1.1), (317, 0.9)):
    for a in range(4): an = a * math.pi / 2; greda(b, (0, yy, 0), (r * math.cos(an), yy, r * math.sin(an)), 0.22, 'greda', kapaci=True)
kutia(b, R_(0.3, 0.3), 329.6, 330.2, 'avia', 'avia')
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((280, 120, 400), (0, 158, 0), 46, 700, 1300), 'cyala2': ((-420, 250, 250), (0, 150, 0), 48, 700, 1300), 'varh': ((34, 300, 46), (0, 284, 0), 34, 900, 1300), 'otdolu': ((70, 3, 118), (0, 105, 0), 22, 900, 1300), 'ploshtadki': ((95, 84, 110), (0, 78, 0), 34, 900, 1300), 'krak': ((95, 16, 110), (28, 30, 30), 34, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'ploshtadki'], ('eiffel', 330 / 1.914, 0.95 * 330 / 1.914, ['cyala', 'ploshtadki']), sila=1.25, zemya=(0.2, 0.2, 0.17))
