# НАШАТА CN TOWER (11.12.2026) вместо assets/heavy/lm/cntower.glb: 553 м, Y-образна основа (три крила), главната шайба 335–365 м, SkyPod 447 м, антена до върха; входът към +Z.
#   ./uni.sh cntower
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('cntower', seed=1976, grub=.7); b, l = B(), B(); PI = math.pi
def ip(L, y): return next((a[1] + (c[1] - a[1]) * (y - a[0]) / (c[0] - a[0]) for a, c in zip(L, L[1:]) if y <= c[0]), L[-1][1])
RK = [(0, 31), (20, 26.5), (50, 21.5), (100, 16.4), (150, 12.9), (200, 10.4), (250, 8.6), (300, 7.4), (330, 6.9)]      # докъде стига крилото
WK = [(0, 4.6), (100, 4.0), (250, 3.4), (330, 3.2)]; RC = 6.4
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c; Y = F([0, 20, 50, 100, 150, 200, 250, 300, 330], [0, 100, 330])
    for k in range(3):      # трите крила: стени, заоблен край
        a = PI / 2 + 2 * PI * k / 3; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); pt = lambda r, s, y: (u[0] * r + v[0] * s, y, u[1] * r + v[1] * s)
        for y0, y1 in zip(Y, Y[1:]):
            r0, r1, w0, w1 = ip(RK, y0), ip(RK, y1), ip(WK, y0), ip(WK, y1)
            for s in (-1, 1): p = [pt(RC * .5, s * w0, y0), pt(r0, s * w0, y0), pt(r1, s * w1, y1), pt(RC * .5, s * w1, y1)]; q.q(p if s < 0 else [p[1], p[0], p[3], p[2]], 'krilo', 0, 1, y0 / 330, y1 / 330)
            n = F(6, 3)
            for j in range(n): t0, t1 = -PI / 2 + PI * j / n, -PI / 2 + PI * (j + 1) / n; e = lambda r, w, t, y: pt(r + w * math.cos(t), w * math.sin(t), y); q.q([e(r0, w0, t0, y0), e(r0, w0, t1, y0), e(r1, w1, t1, y1), e(r1, w1, t0, y1)], 'beton', j / n, (j + 1) / n, y0 / 330, y1 / 330)
    konus(q, RC, 0, RC * .9, 335, 6, 'beton', PI / 6, 3)      # шестоъгълното ядро
    for k in range(3): a = PI / 2 + PI / 3 + 2 * PI * k / 3; c = (RC * .98 * math.cos(a), RC * .98 * math.sin(a)); q.q([(c[0] + 1.6 * math.sin(a) + .3 * math.cos(a), 6, c[1] - 1.6 * math.cos(a) + .3 * math.sin(a)), (c[0] - 1.6 * math.sin(a) + .3 * math.cos(a), 6, c[1] + 1.6 * math.cos(a) + .3 * math.sin(a)), (c[0] - 1.6 * math.sin(a) + .3 * math.cos(a), 340, c[1] + 1.6 * math.cos(a) + .3 * math.sin(a)), (c[0] + 1.6 * math.sin(a) + .3 * math.cos(a), 340, c[1] - 1.6 * math.cos(a) + .3 * math.sin(a))], 'asans')
    # главната шайба
    n = F(36, 12); c = (0, 0)
    vyrt(q, c, [(6.8, 326), (12, 331), (17.5, 335.5), (20.5, 338.5)], n, 'dyno', 6); vyrt(q, c, [(20.5, 338.5), (21.6, 341), (21.6, 349)], n, 'shayba', F(9, 3), v=(0, 1)); vyrt(q, c, [(21.6, 349), (20.6, 350.4), (20.6, 351)], n, 'kupol', 6)
    vyrt(q, c, [(20.6, 351), (22.3, 352.2), (22.3, 356.3)], n, 'resto', F(9, 3)); vyrt(q, c, [(22.3, 356.3), (21.2, 357.2), (16, 358.4)], n, 'kupol', 6)
    vyrt(q, c, [(16, 358.4), (16.2, 359.2), (24.5, 360.2), (24.5, 364.4), (16.5, 365.3)], n, 'halo', F(12, 4)); vyrt(q, c, [(16.5, 365.3), (11, 368.5), (6.2, 370)], n, 'kupol', 6)
    konus(q, 5.6, 368, 4.9, 444, F(12, 6), 'beton', 0, 2); vyrt(q, c, [(4.9, 443), (8.2, 445), (9.4, 447.5), (9.4, 451.5), (7.4, 454), (3.6, 456)], F(20, 8), 'sky', F(5, 2))
    yy = 456; L_ = [(3.4, 470, 'antena'), (3.0, 488, 'antena'), (2.5, 506, 'antena'), (1.9, 520, 'antena_b'), (1.5, 530, 'antena'), (1.1, 540, 'antena_b'), (.7, 547, 'antena'), (.35, 553.3, 'antena_b')]
    r0 = 3.5
    for r1, y1, e in (L_ if d else L_[::3] + [L_[-1]]): konus(q, r0, yy, r1, y1, F(8, 4), e, 0, 2); d and konus(b, r1 * 1.25, y1 - .6, r1 * 1.25, y1, 8, e); yy, r0 = y1, r1
    # основата: павилионът, стъклените входове, площадът
    for k in range(3): a = PI / 2 + 2 * PI * k / 3; c = (32 * math.cos(a), 32 * math.sin(a)); kutia(q, R_(7, 7, *c), 0, 6, 'osnova', 'pokriv') if k else None
    r = (-22, 22, 22, 46); kutia(q, r, 0, 9.5, 'osnova', 'pokriv'); pr(q, r, 0, 9.5, .6, 10.2, 'kap'); q.q([(-14, 0, 46.2), (14, 0, 46.2), (14, 8.5, 46.2), (-14, 8.5, 46.2)], 'stuklo')
    vyrt(q, (0, 0), [(36, 0), (36, 3.5), (34, 3.6)], F(24, 10), 'osnova', 6); vyrt(q, (0, 0), [(34, 3.6), (RC + 1, 3.65)], F(24, 10), 'pokriv', 6)
    r = R_(70, 70); prosto(q, r, -.2, 0, 'kap'); pokriv(q, r, .02, 'ploch', F(14, None))
    for s in (-1, 1): kutia(q, (*sorted((s * 40, s * 66)), -66, -40), .02, .5, 'kap', 'treva'); kutia(q, (*sorted((s * 40, s * 66)), 48, 66), .02, .5, 'kap', 'treva')
for s in (-1, 1):
    for x in (44, 52, 60):
        for z in (-60, -50, -45, 54, 60): dyrvo(b, s * x + random.uniform(-1.5, 1.5), z + random.uniform(-1.5, 1.5), random.uniform(7, 10), .5)
for k in range(3): a = PI / 2 + PI / 3 + 2 * PI * k / 3; [konus(b, .5, y, .5, y + 1, 5, 'avia', 0, 1, (21.8 * math.cos(a + o), 21.8 * math.sin(a + o))) for y in (349.2,) for o in (0, PI / 3)]
konus(b, .45, 553.0, .45, 553.9, 5, 'avia')
o0, o1 = kraj(b, l, 38)
if '--render' in ARGV:
    V = {'cyala': ((420, 180, 600), (0, 270, 0), 44, 700, 1300), 'shayba': ((62, 372, 94), (0, 350, 0), 40, 900, 1300), 'sky': ((26, 470, 40), (0, 462, 0), 34, 900, 1300), 'osnova': ((92, 30, 150), (0, 54, 0), 34, 900, 1300), 'otdolu': ((34, 2, -36), (0, 160, 0), 26, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'shayba'], ('cntower', 553.3 / 404.9, 0, ['cyala']), sila=1.2)
