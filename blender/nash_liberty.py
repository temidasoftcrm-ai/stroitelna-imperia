# НАШАТА СТАТУЯ НА СВОБОДАТА (11.12.2026) вместо assets/heavy/lm/liberty2.glb: 93 м до пламъка, лице към +Z, факел в дясната ръка (−X), форт с 11 върха, островът с кея.
#   ./uni.sh liberty
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('liberty', seed=1886); b, l = B(), B(); PI = math.pi; YS = 47.0
# ---- фигурата: готова мрежа от liberty_statuya.py (глава и длани от Ева, драперия, коса) с UV към клетка 'stat'
import json
J = json.load(open(os.path.join(HERE, 'out', 'liberty_pre', 'statuya.json'))); HX, HY0, HYT, HZF, HZB = J['glava']; HZC = (HZF + HZB) / 2; JH = {k: Vector(v) for k, v in J['H'].items()}
for q, K in ((b, 'lod0'), (l, 'lod1')):
    for p, u in J[K]: q.face([(x, y + YS, z) for x, y, z in p], [uvp('stat', *t) for t in u])
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c; y = lambda v: YS + v
    # короната, лъчите, плочата, факелът
    kc = (0, HZC - .1); RK = HX * 1.12; KZ = (HZF - HZB) / 2 / HX * .92; ky = HYT - 2.1
    konus(q, RK, y(ky), RK * 1.04, y(ky + 1.45), F(22, 10), 'korona', 0, F(2, 1), kc, kz=KZ); konus(q, RK * 1.04, y(ky + 1.45), RK * .7, y(ky + 1.5), F(22, 10), 'medt', 0, 1, kc, kz=KZ); konus(q, RK * 1.06, y(ky - .15), RK * 1.06, y(ky + .2), F(22, 10), 'medt', 0, 1, kc, kz=KZ)
    for k in range(7):
        a_ = math.radians(-72 + 24 * k); v = Vector((math.sin(a_), math.cos(a_) * .80, .40 + .25 * math.cos(a_))).normalized(); o = Vector((1.02 * RK * math.sin(a_), y(ky + 1.0), kc[1] + 1.02 * RK * KZ * abs(math.cos(a_)) * .9 + .3)); t = o + v * 3.5
        if d: s_ = v.cross(Vector((0, 1, 0)) if abs(v.y) < .9 else Vector((1, 0, 0))).normalized() * .27; f_ = v.cross(s_).normalized() * .27; q.t([tuple(o + s_), tuple(o + f_), tuple(t)], 'medt'); q.t([tuple(o + f_), tuple(o - s_), tuple(t)], 'medt'); q.t([tuple(o - s_), tuple(o - f_), tuple(t)], 'medt'); q.t([tuple(o - f_), tuple(o + s_), tuple(t)], 'medt')
        else: trba(q, [tuple(o), tuple(t)], [.3, .04], 3, 'medt', kap=False)
    # плочата: долният ръб в лявата длан, горният опрян в рамото
    Bt = JH['LeftHand'].lerp(JH['LeftHandMiddle1'], .55) + Vector((.25, YS + .55, -.4)); Tp = Vector((5.15, YS + 30.0, 2.3)); ay = (Tp - Bt).normalized(); n0 = Vector((.78, 0, .62)); ax = ay.cross(n0).normalized(); az = ax.cross(ay)
    if az.dot(n0) < 0: ax = -ax; az = -az
    c = (Bt + Tp) / 2; L_ = (Tp - Bt).length / 2; pt = lambda i, j, k: tuple(c + ax * i * 2.1 + ay * j * L_ + az * k * .36)
    q.q([pt(-1, -1, 1), pt(1, -1, 1), pt(1, 1, 1), pt(-1, 1, 1)], 'tabla'); q.q([pt(1, -1, -1), pt(-1, -1, -1), pt(-1, 1, -1), pt(1, 1, -1)], 'medt'); [q.q([pt(*i) for i in f], 'medt') for f in (((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)))]
    # факелът в юмрука
    dR, nR = Vector(J['d']), Vector(J['n']); fc = JH['RightHand'] * .35 + JH['RightHandMiddle1'] * .65 + nR * .62 + dR * .1; f = (fc.x, fc.z); y0 = fc.y + YS; n = F(14, 6)
    vyrt(q, f, [(.02, y0 - 1.9), (.45, y0 - 1.75), (.62, y0 - 1.5), (.5, y0 - 1.25), (.5, y0 + 1.1), (.66, y0 + 1.4), (.56, y0 + 1.8), (.9, y0 + 2.2), (1.75, y0 + 2.75)], n, 'medt', 1)
    vyrt(q, f, [(1.75, y0 + 2.75), (1.9, y0 + 2.95), (1.9, y0 + 3.35), (1.55, y0 + 3.35), (1.5, y0 + 2.95), (1.0, y0 + 3.0), (1.1, y0 + 3.9)], n, 'medt', 1)
    if d: [konus(b, .09, y0 + 3.35, .09, y0 + 4.05, 4, 'medt', 0, 1, (f[0] + 1.72 * math.cos(k * PI / 8), f[1] + 1.72 * math.sin(k * PI / 8))) for k in range(16)]; vyrt(b, f, [(1.95, y0 + 4.0), (1.95, y0 + 4.2), (1.7, y0 + 4.2)], 16, 'medt', 1)
    vyrt(q, f, [(1.1, y0 + 3.9), (1.45, y0 + 4.7), (1.25, y0 + 5.7), (.82, y0 + 6.7), (.40, y0 + 7.5), (0, y0 + 8.3)], F(10, 5), 'zlato', 1, tw=1.3)
    # пиедесталът
    g = lambda h: R_(h, h); kr = lambda h, y0, h1, y1, ce: [q.q([P(g(h), sd, 0, y0), P(g(h), sd, 2 * h, y0), P(g(h1), sd, 2 * h1, y1), P(g(h1), sd, 0, y1)], ce) for sd in ALL]
    konus(q, 6.4, 46.2, 6.2, YS, F(16, 8), 'kap'); kr(6.9, 45, 6.8, 46.2, 'kap'); pokriv(q, g(6.8), 46.2, 'kap'); kr(8.9, 22, 6.6, 43.6, 'post'); pr(q, g(6.6), 0, 43.4, 1.5, 44.4, 'kap'); pr(q, g(6.6), 1.5, 44.4, 1.5, 45, 'kap'); pokriv(q, g(8.1), 45, 'ploch'); pr(q, g(7.9), 0, 45, 0, 46.1, 'kap'); pr(q, g(7.9), -.4, 45, -.4, 46.1, 'kap', obr=True); pr(q, g(7.9), 0, 46.1, -.4, 46.1, 'kap')
    if d:
        hh = lambda yy: 8.9 - 2.3 * (yy - 22) / 21.6
        for sd in ALL:
            for yy, o, t in ((26.6, .35, .5), (30.2, .4, .45), (31.4, .55, .5), (38.9, .5, .5)): hz = hh(yy); r = g(hz); rebro(b, r, sd, .3, 2 * hz - .3, yy, yy + t, o, 'kap')
            for k in range(5): a = (84 + (512 - 168) * k / 4) / 512; h0, h1 = hh(32.0), hh(38.8); p0, p1 = P(g(h0), sd, 2 * h0 * a, 31.9, .3), P(g(h1), sd, 2 * h1 * a, 38.9, .3); greda(b, p0, p1, .62, 'kap')
    # стъпаловидната основа
    for h0, y0, h1, y1 in ((17.6, 9, 16.4, 14.5), (14.2, 14.5, 13.2, 18.5), (11.2, 18.5, 10.4, 22)): kr(h0, y0, h1, y1, 'osnova'); pr(q, g(h1), .0, y1 - .5, .35, y1 - .4, 'kap'); pr(q, g(h1), .35, y1 - .4, .35, y1, 'kap'); pokriv(q, g(h1 + .35), y1, 'ploch', F(9, None))
    q.q([(-2.2, 9, 17.75), (2.2, 9, 17.75), (2.2, 13.6, 16.8), (-2.2, 13.6, 16.8)], 'vrata'); kutia(q, (-3.2, 3.2, 15, 17.4), 13.6, 14.5, 'kap', 'kap'); [kutia(q, (*sorted((s_ * 2.3, s_ * 3.2)), 16, 18.1), 9, 13.8, 'kap', 'kap') for s_ in (-1, 1)]
    for k in range(6): kutia(q, (-3.6 + .0 * k, 3.6, 17.2, 17.2 + .9 * (6 - k)), 9 - .0, 9.01 + 0 * k, 'stap', 'stap', ('+z',)) if False else None
    # фортът: 11 върха
    Z = [(R * math.cos(PI / 2 + PI / 11 - PI * k / 11), R * math.sin(PI / 2 + PI / 11 - PI * k / 11)) for k in range(22) for R in ((33 if k % 2 else 47),)]; Zv = [(x * .955, z * .955) for x, z in Z]; pateka(q, Z, 1.6, 8.2, 'fort', F(16, 24), zatv=True, pts1=[(x * .985, z * .985) for x, z in Z]); Zg = [(x * .985, z * .985) for x, z in Z]
    for i in range(22): j = (i + 1) % 22; q.q([(Zg[i][0], 8.2, Zg[i][1]), (Zg[j][0], 8.2, Zg[j][1]), (Zv[j][0], 8.2, Zv[j][1]), (Zv[i][0], 8.2, Zv[i][1])], 'kap'); q.q([(Zv[j][0], 7.4, Zv[j][1]), (Zv[i][0], 7.4, Zv[i][1]), (Zv[i][0], 8.2, Zv[i][1]), (Zv[j][0], 8.2, Zv[j][1])], 'kap')
    pol(q, Zv, 7.4, 'treva', F(14, None), (0, 0)); Pl = krag(26, F(22, 11), rot=PI / 11); pateka(q, Pl, 7.4, 9, 'kap', 20, zatv=True); pol(q, Pl, 9, 'ploch', F(12, None))
    # входът през стената (+Z) и стълбата
    kutia(q, (-5, 5, 26, 35.6), 1.6, 8.8, 'fort', 'ploch'); q.q([(-2.6, 1.6, 35.75), (2.6, 1.6, 35.75), (2.6, 7.4, 35.75), (-2.6, 7.4, 35.75)], 'vrata')
    for s_ in (-1, 1): kutia(q, (*sorted((s_ * 2.8, s_ * 3.9)), 35, 37), 1.6, 8.2, 'kap', 'kap')
    # островът
    Os = [(76 * math.cos(a) * (1 + .05 * math.sin(3 * a)), 70 * math.sin(a) * (1 + .04 * math.cos(2 * a + 1))) for a in (-2 * PI * k / 26 for k in range(26))]; Oi = [(x * .97, z * .97) for x, z in Os]; pateka(q, [(x * 1.02, z * 1.02) for x, z in Os], 0, 2.2, 'fort', 18, zatv=True, pts1=Os)
    for i in range(26): j = (i + 1) % 26; q.q([(Os[i][0], 2.2, Os[i][1]), (Os[j][0], 2.2, Os[j][1]), (Oi[j][0], 2.2, Oi[j][1]), (Oi[i][0], 2.2, Oi[i][1])], 'kap'); q.q([(Oi[j][0], 1.6, Oi[j][1]), (Oi[i][0], 1.6, Oi[i][1]), (Oi[i][0], 2.2, Oi[i][1]), (Oi[j][0], 2.2, Oi[j][1])], 'kap')
    pol(q, Oi, 1.6, 'alea', F(16, None), (0, 0))
    for a0, a1 in ((-62, 20), (28, 74), (106, 152), (160, 242)):      # тревните площи между алеите
        n = F(9, 5); L = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]; ot = [(66 * math.cos(a), 60 * math.sin(a)) for a in L]; vt = [(50.5 * math.cos(a), 49 * math.sin(a)) for a in L]
        for i in range(n): p = [(vt[i][0], 1.95, vt[i][1]), (vt[i + 1][0], 1.95, vt[i + 1][1]), (ot[i + 1][0], 1.95, ot[i + 1][1]), (ot[i][0], 1.95, ot[i][1])]; q.q(p, 'treva', 0, 1, 0, 1)
        pateka(q, ot[::-1], 1.6, 1.95, 'kap', 20); pateka(q, vt, 1.6, 1.95, 'kap', 20)
    # кеят
    kutia(q, (-4, 4, 64, 92), 1.0, 1.7, 'dyska', 'dyska', dolu='dyska'); kutia(q, (-13, 13, 88, 98), 1.0, 1.72, 'dyska', 'dyska', dolu='dyska')
    for x, z in ((-12, 89), (12, 89), (-12, 97), (12, 97), (0, 97), (-3.6, 80), (3.6, 80)): konus(q, .55, 0, .5, 3.2, F(7, 4), 'stvol', 0, 1, (x, z)); pokriv(q, R_(.4, .4, x, z), 3.2, 'kap')
for k in range(60): a = 2 * PI * k / 60 + random.uniform(-.03, .03); x, z = 78.5 * math.cos(a) * (1 + .05 * math.sin(3 * a)), 72.5 * math.sin(a) * (1 + .04 * math.cos(2 * a + 1)); r = random.uniform(1.3, 2.4); (abs(x) > 6 or z < 0) and kupol(b, (x, z), r, 0, r * .75, 6, 'kamak', 1, [(1, 0), (.85, .6), (.03, 1)], rot=k)
for a in list(range(-58, 20, 13)) + [34, 50, 66, 112, 128, 144] + list(range(166, 242, 13)): t = math.radians(a); h = random.uniform(7, 10.5); R = random.uniform(54, 62); dyrvo(b, R * math.cos(t), R * .94 * math.sin(t), h, 1.9)
o0, o1 = kraj(b, l, 48)
if '--render' in ARGV:
    V = {'cyala': ((105, 66, 215), (0, 38, 6), 33, 900, 1100), 'statuya': ((22, 60, 78), (0, 69, 0), 48, 900, 1100), 'glava': ((7, 80, 24), (-1.2, 80.5, 0), 40, 900, 1100), 'postament': ((34, 26, 58), (0, 28, 2), 34, 900, 1100), 'zad': ((-110, 84, -170), (0, 34, 0), 36, 900, 1100), 'lqvo': ((60, 66, 24), (0, 69, 0), 48, 900, 1100)}
    snimki(o0, o1, V, ['cyala', 'statuya'], ('liberty2', 83, .53 * 83, ['cyala']), sila=1.1, nebe=.75)
