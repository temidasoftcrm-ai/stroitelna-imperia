# largo_zgradi.py — сградите на НАШЕТО Ларго (12.12.2026, София) като функции върху общия атлас nash_atlas_largo.py.
#   Всяка функция строи сградата с лице към +Z и център (0, 0); BT(q, ъгъл, dx, dz) я завърта/мести в сглобката nash_largo.py.
#   partien(q, d) — Партийният дом с 6 колони и кулата (шпил без звезда); krilo(q, d, 0) — Министерският съвет (аркади, зелен меден покрив);
#   krilo(q, d, 1) — Президентството (гранитен партер, часовник); tsum(q, d) — ЦУМ; serdika(q, d) — стъклените куполи, тревата, лехи и пейки.
#   d = True за LOD0. Самостоятелният ministerski v1 (ТОП, заключен) НЕ е част от тук.
import math
from uni_geo5 import *
PI = math.pi
class BT:
    """Обвивка над B: завърта на ъгъл rot (кратен на 90°, +90° = лицето +Z → +X) и мести с (dx, dz)."""
    def __init__(s, base, rot=0.0, dx=0.0, dz=0.0): s.base, s.c, s.s, s.dx, s.dz = base, round(math.cos(rot)), round(math.sin(rot)), dx, dz
    def face(s, pts, uvs): s.base.face([(p[0] * s.c + p[2] * s.s + s.dx, p[1], -p[0] * s.s + p[2] * s.c + s.dz) for p in pts], uvs)
    q = B.q; t = B.t
def venec(q, r, y, o=.9, sides=ALL):      # корниз: наклон, лице, горна плоча навътре
    pr(q, r, 0, y, o, y + .8, 'kap', None, sides); pr(q, r, o, y + .8, o, y + 1.4, 'kap', None, sides); pr(q, r, o, y + 1.4, 0, y + 1.4, 'kap', None, sides)
def mansarda(q, r, y0, y1, ins, cell, top, tile=12.0):
    """Скосен (мансарден) покрив над r: от ръба на y0 до вътрешния правоъгълник (ins навътре) на y1, отгоре плоско."""
    for sd in ALL:
        L = strana(r, sd)[3]; m = max(1, round(L / tile)) if tile else 1
        for k in range(m): t0, t1 = k / m, (k + 1) / m; q.q([P(r, sd, L * t0, y0), P(r, sd, L * t1, y0), P(r, sd, ins + (L - 2 * ins) * t1, y1, -ins), P(r, sd, ins + (L - 2 * ins) * t0, y1, -ins)], cell)
    pokriv(q, (r[0] + ins, r[1] - ins, r[2] + ins, r[3] - ins), y1, top)
def fener(q, x, z, h=5.0): konus(q, .14, 0, .1, h, 4, 'kap', 0, 1, (x, z)); kupol(q, (x, z), .4, h, .8, 5, 'fener', 1, SFERA[::2])
# ---------------- ПАРТИЙНИЯТ ДОМ ----------------
def partien(q, d, zemya=True):
    F = lambda a, c: a if d else c; X, Z, H, HE, HC, E = 55.0, 20.0, 26.0, 28.0, 34.0, 9.0
    r = (-X, X, -Z, Z)
    for a0, a1 in ((E, X - 16), (X + 16, 2 * X - E)): stena(q, r, '+z', 0, H, 'fas', 4, 1, 7.6, H, sluch=False, a0=a0, a1=a1)
    for sd in ('+x', '-x', '-z'): stena(q, r, sd, 0, H, 'fas', 4, 1, 7.6, H, sluch=False)
    venec(q, r, H); pokriv(q, r, H + 1.4, 'pokriv', F(22, None))
    for s in (-1, 1):      # ъгловите ризалити
        re = (-X - .6, -X + E, Z - 6, Z + 1.5) if s < 0 else (X - E, X + .6, Z - 6, Z + 1.5)
        stena(q, re, '+z', 0, HE, 'ugal', 1, 1, E + .6, HE, sluch=False); [stena(q, re, sd, 0, HE, 'glad', 2, 1, 4, 8, sluch=False) for sd in ('+x', '-x', '-z')]
        venec(q, re, HE, .7); pokriv(q, re, HE + 1.4, 'pokriv')
    rc = (-16.0, 16.0, -8.0, Z + 4)      # централният обем с колонадата
    stena(q, rc, '+x', 0, HC, 'glad', 2, 1, 4, 8, sluch=False, a1=4.0); stena(q, rc, '+x', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False, a0=4.0)
    stena(q, rc, '-x', 0, HC, 'glad', 2, 1, 4, 8, sluch=False, a0=28.0); stena(q, rc, '-x', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False, a1=28.0)
    stena(q, rc, '-z', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False); venec(q, rc, HC, .8); pokriv(q, rc, HC + 1.4, 'pokriv', F(16, None))
    if d:
        stena(q, rc, '+z', 0, 7, 'parter', 1, 1, 32, 7, sluch=False); stena(q, rc, '+z', 31, HC, 'atika', 1, 1, 32, 3, sluch=False)
        stena(q, (-16.0, 16.0, Z - 8, Z + 1), '+z', 7, 29, 'centar', 1, 1, 32, 22, sluch=False); pokriv(q, (-16.0, 16.0, Z + 1, Z + 4), 7, 'plocha')
        prosto(q, (-16.5, -16.0, Z + 1, Z + 4), 7, 29, 'kap', ('+x',)); prosto(q, (16.0, 16.5, Z + 1, Z + 4), 7, 29, 'kap', ('-x',))
        for k in range(6): kolona(q, (-14.0 + 5.6 * k, Z + 2.6), 7, 29, 1.0, 10, 'kolona', 'kap')
        kutia(q, (-16.3, 16.3, Z + 1, Z + 4.4), 29, 31, 'kap', 'kap', ('+z', '+x', '-x'), dolu='kap')
        kutia(q, (-12.0, 12.0, Z + 4, Z + 6.4), 0, .35, 'plocha', 'plocha', ('+z', '+x', '-x')); kutia(q, (-12.0, 12.0, Z + 4, Z + 5.2), .35, .7, 'plocha', 'plocha', ('+z', '+x', '-x'))
    else: stena(q, rc, '+z', 0, HC, 'kolonada', 1, 1, 32, HC, sluch=False)
    # кулата: тераса със статуи по ъглите, две нива с колони, фенер, шпил (без звезда)
    y0, cz = HC + 1.4, 8.0; r1 = R_(9.0, 7.0, 0, cz); r2 = R_(5.0, 4.0, 0, cz); r3 = R_(2.4, 2.4, 0, cz)
    [stena(q, r1, sd, y0, y0 + 8.6, 'kula1', 3, 1, 6, 8.6, sluch=False) for sd in ALL]; venec(q, r1, y0 + 8.6, .6); y1 = y0 + 10.0
    [stena(q, r2, sd, y1, y1 + 7, 'kula2', 2, 1, 5, 7, sluch=False) for sd in ALL]; venec(q, r2, y1 + 7, .5); y2 = y1 + 8.4
    kutia(q, r3, y2, y2 + 3.2, 'kula2', 'kap'); pr(q, r3, 0, y2 + 3.2, .4, y2 + 3.6, 'kap'); pokriv(q, (r3[0] - .4, r3[1] + .4, r3[2] - .4, r3[3] + .4), y2 + 3.6, 'kap')
    konus(q, 1.5, y2 + 3.6, 0, y2 + 20, F(8, 4), 'shpil', PI / 8 if d else PI / 4, 2, (0, cz))
    if d:
        for sx in (-1, 1):
            for sz in (-1, 1): kutia(q, R_(.6, .6, sx * 10.4, cz + sz * 8.4), y0, y0 + .8, 'kap', 'kap'); figura(q, (sx * 10.4, cz + sz * 8.4), y0 + .8, 3.0, 'kap', 6, 0 if sz > 0 else PI)
    if zemya:
        rp = (-85.0, 85.0, -45.0, 80.0); prosto(q, rp, -.4, .02, 'kaldaram'); pokriv(q, rp, .02, 'kaldaram', F(10, 42)); pokriv(q, (-40.0, 40.0, Z + 4, Z + 18), .05, 'plocha', F(8, None))
        if d: [fener(q, x, Z + 22) for x in range(-75, 76, 25)]
# ---------------- КРИЛАТА ----------------
def krilo(q, d, var=0, zemya=True):
    """var 0 — Министерският съвет: аркада на партера, зелен меден покрив; var 1 — Президентството: гранитен партер с прозорци, сив покрив, часовник на ризалита към +X."""
    F = lambda a, c: a if d else c; X, Z, H, HP, E = 85.0, 15.0, 27.0, 31.0, 15.0; fas = 'ms_fas' if var == 0 else 'pr_fas'; krov = 'med' if var == 0 else 'pokriv'
    r = (-X, X, -Z, Z); L = 2 * X - 2 * E; nb = round(L / 6); bw = L / nb
    stena(q, r, '+z', 7, H, fas, 4, 1, 6, 20, sluch=False, a0=E, a1=2 * X - E)
    if var == 0 and d: arkada(q, r, '+z', 0, 7, [(E + bw * (i + .5), 2.0, 4.6, 0.0) for i in range(nb)], 'ms_rust', 12, n=8, dep=3.5, sv='svod', stuklo='ms_vytre', A=(E, 2 * X - E))
    else: stena(q, r, '+z', 0, 7, 'ms_ark' if var == 0 else 'pr_parter', 4, 1, 6, 7, sluch=False, a0=E, a1=2 * X - E)
    for sd in ('+x', '-x', '-z'): stena(q, r, sd, 7, H, fas, 4, 1, 6, 20, sluch=False); stena(q, r, sd, 0, 7, 'ms_ark' if var == 0 else 'pr_parter', 4, 1, 6, 7, sluch=False)
    if d: [kolona(q, (-X + E + bw * i, Z + .3), 7.6, 25.0, .55, 6, 'kolona', 'kap', baza=.6, abak=1.25) for i in range(nb + 1)]
    venec(q, r, H, 1.0); mansarda(q, r, H + 1.4, H + 6.5, 4.0, krov, 'pokriv', F(12, None))
    for s in (-1, 1):      # крайните павилиони
        rp = (-X - .6, -X + E, Z - 10, Z + 1.2) if s < 0 else (X - E, X + .6, Z - 10, Z + 1.2)
        stena(q, rp, '+z', 0, HP, 'ms_ugal', 1, 1, E + .6, HP, sluch=False); [stena(q, rp, sd, 0, HP, 'glad', 2, 1, 4, 8, sluch=False) for sd in ('+x', '-x', '-z')]
        venec(q, rp, HP, .8); mansarda(q, rp, HP + 1.4, HP + 5.5, 3.0, krov, 'pokriv', F(8, None))
        if var == 1 and s > 0: cx = (rp[0] + rp[1]) / 2; q.q([(cx - 1.6, 20.2, Z + 1.28), (cx + 1.6, 20.2, Z + 1.28), (cx + 1.6, 23.4, Z + 1.28), (cx - 1.6, 23.4, Z + 1.28)], 'chasovnik')
    if zemya: rz = (-95.0, 95.0, -22.0, Z + 14); prosto(q, rz, -.4, .02, 'plocha'); pokriv(q, rz, .02, 'plocha', F(10, 40)); d and [fener(q, x, Z + 10) for x in range(-80, 81, 20)]
# ---------------- ЦУМ ----------------
def tsum(q, d, zemya=True):
    F = lambda a, c: a if d else c; X, Z, H = 35.0, 30.0, 22.0; r = (-X, X, -Z, Z)
    for sd in ALL: stena(q, r, sd, 0, 5, 'tsum_vitr', 4, 1, 6, 5, sluch=False); stena(q, r, sd, 5, H, 'tsum_fas', 4, 1, 6, 17, sluch=False)
    d and pr(q, r, 0, 4.9, .4, 5.4, 'kap'); venec(q, r, H, .9); pokriv(q, r, H + 1.4, 'pokriv', F(14, None))
    konus(q, 21.0, H + 1.4, 7.0, H + 5.5, 4, 'stuklo', PI / 4, 4); konus(q, 7.0, H + 5.5, 0, H + 7.2, 4, 'stuklo', PI / 4, 1)     # стъкленият покрив над атриума
    if zemya: rz = (-45.0, 45.0, -40.0, Z + 12); prosto(q, rz, -.4, .02, 'plocha'); pokriv(q, rz, .02, 'plocha', F(10, 40))
# ---------------- СЕРДИКА: стъклените куполи ----------------
def serdika(q, d, zemya=True):
    F = lambda a, c: a if d else c; rf = (-20.0, 20.0, -36.0, 36.0)
    bord(q, rf, 0, 1.1, 'plocha', .6); pokriv(q, (rf[0] + .6, rf[1] - .6, rf[2] + .6, rf[3] - .6), .06, 'plocha', F(10, None))
    PR = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in ((0, 22, 45, 68, 90) if d else (0, 40, 90))]
    for cz in (-23.0, 0.0, 23.0):
        for (r0, s0), (r1, s1) in zip(PR, PR[1:]): konus(q, r0, s0 * 5.5, r1, s1 * 5.5, F(16, 8), 'stuklo', 0, 4, (0, cz), (s0, s1), kx=18.6, kz=12.6)
    rt = (-22.0, 22.0, 44.0, 80.0); kutia(q, rt, 0, .25, 'plocha', 'treva')      # тревната площ откъм запад
    if d:
        for x in (-15.0, -5.0, 5.0, 15.0): kutia(q, R_(3.0, 1.4, x, -42.0), 0, .55, 'plocha', 'cvetya'); kutia(q, R_(2.0, .35, x, -46.5), 0, .45, 'plocha', 'plocha')      # лехи и каменни пейки към Партийния дом
        for z in (-28.0, -8.0, 12.0, 32.0):
            for x in (-23.5, 23.5): kutia(q, R_(.35, 2.0, x, z), 0, .45, 'plocha', 'plocha')
            for x in (-25.5, 25.5): kutia(q, R_(1.4, 1.4, x, z + 10), 0, .6, 'plocha', 'cvetya')
    if zemya: rz = (-30.0, 30.0, -52.0, 88.0); prosto(q, rz, -.4, .02, 'kaldaram'); pokriv(q, rz, .02, 'kaldaram', F(10, 40))
