# НАШИЯТ КАПИТОЛИЙ (11.12.2026) вместо assets/heavy/lm/capitol.glb: 229 × 107 м, куполът 88 м; три портика със стълби към +Z, две малки куполчета, двете крила.
#   ./uni.sh capitol
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo3 import *
U.nachalo('capitol', seed=1800); b, l = B(), B(); PI = math.pi; BAY = 4.6; Y0, Y1, Y2, Y3 = 5.5, 18.0, 20.6, 22.4
def korpus(q, r, sides=ALL, y1=Y1):
    d = q is b
    for sd in sides: stena(q, r, sd, .3, Y0, 'rust', 6, 1, BAY, Y0 - .3, off=.35, sluch=False); stena(q, r, sd, Y0, y1, 'fas', 6, 1, BAY, y1 - Y0, sluch=False)
    if d: pr(q, r, .35, Y0, .7, Y0 + .25, 'kap', None, sides); pr(q, r, .7, Y0 + .25, 0, Y0 + .5, 'kap', None, sides)
    pr(q, r, .25, y1 - .1, .25, y1 + 1.6, 'friz', 12 if d else None, sides, (0, .7)); pr(q, r, .25, y1 + 1.5, 1.1, y1 + 2.1, 'friz', 12 if d else None, sides, (.4, .75)); pr(q, r, 1.1, y1 + 2.1, 1.1, y1 + 2.6, 'kap', None, sides); pr(q, r, 1.1, y1 + 2.6, -.2, y1 + 2.65, 'kap', None, sides)
    pr(q, r, -.2, y1 + 2.6, -.2, y1 + 4.2, 'balust', 10 if d else None, sides); d and pr(q, r, -.7, y1 + 2.4, -.7, y1 + 4.2, 'balust', None, sides, obr=True); d and [q.q([P(r, sd, .2, y1 + 4.2, -.2), P(r, sd, strana(r, sd)[3] - .2, y1 + 4.2, -.2), P(r, sd, strana(r, sd)[3] - .7, y1 + 4.2, -.7), P(r, sd, .7, y1 + 4.2, -.7)], 'kap') for sd in sides]
    pokriv(q, r, y1 + 2.65, 'pokriv', 18 if d else None)
def portik(q, cx, z, n, st, dep=8.5, fr=True, stylbi=13):      # n колони на стъпка st, стълби напред
    d = q is b; W = (n - 1) * st / 2 + 1.3; r = (cx - W, cx + W, z - 1, z + dep); kutia(q, r, .3, Y0, 'rust', 'ploch', ('+x', '-x', '+z')); q.q([(cx - W, Y0, z + .12), (cx + W, Y0, z + .12), (cx + W, Y1, z + .12), (cx - W, Y1, z + .12)], 'portal')
    for i in range(n):
        x = cx - (n - 1) * st / 2 + i * st
        if d: kolona(b, (x, z + dep - 1.4), Y0, Y1, .72, 12, abak=1.3, hk=1.5)
        else: prosto(l, R_(.65, .65, x, z + dep - 1.4), Y0, Y1, 'kolona')
    if d: [kolona(b, (cx + s * (W - 1.3), z + 2.6), Y0, Y1, .72, 10, abak=1.3, hk=1.5) for s in (-1, 1)]
    e = (cx - W, cx + W, z, z + dep); kutia(q, e, Y1, Y2, 'friz', 'pokriv', ('+x', '-x', '+z'), dolu='kap'); pr(q, e, 0, Y2 - .9, .9, Y2 - .2, 'kap', None, ('+x', '-x', '+z')); pr(q, e, .9, Y2 - .2, .9, Y2 + .2, 'kap', None, ('+x', '-x', '+z')); pokriv(q, (e[0] - .9, e[1] + .9, e[2], e[3] + .9), Y2 + .2, 'pokriv')
    hF = W * .30; f = (cx - W - .9, cx + W + .9, z - 6, z + dep + .5); dvuskat(q, f, Y2 + .2, Y2 + .2 + hF, 'z', 'pokriv', 12 if d else 60, 'fronton')
    if d: [greda(b, (cx + s * (W + .9), Y2 + .3, z + dep + .7), (cx, Y2 + .35 + hF, z + dep + .7), .7, 'kap', h=.5) for s in (-1, 1)]
    N = 8 if d else 1      # стълбите: наклонена плоча с текстура + страници
    w_ = W - 1.2; z0, z1 = z + dep, z + dep + stylbi
    if d:
        for k in range(N): y = Y0 - (k + 1) * (Y0 - .3) / (N + 1); kutia(b, (cx - w_, cx + w_, z0 - .1, z0 + (k + 1) * stylbi / N), max(.3, y - .65), y, 'stap', 'stap', ('+z',))
    else: q.q([(cx - w_, .3, z1), (cx + w_, .3, z1), (cx + w_, Y0, z0), (cx - w_, Y0, z0)], 'stap')
    for s in (-1, 1): kutia(q, (*sorted((cx + s * w_, cx + s * (w_ + 1.4))), z0 - .1, z0 + stylbi * .45), .3, Y0, 'rust', 'kap', ('+x', '-x', '+z')); kutia(q, (*sorted((cx + s * w_, cx + s * (w_ + 1.4))), z0 + stylbi * .4, z1 + .3), .3, 2.6, 'kap', 'kap', ('+x', '-x', '+z')); d and (konus(b, .25, 2.6, .2, 5.2, 6, 'statuya', 0, 1, (cx + s * (w_ + .7), z1 - .7)), kupol(b, (cx + s * (w_ + .7), z1 - .7), .55, 5.0, 1.1, 8, 'fenerche', 1))
for q in (b, l):
    d = q is b; t = 14 if d else None
    korpus(q, (-31, 31, -22, 20)); portik(q, 0, 20, 8, 4.1, 9, stylbi=14); korpus(q, (-17, 17, -33, -22), ('+x', '-z', '-x')); 
    for s in (-1, 1):
        S_ = lambda a, c: tuple(sorted((s * a, s * c)))
        out = '+x' if s > 0 else '-x'; inn = '-x' if s > 0 else '+x'
        korpus(q, (*S_(31, 62), -17, 14), ('+z', '-z', out)); korpus(q, (*S_(62, 79), -10, 6), ('+z', '-z')); korpus(q, (*S_(79, 113), -36, 30)); portik(q, s * 96, 30, 6, 4.2, 8, stylbi=11)
        # двускатният покрив на крилото, малкото куполче
        r = (*S_(82, 110), -33, 27); dvuskat(q, r, Y1 + 2.7, Y1 + 8.2, 'z', 'pokriv', 11 if d else 99, 'zid', (10, 10)); pokriv(q, (s * 96 - 3, s * 96 + 3, -19, 13), Y1 + 8.0, 'oberl') if False else None
        c = (s * 46, -1); n = 12 if d else 8; konus(q, 9.6, 20.6, 9.6, 24.4, n, 'zid', 0, n // 2, c); konus(q, 9.6, 24.4, 10.2, 25, n, 'kap', 0, 1, c); konus(q, 10.2, 25, 8.4, 25.3, n, 'kap', 0, 1, c); kupol(q, c, 8.6, 25.2, 4.2, 16 if d else 8, 'pokriv', 4, SFERA if d else SFERA[::2]); konus(q, 2.0, 29, 2.0, 31.6, 8, 'fenerche', 0, 2, c); kupol(q, c, 2.3, 31.6, 1.5, 8, 'pokriv', 1, SFERA[::2])
    # ---- големият купол
    kutia(q, R_(19, 19, 0, -1), 20, 27, 'zid', 'pokriv'); pr(q, R_(19, 19, 0, -1), 0, 26.2, .8, 27, 'kap', None); c = (0, -1); n = 32 if d else 12
    konus(q, 19.2, 27, 18.4, 30.5, n, 'zid', 0, 8 if d else 4, c); konus(q, 18.4, 30.5, 14.4, 30.7, n, 'ploch', 0, 1, c)
    konus(q, 14.4, 30.7, 14.4, 42, 24 if d else 12, 'baraban', 0, 24 if d else 12, c)
    konus(q, 17.6, 42, 17.6, 43.6, n, 'friz', 0, 8 if d else 4, c); konus(q, 17.6, 43.6, 18.4, 44.2, n, 'kap', 0, 1, c); konus(q, 14.4, 42, 17.6, 42, n, 'kap', 0, 1, c); konus(q, 17.9, 44.2, 17.9, 45.8, n, 'balust', 0, 8 if d else 4, c); konus(q, 17.9, 44.2, 13.6, 44.4, n, 'ploch', 0, 1, c) if not d else konus(q, 18.4, 44.2, 13.6, 44.3, n, 'ploch', 0, 1, c)
    konus(q, 13.6, 44.3, 13.6, 52.6, 24 if d else 12, 'gorbar', 0, 24 if d else 12, c); konus(q, 13.6, 52.6, 14.6, 53.4, n, 'friz', 0, 8 if d else 4, c, (.4, 1)); konus(q, 14.6, 53.4, 13.2, 53.6, n, 'kap', 0, 1, c); konus(q, 13.0, 53.6, 12.8, 56, n, 'kap', 0, 4, c)
    prof = [(12.8, 56), (12.5, 59), (11.7, 62), (10.3, 65.2), (8.4, 68.2), (6.2, 70.4), (4.6, 71.4)]; vyrt(q, c, prof if d else prof[::2], n if d else 12, 'kupol', n // 4 if d else 6)
    konus(q, 4.6, 71.4, 5.0, 71.9, 16 if d else 8, 'kap', 0, 1, c); konus(q, 5.0, 71.9, 3.0, 72, 16 if d else 8, 'kap', 0, 1, c); konus(q, 2.7, 72, 2.7, 77.4, 12 if d else 6, 'fenerche', 0, 4 if d else 2, c); konus(q, 3.5, 77.4, 3.5, 78, 12 if d else 6, 'kap', 0, 1, c); kupol(q, c, 3.1, 78, 2.6, 12 if d else 6, 'kap', 2, SFERA if d else SFERA[::2]); konus(q, 1.0, 80.3, .8, 82, 8, 'kap', 0, 1, c); figura(q, c, 82, 6.0, 'statuya', 8 if d else 4)
    # теренът
    r = R_(120, 60); prosto(q, r, 0, .3, 'kap'); pokriv(q, r, .3, 'ploch', 20 if d else None)
    for s in (-1, 1): kutia(q, (*sorted((s * 24, s * 80)), 22, 56), .3, .6, 'kap', 'treva'); kutia(q, (*sorted((s * 24, s * 76)), -56, -38), .3, .6, 'kap', 'treva')
    kutia(q, (-18, 18, -56, -40), .3, .6, 'kap', 'treva')
for k in range(28): a = 2 * PI * (k + .5) / 28; p = (16.6 * math.cos(a), -1 + 16.6 * math.sin(a)); konus(b, .62, 31.2, .55, 41, 8, 'kolona', 0, 2, p); konus(b, .55, 41, .95, 42, 6, 'kap', 0, 1, p); konus(b, .85, 30.6, .85, 31.2, 6, 'kap', 0, 1, p)
for k in range(12): a = 2 * PI * k / 12; konus(b, .3, 72, .3, 77.4, 5, 'kolona', 0, 1, (3.1 * math.cos(a), -1 + 3.1 * math.sin(a)))
# пилони със знамена, дървета
for x in (-96, 96): konus(b, .16, 27, .1, 37, 5, 'kap', 0, 1, (x, 8)); [b.q(p, 'flag') for p in ([(x, 33.6, 8), (x + 5.2, 33.6, 8.4), (x + 5.2, 36.8, 8.4), (x, 36.8, 8)], [(x + 5.2, 33.6, 8.38), (x, 33.6, 7.98), (x, 36.8, 7.98), (x + 5.2, 36.8, 8.38)])]
def dyrvo(x, z, h): konus(b, .4, .5, .3, h * .35, 5, 'statuya', 0, 1, (x, z)); kupol(b, (x, z), h * .34, h * .62, h * .4, 7, 'dyrvo', 2, SFERA[::2], rot=x); konus(b, h * .12, h * .3, h * .34, h * .62, 7, 'dyrvo', x, 2, (x, z))
for s in (-1, 1):
    for x in (30, 42, 54, 66): dyrvo(s * x, 50 + random.uniform(-2, 2), random.uniform(8, 12)); dyrvo(s * x, -50 + random.uniform(-2, 2), random.uniform(8, 12))
    for x in (34, 72): dyrvo(s * x, 34, random.uniform(8, 11))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((128, 86, 250), (6, 20, 4), 35, 1200, 800), 'lice': ((22, 14, 118), (0, 36, 10), 28, 1200, 800), 'otgore': ((-130, 120, -150), (0, 16, 0), 34, 1200, 800), 'kupol': ((42, 62, 62), (0, 55, 0), 34, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'lice'], ('capitol', 229 / 1.903, .369 * 229 / 1.903, ['cyala', 'lice']), sila=1.15, nebe=.72)
