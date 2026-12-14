# НАШАТА АРКА НА ВАШИНГТОН СКУЕЪР (12.12.2026, Ню Йорк, част 10): бял мрамор, 19 × 4,4 × 23,5 м, отвор 9,1 м (висок 14,3 м), пиластри, архиволт с ключ, крилати победи в пазвите (релеф),
#   касетиран свод с розети, фриз, корниз, атик с надписи; на северното лице (−Z, към Пето авеню) — двете групи с Вашингтон (Война и Мир) на пиедестали.
#   Пред нея (+Z, юг) — част от площада: гранитна настилка, двете морави с ниска чугунена ограда, фонтанът (кръгъл басейн с централна струя и пръстен от струи), лампи, пейки;
#   дърветата — импостори от библиотеката (nash_darveta_imp.py). Сглобката е центрирана: арката е на z = −36.
#   ./uni.sh arka_vashington   (атлас: nash_atlas_arka_vashington.py; общ код: uni_geo10b.py, uni_atlas10b.py)
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo10b import *
U.nachalo('arka_vashington', alfa=True, dvustr=True, seed=1892, grub=.6); b, l = B(), B(); imp_zaredi('arka_vashington'); rnd = random.Random(1892)
ZA = -36.0; X, Z, H = 9.5, 2.2, 23.5; RO, YP = 4.55, 9.75      # арката: полуширина, полудълбочина, височина; отворът
r = R_(X, Z, 0, ZA); rat = R_(X - .2, Z - .2, 0, ZA); FC = (0.0, 12.0)      # фонтанът
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # ---------------- арката
    for sx in (-1, 1): kutia(q, (*sorted((sx * (X + .3), sx * RO)), ZA - Z - .3, ZA + Z + .3), 0, 1.6, 'cokal', 'kap')
    arkada(q, r, '+z', 1.6, 17.0, [(X, RO, YP, 1.6)], 'lice', 2 * X, F(16, 6), 2 * Z if d else 0, 'svod', stc='kap')
    arkada(q, r, '-z', 1.6, 17.0, [(X, RO, YP, 1.6)], 'lice', 2 * X, F(16, 6), 0, 'svod', stc='kap')
    if not d: q.q([(-RO, 1.6, ZA + Z), (-RO, 1.6, ZA - Z), (-RO, YP, ZA - Z), (-RO, YP, ZA + Z)], 'kap'); q.q([(RO, 1.6, ZA - Z), (RO, 1.6, ZA + Z), (RO, YP, ZA + Z), (RO, YP, ZA - Z)], 'kap')
    prosto(q, r, 1.6, 17.0, 'strana', ('+x', '-x'))
    pr(q, r, 0, 17.0, .15, 17.8, 'kap', None); pr(q, r, .15, 17.8, .15, 19.3, 'friz', None); korniz(q, r, 19.3, 20.4, .7, 'korniz', 'kap', F(4.8, None), o=.15)
    for sd, c in (('+z', 'atik_j'), ('-z', 'atik_s'), ('+x', 'atik_b'), ('-x', 'atik_b')): prosto(q, rat, 20.4, 22.9, c, (sd,))
    pr(q, rat, 0, 22.9, .35, 23.15, 'kap', None); pr(q, rat, .35, 23.15, .35, 23.5, 'kap', None); pokriv(q, R_(X + .15, Z + .15, 0, ZA), 23.5, 'kap')
    if d:
        for sd in ('+z', '-z'):
            arhivolt(q, r, sd, X, YP, RO, RO + .9, .22, 16, 'arhiv'); rebro(q, r, sd, X - .6, X + .6, YP + RO - .3, YP + RO + 1.6, .5, 'klyuch', 'kap', 'klyuch')
            for a in (.35, X - RO - .35, X + RO + .35, 2 * X - .35): rebro(q, r, sd, a - .35, a + .35, 1.6, 17.0, .22, 'kap')
            for a0, a1 in ((0, X - RO), (X + RO, 2 * X)): rebro(q, r, sd, a0, a1, 9.6, 10.3, .3, 'kap')
        # двете групи с Вашингтон на северното лице: пиедестал, фигурата, две алегории зад нея
        for sx, ry in ((-1, (.12, .32)), (1, None)):
            x = sx * (X + RO) / 2; z = ZA - Z - 1.1; kutia(q, R_(1.45, 1.1, x, z), 0, .5, 'cokal', 'kap'); kutia(q, R_(1.25, .95, x, z), .5, 2.6, 'kap', 'kap')
            figura(q, (x, z - .1), 2.6, 4.7, 'figura', 8, PI, False, ry); [figura(q, (x + s_ * .95, z + .55), 2.6, 3.9, 'figura', 6, PI + s_ * .25, s_ > 0) for s_ in (-1, 1)]
    # ---------------- площадът (центриран: z −50…46)
    MO = []
    for sx in (-1, 1):      # моравите: правоъгълник без кръга около фонтана
        th = [math.radians(-109.5 - 141 * k / F(14, 5)) for k in range(F(14, 5) + 1)]; arc = [(FC[0] + 24 * math.cos(t), FC[1] + 24 * math.sin(t)) for t in th]
        K = [(-38.5, -24), (-8, -24)] + arc + [(-8, 44.5), (-38.5, 44.5)]; MO.append(sam_orient([(sx * x_, z_) for x_, z_ in K]))
    plosht(q, [[(-40, -50), (40, -50), (40, 46), (-40, 46)]] + MO, .02, 'pod', F(10, 40))
    for M in MO: plosht(q, [M], .2, 'treva', F(20, 60)); pateka(q, M, 0, .2, 'kap', F(4, 20), zatv=True)
    if d:
        for M in MO: pateka(q, [(x_, z_) for x_, z_ in M], .2, .75, 'ograda', 3, zatv=True)
    bazen(q, FC, 10.0, .55, .45, 'kap', 'voda', F(36, 12), .38)
    konus(q, .55, .38, .08, 9.0, F(6, 4), 'fontan', 0, 1, FC)
    if d:
        for k in range(12): a = 2 * PI * k / 12; fontan(q, FC[0] + 5.5 * math.cos(a), FC[1] + 5.5 * math.sin(a), 2.6, .38, .22)
        for k in range(20): a = 2 * PI * (k + .5) / 20; fontan(q, FC[0] + 8.4 * math.cos(a), FC[1] + 8.4 * math.sin(a), 1.4, .38, .16)
# лампи, пейки, дървета
LAMPI = [(sx * 7.3, z) for sx in (-1, 1) for z in (-22, -8, 6, 30)] + [(sx * 33, -28) for sx in (-1, 1)] + [(FC[0] + 23 * math.cos(a), FC[1] + 23 * math.sin(a)) for a in (PI / 2 - .5, PI / 2 + .5)]
for x, z in LAMPI: lampa(b, x, z, 4.2, .02); petno(b, x - math.copysign(2.2, x) * (abs(x) > 9), z, 0, 4.0, .08)
PEJKI = [(sx * 6.6, z, -sx * PI / 2) for sx in (-1, 1) for z in (-18, -12, -2)] + [(sx * 22, -26.2, PI) for sx in (-1, 1)] + [(sx * 32, -26.2, PI) for sx in (-1, 1)]
for x, z, a in PEJKI: pejka(b, x, z, a, .02)
DAR = []
for sx in (-1, 1):
    for x, z in ((14, -16), (26, -18), (36, -14), (37, -1), (28, 6), (36, 18), (36, 32), (26, 40), (14, 40)): DAR.append((rnd.choice(['dab_1', 'dab_5', 'dab_3', 'buk_0', 'breza_2']), sx * (x + rnd.uniform(-1.5, 1.5)), z + rnd.uniform(-1.5, 1.5)))
for v, x, z in DAR: h = {'buk_0': 17, 'breza_2': 13}.get(v, 13) * rnd.uniform(.88, 1.08); a = rnd.uniform(0, PI); darvo(b, x, z, v, h, a, .2); darvo(l, x, z, v, h, a, .2, lod=1)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((30, 38, 52), (0, 10, -34), 34, 1200, 900), 'sever': ((-22, 9, -78), (0, 12, -36), 32, 1200, 900), 'ploshtad': ((60, 70, 110), (0, 4, -4), 32, 1200, 900),
         'vashington': ((-14, 6, -50), (-7, 5, -38), 36, 1200, 900), 'prohod': ((3, 3.5, -22), (0, 9, -38), 30, 1200, 900), 'otgore': ((0, 170, 20), (0, 0, -2), 34, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'ploshtad'], None, sila=1.2, zemya=(.2, .21, .2))
