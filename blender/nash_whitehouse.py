# НАШИЯТ БЯЛ ДОМ (11.12.2026) вместо assets/heavy/lm/whitehouse.glb: северният портик към +Z, овалната южна фасада към −Z, Западно крило (+X) с Овалния кабинет, Източно крило (−X), градините.
#   ./uni.sh whitehouse
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('whitehouse', seed=1800); b, l = B(), B(); PI = math.pi; G0, Y0, Y1 = .5, 4.2, 16.2
def balus(q, r, y, sides=ALL, h=1.5): d = q is b; pr(q, r, 0, y, 0, y + h, 'balust', 8 if d else None, sides); d and (pr(q, r, -.45, y, -.45, y + h, 'balust', None, sides, obr=True), pr(q, r, 0, y + h, -.45, y + h, 'kap', None, sides))
def antab(q, r, y, sides=ALL): d = q is b; pr(q, r, .15, y, .15, y + 1.1, 'friz', 10 if d else None, sides, (0, .6)); pr(q, r, .15, y + 1.1, 1.0, y + 1.7, 'friz', 10 if d else None, sides, (.5, .85)); pr(q, r, 1.0, y + 1.7, 1.0, y + 2.0, 'kap', None, sides); pr(q, r, 1.0, y + 2.0, -.2, y + 2.05, 'kap', None, sides)
def kol(q, c, y0, y1, r=.62):      # йонийска колона
    if q is b: kutia(b, R_(r * 1.3, r * 1.3, *c), y0, y0 + .35, 'kap', 'kap'); konus(b, r * 1.15, y0 + .35, r, y0 + .6, 10, 'kap', 0, 1, c); konus(b, r, y0 + .6, r * .86, y1 - 1.0, 12, 'kolona', 0, 2, c); konus(b, r * .9, y1 - 1.0, r * 1.15, y1 - .3, 10, 'kap', 0, 1, c); kutia(b, R_(r * 1.4, r * 1.2, *c), y1 - .95, y1 - .2, 'kapitel', 'kap', dolu='kap'); kutia(b, R_(r * 1.45, r * 1.45, *c), y1 - .2, y1, 'kap', 'kap')
    else: prosto(l, R_(r * .9, r * .9, *c), y0, y1, 'kolona')
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # ---- Резиденцията 51,5 × 26
    r = (-25.75, 25.75, -13, 13)
    for sd in ALL: stena(q, r, sd, G0, Y0, 'rust', 4, 1, 4.7, Y0 - G0, off=.2, sluch=False); stena(q, r, sd, Y0, Y1, 'fas', 4, 1, 4.7, Y1 - Y0, sluch=False)
    pr(q, r, .2, Y0 - .02, .5, Y0 + .12, 'kap'); pr(q, r, .5, Y0 + .12, .5, Y0 + .4, 'kap'); pr(q, r, .5, Y0 + .4, 0, Y0 + .45, 'kap'); d and (pr(q, r, 0, 10.0, .3, 10.1, 'kap'), pr(q, r, .3, 10.1, .3, 10.35, 'kap'), pr(q, r, .3, 10.35, 0, 10.4, 'kap')) if False else None
    antab(q, r, Y1); balus(q, r, Y1 + 2.0); pokriv(q, r, Y1 + 2.05, 'pokriv', F(9, None)); t = (-21.5, 21.5, -8.6, 8.6); [stena(q, t, sd, Y1 + 2, Y1 + 4.9, 'treti', 8, 1, 2.7, 2.9, sluch=False) for sd in ALL]; pr(q, t, 0, Y1 + 4.8, .6, Y1 + 5.0, 'kap'); pr(q, t, .6, Y1 + 5.0, .6, Y1 + 5.2, 'kap'); e = (t[0] - .6, t[1] + .6, t[2] - .6, t[3] + .6); dvuskat(q, e, Y1 + 5.2, Y1 + 7.2, 'x', 'pokriv', F(8, 60), None, (9, 9))
    for x in (-16, -9.5, 9.5, 16):
        for z in (-4.6, 4.6): k_ = R_(1.5, .75, x, z); kutia(q, k_, Y1 + 5.4, Y1 + 8.6, 'komin', 'kap'); d and [konus(b, .28, Y1 + 8.6, .22, Y1 + 9.3, 6, 'stvol', 0, 1, (x + o, z)) for o in (-.8, 0, .8)]
    # ---- северният портик (+Z): 4 колони отпред, по една зад тях, фронтон
    W, z1 = 8.6, 24.6; p = (-W, W, 13, z1); kutia(q, p, G0, Y0, 'kap', 'ploch', ('+x', '-x', '+z')); q.q([(-W, Y0, 13.15), (W, Y0, 13.15), (W, Y1, 13.15), (-W, Y1, 13.15)], 'portal')
    for x in (-7.5, -2.6, 2.6, 7.5): kol(q, (x, z1 - 1.1), Y0, Y1)
    for s in (-1, 1): [kol(q, (s * 7.5, z), Y0, Y1) for z in F((18.4, 14.2), (17,))]
    q.q([(-W, Y1, 13), (W, Y1, 13), (W, Y1, z1), (-W, Y1, z1)], 'kap'); antab(q, p, Y1, ('+x', '-x', '+z')); f = (-W - 1, W + 1, 4, z1 + 1); dvuskat(q, f, Y1 + 2.0, Y1 + 5.8, 'z', 'pokriv', F(9, 60), 'fronton'); d and [greda(b, (s * (W + 1), Y1 + 2.1, z1 + 1.1), (0, Y1 + 5.9, z1 + 1.1), .5, 'kap') for s in (-1, 1)]
    for s in (-1, 1): balus(q, (*sorted((s * 7.9, s * 8.5)), 14.5, z1 - 2), Y0, ('+x' if s > 0 else '-x',), 1.1)
    for k in range(F(6, 1)): kutia(q, (-6.2, 6.2, z1 - .1, z1 + (k + 1) * F(.75, 4.4)), G0, F(Y0 - (k + 1) * .53, 2.4), 'stap', 'stap', ('+z', '+x', '-x'))
    if d: vyrt(b, (0, 19), [(.02, 12.2), (.5, 12.5), (.55, 13.8), (.12, 14.3), (.05, 16.2)], 8, 'fener', 1)
    # ---- южната фасада (−Z): овал с 6 колони, балкон, две стълби
    c = (0, -13); n = F(15, 5); ar = lambda R, y0, y1, ce, rp, v=(0, 1): vyrt(q, c, [(R, y0), (R, y1)], n, ce, rp, rot=0, arc=.5, v=v); R1 = 7.4
    ar(R1, G0, Y0, 'rust', F(1.25, 1.25) if False else 1); vyrt(q, c, [(R1, Y0), (R1, Y1)], F(15, 5), 'fas', 1.25 if False else 1, rot=0, arc=.5); R2 = 10.2
    ar(R2, G0, Y0 - .6, 'kolon', 1); ar(R2, Y0 - .6, Y0, 'kap', 1); vyrt(q, c, [(R2, Y0), (R1, Y0 + .02)], n, 'ploch', 3, rot=0, arc=.5); ar(R2 + .02, Y0, Y0 + 1.1, 'balust', 3); d and (ar(R2 - .2, 10.2, 10.6, 'kap', 1), vyrt(q, c, [(R2 - .2, 10.6), (R1, 10.62)], n, 'ploch', 3, rot=0, arc=.5), vyrt(q, c, [(R1, 10.18), (R2 - .2, 10.2)], n, 'kap', 3, rot=0, arc=.5), ar(R2 - .2, 10.6, 11.6, 'balust', 3))
    for k in range(6): a = -PI * (k + .5) / 6; kol(q, (R2 - .75) * math.cos(a) and ((R2 - .75) * math.cos(a), -13 + (R2 - .75) * math.sin(a)), Y0, Y1)
    vyrt(q, c, [(R1, Y1), (R2, Y1)], n, 'kap', 1, rot=0, arc=.5); ar(R2, Y1, Y1 + 1.1, 'friz', 3, (0, .6)); vyrt(q, c, [(R2, Y1 + 1.1), (R2 + .85, Y1 + 1.7), (R2 + .85, Y1 + 2.0), (R2 - .2, Y1 + 2.05)], n, 'kap', 3, rot=0, arc=.5); ar(R2, Y1 + 2.0, Y1 + 3.5, 'balust', 3); vyrt(q, c, [(R2, Y1 + 2.05), (0, Y1 + 2.06)], n, 'pokriv', 3, rot=0, arc=.5)
    for s in (-1, 1):
        if d:
            for k in range(7): a = -PI / 2 + s * (PI / 2 - .12 - k * .0); x0 = R2 - .6 + k * .95; kutia(b, (*sorted((s * x0, s * (x0 + .97))), -18.6, -15.4), G0, Y0 - (k + 1) * .47, 'stap', 'stap')
            pr(b, (*sorted((s * (R2 - .6), s * (R2 + 6.1))), -18.6, -18.2), 0, G0, 0, 1.2, 'kap')
        else: x0, x1 = R2 - .6, R2 + 6; pts = [(s * x0, Y0, -15.4), (s * x1, G0, -15.4), (s * x1, G0, -18.6), (s * x0, Y0, -18.6)]; q.q(pts if s > 0 else pts[::-1], 'stap'); q.t([(s * x1, G0, -18.6), (s * x0, G0, -18.6), (s * x0, Y0, -18.6)][::s], 'kap')
    # ---- колонадите и крилата
    def krilo(r, y1, cell, n, bay, tb=None, sides=ALL):
        for sd in sides: stena(q, r, sd, G0, y1, cell, n, 1, bay, y1 - G0, sluch=False)
        pr(q, r, 0, y1, .6, y1 + .35, 'kap', None, sides); pr(q, r, .6, y1 + .35, .6, y1 + .7, 'kap', None, sides); pr(q, r, .6, y1 + .7, -.1, y1 + .72, 'kap', None, sides); balus(q, r, y1 + .7, sides, 1.1); pokriv(q, r, y1 + .72, tb or 'pokriv', F(9, None))
    for s in (-1, 1):
        S_ = lambda a, c: tuple(sorted((s * a, s * c))); krilo((*S_(25.75, 58), -5, 3), 4.6, 'kolon', 5, 4.1, 'ploch', ('+z', '-z'))
        if d: [kol(b, (s * x, -7.2), G0, 4.5, .28) for x in range(29, 58, 4)]; kutia(b, (*S_(27, 58), -7.7, -5), 4.5, 5.0, 'kap', 'ploch', dolu='kap')
    krilo((-92, -58, -14, 12), 5.6, 'kril', 5, 4.0); krilo((-86, -63, -9, 8), 10.2, 'kril', 5, 4.0); dvuskat(q, (-86.6, -62.4, -9.6, 8.6), 10.9, 13.2, 'z', 'pokriv', F(9, 40), None, (6, 6)); kutia(q, (-97, -92, -4, 4), G0, 5.0, 'kolon', 'ploch'); [d and kol(b, (-97.6, z), G0, 5, .32) for z in (-3.6, -1.2, 1.2, 3.6)]; d and kutia(b, (-98.2, -96.8, -4.2, 4.2), 5, 5.6, 'kap', 'kap', dolu='kap')
    krilo((58, 92, -14, 14), 6.2, 'kril', 5, 4.0); krilo((64, 86, -8, 9), 9.4, 'kril', 5, 4.0); dvuskat(q, (63.4, 86.6, -8.6, 9.6), 10.1, 12.2, 'x', 'pokriv', F(9, 40), None, (6, 6)); kutia(q, (70, 80, 14, 18.5), 5.0, 5.9, 'friz', 'pokriv', dolu='kap'); dvuskat(q, (69.5, 80.5, 12, 19), 5.9, 8.0, 'z', 'pokriv', F(8, 40), 'fronton'); [kol(q, (x, 17.8), G0, 5.0, .38) for x in (70.8, 73.6, 76.4, 79.2)]
    c = (64, -14); n = F(12, 5); vyrt(q, c, [(5.6, G0), (5.6, 6.2)], n, 'oval', 1, rot=0, arc=.5); vyrt(q, c, [(5.6, 6.2), (6.2, 6.5), (6.2, 6.9), (5.5, 6.92)], n, 'kap', 2, rot=0, arc=.5); vyrt(q, c, [(5.6, 6.9), (5.6, 8.0)], n, 'balust', 2, rot=0, arc=.5); vyrt(q, c, [(5.6, 6.92), (0, 7.6)], n, 'pokriv', 2, rot=0, arc=.5)      # Овалният кабинет
    # ---- теренът: морави, алеята-подкова, фонтани, градини
    r = (-106, 106, -62, 66); prosto(q, r, 0, .3, 'kap'); pokriv(q, r, .3, 'treva', F(22, None)); kutia(q, (-100, 100, -26, 27), .3, .5, 'kap', 'ploch') if False else None
    kutia(q, (-100, 100, 14, 19), .3, .42, 'kap', 'ploch'); n = F(18, 8)
    for k in range(n):      # подковообразната алея
        a0, a1 = PI * k / n, PI * (k + 1) / n; e = lambda R, a: (R * 1.25 * math.cos(a), .46, 31 + R * .82 * math.sin(a)); q.q([e(26, a1), e(26, a0), e(31, a0), e(31, a1)][::-1], 'asf')
    for s in (-1, 1): kutia(q, (*sorted((s * 32.5, s * 38.75)), 27, 31.2), .3, .46, 'asf', 'asf')
    kutia(q, (-38.75, 38.75, 25.4, 31.2), .3, .45, 'asf', 'asf')
    for z, R in ((43, 5.2), (-45, 6.4)): P_ = krag(R, F(18, 8), (0, z)); pateka(q, P_, .3, 1.1, 'kap', 12, zatv=True); plocha(q, P_, .85, 'voda'); vyrt(q, (0, z), [(1.5, .85), (.6, 1.6), (.5, 2.2), (1.6, 2.7), (1.5, 2.8), (0, 2.75)], F(10, 5), 'kap', 1); d and [trba(b, [(0, 2.7, z), (.7 * math.cos(a) * R / 3, 4.6, z + .7 * math.sin(a) * R / 3), (R * .6 * math.cos(a), .9, z + R * .6 * math.sin(a))], [.12, .16, .05], 3, 'voda', kap=False) for a in [k * PI / 4 for k in range(8)]]
    for s in (-1, 1):      # розовата градина и градината до Източното крило
        S_ = lambda a, c: tuple(sorted((s * a, s * c))); kutia(q, (*S_(28, 56), -26, -9), .3, .4, 'kap', 'ploch'); kutia(q, (*S_(32, 52), -22.5, -12.5), .4, .5, 'kap', 'treva'); [kutia(q, (*S_(29, 55), z0, z1), .4, 1.0, 'cvetya', 'cvetya') for z0, z1 in ((-25.2, -23.6), (-11.6, -10.2))]; kutia(q, (*S_(12, 24.5), 13.6, 15.4), .42, 1.3, 'dyrvo', 'dyrvo'); kutia(q, (*S_(12, 24.5), 15.4, 16.2), .42, .8, 'cvetya', 'cvetya')
        kutia(q, (*S_(8, 104), 63.2, 64.2), .3, 1.7, 'hrast', 'hrast')
for s in (-1, 1):
    for x, z in ((44, 60), (30, 60), (46, 52), (50, 38), (62, 57), (74, 44), (88, 55), (94, 36), (58, 30), (34, -40), (48, -54), (60, -36), (74, -50), (90, -40), (98, -18), (36, -58), (100, 6)): x_, z_ = s * (x + random.uniform(-2, 2)), z + random.uniform(-2, 2); dyrvo(b, x_, z_, random.uniform(7, 13), .3, random.choice(('dyrvo', 'hrast')))
    for z in (20.5, 23.5): x = s * 11; konus(b, .12, .4, .09, 3.6, 5, 'stvol', 0, 1, (x, z)); kupol(b, (x, z), .35, 3.5, .8, 6, 'fener', 1, SFERA[::2])
konus(b, .13, Y1 + 7.0, .07, Y1 + 15, 5, 'kap'); kupol(b, (0, 0), .22, Y1 + 15, .4, 5, 'zlato', 1, SFERA[::2]); [b.q(p, 'flag') for p in ([(0, Y1 + 11.8, 0), (4.4, Y1 + 11.6, .5), (4.4, Y1 + 14.4, .5), (0, Y1 + 14.6, 0)], [(4.4, Y1 + 11.6, .48), (0, Y1 + 11.8, -.02), (0, Y1 + 14.6, -.02), (4.4, Y1 + 14.4, .48)])]
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((92, 66, 205), (4, 4, 6), 34, 1200, 800), 'lice': ((14, 8, 84), (0, 10.5, 10), 34, 1200, 800), 'yug': ((-26, 15, -82), (0, 9.5, -8), 34, 1200, 800), 'zapad': ((112, 20, -58), (66, 5, -6), 34, 1200, 800), 'otgore': ((-130, 92, -150), (0, 2, 0), 34, 1200, 800)}
    snimki(o0, o1, V, ['cyala', 'lice', 'yug'], (os.path.join(OUT := os.path.join(HERE, 'out', 'whitehouse'), 'staro_centr'), 1, 0, ['cyala']), sila=1.1, nebe=.7)
