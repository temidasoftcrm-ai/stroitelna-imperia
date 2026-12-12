# НАШАТА БУРЖ ХАЛИФА (11.12.2026) вместо assets/heavy/lm/burj.glb: 828 м, план Y от три крила, отстъпите се вият спирално, механични пояси, стоманената игла, езерото и градината.
#   ./uni.sh burj
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('burj', seed=28, grub=0.5, metal=0.05); b, l = B(), B(); PI = math.pi; CX, CZ = 0.0, 0.0
D = [66, 59, 52, 45, 38, 31.5, 25, 19, 13.5]; W = [8.2, 8.6, 9.0, 9.5, 10.0, 10.4, 10.6, 10.4, 9.8]          # край на крилото и полуширина за 9-те степени
HT = lambda w, j: [92, 150, 214, 282, 350, 414, 474, 530, 580][j] + (w - 1) * 21                        # спиралата: всяко крило е с 21 м по-високо от предишното
def krilo(w, j, n, o=0.0):      # U-образна пътека: от ядрото по лявата страна, около носа, обратно (отвън отляво надясно)
    a = PI / 2 + w * 2 * PI / 3; f, s = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); hw, d = W[j] + o, D[j] + o; nos = hw * 0.75; P_ = [(-hw, 0)] + [(-hw * math.cos(PI * k / n), d - nos + nos * math.sin(PI * k / n)) for k in range(n + 1)] + [(hw, 0)]
    return [(CX + f[0] * v + s[0] * u, CZ + f[1] * v + s[1] * u) for u, v in P_]
def plast(q, pts, y0, y1, zatv=False, hh=112.0, tile=26.0):
    y = y0
    while y < y1 - 1e-3: m = min(y1 - y, hh - y % hh); pateka(q, pts, y, y + m, 'fas', tile, ((y % hh) / hh, (y % hh + m) / hh), zatv); y += m
MEH = (74, 154, 244, 342, 438, 520)
for q, n in ((b, 8), (l, 3)):
    for w in range(3):
        y0 = 0.6
        for j in range(9):
            y1 = HT(w, j); p = krilo(w, j, n); plast(q, p, y0, y1); plocha(q, p, y1, 'ter'); y0 = y1
            if q is b: pateka(b, krilo(w, j, n, .35), y1 - 1.2, y1 + 2.2, 'stoman', 26, (0, .4)); pateka(b, krilo(w, j, n, -.3)[::-1], y1, y1 + 2.2, 'stoman', 26, (0, .4))
    for y in MEH:
        for w in range(3): j = next((j for j in range(9) if HT(w, j) > y + 8), None); j is not None and pateka(q, krilo(w, j, n, .25), y, y + 7.5, 'meh', 26)
    m = 18 if q is b else 8; kr = lambda R: [(CX + R * math.sin(2 * PI * k / m), CZ + R * math.cos(2 * PI * k / m)) for k in range(m)]
    plast(q, kr(12.6), 500, 612, True); plocha(q, kr(12.6), 612, 'ter')
    ST_ = ((10.2, 612, 640), (8.2, 640, 668), (6.4, 668, 696), (4.8, 696, 722), (3.4, 722, 746))
    for R, y0, y1 in ST_:
        konus(q, R, y0, R * .96, y1, m, 'stoman', 0, 4, (CX, CZ)); konus(q, R * .96, y1, R * .5, y1 + 1.2, m, 'igla', 0, 1, (CX, CZ))
        if q is b: konus(b, R, y0 + (y1 - y0) * .5, R + .5, y0 + (y1 - y0) * .5 + .8, m, 'igla', 0, 1, (CX, CZ)); konus(b, R + .5, y0 + (y1 - y0) * .5 + .8, R * .97, y0 + (y1 - y0) * .5 + 1.5, m, 'igla', 0, 1, (CX, CZ))
    for R0, y0, R1, y1 in ((2.4, 746, 2.0, 776), (1.6, 776, 1.1, 804), (.8, 804, .25, 828)): konus(q, R0, y0, R1, y1, 8, 'igla', 0, 1, (CX, CZ))
kutia(b, R_(.7, .7, CX, CZ), 827.4, 828.6, 'avia', 'avia')
# вертикалните ребра по носовете и страните
for w in range(3):
    y0 = 5
    for j in range(9):
        y1 = HT(w, j); p, p2 = krilo(w, j, 8), krilo(w, j, 8, 1.1)
        for k in (1, 3, 5, 7, 9): (x, z), (X, Z_) = p[k], p2[k]; t = (Z_ - z, -(X - x)); L = math.hypot(*t) or 1; t = (t[0] / L * .3, t[1] / L * .3); b.q([(x + t[0], y0, z + t[1]), (X, y0, Z_), (X, y1, Z_), (x + t[0], y1, z + t[1])][::-1], 'igla', 0, .3); b.q([(X, y0, Z_), (x - t[0], y0, z - t[1]), (x - t[0], y1, z - t[1]), (X, y1, Z_)][::-1], 'igla', 0, .3)
        y0 = y1
# подиумът: три павилиона между крилата и входове по носовете
for q, n in ((b, 12), (l, 5)):
    for w in range(3):
        a = PI / 2 + (w + .5) * 2 * PI / 3; c = (CX + 30 * math.cos(a), CZ + 30 * math.sin(a)); C = [(c[0] + 19 * math.sin(2 * PI * k / n), c[1] + 19 * math.cos(2 * PI * k / n)) for k in range(n)]; C1 = [(c[0] + 20.5 * math.sin(2 * PI * k / n), c[1] + 20.5 * math.cos(2 * PI * k / n)) for k in range(n)]
        pateka(q, C, .6, 14, 'pod', 24, (0, 1), True); pateka(q, C, 14, 15, 'igla', 24, (0, .3), True, C1); pateka(q, C1, 15, 15.8, 'igla', 24, (0, .3), True); plocha(q, C1, 15.8, 'ter')
        a = PI / 2 + w * 2 * PI / 3; e = (CX + 76 * math.cos(a), CZ + 76 * math.sin(a)); E_ = [(e[0] + 11 * math.sin(2 * PI * k / n), e[1] + 11 * math.cos(2 * PI * k / n)) for k in range(n)]; pateka(q, [(e[0] + (x - e[0]) * .8, e[1] + (z - e[1]) * .8) for x, z in E_], .6, 7, 'pod', 24, (0, .5), True); pateka(q, E_, 7, 8, 'igla', 20, (0, .3), True); plocha(q, E_, 8, 'stoman'); plocha(q, E_, 7, 'svetlo', dolu=True)
    # площадът (кръг), езерото към +Z, алеи и зеленина
    N = 36 if q is b else 14; K_ = lambda R, c=(0, 0), k1=1.0: [(CX + c[0] + R * math.sin(2 * PI * k / N), CZ + c[1] + R * k1 * math.cos(2 * PI * k / N)) for k in range(N)]
    pateka(q, K_(138), 0, .6, 'granit', 30, (0, .2), True); rr = [138, 112, 88, 0]
    for R0, R1, ce in ((138, 112, 'plaza'), (112, 90, 'treva'), (90, 60, 'plaza'), (60, 0, 'plaza')):
        A_, C_ = K_(R0), K_(R1) if R1 else None
        for k in range(N):
            k1 = (k + 1) % N; p0, p1 = A_[k], A_[k1]
            if C_: q.q([(p0[0], .6, p0[1]), (p1[0], .6, p1[1]), (C_[k1][0], .6, C_[k1][1]), (C_[k][0], .6, C_[k][1])], ce)
            else: q.t([(p0[0], .6, p0[1]), (p1[0], .6, p1[1]), (CX, .6, CZ)], ce)
    for s in (-1, 1): plocha(q, K_(26, (s * 62, 78), .62), .95, 'voda'); pateka(q, K_(26.9, (s * 62, 78), .62), .6, 1.3, 'granit', 24, (0, .3), True); pateka(q, K_(26, (s * 62, 78), .62)[::-1], .9, 1.3, 'granit', 24, (0, .3), True)
    for w in range(3): a = PI / 2 + w * 2 * PI / 3; f, s = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); p = [(CX + f[0] * v + s[0] * u, .68, CZ + f[1] * v + s[1] * u) for u, v in ((-8, 136), (8, 136), (8, 80), (-8, 80))]; q.q(p[::-1] if False else p, 'plaza')
for s in (-1, 1):
    for k in range(5): konus(b, .35, .95, .12, 10 + 5 * (k == 2), 5, 'svetlo', 0, 1, (CX + s * 62 + (k - 2) * 9, CZ + 78))
def palma(x, z, h):
    konus(b, .4, .6, .28, h, 5, 'stab', 0, 1, (x, z))
    for k in range(6): a = k * PI / 3 + random.random(); g = lambda R, y, t: (x + R * math.cos(a) - t * math.sin(a), y, z + R * math.sin(a) + t * math.cos(a)); p = [g(.1, h, -.2), g(2.6, h + .8, -.9), g(4.6, h - 1.6, 0), g(2.6, h + .8, .9)]; b.q(p, 'palma'); b.q(p[::-1], 'palma')
for k in range(28):
    a = k * 2 * PI / 28 + .11
    if min(abs((a - (PI / 2 + w * 2 * PI / 3) + PI) % (2 * PI) - PI) for w in range(3)) > .12: palma(CX + 101 * math.cos(a), CZ + 101 * math.sin(a), random.uniform(8, 12))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((420, 260, 1000), (0, 385, 0), 42, 700, 1300), 'otdolu': ((90, 5, 250), (0, 330, 0), 20, 700, 1300), 'otstypi': ((180, 470, 210), (0, 400, 0), 34, 900, 1300), 'varh': ((130, 720, 170), (0, 700, 0), 36, 900, 1300), 'osnova': ((170, 90, 250), (0, 34, 10), 32, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'osnova'], ('burj', 0.01, 0, ['cyala']), sila=1.15)
