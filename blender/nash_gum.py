# НАШИЯТ ГУМ (11.12.2026, Москва): дълга фасада 242 м към Червения площад (+Z), три етажа, централен портал с кула, ъглови и средни кули с шатри, три стъклени свода (пасажите) по дължината.
#   ./uni.sh gum
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('gum', seed=1893, grub=.8); b, l = B(), B(); PI = math.pi
X, Z, H = 121.0, 44.0, 22.0
def kulichka(q, d, c, w, y0, y1, h):
    r = R_(w, w, *c); [stena(q, r, sd, y0, y1, 'kula', 1, 1, 2 * w, y1 - y0, sluch=False) for sd in ALL]; pr(q, r, 0, y1, .5, y1 + .6, 'kap')
    konus(q, w * 1.5, y1 + .6, 0, y1 + .6 + h, 4 if not d else 8, 'shatyr', PI / 8 if d else PI / 4, 4, c); d and kupol(b, c, .35, y1 + .6 + h, .8, 5, 'zlato', 1, SFERA[::2])
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    r = (-X, X, -Z, Z)
    for sd in ALL: stena(q, r, sd, 0, H, 'fas', 4, 1, 7.6, H, sluch=False) if sd != '+z' else (stena(q, r, '+z', 0, H, 'fas', 4, 1, 7.6, H, sluch=False, a1=X - 9), stena(q, r, '+z', 0, H, 'fas', 4, 1, 7.6, H, sluch=False, a0=X + 9))
    q.q([(-9, 0, Z + 1.5), (9, 0, Z + 1.5), (9, 34, Z + 1.5), (-9, 34, Z + 1.5)], 'centar'); prosto(q, (-9.0, 9.0, Z - 1, Z + 1.5), 0, 34, 'kula', ('+x', '-x')); pokriv(q, (-9.0, 9.0, Z - 1, Z + 1.5), 34, 'kap')
    pr(q, r, 0, H, .8, H + .8, 'kap'); pr(q, r, .8, H + .8, .8, H + 1.6, 'kap'); pokriv(q, r, H + 1.6, 'pokriv', F(24, None))
    kulichka(q, d, (0.0, Z - 4), 6, 34, 40, 12)
    for sx in (-1, 1):
        for sz in (-1, 1): kulichka(q, d, (sx * (X - 4), sz * (Z - 4)), 4.5, H, H + 7, 9)
        kulichka(q, d, (sx * 60.0, Z - 3), 3.5, H, H + 5, 7)
    # стъклените сводове над пасажите
    for z in (-24.0, 0.0, 24.0):
        n = F(10, 4); c = lambda a: (math.cos(a) * 7.5, math.sin(a) * 6)
        for k in range(n):
            a0, a1 = PI * k / n, PI * (k + 1) / n; (z0, y0), (z1, y1) = c(a0), c(a1)
            q.q([(-X + 6, H + 1.6 + y0, z + z0), (X - 6, H + 1.6 + y0, z + z0), (X - 6, H + 1.6 + y1, z + z1), (-X + 6, H + 1.6 + y1, z + z1)][::-1] if True else None, 'stuklo', 0, 1, 0, 1)
    r = (-140.0, 140.0, -60.0, 110.0); prosto(q, r, -.4, .02, 'kaldaram'); pokriv(q, r, .02, 'kaldaram', F(12, None))
    if d:
        for x in range(-110, 111, 22): konus(b, .14, 0, .1, 5, 4, 'kap', 0, 1, (x, 56)); kupol(b, (x, 56), .4, 5, .8, 5, 'fener', 1, SFERA[::2])
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((60, 60, 260), (0, 18, 0), 32, 1400, 800), 'centar': ((14, 18, 110), (0, 22, 40), 32, 1200, 800), 'otgore': ((-160, 140, -180), (0, 10, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'centar'], None, sila=1.1)
