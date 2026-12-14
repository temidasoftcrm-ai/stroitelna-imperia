# НАШАТА „LAKESHORE TOWER“ (13.12.2026, Чикаго, за ROAD 66 — по Willis/Sears Tower, без реални имена/лога): 442 м покрив, 2 антени до 527 и 515 м.
#   9 квадратни „тръби“ 22,86 × 22,86 м в мрежа 3×3 (68,6 × 68,6 м), свършват на различни етажи: 2 на 50-ия (СЗ, ЮИ), 2 на 66-ия (СИ, ЮЗ),
#   3 на 90-ия (С, И, Ю), 2 до 108-ия (З и средата) — стъпаловидният силует. Черен алуминий, бронзово стъкло, технически пояси на 29–31, 64–65, 88–89, 104–108 ет.;
#   „Перваза“ — 4 стъклени кутии на 103-ия етаж от западната страна. Север = −Z, лицето (юг) към +Z.   ./uni.sh willis
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('willis', seed=1973, grub=.35, metal=.15); b, l = B(), B()
T, FH, OS = 22.86, 442.0 / 108, 4.572                 # тръба, етаж (средно), ос на фасадата
X0 = -1.5 * T; Y = lambda f: f * FH
# (колона i: запад→изток, ред j: север→юг) → последен етаж
ET = {(0, 0): 50, (2, 2): 50, (2, 0): 66, (0, 2): 66, (1, 0): 90, (2, 1): 90, (1, 2): 90, (0, 1): 108, (1, 1): 108}
POYASI = [(28, 31), (63, 65), (87, 89), (103, 108)]
SOSED = {'+z': (0, 1), '-z': (0, -1), '+x': (1, 0), '-x': (-1, 0)}
rr = lambda i, j: (X0 + i * T, X0 + (i + 1) * T, X0 + j * T, X0 + (j + 1) * T)
def fasada(q, r, sd, f0, f1, d):
    """Стена от етаж f0 до f1: лоби (ет. 1–2), обикновени етажи, технически пояси; на LOD0 — изпъкнали покрития на колоните."""
    if f0 == 0: stena(q, r, sd, 0, Y(2), 'lobi', 5, 1, OS, Y(2), sluch=False); f0 = 2
    k = sorted({f0, f1} | {x for a, c in POYASI for x in (a, c) if f0 < x < f1})
    for a, c in zip(k, k[1:]):
        teh = any(pa <= a and c <= pb for pa, pb in POYASI)
        stena(q, r, sd, Y(a), Y(c), 'teh' if teh else 'fas', 5, 1 if teh else 8, OS, FH, sluch=False)
    if d:
        L = strana(r, sd)[3]
        for m in range(1, 5): rebro(q, r, sd, m * L / 5 - .3, m * L / 5 + .3, Y(2), Y(f1), .28, 'alu')
def parapet(q, r, sd, y, h=1.1, t=.45, c='alu'):
    L = strana(r, sd)[3]
    q.q([P(r, sd, 0, y), P(r, sd, L, y), P(r, sd, L, y + h), P(r, sd, 0, y + h)], 'teh', 0, 1, 0, h / FH)
    q.q([P(r, sd, 0, y + h), P(r, sd, L, y + h), P(r, sd, L - t, y + h, -t), P(r, sd, t, y + h, -t)], c)
    q.q([P(r, sd, L - t, y, -t), P(r, sd, t, y, -t), P(r, sd, t, y + h, -t), P(r, sd, L - t, y + h, -t)], c)
for q in (b, l):
    d = q is b
    for (i, j), f in ET.items():
        r = rr(i, j)
        for sd, (di, dj) in SOSED.items():
            fn = ET.get((i + di, j + dj), 0)
            if f > fn: fasada(q, r, sd, fn, f, d); d and parapet(q, r, sd, Y(f))
        pokriv(q, r, Y(f) + (.3 if d else 0), 'krov')
        if d and f < 108: kutia(q, R_(4.5, 3.0, (r[0] + r[1]) / 2 + random.uniform(-4, 4), (r[2] + r[3]) / 2 + random.uniform(-4, 4)), Y(f), Y(f) + 3.2, 'krov_m', 'krov')
    # ъглите на сградата: черни ръбове по цялата височина на всяка тръба (LOD0)
    if d:
        for (i, j), f in ET.items():
            x0, x1, z0, z1 = rr(i, j)
            for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
                hs = [ET.get((i + a, j + c), 0) for a in ((-1, 0) if x == x0 else (0, 1)) for c in ((-1, 0) if z == z0 else (0, 1))]
                if max(hs) == f and sorted(hs)[-2] < f: kutia(q, R_(.35, .35, x, z), Y(max(2, sorted(hs)[-2])), Y(f) + 1.1, 'alu', 'alu')
    # покривът на върха: машинно, антените (бели, червени светлини)
    kutia(q, (-30.0, 8.0, -7.5, 7.5), Y(108), Y(108) + 4.5, 'krov_m', 'krov')
    n = 6 if d else 4
    for x, top in ((-21.0, 527.0), (0.0, 515.0)):
        c = (x, 0.0); y0 = Y(108) + 4.5
        konus(q, 2.6, y0, 2.0, y0 + 14, n, 'antena', math.pi / 4, 1, c); konus(q, 2.0, y0 + 14, 1.2, y0 + 44, n, 'antena', math.pi / 4, 1, c)
        konus(q, 1.2, y0 + 44, .7, top - 12, n, 'antena', math.pi / 4, 1, c); konus(q, .7, top - 12, .15, top, 4, 'antena', math.pi / 4, 1, c)
        if d:
            for yy in (y0 + 14, y0 + 44): konus(q, 2.9, yy - .6, 2.9, yy + .6, 8, 'alu', 0, 1, c)
            kutia(q, R_(.45, .45, *c), top, top + .9, 'avia', 'avia')
            for yy in (y0 + 30, top - 30): [kutia(q, R_(.3, .3, x + s * 1.4, 0), yy, yy + .6, 'avia', 'avia') for s in (-1, 1)]
    if d:
        for x, z in ((-34.3, -11.4), (11.4, -11.4), (11.4, 11.4), (-34.3, 11.4)): kutia(q, R_(.4, .4, x, z), Y(108) + 1.1, Y(108) + 1.7, 'avia', 'avia')
        # „Перваза“: 4 стъклени кутии на 103-ия етаж, западната страна на тръбата (0, 1)
        for zc in (-7.5, -2.5, 2.5, 7.5): kutia(q, (X0 - 1.3, X0, zc - 1.6, zc + 1.6), Y(102) + .3, Y(103) - .2, 'stuklo', 'alu', sides=('-x', '+z', '-z'), dolu='alu')
        # колоните на лобито (южната и западната страна — входовете)
        for sd in ('+z', '-x'):
            r = R_(1.5 * T, 1.5 * T); L = strana(r, sd)[3]
            for m in range(1, 15): rebro(q, r, sd, m * L / 15 - .45, m * L / 15 + .45, 0, Y(2), .6, 'kolona', 'alu')
    # улицата: тротоари, асфалт, дървета
    pokriv(q, R_(48, 48), .12, 'trotoar', 8 if d else None)
    for k, rs in enumerate(((-64, 64, 48, 64), (-64, 64, -64, -48), (48, 64, -48, 48), (-64, -48, -48, 48))): pokriv(q, rs, .02, 'asfalt', 16 if d else None)
    if d:
        for s in (-1, 1):
            for t in range(-36, 37, 12): dyrvo(q, t, s * 44.5, random.uniform(7, 9), .12); dyrvo(q, s * 44.5, t, random.uniform(7, 9), .12)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((-430, 160, 820), (0, 240, 0), 36, 700, 1300), 'cyala2': ((620, 200, -560), (0, 240, 0), 36, 700, 1300), 'varh': ((-150, 520, 190), (-10, 455, 0), 34, 900, 1300),
         'osnova': ((-80, 14, 150), (0, 30, 0), 26, 900, 1300), 'pervaz': ((-75, 425, 28), (-34, 419, 0), 30, 1100, 900), 'otgore': ((420, 880, 420), (0, 220, 0), 30, 1100, 1100)}
    snimki(o0, o1, V, ['cyala', 'varh'], None, sila=1.1, az=-30)
