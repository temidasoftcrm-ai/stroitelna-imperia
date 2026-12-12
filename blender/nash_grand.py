# НАШАТА ГАРА ГРАНД СЕНТРЪЛ (11.12.2026) вместо Meshy assets/heavy/lm/grandcentral2.glb: 92 × 130 м, корниз 26 м, часовникът със статуите до 43 м. Лице към +Z; отзад — залата с медния покрив и светлинници.
#   ./uni.sh grand
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo2 import *
U.nachalo('grand', seed=13); b, l = B(), B(); r = R_(46, 65); YC, YP = 24.4, 30.0
F = [(26, 5.4, 16.2, 6.4), (46, 5.8, 16.2, 6.4), (66, 5.4, 16.2, 6.4)]; S = [(11 + i * 13.5, 4.1, 14.6, 7.4) for i in range(9)]; Z = [(14 + i * 16, 4.6, 14.6, 7.4) for i in range(5)]
for q, n in ((b, 12), (l, 5)):
    arkada(q, r, '+z', 0, YC, F, 'zid', 17, n, 1.8, 'svod', 'prozor'); arkada(q, r, '-z', 0, YC, Z, 'zid', 17, n, 1.2, 'svod', 'prozor2')
    for sd in ('+x', '-x'): arkada(q, r, sd, 0, YC, S, 'zid', 17, n, 1.2, 'svod', 'prozor2')
    T_ = (lambda t, big: t) if q is b else (lambda t, big: big)
    pr(q, r, 0.25, 22.2, 0.25, 24.0, 'friz', T_(9.6, 46)); korniz(q, r, 24.0, 26.4, 1.9, 'korniz', 'kap', T_(9.2, 46), o=0.25); ra = R_(45.2, 64.2); pr(q, ra, 0, 26.3, 0, YP, 'atik', T_(15, 45)); korniz(q, ra, YP - 0.3, YP + 0.6, 0.5, 'korniz', 'kap', T_(9.2, 46)); pr(q, R_(44.2, 63.2), 0, YP - 1.2, 0, YP + 0.6, 'pano', None, obr=True)
    pokriv(q, R_(44.2, 63.2), YP - 1.2, 'pokriv', T_(15, None)); pr(q, r, 0.7, 0, 0.7, 5.8, 'rust', T_(13, 26)); pr(q, r, 0.7, 5.8, 0, 6.3, 'kap', None)
def skat(q, r0, y0, ox, oz, y1, tile):
    """Четирискатен меден покрив с било/площадка: отстъп ox, oz."""
    x0, x1, z0, z1 = r0; r1 = (x0 + ox, x1 - ox, z0 + oz, z1 - oz)
    for sd in ALL:
        L0, L1 = strana(r0, sd)[3], strana(r1, sd)[3]; n = max(1, round(L0 / tile)); d = (L0 - L1) / 2
        for k in range(n):
            a0, a1 = L0 * k / n, L0 * (k + 1) / n; c = lambda a: min(max(a - d, 0), L1)
            p = [P(r0, sd, a0, y0), P(r0, sd, a1, y0), P(r1, sd, c(a1), y1), P(r1, sd, c(a0), y1)]
            if math.dist(p[2], p[3]) < 1e-3: q.face(p[:3], [U.uvp('med', 0, 0), U.uvp('med', 1, 0), U.uvp('med', 1 if a0 < L0 / 2 else 0, 1)])
            else: q.q(p, 'med')
    pokriv(q, r1, y1, 'med'); return r1
for q, t in ((b, 11), (l, 45)):
    kutia(q, (-43, 43, 30, 62), YP - 1.2, YP + 0.6, 'pano', 'kap'); r1 = skat(q, (-43, 43, 30, 62), YP + 0.6, 11, 11, 37.2, t)          # предният корпус
    kutia(q, (-40, 40, -60, 26), YP - 1.2, YP + 0.6, 'pano', 'kap'); skat(q, (-40, 40, -60, 26), YP + 0.6, 24, 12, 36.0, t)                # голямата зала
bord(b, r1, 37.2, 0.5, 'med', 0.4, 0.3)
for s in (-1, 1):
    for i in range(3 if True else 0):       # светлинниците по ската на залата
        z0, z1 = -44 + i * 20, -30 + i * 20; e = lambda t, dy: (s * (40 - 24 * t), YP + 0.6 + (36.0 - YP - 0.6) * t + dy); (x0, y0), (x1, y1) = e(0.2, 0.5), e(0.8, 0.5); p = [(x0, y0, z1), (x0, y0, z0), (x1, y1, z0), (x1, y1, z1)]; p = p if s > 0 else p[::-1]; b.q(p, 'oberliht'); l.q(p, 'oberliht')
        for (A_, C) in zip(p, p[1:] + p[:1]): b.q([(A_[0], A_[1] - 0.6, A_[2]), (C[0], C[1] - 0.6, C[2]), C, A_], 'med', 0, 0.2)
# ---- лицето: двойните колони, входовете, архиволтите
for c in (16.2, 36, 56, 75.8):
    for d in (-1.85, 1.85):
        p = P(r, '+z', c + d, 0, 1.5); kutia(b, R_(1.35, 1.3, p[0], p[2]), 5.8, 7.4, 'kap', 'kap'); kolona(b, (p[0], p[2]), 7.4, 22.2, 0.98, 12, ent=0.86, abak=1.35, hk=1.6)
        rebro(l, r, '+z', c + d - 1, c + d + 1, 6, 22.2, 1.9, 'kolona')
    for q in (b, l): kutia(q, (P(r, '+z', c - 3.6, 0)[0], P(r, '+z', c + 3.6, 0)[0], 64.5, 67.9), 22.2, 24.2, 'friz', 'kap', dolu='kap'); kutia(q, (P(r, '+z', c - 4, 0)[0], P(r, '+z', c + 4, 0)[0], 64.5, 68.8), 24.2, 26.5, 'korniz', 'kap', dolu='kap')
    kutia(b, (P(r, '+z', c - 3.4, 0)[0], P(r, '+z', c + 3.4, 0)[0], 64.5, 67.5), 0, 5.8, 'rust', 'kap'); p = P(r, '+z', c, 0, 1.2); kutia(b, R_(2.2, 1.3, p[0], p[2]), 26.5, 30.8, 'pano', 'kap'); konus(b, 0.5, 30.8, 1.3, 32.4, 8, 'kap', 0, 1, (p[0], p[2])); konus(b, 1.3, 32.4, 0.4, 33.6, 8, 'kap', 0, 1, (p[0], p[2])); konus(b, 0.4, 33.6, 0, 34.8, 8, 'kap', 0, 1, (p[0], p[2]))
for (c, R, yp, yd) in F:
    arhivolt(b, r, '+z', c, yp, R, R + 0.9, 0.4, 12, 'kap'); rebro(b, r, '+z', c - 0.8, c + 0.8, yp + R - 0.4, 23.4, 0.9, 'kap')
    for q in (b, l): rebro(q, r, '+z', c - 6.6, c + 6.6, 0, 5.0, 1.0, 'kap', 'kap', 'vrata')
    rebro(b, r, '+z', c - 7, c + 7, 4.9, 5.6, 4.4, 'bronz', 'bronz'); b.q([P(r, '+z', c - 7, 4.9, 0.9), P(r, '+z', c + 7, 4.9, 0.9), P(r, '+z', c + 7, 4.9, 4.4), P(r, '+z', c - 7, 4.9, 4.4)], 'lampi')
    for s in (-5.8, 5.8): greda(b, P(r, '+z', c + s, 5.6, 4.0), P(r, '+z', c + s * 0.9, 9.6, 0.1), 0.14, 'bronz')
for sd, Q in (('+x', S), ('-x', S), ('-z', Z)):
    L = strana(r, sd)[3]; cs = [(a[0] + c[0]) / 2 for a, c in zip(Q, Q[1:])] + [Q[0][0] - (Q[1][0] - Q[0][0]) / 2, Q[-1][0] + (Q[1][0] - Q[0][0]) / 2]
    for c in cs: rebro(b, r, sd, max(0, c - 1.1), min(L, c + 1.1), 6.0, 22.2, 0.55, 'kolona', 'kap')
    for (c, R, yp, yd) in Q: arhivolt(b, r, sd, c, yp, R, R + 0.6, 0.25, 12, 'kap')
for a in (4.0, 8.6, 83.4, 88): rebro(b, r, '+z', a - 1.9, a + 1.9, 8, 12.6, 0.15, 'kap', 'kap', 'malko'); rebro(b, r, '+z', a - 1.9, a + 1.9, 15, 19.6, 0.15, 'kap', 'kap', 'malko')
for a in (26, 66): rebro(b, R_(45.2, 64.2), '+z', a - 3.6, a + 3.6, 26.5, YP - 0.3, 0.5, 'kap', 'kap', 'kartush')
for s in (-1, 1):       # ъглите на парапета
    for z in (63, -63): konus(b, 0.8, YP + 0.6, 1.5, YP + 2.6, 8, 'kap', 0, 1, (s * 44, z)); konus(b, 1.5, YP + 2.6, 0, YP + 4.4, 8, 'kap', 0, 1, (s * 44, z))
# ---- часовникът със статуите
zf = 65.6
for q in (b, l): kutia(q, (-10.5, 10.5, 61, zf), 26.4, 31.0, 'pano', 'kap'); kutia(q, (-6.6, 6.6, 61.5, zf - 0.2), 31.0, 32.4, 'pano', 'kap'); kutia(q, (-3.6, 3.6, 62, zf - 0.4), 32.4, 35.4, 'pano', 'kap')
def disk(q, cy, z, R, n, cell, k=0.0): q.face([(R * math.cos(2 * math.pi * i / n), cy + R * math.sin(2 * math.pi * i / n), z) for i in range(n)], [U.uvp(cell, 0.5 + 0.5 * math.cos(2 * math.pi * i / n), 0.5 + 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n)])
CY = 30.6
for q, n in ((b, 28), (l, 12)): disk(q, CY, zf + 0.75, 2.75, n, 'chasovnik')
for i in range(28):
    e = lambda R, k, z: (R * math.cos(2 * math.pi * k / 28), CY + R * math.sin(2 * math.pi * k / 28), z); b.q([e(3.4, i, zf + 0.9), e(3.4, i + 1, zf + 0.9), e(2.7, i + 1, zf + 0.9), e(2.7, i, zf + 0.9)], 'kap'); b.q([e(3.4, i, zf - 0.1), e(3.4, i + 1, zf - 0.1), e(3.4, i + 1, zf + 0.9), e(3.4, i, zf + 0.9)], 'kap')
figura(b, (0, 63.6), 35.4, 8.0, 'figura', 10, 0, False, (0.13, 0.20)); figura(l, (0, 63.6), 35.4, 8.0, 'figura', 4)
for s in (-1, 1):
    for k in range(6): a = 0.12 + k * 0.17; L_ = 4.9 - 0.35 * k; p0 = (s * 0.7, 37.4 + k * 0.28, 62.9 - k * 0.05); p1 = (s * (0.7 + L_ * math.cos(a)), 37.2 + L_ * math.sin(a) * 1.1, 62.6 - k * 0.05); greda(b, p0, p1, 0.35, 'figura', 0.22, 1.15, kapaci=True)        # крилата на орела
    figura(b, (s * 4.7, 64.2), 32.4, 5.6, 'figura', 10, s * 0.75, sed=True); figura(b, (s * 7.8, 64.2), 31.0, 4.0, 'figura', 8, s * 0.5, sed=True); greda(b, (s * 6.2, 32.4, 65.0), (s * 9.6, 31.4, 65.2), 0.9, 'figura', 0.5, kapaci=True)
for q in (b, l): pr(q, r, 5.5, 0, 5.5, 0.3, 'kap', None); pokriv(q, R_(51.5, 70.5), 0.3, 'pokriv', 12 if q is b else None)
for k in range(3): kutia(b, (-30, 30, 66, 70.2 - k * 0.6), 0.3 + k * 0.22, 0.52 + k * 0.22, 'stapala', 'kap')
o0, o1 = kraj(b, l, 50)
if '--render' in ARGV:
    V = {'cyala': ((62, 46, 150), (0, 16, 10), 34, 1200, 800), 'lice': ((16, 14, 132), (0, 19, 64), 30, 1200, 800), 'otgore': ((-110, 110, -70), (0, 14, 0), 34, 1200, 800), 'chasovnik': ((9, 31, 92), (0, 34.5, 64), 46, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('grandcentral2', 92 / 1.907, 0.579 * 92 / 1.907, ['cyala', 'lice']), sila=1.15, nebe=0.75)
