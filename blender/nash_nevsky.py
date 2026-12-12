# НАШИЯТ ХРАМ „СВ. АЛЕКСАНДЪР НЕВСКИ“ (11.12.2026) вместо assets/heavy/lm/nevsky.glb: 62 × 79 м, камбанарията 52,7 м с лице към +Z, златният купол 45 м, три зелени полукупола, абсиди.
#   ./uni.sh nevsky
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('nevsky', seed=24); b, l = B(), B(); PI = math.pi
def stepen(q, r, y0, y1, cell, bays, bay, fl, sides=ALL, kor=True):
    for sd in sides: stena(q, r, sd, y0, y1, cell, bays, 1, bay, y1 - y0, sluch=False)
    if kor: pr(q, r, 0.12, y1 - 1.1, 0.35, y1, 'friz', 9 if q is b else 40, sides); pr(q, r, 0.35, y1, 0.75, y1 + 0.45, 'kap', None, sides); pr(q, r, 0.75, y1 + 0.45, -0.2, y1 + 0.7, 'med', None, sides)
def piramida(q, r, r1, y0, y1, tile=9):      # наклонен меден покрив между два правоъгълника
    c = [((r[0], r[3]), (r[1], r[3]), (r1[1], r1[3]), (r1[0], r1[3])), ((r[1], r[3]), (r[1], r[2]), (r1[1], r1[2]), (r1[1], r1[3])), ((r[1], r[2]), (r[0], r[2]), (r1[0], r1[2]), (r1[1], r1[2])), ((r[0], r[2]), (r[0], r[3]), (r1[0], r1[3]), (r1[0], r1[2]))]
    for A0, A1, C1, C0 in c:
        n = max(1, round(math.dist(A0, A1) / (tile if q is b else 60))); m = lambda p, s, t: (p[0] + (s[0] - p[0]) * t, p[1] + (s[1] - p[1]) * t)
        for k in range(n): p0, p1, q1, q0 = m(A0, A1, k / n), m(A0, A1, (k + 1) / n), m(C0, C1, (k + 1) / n), m(C0, C1, k / n); q.q([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (q1[0], y1, q1[1]), (q0[0], y1, q0[1])], 'med')
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c
    for r in ((-27, 27, -22, 35),): stepen(q, r, 1.6, 10, 'okna', 4, 5.6, 1); prosto(q, r, 0, 1.6, 'sokyl', off=0.35); pr(q, r, 0.35, 1.6, 0, 1.75, 'kap', None); piramida(q, (-27.2, 27.2, -22, 35.2), (-13, 13, -14, 30), 10.6, 14.5)
    # абсидите отзад
    for (cx, cz, R, y1) in ((0, -25, 12.5, 10), (-17, -21.5, 9.5, 9.6), (17, -21.5, 9.5, 9.6)):
        n = N(20, 8); kw = dict(rot=0.0, arc=0.5); c = (cx, cz)
        # долу: половин кръг към −Z (от +X през −Z към −X)
        for y0_, y_1, ce, rp, RR0, RR1 in ((0, 1.6, 'sokyl', 3, R + .35, R + .35), (1.6, y1, 'okna', 1.75, R, R), (y1 - 1.1, y1, 'friz', 4, R + .12, R + .35), (y1, y1 + 0.45, 'kap', 1, R + .35, R + .75)):
            m = max(1, round(rp)) if ce != 'okna' else 2; vyrt(q, c, [(RR0, y0_), (RR1, y_1)], N(16 if ce == 'okna' else n, 8), ce, m, **kw)
        vyrt(q, c, [(R + .75, y1 + .45), (R * 0.55, y1 + 4.2), (0, y1 + 5.4)], n * 2, 'med', 4)
    # вторият ръст: кораб, напречен кораб
    na = (-11, 11, -16, 27); stepen(q, na, 12, 22, 'gorni', 4, 5.5, 1); dvuskat(q, (-11.6, 11.6, -16, 27.4), 22.5, 27.5, 'z', 'med', N(9, 60), 'zid')
    tr = (-21, 21, -19, -1); stepen(q, tr, 12, 19.5, 'gorni', 4, 4.5, 1); piramida(q, (-21.6, 21.6, -19.6, -0.4), (-12, 12, -17, -3), 20, 23.5)
    stepen(q, (-11, 11, -30, -10), 12, 19, 'gorni', 4, 5.5, 1); piramida(q, (-11.6, 11.6, -30.6, -10), (-8, 8, -26, -10), 19.6, 23.5)
    kutia(q, (-12.4, 12.4, -22.4, 2.4), 18, 27.5, 'zid', 'med'); pr(q, (-12.4, 12.4, -22.4, 2.4), 0.1, 26.4, 0.5, 27.5, 'friz', N(9, 30)); piramida(q, (-13, 13, -23, 3), (-9, 9, -19, -1), 27.5, 29.2)
    # зелените куполи
    for c in ((-17.5, -10), (17.5, -10), (0, -27)):
        n = N(16, 8); konus(q, 7.0, 20, 7.0, 25.6, n, 'baraban', 0, N(16, 8), c); konus(q, 7.0, 25.6, 7.6, 26.2, n, 'kap', 0, 1, c); kupol(q, c, 7.5, 26.2, 6.6, n, 'med', 2, SFERA if d else SFERA[::2]); d and (konus(b, 0.35, 32.6, 0.1, 34, 6, 'zl', 0, 1, c))
    for s in (-1, 1): kutia(q, (s * 12.4 - 2.4, s * 12.4 + 2.4, 0, 4.8), 18, 26.4, 'zid', 'med'); konus(q, 2.2, 26.4, 2.2, 29.2, 8, 'baraban', PI / 8, 8, (s * 12.4, 2.4)); kupol(q, (s * 12.4, 2.4), 2.5, 29.2, 2.3, N(12, 6), 'med', 1, SFERA if d else SFERA[::2])
    # златният купол
    c = (0, -10); n = N(24, 12); konus(q, 11.0, 28.6, 10.4, 29.8, n, 'kap', 0, 1, c); konus(q, 9.9, 29.6, 9.9, 37.4, N(16, 12), 'baraban', 0, N(16, 12), c); konus(q, 9.9, 37.4, 10.9, 38.2, n, 'kap', 0, 1, c); kupol(q, c, 10.6, 38.2, 8.6, n, 'zlato', 3, SFERA if d else SFERA[::2])
# фенерчето и кръстът; дъгите в основата на златния купол
c = (0, -10); konus(b, 1.5, 46.4, 1.3, 47.6, 8, 'kap', 0, 1, c); kupol(b, c, 1.5, 47.6, 1.5, 8, 'zlato'); kryst(b, c, 48.9, 2.9, 'zl')
kokosh(b, c, 11.15, 16, 38.1, 4.1, 2.0, 'kap', PI / 16, 0.35)
# ---- камбанарията (лице +Z)
for q in (b, l):
    d = q is b; N = lambda a, c: a if d else c; t = (-6.2, 6.2, 22.5, 34.9)
    stepen(q, (-9, 9, 28, 38.5), 0, 13.2, 'zid', 1, 18, 1, ('+x', '-x')); fr = (-9, 9, 28, 38.5)
    q.q([P(fr, '+z', 0, 0), P(fr, '+z', 18, 0), P(fr, '+z', 18, 10.4), P(fr, '+z', 0, 10.4)], 'portal'); q.q([P(fr, '+z', 0, 10.4), P(fr, '+z', 18, 10.4), P(fr, '+z', 18, 13.2), P(fr, '+z', 0, 13.2)], 'zid', 0, 1, 0, 0.3); pr(q, fr, 0.15, 12.1, 0.4, 13.2, 'friz', N(9, 18)); pr(q, fr, 0.4, 13.2, 0.8, 13.7, 'kap', None); pokriv(q, (-9.8, 9.8, 28, 39.3), 13.7, 'med')
    g_ = (-8, 8, 27, 37.2); n = N(14, 6)      # голямата арка с полукръгъл фронтон
    for sd in ('+x', '-x'): q.q([P(g_, sd, 0, 13.7), P(g_, sd, 10.2, 13.7), P(g_, sd, 10.2, 21), P(g_, sd, 0, 21)], 'zid')
    ar = [(8 * math.cos(PI * k / n), 21 + 6.4 * math.sin(PI * k / n)) for k in range(n + 1)]; F = [(-8, 13.7), (8, 13.7)] + ar; q.face([(x, y, 37.2) for x, y in F], [U.uvp('golyam', (x + 8) / 16, (y - 13.7) / 13.8) for x, y in F])
    for (xa, ya), (xb, yb) in zip(ar, ar[1:]): q.q([(xa, ya, 37.7), (xa, ya, 27), (xb, yb, 27), (xb, yb, 37.7)], 'med', 0, 1, 0, 0.7); d and q.q([(xa * .93, 21 + (ya - 21) * .92, 37.7), (xa, ya, 37.7), (xb, yb, 37.7), (xb * .93, 21 + (yb - 21) * .92, 37.7)], 'kap')
    stepen(q, t, 13.7, 33, 'zid', 1, 12.4, 1); pr(q, t, 0.3, 28, 0.3, 28.6, 'kap', None)
    for sd in ALL:
        for a in (3.3, 9.1) if d else (): rebro(b, t, sd, a - 1.5, a + 1.5, 28.8, 31.9, 0.1, 'kap', 'kap', 'gorni') if False else b.q([P(t, sd, a - 1.3, 28.8, 0.08), P(t, sd, a + 1.3, 28.8, 0.08), P(t, sd, a + 1.3, 32, 0.08), P(t, sd, a - 1.3, 32, 0.08)], 'gorni', 0, 0.25)
    piramida(q, (-6.9, 6.9, 21.8, 35.6), (-4.6, 4.6, 24.1, 33.3), 33.7, 35.2, 14); c = (0, 28.7)
    konus(q, 5.1, 34.6, 5.1, 42.6, 8, 'kamb', PI / 8, 8, c); konus(q, 5.1, 42.6, 5.8, 43.4, 8, 'kap', PI / 8, 8, c); kupol(q, c, 5.2, 43.4, 4.5, N(16, 8), 'zlato', 2, SFERA if d else SFERA[::2])
    # предните параклиси със златни куполчета
    for s in (-1, 1):
        x = s * 23; e = (x - 5.4, x + 5.4, 28, 38); stepen(q, e, 0, 11, 'zid', 1, 10.8, 1, ('+z', '-z')); stepen(q, e, 0, 11, 'okna', 4, 5, 1, ('+x', '-x')); piramida(q, (x - 6, x + 6, 27.4, 38.6), (x - 2.6, x + 2.6, 30.4, 35.6), 11.6, 13.2, 14)
        q.q([(x - 2.6, 0.8, 38.1), (x + 2.6, 0.8, 38.1), (x + 2.6, 8.2, 38.1), (x - 2.6, 8.2, 38.1)], 'vrata'); konus(q, 2.5, 13, 2.5, 15.4, 8, 'baraban', PI / 8, 8, (x, 33)); kupol(q, (x, 33), 2.8, 15.4, 2.5, N(12, 6), 'zlato', 1, SFERA if d else SFERA[::2]); d and kryst(b, (x, 33), 17.7, 1.8, 'zl')
        # странични входове
        X = s * 27; y = (X - 1.2, X + 1.2, -1, 9) if s > 0 else (X - 1.2, X + 1.2, -1, 9); stepen(q, y, 0, 9.4, 'zid', 1, 10, 1); dvuskat(q, (X - 8, X + 1.8, -1.5, 9.5) if s > 0 else (X - 1.8, X + 8, -1.5, 9.5), 10, 13.4, 'x', 'med', 20, 'mozayka'); sd = '+x' if s > 0 else '-x'; q.q([P(y, sd, 2.4, 0.8, .1), P(y, sd, 7.6, 0.8, .1), P(y, sd, 7.6, 8, .1), P(y, sd, 2.4, 8, .1)], 'vrata')
c = (0, 28.7); kryst(b, c, 47.6, 4.2, 'zl')
for k in range(8): a = PI / 8 + k * PI / 4; konus(b, 0.5, 35, 0.5, 42.6, 6, 'kol', 0, 1, (c[0] + 5.2 * math.cos(a), c[1] + 5.2 * math.sin(a)))
for x in (-8.4, -3, 3, 8.4): kutia(b, R_(0.75, 0.75, x, 39.1), 0, 1.6, 'kap', 'kap'); konus(b, 0.55, 1.6, 0.5, 6.2, 10, 'kol', 0, 1, (x, 39.1)); konus(b, 0.5, 6.2, 0.95, 7.2, 10, 'kap', 0, 1, (x, 39.1))
# стълби и площад
for k in range(5): kutia(b, (-12 - k * .5, 12 + k * .5, 38, 44 - k * 0.0 - (4 - k) * 0.8), 0.15, 1.0 - k * 0.17, 'stap', 'kap')
for s in (-1, 1):
    for k in range(3): kutia(b, (s * 23 - 4, s * 23 + 4, 38, 39.6 + k * .7), 0.15, 0.8 - k * .2, 'stap', 'kap')
for q in (b, l): r = (-33, 33, -42, 46); prosto(q, r, 0, 0.15, 'kap'); pokriv(q, r, 0.15, 'ploch', 11 if q is b else 33)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((78, 46, 120), (0, 21, 2), 34, 1200, 900), 'zad': ((-88, 60, -105), (0, 18, -2), 34, 1200, 900), 'lice': ((14, 12, 92), (0, 22, 30), 30, 1200, 900), 'kupoli': ((46, 62, 44), (0, 34, 0), 36, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('nevsky', 1.0, -0.2, ['cyala', 'lice']), sila=1.15, nebe=0.8)
