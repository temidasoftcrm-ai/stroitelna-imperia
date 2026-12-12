# НАШАТА СВЕТА СОФИЯ, ИСТАНБУЛ (11.12.2026) вместо assets/heavy/lm/hagia.glb: куполът Ø33 м до 56 м, полукуполи по ±Z, тимпани с арки по ±X, четири минарета 62 м, гробниците към +X, преддверие към +Z.
#   ./uni.sh sofia
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('sofia', seed=537); b, l = B(), B(); PI = math.pi
def naklon(q, r, r1, y0, y1, cell='olovo', tile=10):
    for sd in ALL:
        L0, L1 = strana(r, sd)[3], strana(r1, sd)[3]; n = max(1, round(L0 / tile)) if q is b else 1; f0 = lambda t: P(r, sd, L0 * t, y0); f1 = lambda t: P(r1, sd, L1 * t, y1)
        for k in range(n): q.q([f0(k / n), f0((k + 1) / n), f1((k + 1) / n), f1(k / n)], cell)
def blok(q, r, y0, y1, cell='okna', bay=5.2, bays=4, sides=ALL, pok=True):
    for sd in sides: stena(q, r, sd, y0, y1, cell, bays, 1, bay, y1 - y0, sluch=False)
    pr(q, r, .1, y1 - .7, .6, y1, 'friz', 12 if q is b else None, sides); pr(q, r, .6, y1, -.3, y1 + .35, 'olovo', None, sides); pok and pokriv(q, r, y1 + .3, 'olovo', 12 if q is b else None)
KV = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 15, 30, 45, 60, 75)] + [(.03, 1.0)]
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c; kv = KV if d else KV[::3]
    # долният ръст и галериите
    blok(q, (-35, 35, -38, 38), .3, 15, pok=False); naklon(q, (-35.3, 35.3, -38.3, 38.3), (-27, 27, -31, 31), 15.3, 18.5)
    blok(q, (-27, 27, -32, 32), 17, 25, 'okna', 5.4, pok=False); naklon(q, (-27.3, 27.3, -32.3, 32.3), (-18, 18, -26, 26), 25.3, 28)
    # преддверието към +Z
    e = (-32, 32, 38, 49); blok(q, e, .3, 12.5, pok=False); naklon(q, (-32.3, 32.3, 37, 49.3), (-30, 30, 37, 40), 12.8, 16.5); r = (-9, 9, 40, 50.4); prosto(q, r, .3, 11, 'zid', ('+x', '-x')); q.q([(-9, .3, 50.4), (9, .3, 50.4), (9, 11, 50.4), (-9, 11, 50.4)], 'portal'); dvuskat(q, (-9.6, 9.6, 40, 51), 11, 14, 'z', 'olovo', N(8, 20), 'zid')
    # средният куб
    S = R_(19.5, 19.5); prosto(q, S, 24, 39.5, 'zid', ('+z', '-z')); pokriv(q, S, 39.5, 'olovo'); pr(q, S, 0, 38.8, .7, 39.5, 'friz', N(13, None)); pr(q, S, .7, 39.5, 0, 39.8, 'olovo', None)
    for s, sd in ((1, '+x'), (-1, '-x')):      # тимпанът в арката
        n = N(16, 6); R_A, yp = 15.6, 23.0; cut = lambda o, k, R: P(S, sd, 19.5 - R * math.cos(PI * k / n), yp + R * .96 * math.sin(PI * k / n), o); arkada(q, S, sd, 22, 39.5, [(19.5, R_A, 23.2, 22.0)], 'zid', 39, n, 2.2, 'kap', 'timpan')
        if d: arhivolt(b, S, sd, 19.5, 23.2, R_A, R_A + 1.3, .35, n, 'friz')
        for z in (-1, 1):      # четирите огромни контрафорса
            t = (*sorted((s * 18, s * 33)), *sorted((z * 13.6, z * 20.4))); blok(q, t, 14, 33.5, 'kontra', 7.4, 3, pok=False); dvuskat(q, (t[0] - .4, t[1] + .4, t[2] - .4, t[3] + .4), 33.8, 36.6, 'x', 'olovo', N(8, 30), 'zid')
            c = (s * 25.5, z * 17); d and (konus(b, 2.1, 35, 2.1, 37, 8, 'kap', 0, 2, c), kupol(b, c, 2.3, 37, 1.6, 8, 'olovo', 1))
    # барабанът и куполът
    n = N(40, 16); c = (0, 0); konus(q, 18.4, 39.6, 17.6, 41, n, 'olovo', 0, 4, c); konus(q, 17.0, 41, 17.0, 45.4, N(40, 16), 'baraban', 0, N(40, 16), c); konus(q, 17.4, 45.4, 15.8, 46.2, n, 'olovo', 0, 4, c); kupol(q, c, 16.0, 46, 9.6, n, 'olovo', N(5, 4), kv)
    # полукуполите по ±Z и ексердрите
    for s in (-1, 1):
        rot = PI if s > 0 else 0.0      # започва от −X през +Z (или +X през −Z) — отвън отляво надясно
        kw = dict(rot=(PI if s > 0 else 0.0), arc=.5); c = (0, s * 18.5); R = 16.4; n = N(16, 6)
        vyrt(q, c, [(R, 25), (R, 29.6)], N(11, 6), 'baraban', N(11, 6), **kw); vyrt(q, c, [(R + .7, 29.6), (R - .4, 30.3)], n, 'olovo', 2, **kw); vyrt(q, c, [(R * a, 30.1 + 9.6 * t) for a, t in kv], n, 'olovo', N(4, 2), **kw)
        for x in (-1, 1):
            c = (x * 13.5, s * 27); konus(q, 7.6, 24, 7.6, 26.4, N(12, 6), 'baraban', 0, N(12, 6), c); konus(q, 8.1, 26.4, 7.2, 26.9, N(12, 6), 'olovo', 0, 2, c); kupol(q, c, 7.5, 26.7, 4.4, N(14, 6), 'olovo', 2, kv[::2] if d else kv)
        c = (0, s * 34); r = (-6.5, 6.5, *sorted((s * 30, s * 37.4))); blok(q, r, 17, 23.5, 'okna', 4.4, pok=False); dvuskat(q, (-7, 7, *sorted((s * 30, s * 38))), 23.8, 26.6, 'z', 'olovo', N(8, 20), 'zid')
    # минаретата
    for x, z, ce in ((-33, 46, 'minar'), (33, 46, 'minar'), (-33, -42, 'minar'), (33, -42, 'tuhla')):
        c = (x, z); n = N(14, 6); kutia(q, R_(3.4, 3.4, x, z), .3, 15, 'zid', 'kap'); pr(q, R_(3.4, 3.4, x, z), 0, 14.3, .4, 15, 'friz', None); konus(q, 4.2, 15, 2.2, 20, 4 if not d else 8, 'kap', PI / 4 if not d else PI / 8, 4, c); konus(q, 2.1, 19.5, 1.9, 44, n, ce, 0, 2, c); konus(q, 1.9, 43, 2.9, 44.6, n, 'kap', 0, 2, c); konus(q, 2.9, 44.6, 2.9, 46, n, 'balkon', 0, 2, c); konus(q, 2.9, 44.7, 1.5, 44.8, n, 'kap', 0, 1, c) if not d else plocha(q, [(x + 2.8 * math.sin(2 * PI * k / n), z + 2.8 * math.cos(2 * PI * k / n)) for k in range(n)], 44.8, 'kap'); konus(q, 1.5, 44.8, 1.45, 51, n, ce, 0, 2, c, (0, .5)); konus(q, 2.0, 51, .1, 60, n, 'olovo', 0, 2, c); d and (konus(b, .4, 59.6, .4, 60.4, 6, 'zl', 0, 1, c), konus(b, .3, 60.4, .05, 62.4, 6, 'zl', 0, 1, c))
    # гробниците към +X
    for x, z, R, h_ in ((49, 22, 8.4, 10), (50, 2, 8.0, 9.5), (49, -17, 8.4, 10), (40.5, 33, 5.0, 8)):
        c = (x, z); konus(q, R, .3, R, h_, 8, 'grob', PI / 8, 8, c); konus(q, R + .5, h_, R - .6, h_ + .5, 8, 'olovo', PI / 8, 8, c); konus(q, R * .80, h_ + .3, R * .80, h_ + 2.4, 8 if not d else 12, 'baraban', 0, 8 if not d else 12, c); kupol(q, c, R * .86, h_ + 2.4, R * .56, N(16, 6), 'olovo', 2, kv); d and konus(b, .3, h_ + 2.2 + R * .56, .05, h_ + 4.6 + R * .56, 6, 'zl', 0, 1, c)
    r = (-48, 62, -54, 62); prosto(q, r, 0, .3, 'kap'); pokriv(q, r, .3, 'ploch', 14 if d else None)
    for g_ in ((38, 60, 44, 60), (-46, -38, -34, 34), (38, 60, -52, -30)): kutia(q, g_, .3, .6, 'kap', 'treva')
konus(b, 1.0, 55.2, .5, 56.2, 8, 'zl'); konus(b, .7, 56.2, .7, 57, 8, 'zl'); konus(b, .4, 57, .05, 59.4, 6, 'zl')
def kip(x, z, h): konus(b, h * .02, .5, h * .11, h * .25, 6, 'dyrvo', 0, 2, (x, z)); konus(b, h * .11, h * .25, 0, h, 6, 'dyrvo', 0, 2, (x, z))
for z in (-30, -18, -6, 6, 18, 30): kip(-42, z, random.uniform(9, 13))
for x, z in ((43, 50), (50, 55), (57, 48), (43, -46), (50, -40), (57, -48), (57, -34)): kip(x, z, random.uniform(9, 14))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((142, 70, 96), (4, 18, 2), 36, 1200, 900), 'lice': ((-12, 20, 150), (0, 27, 20), 34, 1200, 900), 'timpan': ((104, 50, 8), (6, 27, 0), 34, 1200, 900), 'otgore': ((-70, 130, -100), (2, 14, 0), 36, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('hagia', 62 / .896, .463 * 62 / .896, ['cyala']), sila=1.15, nebe=.8)
