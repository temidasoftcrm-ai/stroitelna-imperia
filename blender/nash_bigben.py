# НАШИЯТ БИГ БЕН (11.12.2026) вместо assets/heavy/lm/bigben2.glb: 12 × 12 м, 96 м; четири циферблата Ø6,9 м с истински стрелки, камбанария, чугунен покрив със златото, фенерът.
#   ./uni.sh bigben
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('bigben', seed=96); b, l = B(), B(); PI = math.pi; r = R_(6, 6); rc = R_(6.9, 6.9)
for q in (b, l):
    d = q is b
    prosto(q, r, 0, 10.5, 'osnova'); pr(q, r, 0.9, 0, 0.9, 1.6, 'kap', None); pr(q, r, 0.9, 1.6, 0.1, 2.3, 'kap', None)
    prosto(q, r, 10.5, 51.5, 'stvol'); pr(q, r, 0.35, 10.2, 0.35, 11.2, 'friz', 6 if d else None); pr(q, r, .35, 11.2, 0, 11.5, 'kap', None)
    pr(q, r, 0, 50.4, 0.9, 52.4, 'friz', 6 if d else None); prosto(q, rc, 52.4, 65.2, 'ram'); pr(q, rc, 0.1, 65.2, 0.8, 66.4, 'friz', 6.9 if d else None); pokriv(q, R_(7.7, 7.7), 66.4, 'kap')
    rb = R_(6.1, 6.1); prosto(q, rb, 66.4, 73.2, 'kambana'); pr(q, rb, 0, 73, 0.9, 74.2, 'friz', 6 if d else None)
    # чугуненият покрив: вдлъбната пирамида, после фенерът, после горната пирамида
    H = [(7.0, 74.2), (5.3, 77.4), (4.0, 81.0), (3.1, 84.0)] if d else [(7.0, 74.2), (3.1, 84)]
    for (a0, y0), (a1, y1) in zip(H, H[1:]): pr(q, R_(a0, a0), 0, y0, a1 - a0, y1, 'pokriv', None, v=((y0 - 74.2) / 10, (y1 - 74.2) / 10))
    pr(q, R_(3.1, 3.1), 0, 83.8, 0.5, 84.4, 'zlato', None); pokriv(q, R_(3.6, 3.6), 84.4, 'chern'); prosto(q, R_(2.5, 2.5), 84.4, 87.6, 'feneri'); pr(q, R_(2.5, 2.5), 0, 87.4, 0.5, 88, 'zlato', None)
    H = [(3.0, 88), (2.0, 90), (0.9, 93)] if d else [(3.0, 88), (.9, 93)]
    for (a0, y0), (a1, y1) in zip(H, H[1:]): pr(q, R_(a0, a0), 0, y0, a1 - a0, y1, 'pokriv', None, v=(0, .5))
    konus(q, 1.27, 93, 0, 95.2, 4, 'zlato', PI / 4, 4)
    # ъгловите осмостенни кули
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (sx * 6, sz * 6); n = 8 if d else 4; konus(q, 1.25, 0, 1.25, 52, n, 'kula', PI / n, n, c); c = (sx * 6.9, sz * 6.9); d and konus(b, .3, 49.6, 1.25, 52, 8, 'kap', PI / 8, 8, c); konus(q, 1.25, 52, 1.3, 66.8, n, 'kula', PI / n, n, c, (0, .4)); konus(q, 1.0, 66.8, 1.0, 69.4, n, 'kap', PI / n, n, c); konus(q, 1.25, 69.4, 0, 73.6, n, 'pokriv', PI / n, n, c, (0, .5))
            if d: konus(b, 0.16, 73.2, 0.05, 75, 4, 'zlato', 0, 1, c); kutia(b, R_(1.7, 1.7, sx * 6, sz * 6), 0, 2.2, 'kap', 'kap')
    for sd in ALL: oko(q, rc, sd, 6.9, 58.8, 3.75, 28 if d else 12, 'chas', 0.12, 'zlato' if d else None, 0.4)
for sd in ALL:
    # стрелките, 10:09
    for L, ug, w_ in ((2.1, math.radians(304), 0.42), (3.05, math.radians(54), 0.26)): b.q((lambda t: t)([P(rc, sd, 6.9 + x, 58.8 + y, .24) for x, y in ((lambda s, c: [(-.5 * s - w_ * c / 2, -.5 * c + w_ * s / 2), (-.5 * s + w_ * c / 2, -.5 * c - w_ * s / 2), (L * s + w_ * c / 5, L * c - w_ * s / 5), (L * s - w_ * c / 5, L * c + w_ * s / 5)])(math.sin(ug), math.cos(ug)))]), 'strelka')
    for a in (2.6, 6, 9.4): pass
    for k in range(1, 3): rebro(b, r, sd, 4 * k - .35, 4 * k + .35, 11.3, 50.4, 0.35, 'kyrt')
    for y in (20.75, 31, 41.25): rebro(b, r, sd, 1.2, 10.8, y - .25, y + .35, 0.42, 'kap', 'kap')
    # балконът под камбанарията, зъбци и фронтончета
    for k in range(7): a = 1.6 + k * 2.03; rebro(b, R_(7.7, 7.7), sd, a - .45 + .2, a + .65, 66.4, 67.8, 0.02, 'kap', 'kap')
    for k in range(8): a = k * 12.2 / 7; rebro(b, R_(6.1, 6.1), sd, max(0, a - .3), min(12.2, a + .3), 66.4, 73, 0.4, 'kyrt', 'kap')
    # капандурите на двата реда
    for y, xs, o, s in ((75.4, (-3.2, 0, 3.2), 6.35, 1.0), (79.2, (-1.6, 1.6), 4.6, .75)):
        for x in xs:
            R_d = R_(o + .1, o + .1); a = o + .1 + x; e = lambda u, v, t: P(R_d, sd, a + u, v, t); b.q([e(-.75 * s, y, 0), e(.75 * s, y, 0), e(.75 * s, y + 1.7 * s, 0), e(-.75 * s, y + 1.7 * s, 0)], 'feneri', 0, .25); b.t([e(-.95 * s, y + 1.7 * s, .1), e(.95 * s, y + 1.7 * s, .1), e(0, y + 3.1 * s, .1)], 'zlato')
            b.q([e(.95 * s, y + 1.7 * s, .1), e(.95 * s, y + 1.7 * s, -1.6), e(0, y + 3.1 * s, -1.6), e(0, y + 3.1 * s, .1)], 'chern'); b.q([e(-.95 * s, y + 1.7 * s, -1.6), e(-.95 * s, y + 1.7 * s, .1), e(0, y + 3.1 * s, .1), e(0, y + 3.1 * s, -1.6)], 'chern'); b.q([e(.75 * s, y, 0), e(.75 * s, y, -1.6), e(.75 * s, y + 1.7 * s, -1.6), e(.75 * s, y + 1.7 * s, 0)], 'chern'); b.q([e(-.75 * s, y, -1.6), e(-.75 * s, y, 0), e(-.75 * s, y + 1.7 * s, 0), e(-.75 * s, y + 1.7 * s, -1.6)], 'chern')
for sx in (-1, 1):
    for sz in (-1, 1): pinakyl(b, (sx * 2.9, sz * 2.9), .22, 84.4, 87.2, 89.4, 'zlato'); [greda(b, (sx * a0, y0, sz * a0), (sx * a1, y1, sz * a1), .28, 'zlato') for a0, y0, a1, y1 in ((7, 74.2, 5.3, 77.4), (5.3, 77.4, 4, 81), (4, 81, 3.1, 84), (3, 88, 2, 90), (2, 90, .9, 93))]
konus(b, .5, 94.4, .5, 95.2, 8, 'zlato'); konus(b, .5, 95.2, 0, 95.6, 8, 'zlato'); greda(b, (0, 95.4, 0), (0, 98, 0), .16, 'zlato'); [greda(b, *p, .12, 'zlato', kapaci=True) for p in (((-.6, 96.9, 0), (.6, 96.9, 0)), ((0, 96.9, -.6), (0, 96.9, .6)))]
# площадката с оградата
for q in (b, l):
    prosto(q, R_(13, 13), 0, .3, 'kap'); pokriv(q, R_(13, 13), .3, 'ploch', 6.5 if q is b else None)
    for sx in (-1, 1):
        for sz in (-1, 1): kutia(q, R_(2, 2, sx * 10.4, sz * 10.4), .3, .6, 'kap', 'treva')
for sd in ALL:
    for k in range(14):
        if sd != '+z' or k not in (6, 7): a = 1 + k * 24 / 13; p = P(R_(13, 13), sd, a, .3, -.4); greda(b, p, (p[0], 1.9, p[2]), .14, 'chern', kapaci=True)
    for y in (.8, 1.6): greda(b, P(R_(13, 13), sd, .9, y, -.4), P(R_(13, 13), sd, 25.1, y, -.4), .09, 'chern') if sd != '+z' else [greda(b, P(R_(13, 13), sd, u, y, -.4), P(R_(13, 13), sd, v, y, -.4), .09, 'chern') for u, v in ((.9, 10.3), (15.7, 25.1))]
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((58, 34, 118), (0, 48, 0), 40, 700, 1300), 'otdolu': ((14, 2.2, 30), (0, 50, 0), 19, 700, 1300), 'chasovnik': ((14, 62, 34), (0, 60, 4), 44, 900, 1300), 'varh': ((20, 92, 32), (0, 82, 0), 44, 900, 1300), 'osnova': ((18, 7, 30), (0, 9, 0), 30, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'chasovnik'], ('bigben2', 96 / 539.9, 6.3 * 96 / 539.9, ['cyala']), sila=1.15, nebe=0.8)
