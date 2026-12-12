# НАШЕТО ДУОМО (11.12.2026, Флоренция): корабът (фасадата към +Z), трансептът и апсидата с три полуосмоъгълни трибуни, осмоъгълният барабан и куполът с бели ребра (114 м с фенера), камбанарията (85 м) и баптистерият отпред, площадът.
#   ./uni.sh duomo
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('duomo', seed=1436, grub=.7); b, l = B(), B(); PI = math.pi
DC = (0.0, -12.0); R8 = 26.0; Y8 = 55.0          # кръстовището: център, радиус и височина на барабана
KUP = [(1.0, 0), (.96, .25), (.86, .47), (.71, .66), (.5, .83), (.27, .95), (.17, 1.0)]       # остър (готически) профил
def kupol8(q, c, R, y, h, cell, n_ref=1):
    vyrt(q, c, [(R * r, y + h * t) for r, t in KUP], 8, cell, 1, rot=PI / 8)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # корабът: x ±19, z 6…75, стени 38 м, двускатен покрив до 50
    r = (-19.0, 19.0, 6.0, 75.0); [stena(q, r, sd, 0, 38, 'mramor', 2, 1, 11.5, 19, sluch=False) for sd in ('+x', '-x')]; stena(q, r, '+z', 0, 38, 'fasada', 1, 1, 38, 38, sluch=False)
    dvuskat(q, (-19.6, 19.6, 6.0, 75.6), 38, 50, 'z', 'pokriv', F(10, 80), 'fasada')
    if d: pr(b, r, 0, 38, .8, 38.8, 'kap', None, ('+x', '-x', '+z')); [pinakyl(b, (x, 75.6), .9, 38, 44, 48, 'fener') for x in (-19, 19)]
    # трансептът и апсидата
    r = (-30.0, 30.0, -28.0, 6.0); [stena(q, r, sd, 0, 34, 'mramor', 2, 1, 11.5, 17, sluch=False) for sd in ('+z', '-z')]; dvuskat(q, (-30.6, 30.6, -28.6, 6.6), 34, 44, 'x', 'pokriv', F(10, 80))
    r = (-19.0, 19.0, -40.0, -28.0); [stena(q, r, sd, 0, 34, 'mramor', 2, 1, 11.5, 17, sluch=False) for sd in ('+x', '-x')]; pokriv(q, r, 34, 'pokriv')
    # трибуните: полуосмоъгълници с полукуполи
    for c, rot in (((-30.0, -11.0), PI / 2), ((30.0, -11.0), -PI / 2), ((0.0, -40.0), 0.0)):
        vyrt(q, c, [(16, 0), (16, 30)], 4, 'tribuna', 1, rot=rot, arc=.5); vyrt(q, c, [(16, 30), (16.8, 30.6), (16.8, 31.4)], 4, 'kap', 1, rot=rot, arc=.5)
        vyrt(q, c, [(16.2, 31.4), (13, 36), (7, 40), (0.5, 41.5)], 4, 'keremida', 1, rot=rot, arc=.5)
        if d: [kupol8(b, (c[0] + 9 * math.cos(rot + a), c[1] + 9 * math.sin(rot + a)), 3.2, 41, 4.2, 'keremida') for a in (0,)] if False else None
    # барабанът и куполът
    vyrt(q, DC, [(R8, 30), (R8, 52)], 8, 'baraban', 1, rot=PI / 8); vyrt(q, DC, [(R8, 52), (R8 + 1.2, 53.4), (R8 + 1.2, 55), (R8, 55.2)], 8, 'kap', 1, rot=PI / 8)
    kupol8(q, DC, R8, 55.2, 35.4, 'keremida')
    if d:      # бели ребра по 8-те ръба
        for k in range(8):
            a = PI / 8 + 2 * PI * k / 8; Rr = R8 / math.cos(PI / 8); pts = [(DC[0] + Rr * r * math.cos(a) * 1.01, 55.2 + 35.4 * t + .3, DC[1] + Rr * r * math.sin(a) * 1.01) for r, t in KUP]
            for p0, p1 in zip(pts, pts[1:]): greda(b, p0, p1, 1.3, 'fener', h=.8)
    # фенерът
    vyrt(q, DC, [(4.6, 90.6), (4.6, 99)], 8, 'fener', 1, rot=PI / 8); vyrt(q, DC, [(5.2, 99), (5.2, 100)], 8, 'fener', 1, rot=PI / 8); vyrt(q, DC, [(4.2, 100), (.6, 107.5)], 8, 'fener', 1, rot=PI / 8)
    kupol(q, DC, 1.1, 107.3, 2.2, F(8, 4), 'zlato', 1, SFERA[::2]); d and kryst(b, DC, 109.4, 4, 'zlato')
    if d:
        for k in range(8): a = 2 * PI * k / 8; pinakyl(b, (DC[0] + 5.6 * math.cos(a), DC[1] + 5.6 * math.sin(a)), .5, 90.6, 98, 99.5, 'fener')
    # камбанарията (15×15, 85 м) вдясно от фасадата
    c = (31.0, 68.0); r = R_(7.4, 7.4, *c); [stena(q, r, sd, 0, 80, 'kampanila', 1, 1, 14.8, 80, sluch=False) for sd in ALL]
    pr(q, r, 0, 80, 1.2, 81.4, 'kap'); pr(q, r, 1.2, 81.4, 1.2, 83, 'kap'); pokriv(q, R_(8.6, 8.6, *c), 83, 'plocha'); d and [pinakyl(b, (c[0] + sx * 7.4, c[1] + sz * 7.4), .7, 0, 80, 80.01, 'fener') for sx in (-1, 1) for sz in (-1, 1)]
    if d:
        for k in range(28): t = k / 28; pass
    # баптистерият (осмоъгълник) отпред
    c = (0.0, 118.0); vyrt(q, c, [(14.2, 0), (14.2, 26)], 8, 'baptisteri', 1, rot=PI / 8); vyrt(q, c, [(14.2, 26), (14.2, 31)], 8, 'mramor', 1, rot=PI / 8, v=(0, .25)); vyrt(q, c, [(14.6, 31), (0, 38)], 8, 'fener', 1, rot=PI / 8)
    vyrt(q, c, [(2.2, 37.4), (2.2, 41)], 8, 'fener', 1, rot=PI / 8); vyrt(q, c, [(2.6, 41), (0, 44)], 8, 'fener', 1, rot=PI / 8); d and kupol(b, c, .6, 44, 1.2, 6, 'zlato', 1, SFERA[::2])
    # площадът и околните къщи (ниски)
    r = (-110.0, 110.0, -90.0, 160.0); prosto(q, r, -.4, .02, 'plocha'); pokriv(q, r, .02, 'plocha', F(16, None))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((150, 110, 240), (0, 45, 20), 34, 1400, 900), 'fasada': ((10, 30, 175), (0, 40, 60), 32, 1100, 900), 'kupol': ((-90, 110, -90), (0, 75, -12), 32, 1100, 900), 'otgore': ((-200, 220, 220), (0, 30, 20), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'fasada'], None, sila=1.1)
