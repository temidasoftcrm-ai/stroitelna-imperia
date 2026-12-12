# НАШАТА БРАНДЕНБУРГСКА ВРАТА (11.12.2026) вместо assets/heavy/lm/brandenburg3.glb: 62,5 м с павилионите, 26 м висока, 12 дорийски колони, 5 прохода, квадригата с лице към +Z.
#   ./uni.sh vrata
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('vrata', seed=1791); b, l = B(), B(); PI = math.pi; G0, YK, YA = .6, 14.2, 17.1
X = [-15.3, -9.5 - .05, -3.65, 3.65, 9.55, 15.3]; Zk = 4.55
def dor(q, c, y0, y1, r, n=16):      # дорийска колона с база
    if q is b: kutia(b, R_(r * 1.32, r * 1.32, *c), y0, y0 + .3 * r, 'bazi', 'bazi'); konus(b, r * 1.25, y0 + .3 * r, r * 1.02, y0 + .75 * r, n, 'bazi', 0, 1, c); ym = y0 + (y1 - y0) * .4; yk = y1 - r * 1.05; konus(b, r, y0 + .75 * r, r * .97, ym, n, 'kolona', 0, 2, c, (0, .4)); konus(b, r * .97, ym, r * .81, yk, n, 'kolona', 0, 2, c, (.4, 1)); konus(b, r * .81, yk, r * 1.2, yk + r * .55, n, 'kapitel', 0, 2, c); kutia(b, R_(r * 1.28, r * 1.28, *c), yk + r * .55, y1, 'kap', 'kap', dolu='kap')
    else: konus(l, r, y0, r * .84, y1, 6, 'kolona', 0, 2, c)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # ---- проходите: стени между предната и задната колона
    for x in X:
        for s in (-1, 1): dor(q, (x, s * Zk), G0, YK, .92)
        r = (x - .62, x + .62, -3.7, 3.7); prosto(q, r, G0, YK, 'prohod', ('+x', '-x')); prosto(q, r, G0, YK, 'steni', ('+z', '-z'))
    e = (-16.6, 16.6, -5.75, 5.75); pokriv(q, e, YK, 'tavan', F(4, None), dolu=True); pr(q, e, 0, YK, 0, YA - .5, 'antab', F(11, None)); pr(q, e, 0, YA - .5, 1.05, YA, 'frizk', F(6, None)); pr(q, e, 1.05, YA, 1.05, YA + .4, 'kap'); pr(q, e, 1.05, YA + .4, -1, YA + .55, 'pokriv', F(5, None)); d and pr(b, e, .0, YK + 1.35, .18, YK + 1.4, 'kap'); d and pr(b, e, .18, YK + 1.4, .18, YK + 1.6, 'kap')
    # ---- атиката: релефът в средата, стъпалата към квадригата
    a = (-14.6, 14.6, -4.6, 4.6); pr(q, a, 0, YA + .4, 0, YA + 2.6, 'metopi', F(7.3, None)); pr(q, a, 0, YA + 2.6, .45, YA + 2.8, 'kap'); pr(q, a, .45, YA + 2.8, .45, YA + 3.0, 'kap'); pr(q, a, .45, YA + 3.0, -1.4, YA + 3.7, 'pokriv', F(5, None)); pokriv(q, (a[0] + 1.4, a[1] - 1.4, a[2] + 1.4, a[3] - 1.4), YA + 3.7, 'pokriv', F(5, None))
    c_ = (-6.2, 6.2, -5.2, 5.2); kutia(q, c_, YA + .4, YA + 3.1, 'zid', 'kap'); [q.q([P(c_, sd, .3, YA + .7, .08), P(c_, sd, 12.1, YA + .7, .08), P(c_, sd, 12.1, YA + 2.95, .08), P(c_, sd, .3, YA + 2.95, .08)], 'atika') for sd in ('+z', '-z')]; pr(q, c_, 0, YA + 3.0, .5, YA + 3.25, 'kap'); pr(q, c_, .5, YA + 3.25, .5, YA + 3.5, 'kap'); pokriv(q, (-6.7, 6.7, -5.7, 5.7), YA + 3.5, 'kap'); g = (-4.1, 4.1, -3.4, 3.8); kutia(q, g, YA + 3.5, YA + 4.5, 'zid', 'kap'); YQ = YA + 4.5
    # ---- квадригата
    for k, x in enumerate((-2.7, -.95, .95, 2.7)): kon3(q, (x, 1.9), YQ, 2.9, 'med', F(8, 4), k, d)
    if d:
        trba(b, [(-3.3, YQ + 1.65, 2.5), (3.3, YQ + 1.65, 2.5)], .06, 5, 'med'); trba(b, [(0, YQ + .9, -1.2), (0, YQ + 1.5, 2.5)], .07, 5, 'med'); vyrt(b, (0, -1.5), [(.95, YQ + .75), (1.05, YQ + 1.9), (.92, YQ + 1.95), (.85, YQ + .95), (0, YQ + .95)], 12, 'med', 2)
        for s in (-1, 1):      # колелата
            c = (s * 1.25, YQ + .75, -1.6); K_ = [(c[0], c[1] + .72 * math.sin(2 * PI * k / 12), c[2] + .72 * math.cos(2 * PI * k / 12)) for k in range(13)]; [trba(b, [m, n_], .08, 4, 'med', kap=False) for m, n_ in zip(K_, K_[1:])]; [trba(b, [c, K_[k]], .05, 3, 'med', kap=False) for k in range(0, 12, 2)]
            trba(b, [(s * .3, YQ + 2.2, -1.3), (s * 1.6, YQ + 1.95, 2.2)], .025, 3, 'med', kap=False)
    figura(q, (0, -1.6), YQ + .9, 3.5, 'med', F(10, 5), 0, False, (.16, .16))
    xs, zs = .98, -1.4; trba(q, [(xs, YQ + 1.1, zs), (xs, YQ + 5.6, zs)], .05, F(5, 3), 'med')      # жезълът: венец, кръст, орел
    if d:
        K_ = [(xs + .48 * math.cos(2 * PI * k / 12), YQ + 5.2 + .48 * math.sin(2 * PI * k / 12), zs) for k in range(13)]; [trba(b, [m, n_], .09, 4, 'zlato', kap=False) for m, n_ in zip(K_, K_[1:])]; [greda(b, (xs + p[0] * .3, YQ + 5.2 + p[1] * .3, zs), (xs - p[0] * .3, YQ + 5.2 - p[1] * .3, zs), .14, 'zheleyzo', kapaci=True) for p in ((1, 0), (0, 1))]
        kupol(b, (xs, zs), .16, YQ + 5.7, .5, 6, 'zlato', 1, SFERA[::2]); plo = lambda L, ce, t=.05: (lambda A_, C: (b.q(A_, ce), b.q(C[::-1], ce)))([(x, y, z + t) for x, y, z in L], [(x, y, z - t) for x, y, z in L]); fl = lambda L, s: L if s > 0 else L[::-1]; [plo(fl([(xs, YQ + 5.75, zs), (xs + s * .3, YQ + 5.65, zs), (xs + s * .85, YQ + 6.5, zs - .1), (xs, YQ + 6.15, zs)], s), 'zlato') for s in (-1, 1)]; [plo(fl([(s * .25, YQ + 2.6, -1.95), (s * 1.05, YQ + 2.9, -2.35), (s * 1.75, YQ + 5.0, -2.5), (s * .25, YQ + 3.9, -2.0)], s), 'med', .06) for s in (-1, 1)]
    # ---- страничните павилиони: малки храмове с дорийска колонада
    for s in (-1, 1):
        S_ = lambda a, c: tuple(sorted((s * a, s * c))); out, inn = ('+x', '-x') if s > 0 else ('-x', '+x')
        r = (*S_(22.6, 27.6), -7.2, 13.2); H = 8.0; kutia(q, r, G0, H, 'steni', 'tavan', ('+z', '-z', inn, out)); stena(q, r, inn, G0, H, 'nisha', 1, 1, 5.1, H - G0, .06, False); stena(q, r, out, G0, H, 'nisha', 1, 1, 5.1, H - G0, .06, False); q.q([P(r, '+z', .9, G0, .08), P(r, '+z', 4.1, G0, .08), P(r, '+z', 4.1, 5.9, .08), P(r, '+z', .9, 5.9, .08)], 'vrat')
        E2 = (*S_(20.4, 29.8), -9.6, 15.6)
        for z in [-8.7 + k * 3.35 for k in range(8)]: [dor(q, (s * x, z), G0, H, .52, 12) for x in ((21.3, 28.9) if d or True else (21.3,))]
        for z in (-8.7, 14.7): dor(q, (s * 25.1, z), G0, H, .52, 12)
        pokriv(q, E2, H, 'tavan', F(4, None), dolu=True); pr(q, E2, 0, H, 0, H + 1.5, 'antab', F(7, None)); pr(q, E2, 0, H + 1.5, .6, H + 1.8, 'frizk', F(5, None)); pr(q, E2, .6, H + 1.8, .6, H + 2.05, 'kap'); dvuskat(q, (E2[0] - .6, E2[1] + .6, E2[2] - .6, E2[3] + .6), H + 2.05, H + 4.1, 'z', 'pokriv', F(5, 40), 'fronton')
        d and [greda(b, (s * 25.1 + t * 5.3, H + 2.15, z), (s * 25.1, H + 4.2, z), .35, 'kap') for t in (-1, 1) for z in (-10.3, 16.3)]
        kutia(q, (*S_(16.2, 20.4), -3.2, 3.2), G0, 9.6, 'steni', 'pokriv'); [q.q([P((*S_(16.2, 20.4), -3.2, 3.2), sd, .6, G0, .06), P((*S_(16.2, 20.4), -3.2, 3.2), sd, 3.6, G0, .06), P((*S_(16.2, 20.4), -3.2, 3.2), sd, 3.6, 6, .06), P((*S_(16.2, 20.4), -3.2, 3.2), sd, .6, 6, .06)], 'vrat') for sd in ('+z', '-z')]; pr(q, (*S_(16.2, 20.4), -3.2, 3.2), 0, 8.9, .35, 9.6, 'frizk', None, ('+z', '-z'))
    # ---- площадът
    r = (-38, 38, -22, 28); prosto(q, r, 0, .25, 'kap'); pokriv(q, r, .25, 'ploch', F(8, None)); kutia(q, (-31, 31, -11, 17.4), .25, .42, 'kap', 'red'); kutia(q, (-17.4, 17.4, -6.6, 6.6), .42, G0, 'kap', 'red'); d and [kutia(b, (x - .06, x + .06, -22, 28), .25, .27, 'kap', 'kap') for x in (-6.6, 6.6)] if False else None
for s in (-1, 1):
    for z in (22, -17):
        for x in (10, 26): p = (s * x, z); konus(b, .2, .25, .12, 1.2, 6, 'zheleyzo', 0, 1, p); konus(b, .09, 1.2, .07, 4.4, 5, 'zheleyzo', 0, 1, p); konus(b, .2, 4.4, .36, 5.1, 6, 'fener', 0, 1, p); konus(b, .42, 5.1, 0, 5.5, 6, 'zheleyzo', 0, 1, p); konus(b, .36, 5.08, .42, 5.1, 6, 'zheleyzo', 0, 1, p)
o0, o1 = kraj(b, l, 42)
if '--render' in ARGV:
    V = {'cyala': ((33, 15, 60), (0, 10.5, 2), 35, 1200, 800), 'lice': ((4, 4, 58), (0, 12.5, 0), 32, 1200, 800), 'kvadriga': ((9, 24.5, 15), (0, 23.4, 0), 36, 1200, 800), 'pavilion': ((52, 10, 30), (23, 6, 3), 34, 1200, 800), 'otgore': ((-44, 40, -50), (0, 9, 2), 34, 1200, 800), 'prohod': ((-1, 2.6, 18), (1, 9, -4), 24, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'kvadriga'], ('brandenburg3', 33, 0, ['cyala']), sila=1.15, nebe=.8)
