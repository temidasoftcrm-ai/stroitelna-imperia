# НАШИЯТ КУРОРТ „PROMENADE & SKY WHEEL“ (13.12.2026; по The LINQ + High Roller, без имена и лога): хотелска плоча (30 етажа, 107 м), алея с магазини от булеварда (+Z)
#   до наблюдателното колело — ~168 м височина с капсулите (обръч Ø142 м), 28 стъклени капсули. Колелото е с лице към булеварда (равнината XY, оста Z).
#   ОТДЕЛНИ ОБЕКТИ (за анимация): linq_kolelo — въртящата се част (обръчи, спици, главина), началото е в оста; въртене около локалната ос Z;
#   linq_kapsula_00 … _27 — капсулите, началото е в центъра на капсулата: играта ги движи по окръжност R_KAP около оста и ги държи изправени.
#   Опорите (краката) са в основния обект. Позициите са в linq.json (opora_three).   ./vegas2.sh linq
import math, random, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('linq', seed=2014, grub=.4, metal=.1); b, l = B(), B(); kb, kl = B(), B()
WX, WZ, R = 40.0, -150.0, 71.0; N = 28; R_KAP = R + 6.4; WY = R_KAP + 5.6 + 2.0; WC = (WX, WY, WZ)      # най-долната капсула е на 2 м над земята, общо ~168 м
for q in (b, l):
    d = q is b
    teren(q, d, (-200.0, 200.0, -260.0, 200.0), 172.0)
    # хотелът вляво, алеята с магазините до колелото
    C = sam_orient(rot_rect((-90.0, -40.0), PI / 2, -60, 60, 12)); blok(q, C, 107, 12.0, 24, 4.0, 'pokriv', 'fas')
    r = (-150.0, 0.0, -100.0, 60.0); kutia(q, r, 0, 18, 'podium', 'pokriv')
    for x0, x1 in ((0.0, 26.0), (54.0, 80.0)):
        r = (x0, x1, -110.0, 150.0); stena(q, r, '+x' if x0 < 1 else '-x', 0, 12, 'magazini', 6, 1, 20, 12, sluch=False) if d else prosto(q, r, 0, 12, 'magazini', ('+x' if x0 < 1 else '-x',))
        prosto(q, r, 0, 12, 'podium', ('+z', '-z', '-x' if x0 < 1 else '+x')); pokriv(q, r, 12, 'pokriv')
    if d:
        lice(b, [(28.0, 12, 150.2), (52.0, 12, 150.2), (52.0, 18, 150.2), (28.0, 18, 150.2)], 'tabela2', (40.0, 150.2), (1, 0), 24, 12, 6); kutia(b, (26.0, 54.0, 149.0, 150.1), 11.5, 18.5, 'kabeli', 'kabeli')
        for k in range(8): z = 140 - k * 30; [konus(b, .15, 0, .12, 5, 4, 'kabeli', 0, 1, (x, z)) for x in (30, 50)]
        palmi(b, -190, 190, 160, 16, ((20, 60),))
    # опорите на колелото: две наклонени двойки крака до оста + стълбище/станция
    for s in (-1, 1):
        z = WZ + s * 9
        for x in (WX - 45, WX + 45): greda(q, (x, 0, z + s * 6), (WX, WY, WZ + s * 6), 3.2 if d else 3, 'beton', h=2.4)
    kutia(q, (WX - 20, WX + 20, WZ - 12, WZ + 18), 0, 8, 'podium', 'pokriv')
    if d: lice(b, [(WX - 16, 8.5, WZ + 18.3), (WX + 16, 8.5, WZ + 18.3), (WX + 16, 16, WZ + 18.3), (WX - 16, 16, WZ + 18.3)], 'tabela', (WX, WZ + 18.3), (1, 0), 32, 8.5, 7.5); kutia(b, (WX - 17, WX + 17, WZ + 17.0, WZ + 18.2), 8, 16.5, 'kabeli', 'kabeli')
# въртящата се част — координати спрямо оста (обектът се мести там от kraj_mnogo)
for q, d in ((kb, True), (kl, False)):
    n = 56 if d else 28
    obruch(q, WC, R, 0, 1.4 if d else 1.2, n, 'obrach', 4 if d else 3); obruch(q, WC, R - 6, 0, .8, n, 'obrach', 4) if d else None
    if d:
        for k in range(N):      # ферма между обръчите + спиците (двойни, към двата края на главината)
            a = 2 * PI * k / N; ca, sa = math.cos(a), math.sin(a); p = lambda rr, z=0.0: (WX + rr * ca, WY + rr * sa, WZ + z)
            a2 = 2 * PI * (k + .5) / N; greda(kb, p(R - 6), (WX + R * math.cos(a2), WY + R * math.sin(a2), WZ), .45, 'obrach')
            for z in (-6, 6): greda(kb, (WX + 3 * ca, WY + 3 * sa, WZ + z), p(R - 6), .25, 'kabeli')
        konus(kb, 4, 0, 4, 1, 8, 'obrach', 0, 1, (WX, WZ)) if False else trba(kb, [(WX, WY, WZ - 8), (WX, WY, WZ + 8)], 4.2, 10, 'obrach', 2)
    else:
        for k in range(0, N, 4): a = 2 * PI * k / N; greda(kl, (WX, WY, WZ), (WX + R * math.cos(a), WY + R * math.sin(a), WZ), .6, 'kabeli')
# капсулите — всяка е отделен обект (сфера Ø 11 м със стъклени ленти) с център на окръжност R_KAP
chasti = [('', b, l, None), ('_kolelo', kb, kl, WC)]
for k in range(N):
    a = 2 * PI * k / N; c = (WX + R_KAP * math.cos(a), WY + R_KAP * math.sin(a), WZ); k0, k1 = B(), B()
    vyrt(k0, (c[0], c[2]), [(r_ * 5.6, c[1] + y_ * 5.4) for r_, y_ in ((.05, -1), (.6, -.8), (.92, -.38), (1, 0), (.92, .38), (.6, .8), (.05, 1))], 10, 'kapsula', 2)
    konus(k1, 4.6, c[1] - 4.6, 4.6, c[1] + 4.6, 4, 'kapsula', PI / 4, 2, (c[0], c[2]))
    chasti.append((f'_kapsula_{k:02d}', k0, k1, c))
o0, o1 = kraj_mnogo(chasti, 30)
inf = json.load(open(os.path.join(U.OUT, 'linq.json'))); inf['kolelo'] = dict(os_three=list(WC), R_kapsuli=R_KAP, broi=N, obikolka_min=30); json.dump(inf, open(os.path.join(U.OUT, 'linq.json'), 'w'), ensure_ascii=False, indent=1)
if '--render' in ARGV:
    V = {'cyala': ((40, 90, 560), (20, 80, -40), 30, 1400, 900), 'kolelo': ((150, 40, 60), (40, 90, -150), 28, 900, 1200), 'aleya': ((40, 5, 140), (40, 45, -60), 30, 1400, 900),
         'bok': ((460, 160, -60), (0, 80, -60), 32, 1400, 800), 'otgore': ((-300, 380, -300), (20, 60, -60), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'kolelo'], None, sila=1.2)
