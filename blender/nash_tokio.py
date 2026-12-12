# НАШАТА ТОКИЙСКА КУЛА (11.12.2026) вместо assets/heavy/lm/tokyotower.glb: 333 м, основа 80 м, главна площадка 141–153 м, горна 243–254 м, сградата между краката; истински греди + прозрачна решетка (двустранно, alphaTest 0,4).
#   ./uni.sh tokio
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('tokio', alfa=True, dvustr=True, seed=1958, grub=.55, metal=.05); b, l = B(), B(); PI = math.pi
def ip(L, y): return next((a[1] + (c[1] - a[1]) * (y - a[0]) / (c[0] - a[0]) for a, c in zip(L, L[1:]) if y <= c[0]), L[-1][1])
RO = [(0, 40), (15, 34.2), (30, 29.2), (50, 23.6), (75, 18.2), (100, 14.4), (125, 11.7), (150, 9.6), (180, 7.5), (223, 5.2), (245, 4.2)]; RI = [(0, 30.5), (15, 25.6), (30, 21), (50, 15.4), (75, 9.6), (100, 4.6), (118, 1.2)]; ro, ri = (lambda y: ip(RO, y)), (lambda y: ip(RI, y))
def krak(q, Y, w, sx, sz, det):
    ug = lambda y: [(sx * ro(y), y, sz * ro(y)), (sx * ri(y), y, sz * ro(y)), (sx * ri(y), y, sz * ri(y)), (sx * ro(y), y, sz * ri(y))]
    for y0, y1 in zip(Y, Y[1:]):
        A_, C = ug(y0), ug(y1); w_ = w * (1 - .45 * y0 / 118)
        for i in range(4): j = (i + 1) % 4; q.q([A_[i], A_[j], C[j], C[i]], 'resh_o'); det and (greda(b, A_[i], C[i], w_, 'greda_o'), greda(b, C[i], C[j], w_ * .6, 'greda_o'), i < 2 and [greda(b, A_[i], C[j], w_ * .4, 'greda_o'), greda(b, A_[j], C[i], w_ * .4, 'greda_o')])
N = [2.5, 14, 26, 38, 50, 62, 74, 86, 97, 108, 118]
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c; g = lambda h: R_(h, h)
    for sx in (1, -1):
        for sz in (1, -1): krak(q, F(N, N[::5]), 1.7, sx, sz, d); kutia(q, R_(6.6, 6.6, sx * 35.2, sz * 35.2), 0, 2.6, 'beton', 'beton')
    for y0, h in ((35, 5.2), (59, 4.4), (83, 3.6), (105, 3.0)):      # хоризонталните ферми между краката
        r0, r1 = g(ro(y0)), g(ro(y0 + h)); a0, a1 = ro(y0) - ri(y0), ro(y0 + h) - ri(y0 + h); n = F(max(1, round(2 * ri(y0) / (h * 3.2))), 1)
        for sd in ALL:
            L0, L1 = 2 * ri(y0), 2 * ri(y0 + h); [q.q([P(r0, sd, a0 + L0 * i / n, y0), P(r0, sd, a0 + L0 * (i + 1) / n, y0), P(r1, sd, a1 + L1 * (i + 1) / n, y0 + h), P(r1, sd, a1 + L1 * i / n, y0 + h)], 'ferma') for i in range(n)]
            if d: [greda(b, P(r, sd, a, yy), P(r, sd, a + L, yy), .7, 'greda_o') for r, a, L, yy in ((r0, a0, L0, y0), (r1, a1, L1, y0 + h))]
    for sd in ALL:      # дъгите между краката под първата ферма
        n = F(10, 4); pt = lambda k, o: (lambda t: (lambda y: P(g(ro(y)), sd, ro(y) + (ri(y) - .3) * math.cos(t) * -1, y))(17 + (18 - o) * math.sin(t)))(PI * k / n)
        for k in range(n): q.q([pt(k, 2.6), pt(k + 1, 2.6), pt(k + 1, 0), pt(k, 0)], 'ferma', 0, .5)
    # ---- стволът: полета с цвят по височина
    S1 = [118, 129.5, 141.5]; S2 = [153, 163, 173, 183, 193, 203, 213, 223, 233, 243]; cv = lambda y: '_b' if 178 < y < 206 or y > 230 else '_o'
    for Y in (F(S1, S1[::2]), F(S2, S2[::3])):
        for y0, y1 in zip(Y, Y[1:]):
            r0, r1, e = g(ro(y0)), g(ro(y1)), cv((y0 + y1) / 2); prosto_ = [q.q([P(r0, sd, 0, y0), P(r0, sd, 2 * ro(y0), y0), P(r1, sd, 2 * ro(y1), y1), P(r1, sd, 0, y1)], ('resh' if d else 'tqlo') + e) for sd in ALL]
            if d: w = 1.15 - .35 * (y0 - 118) / 125; [(greda(b, P(r0, sd, 0, y0), P(r1, sd, 0, y1), w, 'greda' + e), greda(b, P(r1, sd, 0, y1), P(r1, sd, 2 * ro(y1), y1), w * .6, 'greda' + e), greda(b, P(r0, sd, 0, y0), P(r1, sd, 2 * ro(y1), y1), w * .42, 'greda' + e), greda(b, P(r0, sd, 2 * ro(y0), y0), P(r1, sd, 0, y1), w * .42, 'greda' + e)) for sd in ALL]
    prosto(q, g(3.4), 20, 141, 'asansyor') if not d else [prosto(b, g(3.4), y, y + 20.2, 'asansyor') for y in (20, 40.2, 60.4, 80.6, 100.8, 121)]; prosto(q, g(2.0), 153, 243, 'asansyor') if not d else [prosto(b, g(2.0), y, y + 15, 'asansyor') for y in range(153, 243, 15)]
    # ---- главната площадка (два етажа, скосена отдолу)
    h0, h1 = 10.6, 14.2; [q.q([P(g(h0), sd, 0, 139), P(g(h0), sd, 2 * h0, 139), P(g(h1), sd, 2 * h1, 142.5), P(g(h1), sd, 0, 142.5)], 'byalo') for sd in ALL]; pokriv(q, g(h0), 139, 'pod', dolu=True)
    for sd in ALL: n = F(3, 1); [q.q([P(g(h1), sd, 2 * h1 * i / n, 142.5), P(g(h1), sd, 2 * h1 * (i + 1) / n, 142.5), P(g(h1), sd, 2 * h1 * (i + 1) / n, 151.5), P(g(h1), sd, 2 * h1 * i / n, 151.5)], 'paluba') for i in range(n)]
    pr(q, g(h1), 0, 151.3, .5, 151.6, 'byalo'); pr(q, g(h1), .5, 151.6, .5, 152.4, 'byalo'); pokriv(q, g(h1 + .5), 152.4, 'pod', F(10, None)); kutia(q, g(11), 152.4, 155.2, 'byalo', 'pod')
    if d: pr(b, g(h1), .3, 152.4, .3, 153.8, 'ograda', 7); [kutia(b, R_(1.2, .9, sx * 12.4, sz * 12.4), 152.4, 154, 'klima', 'klima') for sx in (-1, 1) for sz in (-1, 1)]; pr(b, g(h1), .02, 146.6, .25, 146.7, 'byalo'); pr(b, g(h1), .25, 146.7, .25, 147.2, 'byalo'); pr(b, g(h1), .25, 147.2, .02, 147.3, 'byalo')
    # ---- горната площадка (кръгла) и преходът
    n = F(20, 8); vyrt(q, (0, 0), [(3.6, 240.5), (6.6, 244)], n, 'byalo', 4); vyrt(q, (0, 0), [(6.6, 244), (6.6, 251.5)], n, 'kragla', F(2, 1)); vyrt(q, (0, 0), [(6.6, 251.5), (6.9, 251.8), (6.9, 252.4), (4.6, 252.5), (4.4, 256), (2.4, 258.5)], n, 'byalo', 4)
    if d: vyrt(b, (0, 0), [(6.8, 252.4), (6.8, 253.6)], 20, 'ograda', 2)
    # ---- антената
    An = [(258, 272, 2.0, 1.9, 'antena_o'), (272, 290, 1.9, 1.7, 'antena_b'), (290, 305, 1.35, 1.2, 'antena_b'), (305, 319, .85, .7, 'antena_o'), (319, 329, .42, .3, 'antena_o'), (329, 333, .16, .05, 'antena_o')]
    for y0, y1, r0, r1, e in (An if d else An[:4]): konus(q, r0, y0, r1, y1 if d or y0 < 305 else 333, F(8, 4), e, PI / 4, F(2, 1)); d and konus(b, r0 * 1.35, y1 - .5, r0 * 1.35, y1, 8, 'byalo' if e[-1] == 'b' else 'oranzh'); d and (konus(b, r1, y1 - .5, r0 * 1.35, y1 - .5, 8, 'byalo'), konus(b, r0 * 1.35, y1, .01, y1 + .01, 8, 'byalo'))
    # ---- сградата между краката
    r = g(22.5); st = lambda r, y0, y1, vis: [[q.q([P(r, sd, L * i / n, y0), P(r, sd, L * (i + 1) / n, y0), P(r, sd, L * (i + 1) / n, y1), P(r, sd, L * i / n, y1)], 'stan', 0, 1, 0, vis) for i in range(n)] for sd in ALL for L in (strana(r, sd)[3],) for n in (F(max(1, round(L / 24)), 1),)]; st(r, 0, 16.5, 1); pr(q, r, 0, 16.3, .5, 16.6, 'beton'); pr(q, r, .5, 16.6, .5, 17.6, 'byalo'); pr(q, r, .5, 17.6, -.2, 17.65, 'byalo'); pokriv(q, r, 16.9, 'pokriv', F(11, None)); kutia(q, R_(9, 7), 16.9, 20.8, 'byalo', 'pokriv')
    kutia(q, (-9, 9, 22.5, 28.5), 4.6, 5.4, 'oranzh', 'byalo', dolu='byalo'); q.q([(-9, 0, 22.7), (9, 0, 22.7), (9, 4.6, 22.7), (-9, 4.6, 22.7)], 'vhod'); d and [konus(b, .22, 0, .22, 4.6, 6, 'byalo', 0, 1, (x, 28)) for x in (-8.5, 8.5)]
    if d: [kutia(b, R_(1.4, 1, x, z), 16.9, 18.6, 'klima', 'klima') for x, z in ((-16, 14), (-12, 14), (15, -13), (15, -9), (-17, -12), (13, 16))]
    r = R_(50, 50); prosto(q, r, -.3, 0, 'beton'); pokriv(q, r, .02, 'ploch', F(12.5, None))
    for sx in (1, -1):
        for sz in (1, -1): S_ = lambda s, a, c: tuple(sorted((s * a, s * c))); kutia(q, (*S_(sx, 11, 27), *S_(sz, 43.5, 48.5)), .02, .6, 'beton', 'treva'); kutia(q, (*S_(sx, 43.5, 48.5), *S_(sz, 8, 27)), .02, .6, 'beton', 'treva')
for sx in (1, -1):
    for sz in (1, -1):
        for a in (13, 18.5, 24.5): h = random.uniform(5.5, 8); dyrvo(b, sx * a, sz * 46, h, .5); dyrvo(b, sx * 46, sz * a, random.uniform(5.5, 8), .5)
        kutia(b, R_(.4, .4, sx * 14, sz * 14), 152.4, 153, 'avia', 'avia') if False else None
konus(b, .3, 332.6, .3, 333.2, 5, 'avia'); [konus(b, .35, 251.9, .35, 252.8, 5, 'avia', 0, 1, (7.0 * math.cos(k * PI / 2), 7.0 * math.sin(k * PI / 2))) for k in range(4)]
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((260, 110, 380), (0, 160, 0), 46, 700, 1300), 'gore': ((46, 262, 62), (0, 262, 0), 26, 900, 1300), 'paluba': ((48, 166, 62), (0, 146, 0), 36, 900, 1300), 'osnova': ((72, 22, 118), (0, 46, 0), 32, 900, 1300), 'otdolu': ((58, 3, 84), (0, 92, 0), 20, 900, 1300), 'vhod': ((-14, 6, 82), (2, 20, 10), 30, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'osnova'], ('tokyotower', 1, 0, ['cyala', 'osnova']), sila=1.2, zemya=(.2, .2, .18))
