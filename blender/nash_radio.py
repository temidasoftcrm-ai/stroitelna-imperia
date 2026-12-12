# НАШЕТО РАДИО СИТИ (11.12.2026) вместо Meshy assets/heavy/lm/radiocity2.glb: театърът със заобления ъгъл (+X, +Z), неоновата козирка и кулата до 128 м. Буквите са наши: „MUSIC HALL“.
#   ./uni.sh radio
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo2 import *
U.nachalo('radio', seed=32); b, l = B(), B(); BAY, FH = 2.85, 3.7; HX, HZ, RR = 38.0, 20.0, 7.0
def ygyl(o, n): return [(HX - RR + (RR + o) * math.sin(math.pi / 2 * k / n), HZ - RR + (RR + o) * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
def forma(o, n=8): return [(-HX - o, HZ + o)] + ygyl(o, n) + [(HX + o, -HZ - o), (-HX - o, -HZ - o)]
def lice(o, n=8, x0=-36.5, z1=-9): return [(x0, HZ + o)] + ygyl(o, n) + [(HX + o, z1)]
for q, n in ((b, 8), (l, 3)):
    pateka(q, forma(0, n), 0, 5.6, 'baza', 17, zatv=True); pateka(q, forma(0, n), 5.6, 20, 'nad', 13, zatv=True); plocha(q, forma(0, n), 20, 'terasa')
    pateka(q, forma(0, n), 20, 21.2, 'kamak', 8, zatv=True); pateka(q, forma(-0.6, n)[::-1], 20, 21.2, 'kamak', 8, zatv=True)
    for p0, p1 in zip(forma(0, n), forma(0, n)[1:] + forma(0, n)[:1]):
        i0, i1 = [(p[0] + (-0.6 if p[0] > 0 else 0.6), p[1] + (-0.6 if p[1] > 0 else 0.6)) for p in (p0, p1)]; q.q([(p0[0], 21.2, p0[1]), (p1[0], 21.2, p1[1]), (i1[0], 21.2, i1[1]), (i0[0], 21.2, i0[1])], 'kamak')
    # козирката
    M, I = lice(3.6, n), lice(0, n); pateka(q, M, 5.4, 10.0, 'markiza', 36, s0=4.0)
    for k in range(len(M) - 1): q.q([(I[k][0], 5.4, I[k][1]), (I[k + 1][0], 5.4, I[k + 1][1]), (M[k + 1][0], 5.4, M[k + 1][1]), (M[k][0], 5.4, M[k][1])], 'lampi', 0, 1); q.q([(M[k][0], 10, M[k][1]), (M[k + 1][0], 10, M[k + 1][1]), (I[k + 1][0], 10, I[k + 1][1]), (I[k][0], 10, I[k][1])], 'pokriv')
    q.q([(-36.5, 5.4, HZ), (-36.5, 5.4, HZ + 3.6), (-36.5, 10, HZ + 3.6), (-36.5, 10, HZ)], 'chereno'); q.q([(HX + 3.6, 5.4, -9), (HX, 5.4, -9), (HX, 10, -9), (HX + 3.6, 10, -9)], 'chereno')
M = lice(3.95, 8)
for y0, y1 in ((5.1, 5.5), (9.9, 10.3)): pateka(b, M, y0, y1, 'ryb', 8, v=(0.4, 0.6)); [b.q([(a[0], y1, a[1]), (c[0], y1, c[1]), (e[0], y1, e[1]), (d[0], y1, d[1])], 'metal') for a, c, d, e in zip(M, M[1:], lice(3.5, 8), lice(3.5, 8)[1:])]
def telo(r, y0, y1, pil=True, kr=True, sides=ALL):
    for sd in sides:
        for q in (b, l): stena(q, r, sd, y0, y1, 'fas', 12, 24, BAY, FH)
        L = strana(r, sd)[3]; n = max(1, round(L / BAY)); bw = L / n
        if pil: [rebro(b, r, sd, max(0, k * bw - 0.5), min(L, k * bw + 0.5), y0, y1 + (1.9 if k % 2 == 0 else 1.1), 0.4, 'pil', 'kamak') for k in range(n + 1)]
        if kr: stena(b, r, sd, y1 - 3, y1, 'vrah', 12, 1, BAY, 3, off=0.12, sluch=False)
    for q in (b, l): pokriv(q, r, y1, 'pokriv')
    bord(b, r, y1, 1.0, 'kamak')
telo((-34.2, 22.8, -18.5, 5.2), 20, 43); telo((-20, 22.8, 5.2, 11.2), 20, 33, sides=('+z', '+x', '-x')); telo((-28, -11, -17, 2.5), 43, 54)
telo((-36.5, -27.4, 8.2, 19.6), 20, 62); telo((-34.8, -29.1, 10.2, 17.6), 62, 68); telo((22.2, 30.8, 7.6, 19.6), 20, 47); telo((24.0, 29.0, 9.6, 17.6), 47, 52)        # двете кули с табелите
telo((10.8, 28.0, -17.6, 2.4), 20, 84); telo((-9.2, 11.0, -13.2, 7.0), 20, 99); telo((-7.0, 8.8, -11.2, 5.4), 99, 113); telo((-4.6, 6.4, -8.8, 3.2), 113, 121.5); telo((-2.2, 4.0, -6.4, 0.8), 121.5, 126.5, kr=False)
kutia(b, R_(1.6, 1.6, 0.9, -2.8), 126.5, 129.5, 'metal', 'pokriv'); konus(b, 0.45, 129.5, 0.12, 137, 6, 'metal', 0, 1, (0.9, -2.8)); kutia(b, R_(0.35, 0.35, 0.9, -2.8), 136.8, 137.5, 'avia', 'avia')
# вертикалните табели (перпендикулярни, с букви от двете страни) + опори
for x, y0, y1 in ((-31.9, 13.5, 47.5), (26.5, 12.5, 41.0)):
    for q in (b, l): r = (x - 0.7, x + 0.7, 20.4, 24.6); prosto(q, r, y0, y1, 'vert', ('+x', '-x')); prosto(q, r, y0, y1, 'ryb', ('+z', '-z')); pokriv(q, r, y1, 'chereno'); pokriv(q, r, y0, 'chereno', dolu=True)
    for y in (y0 + 1.5, (y0 + y1) / 2, y1 - 1.5): greda(b, (x, y, 19.4), (x, y, 20.5), 0.5, 'metal')
    kutia(b, (x - 0.35, x + 0.35, 20.9, 24.1), y1, y1 + 1.4, 'ryb', 'chereno')
# медальоните на страничната фасада и ребра по нея
def disk(q, r, sd, a, y, R, n, cell, off):
    e = lambda k, RR_, o: P(r, sd, a + RR_ * math.cos(2 * math.pi * k / n), y + RR_ * math.sin(2 * math.pi * k / n), o); q.face([e(k, R, off) for k in range(n)], [U.uvp(cell, .5 + .5 * math.cos(2 * math.pi * k / n), .5 + .5 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    for k in range(n): q.q([e(k + 1, R, off), e(k, R, off), e(k, R, 0), e(k + 1, R, 0)], 'metal')
r0 = R_(HX, HZ)
for sd, A_ in (('+x', (14, 21.5, 29)), ('-z', (14, 38, 62)), ('-x', (10, 20, 30))):
    for a in A_: rebro(b, r0, sd, a - 3.1, a + 3.1, 10.8, 19.4, 0.3, 'kamak', 'kamak'); disk(b, r0, sd, a, 15.1, 2.6, 18, 'medal', 0.6)
for x in (-21, 0, 18): kutia(b, (x - 4, x + 4, 12.4, 17.8), 20, 20.9, 'kamak', 'gradina')
for x, z, hx, hz, y, h in ((-24, -8, 4, 3, 54, 3), (18, -8, 4, 5, 84, 3.4), (-16, 4, 2, .8, 43, 2), (-26, -14, 3, 2, 43, 3), (6, 8.5, 5, 1.6, 33, 2.2)): kutia(b, R_(hx, hz, x, z), y, y + h, 'metal', 'pokriv')
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((125, 70, 175), (0, 62, 0), 44, 700, 1300), 'cyala2': ((-140, 110, 165), (0, 60, 0), 44, 700, 1300), 'otzad': ((-120, 100, -170), (0, 60, 0), 44, 700, 1300), 'ygyl': ((74, 12, 62), (20, 19, 10), 34, 900, 1300), 'tabela': ((-58, 22, 62), (-28, 29, 18), 40, 900, 1300), 'varh': ((55, 128, 62), (1, 108, -3), 42, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'ygyl'], ('radiocity2', 137.5 / 1.901, 0.952 * 137.5 / 1.901, ['cyala']), sila=1.2)
