# НАШИТЕ КУЛИ ПЕТРОНАС (11.12.2026) вместо Meshy assets/heavy/lm/petronas.glb: 452 м, план осемлъчна звезда с обли издатини, мост на 170 м с V-опора, кръгли пристройки, подиум, водно огледало.
#   ./uni.sh petronas     (лице към +Z, кулите по X)
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo2 import *
U.nachalo('petronas', seed=8, grub=0.45, metal=0.15); b, l = B(), B(); CX, CZ = 50.0, -14.0
PR = [(0, 23.1), (10.5, 19.2), (16, 21.0), (22.5, 21.6), (29, 21.0), (34.5, 19.2)]
def zv(c, s, det=True):      # звездата; отвън отляво надясно (от +Z към +X)
    P_ = PR if det else [PR[0], PR[3]]; return [(c[0] + s * R * math.sin(math.radians(45 * k + a)), c[1] + s * R * math.cos(math.radians(45 * k + a))) for k in range(8) for a, R in P_]
def kr(c, R, n): return [(c[0] + R * math.sin(2 * math.pi * k / n), c[1] + R * math.cos(2 * math.pi * k / n)) for k in range(n)]
def plast(q, pts, y0, y1, cell='fas', tile=18.0, hh=66.4):        # пласт с повторение на 16 етажа
    y = y0
    while y < y1 - 1e-3: m = min(y1 - y, hh); pateka(q, pts, y, y + m, cell, tile, (0, m / hh), True); y += m
NIVA = [(1.0, 0, 249), (0.90, 249, 299), (0.79, 299, 336.5), (0.66, 336.5, 357), (0.52, 357, 371), (0.38, 371, 381)]
for s in (-1, 1):
    c = (s * CX, CZ)
    for q, det in ((b, True), (l, False)):
        for k, y0, y1 in NIVA: plast(q, zv(c, k, det), y0, y1); plocha(q, zv(c, k, det), y1, 'pokriv')
    y = 41.5
    while y < 379:      # стоманените пръстени
        k = next(k for k, a0, a1 in NIVA if y < a1); P0, P1 = zv(c, k), zv(c, k + 0.045 if k > 0.6 else k + 0.07); pateka(b, P0, y, y + 0.9, 'stoman', 18, (0, 0.5), True, P1); pateka(b, P1, y + 0.9, y + 1.5, 'stoman', 18, (0.5, 1), True, P0); y += 33.2
    for k, y0, y1 in NIVA: pateka(b, zv(c, k * 1.03), y1 - 1.6, y1 + 1.2, 'stoman', 18, (0, 1), True); pateka(b, zv(c, k * 0.97)[::-1], y1, y1 + 1.2, 'stoman', 18, (0, 1), True)
    # върхът: конус, пръстени, игла, топка
    for q, n in ((b, 12), (l, 6)):
        for r0, y0, r1, y1 in ((7.2, 381, 4.6, 389), (4.6, 389, 3.2, 398), (3.2, 398, 2.2, 410), (2.2, 410, 1.3, 430), (1.3, 430, 0.7, 442), (0.35, 446, 0.0, 452)): konus(q, r0, y0, r1, y1, n, 'shpil', 0, 2, c)
        for a0, a1 in zip(range(-90, 90, 45 if n < 9 else 30), range(-45 if n < 9 else -60, 91, 45 if n < 9 else 30)): A0, A1 = math.radians(a0), math.radians(a1); konus(q, 2.5 * max(0, math.cos(A0)), 444 + 2.5 * math.sin(A0), 2.5 * max(0, math.cos(A1)), 444 + 2.5 * math.sin(A1), n, 'shpil', 0, 2, c)
    for y, R in ((389, 5.6), (394, 4.9), (398.5, 4.3), (403, 3.7), (408, 3.2), (414, 2.7), (420, 2.3), (426, 2.0)): konus(b, R * 0.8, y, R, y + 0.5, 12, 'stoman', 0, 1, c); konus(b, R, y + 0.5, R * 0.7, y + 1.0, 12, 'stoman', 0, 1, c)
    kutia(b, R_(0.4, 0.4, *c), 451.4, 452.4, 'avia', 'avia')
    # кръглата пристройка
    c2 = (s * (CX + 19), CZ - 25)
    for q, n in ((b, 20), (l, 8)): plast(q, kr(c2, 11.6, n), 0, 166); plocha(q, kr(c2, 11.6, n), 166, 'pokriv'); plast(q, kr(c2, 9.2, n), 166, 178); plocha(q, kr(c2, 9.2, n), 178, 'pokriv')
    y = 41.5
    while y < 166: pateka(b, kr(c2, 11.6, 20), y, y + 0.9, 'stoman', 18, (0, .5), True, kr(c2, 12.3, 20)); pateka(b, kr(c2, 12.3, 20), y + 0.9, y + 1.5, 'stoman', 18, (.5, 1), True, kr(c2, 11.6, 20)); y += 33.2
    konus(b, 1.2, 178, 0.1, 192, 8, 'shpil', 0, 1, c2)
# ---- мостът: два етажа на 170 м, V-опорите, шарнирът
X = CX - 20.2
for q in (b, l):
    r = (-X, X, CZ - 2.8, CZ + 2.8); m = 4 if q is b else 1
    for sd in ('+z', '-z'):
        for k in range(m): L = 2 * X; q.q([P(r, sd, L * k / m, 169.0), P(r, sd, L * (k + 1) / m, 169.0), P(r, sd, L * (k + 1) / m, 177.6), P(r, sd, L * k / m, 177.6)], 'most')
    pokriv(q, r, 177.6, 'stoman'); pokriv(q, r, 169.0, 'stoman', dolu=True)
    for s in (-1, 1):
        for z in ((-1.7, 1.7) if q is b else (0,)): greda(q, (s * 1.0, 168.6, CZ + z), (s * (X + 0.6), 121.0, CZ + z), 1.7 if q is b else 2.6, 'stoman')
for s in (-1, 1): konus(b, 2.6, 119.5, 2.6, 122.5, 10, 'stoman', 0, 1, (s * (X + 0.8), CZ)); greda(b, (s * 14.5, 145.6, CZ - 1.7), (s * 14.5, 145.6, CZ + 1.7), 0.8, 'stoman'); [kutia(b, (*sorted((s * (X - 1.6), s * (X + 2.4))), CZ - 3.6, CZ + 3.6), 168.0, 178.6, 'stoman', 'pokriv', dolu='stoman')]
kutia(b, (-3.2, 3.2, CZ - 3.0, CZ + 3.0), 166.6, 169.0, 'stoman', 'stoman', dolu='stoman')
# ---- подиумът: елипса на 6 етажа + отстъп, стъкленият купол-цев, порталът
def el(a, b_, n, cz=-10.0): return [(a * math.sin(2 * math.pi * k / n), cz + b_ * math.cos(2 * math.pi * k / n)) for k in range(n)]
for q, n in ((b, 40), (l, 14)):
    E0, E1, E2 = el(96, 56, n), el(98, 58, n), el(76, 42, n); pateka(q, E0, 0.6, 25.5, 'podium', 34, (0, 1), True); pateka(q, E0, 25.5, 26.6, 'stoman', 18, (0, .5), True, E1); pateka(q, E1, 26.6, 27.6, 'stoman', 18, (.5, 1), True, E0); plocha(q, E0, 27.4, 'pokriv')
    pateka(q, E2, 27.4, 35.5, 'podium', 34, (0, 0.33), True); plocha(q, E2, 35.5, 'pokriv'); pateka(q, el(77.5, 43.5, n), 34.6, 36.2, 'stoman', 18, (0, 1), True)
for q, n in ((b, 10), (l, 4)):      # светлинникът над атриума
    e = lambda k, z: (15 * math.cos(math.pi * k / n), 35.5 + 10 * math.sin(math.pi * k / n), z)
    for k in range(n):
        for z0, z1 in ((4, 18), (18, 32)): q.q([e(k, z1), e(k, z0), e(k + 1, z0), e(k + 1, z1)], 'oberl')
    for z, o in ((32, 1), (4, -1)): F = [e(k, z) for k in range(n + 1)]; F = F if o > 0 else F[::-1]; q.face(F, [U.uvp('oberl', (p[0] + 15) / 30, (p[1] - 35.5) / 10) for p in F])
for q in (b, l):      # входният корпус към +Z
    r = (-26, 26, 38, 56); kutia(q, r, 0.6, 30, 'podium', 'pokriv', ('+x', '-x')); prosto(q, r, 0.6, 30, 'vhod', ('+z',)); kutia(q, (-29, 29, 54, 63), 30, 31.6, 'stoman', 'pokriv', dolu='stoman'); kutia(q, (-15, 15, 55.5, 66), 7.4, 8.4, 'stoman', 'pokriv', dolu='svetlo')
for x in (-27, -13.5, 13.5, 27): konus(b, 1.0, 0.6, 1.0, 30, 10, 'granit', 0, 1, (x, 61.2))
for x in (-13, 13): konus(b, 0.5, 0.6, 0.5, 7.4, 8, 'stoman', 0, 1, (x, 65))
# ---- площадът: плочник, водното огледало с фонтани, дървета
for q in (b, l):
    r = R_(139, 92); prosto(q, r, 0, 0.6, 'granit')
    nx, nz = (9, 6) if q is b else (2, 1); [q.q([(-139 + 278 * i / nx, 0.6, -92 + 184 * (j + 1) / nz), (-139 + 278 * (i + 1) / nx, 0.6, -92 + 184 * (j + 1) / nz), (-139 + 278 * (i + 1) / nx, 0.6, -92 + 184 * j / nz), (-139 + 278 * i / nx, 0.6, -92 + 184 * j / nz)], 'plaza') for i in range(nx) for j in range(nz)]
    n = 24 if q is b else 8
    for s in (-1, 1): plocha(q, [(s * 72 + 34 * math.sin(2 * math.pi * k / n), 71 + 14 * math.cos(2 * math.pi * k / n)) for k in range(n)], 0.95, 'voda'); pateka(q, [(s * 72 + 34.8 * math.sin(2 * math.pi * k / n), 71 + 14.8 * math.cos(2 * math.pi * k / n)) for k in range(n)], 0.6, 1.3, 'granit', 16, (0, .3), True); pateka(q, [(s * 72 + 34 * math.sin(2 * math.pi * k / n), 71 + 14 * math.cos(2 * math.pi * k / n)) for k in range(n)][::-1], 0.9, 1.3, 'granit', 16, (0, .3), True)
    for s in (-1, 1): kutia(q, (*sorted((s * 112, s * 135)), -86, 50), 0.6, 1.0, 'granit', 'treva'); kutia(q, (*sorted((s * 20, s * 104)), -88, -74), 0.6, 1.0, 'granit', 'treva')
for s in (-1, 1):
    for k in range(5): konus(b, 0.3, 0.95, 0.12, 5.5 + 2.5 * (k == 2), 5, 'svetlo', 0, 1, (s * 72 + (k - 2) * 10, 71))
def dyrvo(x, z, h): konus(b, 0.35, 1.0, 0.3, 3.0, 5, 'granit', 0, 1, (x, z)); konus(b, 0.8 * h * .3, 2.6, h * 0.36, 2.6 + h * 0.3, 7, 'dyrvo', 0, 1, (x, z)); konus(b, h * 0.36, 2.6 + h * 0.3, 0, 2.6 + h * 0.95, 7, 'dyrvo', 0, 1, (x, z))
for s in (-1, 1):
    for k in range(9): dyrvo(s * (118 + (k % 2) * 10), -78 + k * 14.5 + random.uniform(-2, 2), random.uniform(9, 13))
    for k in range(6): dyrvo(s * (28 + k * 14), -81, random.uniform(8, 12))
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((230, 150, 560), (0, 210, 0), 44, 700, 1300), 'cyala2': ((-420, 300, 480), (0, 205, 0), 46, 700, 1300), 'otdolu': ((30, 8, 165), (0, 165, -14), 20, 900, 1300), 'most': ((62, 190, 130), (0, 158, -14), 34, 900, 1300), 'varh': ((130, 420, 130), (50, 385, -14), 46, 900, 1300), 'podium': ((120, 60, 190), (0, 34, 10), 30, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'most'], ('petronas', 452 / 1.903, 0.953 * 452 / 1.903, ['cyala', 'most']), sila=1.15)
