# НАШИЯТ ИСТОРИЧЕСКИ МУЗЕЙ (11.12.2026, Москва): червена тухла, главната фасада към Червения площад (+Z) с две високи кули (≈ 50 м) с шатри, порталът, ъглови и задни кулички, бели рамки и кокошници.
#   ./uni.sh istoricheski
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('istoricheski', seed=1883, grub=.8); b, l = B(), B(); PI = math.pi
X, Z, H = 40.0, 22.0, 22.0
def kula(q, d, c, w, y1, h, n=4):
    r = R_(w, w, *c); [stena(q, r, sd, 0, y1, 'kula', 1, 1, 2 * w, y1, sluch=False) for sd in ALL]; pr(q, r, 0, y1, .5, y1 + .6, 'kap'); pr(q, r, .5, y1 + .6, .5, y1 + 1.2, 'kap')
    if d: [pinakyl(b, (c[0] + sx * w, c[1] + sz * w), .45, y1, y1 + 2.5, y1 + 4.5, 'kap', 'shatyr') for sx in (-1, 1) for sz in (-1, 1)]
    konus(q, w * 1.05, y1 + 1.2, w * .95, y1 + 4, 8 if d else 4, 'tuhla', PI / 8, 4, c); konus(q, w * 1.05, y1 + 4, 0, y1 + 4 + h, 8 if d else 4, 'shatyr', PI / 8, 4, c)
    if d: kupol(b, c, .4, y1 + 4 + h, .9, 5, 'zlato', 1, SFERA[::2]); konus(b, .07, y1 + 4.8 + h, .04, y1 + 7 + h, 4, 'zlato', 0, 1, c)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    r = (-X, X, -Z, Z); [stena(q, r, sd, 0, H, 'fas', 4, 1, 8, H, sluch=False) for sd in ALL]; pr(q, r, 0, H, .6, H + .8, 'kap'); dvuskat(q, (-X - .6, X + .6, -Z - .6, Z + .6), H + .8, H + 8, 'x', 'pokriv', F(10, 80), 'tuhla', (10, 10))
    # главната фасада: портален ризалит и двете високи кули
    r = (-9.0, 9.0, Z, Z + 5); [stena(q, r, sd, 0, H + 4, 'portal', 1, 1, 18 if sd == '+z' else 5, H + 4, sluch=False) for sd in ('+z', '+x', '-x')]; dvuskat(q, (-9.5, 9.5, Z - 2, Z + 5.5), H + 4, H + 11, 'z', 'pokriv', F(8, 40), 'tuhla')
    for s in (-1, 1): kula(q, d, (s * 17.0, Z + 1.5), 5.0, 34, 14)
    for sx in (-1, 1):
        for sz in (-1, 1): kula(q, d, (sx * (X - 3), sz * (Z - 3)), 3.5, H + 4, 8)
    kula(q, d, (0.0, -Z + 1), 4.5, H + 10, 10)
    for sx in (-1, 1): kula(q, d, (sx * 26.0, -Z + 1), 2.6, H + 2, 6)
    r = (-90.0, 90.0, -60.0, 100.0); prosto(q, r, -.4, .02, 'kaldaram'); pokriv(q, r, .02, 'kaldaram', F(12, None))
    if d:
        for x in range(-80, 81, 20): konus(b, .14, 0, .1, 5, 4, 'kap', 0, 1, (x, 40)); kupol(b, (x, 40), .4, 5, .8, 5, 'fener', 1, SFERA[::2])
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((60, 40, 130), (0, 22, 0), 32, 1200, 900), 'lice': ((0, 22, 95), (0, 30, 20), 32, 1200, 900), 'otgore': ((-110, 110, -120), (0, 15, 0), 30, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
