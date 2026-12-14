# НАШИЯТ ЗНАК „WELCOME TO FABULOUS STRIP CITY“ (13.12.2026; по прочутия знак на Стрипа, само с наш текст): ромбово табло 8,4 × 4,8 м на двоен стълб,
#   осмолъчна звезда отгоре (общо 8,6 м), лице към +Z (гърбът — „DRIVE CAREFULLY / COME BACK SOON“), кант с крушки, островче с трева, палми и паркинг пред него.
#   ./vegas2.sh welcome_znak
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('welcome_znak', seed=1959, grub=.5); b, l = B(), B()
TB = [(-4.2, 4.6), (-2.4, 7.0), (2.4, 7.0), (4.2, 4.6), (2.4, 2.2), (-2.4, 2.2)]; T2 = .22
for q in (b, l):
    d = q is b
    uv = lambda x, y: ((x + 4.2) / 8.4, (y - 2.2) / 4.8)
    q.face([(x, y, T2) for x, y in TB[::-1]][::-1] if False else [(x, y, T2) for x, y in ((-4.2, 4.6), (-2.4, 2.2), (2.4, 2.2), (4.2, 4.6), (2.4, 7.0), (-2.4, 7.0))], [uvp('znak', *uv(x, y)) for x, y in ((-4.2, 4.6), (-2.4, 2.2), (2.4, 2.2), (4.2, 4.6), (2.4, 7.0), (-2.4, 7.0))])
    q.face([(x, y, -T2) for x, y in TB], [uvp('zad', 1 - uv(x, y)[0], uv(x, y)[1]) for x, y in TB])
    for (x0, y0), (x1, y1) in zip(TB, TB[1:] + TB[:1]): q.q([(x0, y0, -T2), (x1, y1, -T2), (x1, y1, T2), (x0, y0, T2)][::-1], 'kant')
    for x in (-1.6, 1.6): kutia(q, (x - .18, x + .18, -.12, .12), 0, 2.3, 'stalb', 'stalb')
    if d:
        kutia(b, (-.1, .1, -.08, .08), 7.0, 7.5, 'stalb', 'stalb'); S = [(1.1 if k % 2 == 0 else .48) for k in range(16)]
        P_ = [(S[k] * math.cos(PI * k / 8 + PI / 2), 8.3 + S[k] * math.sin(PI * k / 8 + PI / 2)) for k in range(16)]
        for z, rev in ((.06, False), (-.06, True)):
            pts = [(x, y, z) for x, y in P_]; uvs = [uvp('zvezda', .5 + x / 2.2, .5 + (y - 8.3) / 2.2) for x, y in P_]
            b.face(pts[::-1] if rev else pts, uvs[::-1] if rev else uvs)
        # островчето с трева, бордюр, палми и малък паркинг
        r = (-9.0, 9.0, -5.0, 5.0); kutia(b, r, 0, .25, 'bial', 'treva'); pokriv(b, (-30.0, 30.0, -20.0, 20.0), .02, 'asf', 10); prosto(b, (-30.0, 30.0, -20.0, 20.0), -.3, .02, 'asf')
        for x in (-7.5, 7.5): palma(b, x, -3.5, random.uniform(7, 9), .25)
        for x in range(-24, 25, 4): kutia(b, (x - .06, x + .06, 8.0, 13.0), .02, .04, 'bial', 'bial')
    else: pokriv(q, (-30.0, 30.0, -20.0, 20.0), .02, 'asf')
o0, o1 = kraj(b, l, 20)
if '--render' in ARGV:
    V = {'lice': ((2, 4.5, 16), (0, 4.8, 0), 30, 1400, 900), 'koso': ((10, 3, 12), (0, 5, 0), 30, 1400, 900), 'zad': ((-3, 4, -15), (0, 4.8, 0), 30, 1400, 900), 'otgore': ((-25, 22, 25), (0, 3, 0), 30, 1400, 900)}
    snimki(o0, o1, V, ['lice', 'koso'], None, sila=1.3)
