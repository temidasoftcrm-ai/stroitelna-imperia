# НАШИЯТ ТАУЪР БРИДЖ (11.12.2026): мостът е по X, две готически кули (65 м) на каменни устои в реката, горни пасарели на 42 м, сини вериги към бреговите кули, пътят на 9 м.
#   ./uni.sh towerbridge
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('towerbridge', seed=1894); b, l = B(), B(); PI = math.pi
D0, D1 = 8.6, 9.6                      # пътят: долу/горе
TX, TH, TW, TD = 40.5, 56.0, 10.0, 13.0   # центрове ±TX, корпус до TH, полуширини по X/Z
def kula(q, cx, d):
    r = R_(TW, TD, cx, 0)
    # устоят в реката (заострен по течението ±Z)
    P_ = [(cx - 15, 20), (cx + 15, 20), (cx + 15, -20), (cx - 15, -20)]
    pts = [(cx - 15, 18), (cx, 26), (cx + 15, 18), (cx + 15, -18), (cx, -26), (cx - 15, -18)]; pts = pts[::-1]
    pts = [(cx - 15, 18), (cx, 26), (cx + 15, 18), (cx + 15, -18), (cx, -26), (cx - 15, -18)]
    lent(q, [(x, z) for x, z in pts[::-1]][::-1] if False else pts, pts, -2, D0, 'granit', 12, -2, True, 12) if False else None
    loft(q, lambda y: [(cx - 15, 18), (cx, 26), (cx + 15, 18), (cx + 15, -18), (cx, -26), (cx - 15, -18)][::-1][::-1] if False else [(cx - 15, -18), (cx, -26), (cx + 15, -18), (cx + 15, 18), (cx, 26), (cx - 15, 18)][::-1], [-2, D0], 'granit', 12, kapak='granit', W=14)
    # краката (под тях минава пътят) и корпусът над арката
    for sx in (-1, 1):
        for sz in (-1, 1): kutia(q, R_(3.2, 2.6, cx + sx * (TW - 3.2), sz * (TD - 2.6)), D0, 22, 'kam', 'kam') if True else None
    for sd in ALL: stena(q, r, sd, 22, TH, 'kula', 1, 1, 26 if sd in ('+x', '-x') else 20, 34, sluch=False)
    q.q([(cx - TW, 22, -TD), (cx + TW, 22, -TD), (cx + TW, 22, TD), (cx - TW, 22, TD)], 'kam')      # таванът на арката (отдолу)
    if d:
        arkada(b, R_(TW, TD, cx, 0), '+x', D1, 22, 6.0, 'kam', 26, 10, 0, 'kam') if False else None
        pr(b, r, 0, 22, .6, 22.8, 'kam'); pr(b, r, 0, 39, .5, 39.8, 'kam'); pr(b, r, 0, TH - 1, .8, TH, 'kam')
    # покривът: пирамида, фенер и шпил
    konus(q, TW * 1.5, TH, 0, TH + 10, 4, 'pokriv', PI / 4, 4, (cx, 0), kx=1.0, kz=TD / TW) if False else None
    dvuskat(q, (cx - TW - .6, cx + TW + .6, -TD - .6, TD + .6), TH, TH + 9, 'z', 'pokriv', 8 if d else 40, 'pokriv', (8, 8))
    if d:
        prosto(b, R_(1.6, 1.6, cx, 0), TH + 8, TH + 11, 'kulica'); konus(b, 2.4, TH + 11, 0, TH + 17, 4, 'pokriv', PI / 4, 4, (cx, 0)); kupol(b, (cx, 0), .5, TH + 17, .9, 5, 'zlato', 1, SFERA[::2])
    # ъгловите кулички (осмоъгълни) с остри покриви
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (cx + sx * TW, sz * TD); n = 8 if d else 4
            konus(q, 2.9, 22, 2.9, TH + 4, n, 'kulica', PI / 8, 2, c, (0, 1)); konus(q, 3.4, TH + 4, 0, TH + 13, n, 'pokriv', PI / 8, 2, c)
            if d: konus(b, 3.4, TH + 3.6, 3.4, TH + 4, n, 'kam', PI / 8, 2, c); kupol(b, c, .35, TH + 13, .9, 5, 'zlato', 1, SFERA[::2])
def bryag(q, cx, d):
    r = R_(6.5, 8, cx, 0); [stena(q, r, sd, D1, 24, 'kulica', 1, 1, 13 if sd in ('+z', '-z') else 16, 14.4, sluch=False) for sd in ALL]
    dvuskat(q, (cx - 7, cx + 7, -8.5, 8.5), 24, 30, 'z', 'pokriv', 8 if d else 40, 'pokriv', (5, 5))
    for sx in (-1, 1):
        for sz in (-1, 1): c = (cx + sx * 6.5, sz * 8); konus(q, 1.6, D1, 1.6, 27, 6 if d else 4, 'kulica', 0, 1, c); konus(q, 2.0, 27, 0, 33, 6 if d else 4, 'pokriv', 0, 1, c)
def verigi(q, s, d):
    """Верига от горе на кулата до бреговата кула (квадратна крива), висящи пръти."""
    P0, P1, P2 = (s * (TX + TW), 46.0), (s * 92.0, 2.0), (s * 125.5, 26.0); n = 14 if d else 5
    pt = lambda t: ((1 - t) ** 2 * P0[0] + 2 * t * (1 - t) * P1[0] + t * t * P2[0], (1 - t) ** 2 * P0[1] + 2 * t * (1 - t) * P1[1] + t * t * P2[1])
    for z in (-9.6, 9.6):
        for k in range(n):
            a, c = pt(k / n), pt((k + 1) / n); greda(q, (a[0], a[1], z), (c[0], c[1], z), 1.0, 'sin', h=2.2 if d else 1.6, kapaci=not d)
            if d and 0 < k: greda(b, (a[0], a[1] - 1, z), (a[0], D1, z), .3, 'bial')
for q in (b, l):
    d = q is b
    for s in (-1, 1): kula(q, s * TX, d); bryag(q, s * 132.0, d); verigi(q, s, d)
    # пътят и бордовете
    r = (-180.0, 180.0, -9.0, 9.0); kutia(q, r, D0, D1, 'sin', 'pat', ('+z', '-z'), dolu='sin') if False else None
    for x0, x1 in ((-180.0, -TX - TW), (-TX + TW, TX - TW), (TX + TW, 180.0)): r = (x0, x1, -9.0, 9.0); prosto(q, r, D0, D1, 'sin', ('+z', '-z')); pokriv(q, r, D1, 'pat', 24 if d else None); pokriv(q, r, D0, 'sin', None, dolu=True)
    q.q([(-TX - TW, D1, 9), (-TX + TW, D1, 9), (-TX + TW, D1, -9), (-TX - TW, D1, -9)][::-1] if False else [(-TX - TW, D1, 9), (-TX + TW, D1, 9), (-TX + TW, D1, -9), (-TX - TW, D1, -9)], 'pat')
    q.q([(TX - TW, D1, 9), (TX + TW, D1, 9), (TX + TW, D1, -9), (TX - TW, D1, -9)], 'pat')
    if d:
        for z, sd in ((9.0, '+z'), (-9.0, '-z')): pr(b, (-180, 180, -9, 9), 0, D1, 0, D1 + 1.2, 'ograda', 10, (sd,)); pr(b, (-180, 180, -9, 9), 0, D1 + 1.2, 0, D1, 'ograda', 10, (sd,), obr=True)
    # горните пасарели (две ферми) между кулите
    for z in (-7.0, 7.0):
        r = (-TX + TW, TX - TW, z - 2.0, z + 2.0); [stena(q, r, sd, 41, 47, 'ferma', 1, 1, 61 / 4 if sd in ('+z', '-z') else 4, 6, sluch=False) for sd in ('+z', '-z')]; pokriv(q, r, 47, 'sin'); pokriv(q, r, 41, 'sin', dolu=True)
    # реката и бреговете
    pokriv(q, (-300.0, 300.0, -170.0, 170.0), 0, 'voda', 50 if d else None)
    for s in (-1, 1):
        r = tuple(sorted((s * 150.0, s * 300.0))) + (-170.0, 170.0); prosto(q, r, -1, D1 - .02, 'granit', ('-x',) if s > 0 else ('+x',)); pokriv(q, r, D1 - .02, 'plaza', 24 if d else None)
        if d:
            for z in range(-150, 151, 16):
                if abs(z) > 14: dyrvo(b, s * 160 + random.uniform(-2, 2), z, random.uniform(8, 11), D1)
            for x in range(158, 300, 18): [dyrvo(b, s * x, z, random.uniform(8, 11), D1) for z in (-20, 20)]
            for x in range(-170, 171, 20):
                if abs(abs(x) - TX) > 14: [konus(b, .12, D1, .1, D1 + 4.5, 4, 'sin', 0, 1, (x, z)) or kupol(b, (x, z), .35, D1 + 4.5, .7, 5, 'fener', 1, SFERA[::2]) for z in (-8.6, 8.6)]
    for s in (-1, 1):
        for z in (-9.6, 9.6): d and kutia(b, R_(.4, .4, s * 125.5, z), 25.5, 26.5, 'sv_sin', 'sv_sin')
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((60, 70, 330), (0, 30, 0), 30, 1400, 800), 'kula': ((90, 40, 90), (40, 40, 0), 32, 900, 1100), 'pasarel': ((0, 30, 70), (0, 42, 0), 30, 1200, 800), 'bok': ((330, 60, 160), (0, 25, 0), 30, 1400, 800), 'otgore': ((-200, 220, -240), (0, 20, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'kula'], None, sila=1.1)
