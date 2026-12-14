# НАШИЯТ ТАЙМ СКУЕЪР (12.12.2026, Ню Йорк, част 9): сглобка от 6 сгради около площада — тясната кула (по One Times Square, 111 м) с екрани отгоре додолу,
#   бягаща лента и топката на мачтата; две стъклени кули с подиуми в табла (едната с цилиндричния екран на ъгъла), тухлената сграда с вертикалната табела,
#   театърът с козирката с крушки, северната сграда с табла над червените стъпала. ВСИЧКИ надписи са наши измислени (виж nash_atlas_taim_skuear.py).
#   Ориентация: кулата е на юг (−Z) с екраните към +Z; стъпалата — в северния край (+Z), качват се на север, седнали гледат на юг към кулата.
#   ./uni.sh taim_skuear
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('taim_skuear', seed=1904, grub=.5, metal=.05); b, l = B(), B(); PI = math.pi
def ekran(q, d, r, sd, a0, a1, y0, y1, cell, dep=.5, u=(0, 1)):
    """Табло върху страна sd на r: лицето с цялата клетка, рамка отстрани (само в LOD0)."""
    q.q([P(r, sd, a0, y0, dep), P(r, sd, a1, y0, dep), P(r, sd, a1, y1, dep), P(r, sd, a0, y1, dep)], cell, *u)
    if d:
        q.q([P(r, sd, a1, y0, dep), P(r, sd, a1, y0), P(r, sd, a1, y1), P(r, sd, a1, y1, dep)], 'ramka'); q.q([P(r, sd, a0, y0), P(r, sd, a0, y0, dep), P(r, sd, a0, y1, dep), P(r, sd, a0, y1)], 'ramka')
        q.q([P(r, sd, a0, y1, dep), P(r, sd, a1, y1, dep), P(r, sd, a1, y1), P(r, sd, a0, y1)], 'ramka'); q.q([P(r, sd, a0, y0), P(r, sd, a1, y0), P(r, sd, a1, y0, dep), P(r, sd, a0, y0, dep)], 'ramka')
FAS = dict(fas_st=(12, 8, 2.0, 4.0), fas_tuh=(6, 8, 3.5, 3.6), fas_tym=(8, 8, 3.0, 4.0), fas_kam=(4, 6, 5.5, 4.0))
def telo(q, d, r, y0, y1, fas, vitr=True, krona=True, sides=ALL):
    bays, fl, bay, fh = FAS[fas]
    for sd in sides:
        if vitr and y0 == 0: stena(q, r, sd, 0, 6, 'vitrina', 8, 1, 3.0, 6, sluch=False)
        stena(q, r, sd, 6 if vitr and y0 == 0 else y0, y1, fas, bays, fl, bay, fh)
    pokriv(q, r, y1, 'krov')
    if d and krona: bord(q, r, y1, 1.4, 'krona', .4)
def rezervoar(q, x, z, y):
    kutia(q, R_(2.2, 2.2, x, z), y, y + 2.5, 'metal', 'metal'); konus(q, 2.8, y + 2.5, 2.8, y + 7.5, 8, 'rezervoar', 0, 2, (x, z)); konus(q, 3.0, y + 7.5, 0, y + 9.5, 8, 'krov', 0, 2, (x, z))
def taksi(q, x, z, s=1):
    kutia(q, R_(.95, 2.3, x, z), .35, 1.15, 'taksi', 'taksi'); kutia(q, R_(.85, 1.15, x, z - .2 * s), 1.15, 1.7, 'steklo_t', 'taksi')
    for k, c in ((1, 'farove'), (-1, 'stopove')):
        zz = z + k * s * 2.31; p = [(x - .8, .7, zz), (x + .8, .7, zz), (x + .8, .95, zz), (x - .8, .95, zz)]; q.q(p if k * s > 0 else [p[1], p[0], p[3], p[2]], c)
def fener(q, x, z, h=8.0): konus(q, .14, .18, .1, h, 4, 'metal', PI / 4, 1, (x, z)); kutia(q, R_(.4, .4, x, z), h, h + .6, 'fener', 'fener')
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # ---- кулата (по One Times Square): 22 × 32 м, 111 м, екрани по северното лице, лента около трите страни, мачта с топка
    r = (-11.0, 11.0, -110.0, -78.0); telo(q, d, r, 0, 104, 'fas_kam'); stena(q, r, '+z', 104, 111, 'krona', 1, 1, 22, 7, sluch=False)
    for sd in ('+x', '-x', '-z'): stena(q, r, sd, 104, 111, 'krona', 1, 1, 16, 7, sluch=False)
    pokriv(q, r, 111, 'krov')
    for y0, y1, c in ((8, 21, 'r_zora'), (26.5, 40, 'r_hami'), (41, 55, 'r_road66'), (56, 69, 'r_pop'), (70, 83, 'r_attic'), (84, 101, 'r_temida')): ekran(q, d, r, '+z', .3, 21.7, y0, y1, c, .6)
    ekran(q, d, r, '-x', 16, 32, 23, 25.5, 'lenta', .6, (0, .3)); ekran(q, d, r, '+z', -.3, 22.3, 23, 25.5, 'lenta', .6, (.3, .72)); ekran(q, d, r, '+x', 0, 16, 23, 25.5, 'lenta', .6, (.72, 1))
    for sd, a0, a1, c1, c2 in (('+x', .3, 15.7, 'r_kletva', 'r_lantern'), ('-x', 16.3, 31.7, 'r_bistra', 'r_tiha')): ekran(q, d, r, sd, a0, a1, 30, 40.5, c1, .6); ekran(q, d, r, sd, a0, a1, 46, 56.5, c2, .6)
    konus(q, .7, 111, .4, 128, 6, 'metal', 0, 1, (0, -94))
    if d: vyrt(q, (0, -94), [(.05, 121.6), (1.5, 122.1), (2.2, 123.6), (1.6, 125.4), (.05, 126.0)], 10, 'topka', 2); kutia(q, R_(.3, .3, 0, -94), 128, 128.6, 'avia', 'avia')
    # ---- западна кула: подиум в табла + стъклена кула
    r = (-72.0, -30.0, -72.0, -22.0); telo(q, d, r, 0, 40, 'fas_tym'); telo(q, d, (-68.0, -36.0, -66.0, -30.0), 40, 168, 'fas_st')
    ekran(q, d, r, '+x', 3, 47, 9, 22, 'r_mega', .8); ekran(q, d, r, '+x', 3, 23, 24, 37, 'r_road66', .8); ekran(q, d, r, '+x', 27, 47, 24, 37, 'r_pop', .8); ekran(q, d, r, '+z', 21, 41, 12, 26, 'r_sunset', .8)
    ekran(q, d, (-68.0, -36.0, -66.0, -30.0), '+x', 6, 30, 46, 62, 'r_lantern', .6)        # табло и високо на кулата
    # ---- тухлената сграда с вертикалната табела TEMIDA и водната кула на покрива
    r = (-74.0, -36.0, -8.0, 38.0); telo(q, d, r, 0, 48, 'fas_tuh')
    ekran(q, d, r, '+x', 5, 21, 13, 24, 'r_kondor', .6); ekran(q, d, r, '+x', 25, 42, 13, 24, 'r_imperia', .6); ekran(q, d, r, '+x', 6, 40, 28, 44, 'r_zora', .6)
    rv = (-35.8, -32.6, 33.6, 34.4); prosto(q, rv, 9, 33, 'r_vert', ('+z', '-z')); prosto(q, rv, 9, 33, 'ramka', ('+x',)); pokriv(q, rv, 33, 'ramka'); pokriv(q, rv, 9, 'ramka', dolu=True)
    if d: rezervoar(q, -52, 18, 48)
    # ---- източна кула с цилиндричния екран на ъгъла
    r = (30.0, 72.0, -74.0, -24.0); telo(q, d, r, 0, 36, 'fas_tym'); telo(q, d, (36.0, 68.0, -70.0, -30.0), 36, 182, 'fas_st')
    if d: konus(q, 1.2, 183.4, .2, 200, 6, 'metal', 0, 1, (52, -50)); kutia(q, R_(.3, .3, 52, -50), 200, 200.6, 'avia', 'avia')
    n = 18 if d else 8; C = (30.0, -24.0); vyrt(q, C, [(8.0, 6.0), (8.0, 32.0)], n, 'r_cil', 1, rot=1.5 * PI, arc=.75)
    K = [C] + [(C[0] + 8 * math.cos(1.5 * PI - 1.5 * PI * k / n), C[1] + 8 * math.sin(1.5 * PI - 1.5 * PI * k / n)) for k in range(n + 1)]; plocha(q, sam_orient(K), 32, 'ramka'); plocha(q, sam_orient(K), 6, 'ramka', dolu=True)
    ekran(q, d, r, '-x', 4, 22, 8, 21, 'r_hami', .6); ekran(q, d, r, '-x', 26, 40, 8, 30, 'r_temida', .6, (.12, .88)); ekran(q, d, r, '+z', 12, 38, 8, 26, 'r_attic', .6)
    ekran(q, d, (36.0, 68.0, -70.0, -30.0), '-x', 14, 38, 42, 58, 'r_imperia', .6)
    # ---- театърът: козирка с крушки, големи табла
    r = (34.0, 76.0, -12.0, 38.0); telo(q, d, r, 0, 62, 'fas_kam')
    rebro(q, r, '-x', 14, 36, 5, 9, 3.2, 'markiza', 'ramka', 'markiza') if d else ekran(q, d, r, '-x', 14, 36, 5, 9, 'markiza', 3.2)
    d and q.q([P(r, '-x', 14, 5), P(r, '-x', 36, 5), P(r, '-x', 36, 5, 3.2), P(r, '-x', 14, 5, 3.2)], 'svetlo')
    ekran(q, d, r, '-x', 6, 44, 13, 33, 'r_drako', .6); ekran(q, d, r, '-x', 10, 40, 38, 56, 'r_lantern', .6); ekran(q, d, r, '+z', 8, 34, 12, 28, 'r_kletva', .6)
    if d: rezervoar(q, 62, 20, 62)
    # ---- северната сграда зад стъпалата: табла към юг
    r = (-50.0, 50.0, 104.0, 134.0); telo(q, d, r, 0, 72, 'fas_tuh')
    ekran(q, d, r, '-z', 8, 30, 9, 24, 'r_poker', .6); ekran(q, d, r, '-z', 36, 64, 9, 28, 'r_temida', .6); ekran(q, d, r, '-z', 70, 92, 9, 24, 'r_sunset', .6); ekran(q, d, r, '-z', 18, 82, 33, 50, 'r_mega', .6)
    # ---- червените стъпала (14 стъпала до 5 м), стъклената каса отдолу към север
    N = 14 if d else 3; z0, z1, H = 66.0, 84.0, 5.0
    for k in range(N):
        za, zb = z0 + (z1 - z0) * k / N, z0 + (z1 - z0) * (k + 1) / N; ya, yb = .2 + H * k / N, .2 + H * (k + 1) / N
        q.q([(9.0, ya, za), (-9.0, ya, za), (-9.0, yb, za), (9.0, yb, za)], 'stapala'); pokriv(q, (-9.0, 9.0, za, zb), yb, 'stapala', None)
        prosto(q, (-9.0, 9.0, za, zb), .2, yb, 'stapala_bok', ('+x', '-x'))
    prosto(q, (-9.0, 9.0, z0, z1), .2, .2 + H, 'kabina', ('+z',))
    # ---- земята: асфалт, тротоари около сградите, пешеходният площад в средата, зебри
    prosto(q, (-100.0, 100.0, -125.0, 145.0), -.6, .05, 'asfalt'); pokriv(q, (-100.0, 100.0, -125.0, 145.0), .05, 'asfalt', F(20, None))
    for rr in ((-11.0, 11.0, -110.0, -78.0), (-72.0, -30.0, -72.0, -22.0), (-74.0, -36.0, -8.0, 38.0), (30.0, 72.0, -74.0, -24.0), (34.0, 76.0, -12.0, 38.0), (-50.0, 50.0, 104.0, 134.0)):
        e = (rr[0] - 3.5, rr[1] + 3.5, rr[2] - 3.5, rr[3] + 3.5); prosto(q, e, .05, .2, 'trotoar'); pokriv(q, e, .2, 'trotoar', F(8, None))
    T_ = sam_orient([(-13.0, -70.0), (13.0, -70.0), (20.0, 96.0), (-20.0, 96.0)])
    if d: pol(q, T_, .22, 'plocha', 8); pateka(q, T_, .05, .22, 'trotoar', 6, zatv=True)
    else: plocha(q, T_, .22, 'plocha')
    if d:
        for rr in ((-26.5, -13.5, -76.0, -72.0), (13.5, 26.5, -76.0, -72.0), (-30.5, -16.5, 96.5, 100.5), (16.5, 30.5, 96.5, 100.5), (-26.5, -13.5, -16.0, -12.0), (13.5, 26.5, -16.0, -12.0)): pokriv(q, rr, .08, 'zebra', 3)
        for x, z, s in ((-22, -40, 1), (-24, 10, 1), (-25, 60, 1), (22, -50, -1), (24, 5, -1), (26, 70, -1), (-28, 30, 1), (27, -10, -1), (20, -60, -1)): taksi(q, x, z, s)
        for z in range(-60, 96, 22): fener(q, -14.5 - (z + 70) * 7 / 166, float(z)); fener(q, 14.5 + (z + 70) * 7 / 166, float(z))
        for z in range(-80, 140, 30):
            for x in (-31.0, 31.0): fener(q, x, float(z) + 5)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((170, 170, 280), (0, 40, -20), 30, 1400, 900), 'tkts': ((0, 8.5, 84), (0, 52, -90), 24, 900, 1300), 'ulica': ((-12, 4, 40), (36, 22, -12), 22, 1400, 900),
         'zapad': ((22, 5, 60), (-40, 24, 0), 24, 1400, 900), 'stapala': ((6, 5, 28), (0, 14, 100), 28, 1400, 900), 'otgore': ((-180, 330, -220), (0, 30, 10), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'tkts', 'ulica', 'stapala'], None, sila=1.3)
