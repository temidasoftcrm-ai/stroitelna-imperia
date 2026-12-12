# НАШАТА СПАСКА КУЛА (11.12.2026): тухлена кула с портата към Червения площад (+Z), часовник от 4-те страни, аркада, осмоъгълен зелен шатър, рубинена звезда (71 м); стената от двете страни с бойници „лястовича опашка“.
#   ./uni.sh spasska
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('spasska', seed=1491); b, l = B(), B(); PI = math.pi
def lastovica(q, x, z, ax, y, w=1.9, h=2.4, t=.8):
    """Бойница с V-изрез отгоре; ax — посока на стената ('x' или 'z')."""
    o = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (w * .12, h - .75), (-w * .12, h - .75), (-w / 2, h)][::-1]
    o = o[::-1]
    pt = lambda u, v, s: (x + u, y + v, z + s * t / 2) if ax == 'x' else (x + s * t / 2, y + v, z - u)
    q.face([pt(u, v, 1) for u, v in o], [uvp('tuhla', .5 + u / 4, v / 4) for u, v in o]); q.face([pt(u, v, -1) for u, v in o[::-1]], [uvp('tuhla', .5 + u / 4, v / 4) for u, v in o[::-1]])
    for (u0, v0), (u1, v1) in zip(o, o[1:] + o[:1]): q.q([pt(u0, v0, -1), pt(u1, v1, -1), pt(u1, v1, 1), pt(u0, v0, 1)][::-1], 'tuhla', 0, .2, 0, .2)
def zvezda(q, c, y, R, t=.5):
    o = [(R * (1 if k % 2 == 0 else .42) * math.sin(PI * k / 5), R * (1 if k % 2 == 0 else .42) * math.cos(PI * k / 5)) for k in range(10)]
    for s, oo in ((1, o[::-1]), (-1, o)):
        for i in range(10): a, e = oo[i], oo[(i + 1) % 10]; q.t([(c[0] + a[0], y + a[1], c[1] + s * t / 2), (c[0] + e[0], y + e[1], c[1] + s * t / 2), (c[0], y, c[1] + s * t)], 'rubin', ((0, 0), (1, 0), (.5, 1)))
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    r = R_(7, 7); [stena(q, r, sd, 0, 28, 'porta' if sd in ('+z', '-z') else 'kula', 1, 1, 14, 28, sluch=False) for sd in ALL]
    pr(q, r, 0, 28, .5, 28.6, 'bial'); pr(q, r, .5, 28.6, .5, 29.4, 'bial'); pokriv(q, R_(7.5, 7.5), 29.4, 'tuhla')
    if d:
        for x in (-6.4, -3.2, 0, 3.2, 6.4):
            for sd in ((x, 6.9), (x, -6.9), (6.9, x), (-6.9, x)): pass
        for sx in (-1, 1):
            for sz in (-1, 1): c = (sx * 6.6, sz * 6.6); konus(b, .7, 29.4, .7, 33, 6, 'bial', 0, 1, c); konus(b, .9, 33, 0, 37.5, 6, 'zelen', 0, 1, c); kupol(b, c, .2, 37.5, .5, 4, 'zlato', 1, SFERA[::2])
        for k in range(8): t_ = -6 + 12 * k / 7; [kutia(b, R_(.35, .35, *p), 29.4, 30.6, 'bial', 'bial') for p in ((t_, 7.2), (t_, -7.2), (7.2, t_), (-7.2, t_))]
    r = R_(5.2, 5.2); [stena(q, r, sd, 29.4, 42, 'chas', 1, 1, 10.4, 12.6, sluch=False) for sd in ALL]; pr(q, r, 0, 42, .5, 42.6, 'bial'); pr(q, r, .5, 42.6, 0, 43, 'bial')
    c = (0, 0); n = 8
    konus(q, 4.6, 43, 4.6, 49, n, 'arkada', PI / 8, n, c); konus(q, 4.6, 49, 5.0, 49.6, n, 'bial', PI / 8, n, c); konus(q, 5.0, 49.6, 3.9, 50.2, n, 'bial', PI / 8, n, c)
    konus(q, 3.9, 50.2, 3.9, 54.5, n, 'tuhla', PI / 8, n, c); konus(q, 3.9, 54.5, 4.2, 55, n, 'bial', PI / 8, n, c)
    konus(q, 4.2, 55, .5, 67, n, 'zelen', PI / 8, n, c); kupol(q, c, .7, 67, 1.6, 6 if d else 4, 'zlato', 1, SFERA[::2]); konus(q, .2, 68.4, .12, 69.4, 4, 'zlato', 0, 1, c)
    if d:
        for k in range(8): a = PI / 8 + 2 * PI * k / 8; konus(b, .5, 49.6, .2, 50.6, 4, 'bial', 0, 1, (4.0 * math.cos(a), 4.0 * math.sin(a))) if False else None
        zvezda(b, (0, 0), 71.2, 2.4)
    else: zvezda(l, (0, 0), 71.2, 2.4)
    # стената по X: 12 м висока, 6 м дебела, бойници, пътека отгоре
    for s in (-1, 1):
        x0, x1 = sorted((s * 7, s * 80)); r = (x0, x1, -3, 3); [stena(q, r, sd, 0, 12, 'zid', 1, 1, 16, 12, sluch=False) for sd in ('+z', '-z', '+x' if s > 0 else '-x')]; pokriv(q, r, 12, 'plocha', F(16, None))
        if d:
            for k in range(int((x1 - x0) / 2.6)):
                x = x0 + 1.6 + k * 2.6
                for z in (-2.6, 2.6): lastovica(b, x, z, 'x', 12)
    # площадът (+Z), тревата зад стената, лампи
    r = (-110.0, 110.0, 3.0, 110.0); prosto(q, r, -.4, .02, 'kaldaram', ('+z', '-x', '+x')); pokriv(q, r, .02, 'kaldaram', F(12, None))
    r = (-110.0, 110.0, -80.0, -3.0); pokriv(q, r, .02, 'treva', F(20, None))
    if d:
        for x in range(-100, 101, 12):
            if abs(x) > 10: dyrvo(b, x + random.uniform(-2, 2), -16 + random.uniform(-3, 3), random.uniform(9, 13))
        for x in range(-90, 91, 30): konus(b, .14, 0, .1, 5, 4, 'tuhla', 0, 1, (x, 30)); kupol(b, (x, 30), .4, 5, .8, 5, 'fener', 1, SFERA[::2])
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((70, 40, 150), (0, 32, 0), 32, 900, 1200), 'lice': ((0, 12, 70), (0, 36, 0), 34, 900, 1200), 'varh': ((26, 62, 34), (0, 60, 0), 34, 900, 1100), 'stena': ((130, 50, 110), (20, 14, 0), 30, 1400, 800), 'otgore': ((-120, 120, -140), (0, 20, 0), 30, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
