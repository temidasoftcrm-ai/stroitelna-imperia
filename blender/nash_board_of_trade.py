# НАШАТА „PRAIRIE EXCHANGE“ (13.12.2026, Чикаго, за ROAD 66 — по борсата в края на LaSalle St, без реални имена/лога; арт деко 1930):
#   сив варовик, 184 м до върха на статуята; основа 53 × 62 м (12 ет., 48 м), стъпаловидни отстъпи на 48, 92, 132 и 150 м, корона с високи прозорци 150–158 м,
#   стръмен пирамидален покрив до 174 м и НАШАТА алуминиева статуя „Lady of the Harvest“ (9,4 м: сноп в лявата ръка, сърп в дясната; глава от Ева, тяло — части → воксел).
#   Непрекъснати вертикални пиластри, порталът с часовника и двете релефни фигури, наш надпис „PRAIRIE EXCHANGE“; отзад ниското крило (88 м).
#   Фасадата затваря улицата: лицето към +Z, LaSalle St идва по оста от +Z.   ./uni.sh board_of_trade
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_chi import *
U.nachalo('board_of_trade', seed=1930, grub=.8); b, l = B(), B()
BAY, FH = 2.9, 3.9; YS, ZC = 175.0, -20.0          # статуята: стъпалата, центърът по Z
NIVA = [((-26.5, 26.5, -62.0, 0.0), 0.0, 48.0), ((-21.5, 21.5, -54.0, -1.5), 48.0, 92.0), ((-16.0, 16.0, -44.0, -1.5), 92.0, 132.0), ((-13.0, 13.0, -38.0, -4.0), 132.0, 150.0)]
RK = (-11.0, 11.0, -34.0, -6.0); YK0, YK1, YP = 150.0, 158.0, 174.0
FAS = lambda q, r, sd, y0, y1, **k: stena(q, r, sd, y0, y1, 'fas', 6, 6, BAY, FH, sluch=False, **k)
def pilastri(q, r, sd, y0, y1, a0=0.0, a1=None):
    L = strana(r, sd)[3]; a1 = L if a1 is None else a1; n = max(1, round((a1 - a0) / (2 * BAY)))
    for k in range(n + 1): a = a0 + (a1 - a0) * k / n; rebro(q, r, sd, max(a0, a - .55), min(a1, a + .55), y0, y1, .45, 'pil', 'kamak')
for q in (b, l):
    d = q is b
    # ---- основата: каменна база (0–14 м), портал в средата отпред, етажи до 48 м
    r = NIVA[0][0]
    for sd in ('+x', '-z', '-x'): stena(q, r, sd, 0, 14, 'baza', 6, 1, BAY, 14, sluch=False); FAS(q, r, sd, 14, 48); d and pilastri(q, r, sd, 14, 48.8)
    for a0, a1 in ((0, 17.5), (35.5, 53.0)): stena(q, r, '+z', 0, 14, 'baza', 6, 1, BAY, 14, sluch=False, a0=a0, a1=a1); FAS(q, r, '+z', 14, 48, a0=a0, a1=a1); d and pilastri(q, r, '+z', 14, 48.8, a0, a1)
    FAS(q, r, '+z', 28, 48, a0=17.5, a1=35.5)
    if d:
        rebro(q, r, '+z', 17.5, 35.5, 0, 28, 1.2, 'kamak', 'kamak', 'portal'); pilastri(q, r, '+z', 28, 48.8, 17.5, 35.5)
        trba(q, [(0, 20.5, 1.15), (0, 20.5, 1.55)], 3.35, 24, 'kamak', kap=False, up=(0, 1, 0)); disk(q, (0, 20.5, 1.56), 3.05, 24, 'sat')          # часовникът
        for x in (-8.6, 8.6): kutia(q, R_(.5, .35, x, 1.5), 3.2, 4.6, 'lampa', 'kamak')                                                             # фенерите до входа
    else: q.q([P(r, '+z', 17.5, 0), P(r, '+z', 35.5, 0), P(r, '+z', 35.5, 28), P(r, '+z', 17.5, 28)], 'portal'); disk(q, (0, 20.5, .05), 3.05, 8, 'sat')
    # ---- отстъпите: всяко ниво с пиластри, назъбен парапет, плосък покрив
    for k, (r, y0, y1) in enumerate(NIVA):
        if k: [FAS(q, r, sd, y0, y1) for sd in ALL]
        for sd in ALL: stena(q, r, sd, y1, y1 + 2.2, 'parapet', 6, 1, BAY, 2.2, sluch=False)
        pokriv(q, r, y1 + (.6 if d else 0), 'pokriv')
        if d:
            if k: [pilastri(q, r, sd, y0, y1 + .8) for sd in ALL]
            for x, z in ((r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])): kutia(q, R_(1.1, 1.1, x, z), y1, y1 + 4.2, 'kamak', 'kamak')       # ъгловите кули на парапета
    # ---- короната и пирамидата
    for sd in ALL: stena(q, RK, sd, YK0, YK1, 'krona', 6, 1, BAY, YK1 - YK0, sluch=False)
    if d: [pilastri(q, RK, sd, YK0, YK1 + .6) for sd in ALL]; pr(q, RK, 0, YK1, .9, YK1 + .7, 'kamak')
    x0, x1, z0, z1 = RK; e = .9 if d else 0; A_ = (0, YP, ZC); C_ = [(x0 - e, YK1 + (.7 if d else 0), z1 + e), (x1 + e, YK1 + (.7 if d else 0), z1 + e), (x1 + e, YK1 + (.7 if d else 0), z0 - e), (x0 - e, YK1 + (.7 if d else 0), z0 - e)]
    for i in range(4): q.t([C_[i], C_[(i + 1) % 4], A_], 'krov_p')
    kutia(q, R_(1.3, 1.1, 0, ZC), YP - 1.5, YS, 'kamak', 'kamak')
    # ---- задното крило
    rz = (-26.5, 26.5, -108.0, -62.0)
    for sd in ('+x', '-z', '-x'): stena(q, rz, sd, 0, 88, 'zad', 12, 6, BAY, FH, sluch=False)
    stena(q, rz, '+z', 48, 88, 'zad', 12, 6, BAY, FH, sluch=False); pokriv(q, rz, 88, 'pokriv')
    rz2 = (-18.0, 18.0, -100.0, -70.0); [stena(q, rz2, sd, 88, 96, 'zad', 12, 6, BAY, FH, sluch=False) for sd in ALL]; pokriv(q, rz2, 96, 'pokriv')
    # ---- улиците: LaSalle идва от +Z право към входа, Джаксън минава отпред
    pokriv(q, (-70, 70, 0, 8), .12, 'trotoar', 8 if d else None)
    for rs in ((-34, -26.5, -108, 0), (26.5, 34, -108, 0), (-70, -10, 26, 34), (10, 70, 26, 34), (-24, -10, 34, 160), (10, 24, 34, 160)): pokriv(q, rs, .12, 'trotoar', 8 if d else None)
    for rs in ((-70, 70, 8, 26), (-10, 10, 26, 160), (-50, -34, -108, 8), (34, 50, -108, 8)): pokriv(q, rs, .02, 'asfalt', 16 if d else None)
    if d:
        for z in range(40, 160, 22):
            for s in (-1, 1): dyrvo(q, s * 21, z, random.uniform(6.5, 8.5), .12); konus(q, .12, .12, .1, 6.5, 4, 'kamak', 0, 1, (s * 11.2, z + 11)); kutia(q, R_(.3, .3, s * 11.2, z + 11), 6.5, 7.1, 'lampa', 'kamak')
# ---- „Lady of the Harvest“: тяло от части → воксел, глава от Ева
s = B(); f = lambda x, y, z: (x, YS + y, ZC + z)
prof = [(0, 1.15, .9), (1.5, 1.05, .85), (3.5, .9, .72), (4.6, .85, .66), (5.6, .98, .7), (6.5, 1.05, .66), (7.05, .95, .55), (7.4, .42, .36)]
for (y0, a0, c0), (y1, a1, c1) in zip(prof, prof[1:]): trba(s, [f(0, y0, 0), f(0, y1, 0)], [a0, a1], 16, 'statuya', el=c0 / a0, up=(0, 0, 1))
for k in range(9): t = math.pi * (k / 8 - .5) * 1.4; trba(s, [f(1.1 * math.sin(t), .1, .86 * math.cos(t)), f(.86 * math.sin(t), 4.4, .68 * math.cos(t))], [.2, .12], 5, 'statuya')      # гънките на робата
trba(s, [f(-1.0, 6.85, 0), f(1.0, 6.85, 0)], .42, 8, 'statuya')                                                                               # раменете
trba(s, [f(1.0, 6.8, 0), f(1.2, 5.5, .25), f(1.05, 6.0, .9), f(.95, 6.1, .98)], [.32, .27, .22, .2], 8, 'statuya')                            # лявата ръка държи снопа
trba(s, [f(-1.0, 6.8, 0), f(-1.2, 5.3, .05), f(-1.25, 4.0, .35), f(-1.25, 3.8, .42)], [.32, .27, .22, .21], 8, 'statuya')                    # дясната пада надолу със сърпа
SN = [f(1.4, 3.9, .8), f(1.25, 5.2, .86), f(1.15, 6.1, .88), f(1.08, 7.3, .86), f(1.02, 8.5, .8), f(1.0, 9.0, .78)]
trba(s, SN, [.16, .21, .17, .28, .36, .12], 10, 'statuya')                                                                                     # снопът
for k in range(5): trba(s, [f(1.08, 7.6, .86), f(1.05 + (k - 2) * .26, 9.3 - abs(k - 2) * .28, .76 + (k % 2) * .2)], [.11, .08], 5, 'statuya')    # класовете
trba(s, [f(-1.25, 4.15, .42), f(-1.25, 3.25, .47)], .1, 5, 'statuya')                                                                        # дръжката на сърпа
trba(s, [f(-1.25, 3.0 + .55 * math.sin(math.radians(a)), .95 + .55 * math.cos(math.radians(a))) for a in (150, 110, 70, 30, -10, -45)], [.1, .1, .09, .08, .07, .05], 6, 'statuya', up=(1, 0, 0), el=.6)   # острието
GL, (HX, YT, ZF, ZB) = glava_eva(1.15, (0, YS + 7.2, ZC + .05), 6, 1.0, (1600, 140))
trba(s, [f(0, 7.25, -.25), f(0, 8.15, -.42), f(0, 8.45, -.3)], [.5, .62, .4], 10, 'statuya')                                               # кокът/качулката отзад
T0, T1 = voksel(s, .09, [2600, 300], 2)
c = (0, YS, ZC); slagay(b, T0, 'statuya', c); slagay(b, GL[0], 'statuya', c); slagay(l, T1, 'statuya', c); slagay(l, GL[1], 'statuya', c)
o0, o1 = kraj(b, l, 35)
if '--render' in ARGV:
    V = {'cyala': ((0, 40, 460), (0, 98, -20), 34, 700, 1300), 'cyala2': ((230, 110, 260), (0, 95, -30), 38, 700, 1300), 'portal': ((0, 12, 62), (0, 16, 0), 30, 900, 1300),
         'varh': ((42, 182, 50), (0, 166, -20), 30, 900, 1300), 'statuya': ((4, 181, -3), (0, 179.8, -20), 42, 900, 1300), 'zad': ((-260, 160, -380), (0, 80, -50), 36, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'portal', 'varh'], None, sila=1.2, az=-30)
