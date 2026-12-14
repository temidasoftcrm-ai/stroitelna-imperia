# НАШАТА НЮЙОРКСКА ОБЩЕСТВЕНА БИБЛИОТЕКА (12.12.2026, част 9; сградата на 5-о авеню): бозарт, бял мрамор, фасада 120 м към +Z.
#   В средата портикът: три арки, 6 коринтски колони (двойни в краищата, единични между арките), антаблемент, атика с 6 статуи над колоните;
#   крилата с високи арки горе и рустика долу, крайните павилиони с двойни колони; терасата, широките стъпала, двата лъва на постаменти (стилизирани), фонтаните в ниши.
#   Отзад — Розовата читалня над покрива.   ./uni.sh biblioteka_ny
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('biblioteka_ny', seed=1911, grub=.75); b, l = B(), B(); PI = math.pi
Y0, YC = 2.4, 22.4; r = (-60.0, 60.0, -72.0, 0.0)
# ---- лъвът (легнал, гледа към +Z): части → воксел, веднъж за двата
s = B()
trba(s, [(0, .78, -1.6), (0, .88, -.9), (0, .98, -.1), (0, 1.06, .5)], [.42, .58, .62, .62], 12, 'lav', el=.82)
for sx in (-1, 1):
    trba(s, [(sx * .34, .62, -1.45), (sx * .40, .56, -.95), (sx * .36, .5, -.6)], [.3, .46, .3], 10, 'lav')
    trba(s, [(sx * .42, .16, -1.75), (sx * .44, .15, -.75)], [.16, .2], 8, 'lav')
    trba(s, [(sx * .30, .58, .80), (sx * .31, .26, 1.25), (sx * .31, .15, 1.75), (sx * .31, .14, 2.05)], [.22, .18, .16, .16], 8, 'lav')
trba(s, [(0, .95, .45), (0, 1.35, .9), (0, 1.72, 1.08)], [.66, .62, .48], 12, 'lav')                      # гърдите и гривата
trba(s, [(0, 1.62, 1.0), (0, 1.78, 1.12)], [.56, .5], 12, 'lav')
trba(s, [(0, 1.74, 1.18), (0, 1.74, 1.48), (0, 1.62, 1.74)], [.36, .3, .18], 10, 'lav')                    # главата и муцуната
trba(s, [(.32, .3, -1.8), (.55, .16, -1.3), (.6, .12, -.5)], .07, 5, 'lav')                                   # опашката
LAV = voksel(s, .07, [1400, 160], 2)
def lav(q, T, x, y, z):
    for t in T:
        P_ = [(p[0] + x, p[1] + y, p[2] + z) for p in t]; q.face(P_, [uvp('lav', min(1, max(0, (p[2] + 2.2) / 4.6)), min(1, max(0, p[1] / 2.2))) for p in t])
def pas_stap(q, cx, w_, z0, z1, n):
    if q is b:
        for k in range(n): y = Y0 - (k + 1) * Y0 / (n + 1); kutia(b, (cx - w_, cx + w_, z0 - .1, z0 + (k + 1) * (z1 - z0) / n), max(0, y - .5), y + Y0 / (n + 1), 'stap', 'stap', ('+z',))
    else: q.q([(cx - w_, 0, z1), (cx + w_, 0, z1), (cx + w_, Y0, z0), (cx - w_, Y0, z0)], 'stap')
for q in (b, l):
    d = q is b; t = (lambda a: a) if d else (lambda a: None)
    # ---- терасата и корпусът
    kutia(q, (-62.0, 62.0, -74.0, 12.0), 0, Y0, 'rust', 'ploch'); pokriv(q, (-62.0, 62.0, -2.0, 12.0), Y0 + .01, 'ploch', t(14))
    for sd in ALL: stena(q, r, sd, Y0, YC, 'krilo', 4, 1, 6.0, YC - Y0, sluch=False)
    pr(q, r, .25, 20.6, .25, YC, 'friz', t(12)); korniz(q, r, YC, YC + 1.6, 1.1, 'korniz', 'kap', 12 if d else 60, o=.25)
    pr(q, r, -.2, YC + 1.6, -.2, YC + 3.0, 'balust', t(10)); d and pr(q, r, -.8, YC + 1.4, -.8, YC + 3.0, 'balust', None, obr=True); pokriv(q, r, YC + 1.6, 'pokriv', t(20))
    # читалнята отзад
    rz = (-40.0, 40.0, -66.0, -38.0); [stena(q, rz, sd, YC + 1.6, YC + 9.4, 'zala', 8, 1, 3.9, 7.8, sluch=False) for sd in ALL]; korniz(q, rz, YC + 9.4, YC + 10.4, .6, 'korniz', 'kap', t(12) or 80); pokriv(q, rz, YC + 10.4, 'pokriv')
    d and [pokriv(q, (x - 6, x + 6, -60.0, -44.0), YC + 10.45, 'oberl') for x in (-24.0, 0.0, 24.0)]
    # ---- централният портик
    rp = (-19.5, 19.5, -1.0, 2.0); ots = [(9.5 + 10 * k, 3.0, 11.6, Y0) for k in range(3)]
    arkada(q, rp, '+z', Y0, YC, ots, 'zid', 13, 10 if d else 4, 1.4, 'svod', 'vrata')
    for sd in ('+x', '-x'): prosto(q, rp, Y0, YC, 'zid', (sd,))
    for k in range(3): d and arhivolt(q, rp, '+z', 9.5 + 10 * k, 11.6, 3.0, 3.6, .3, 10, 'kap')
    XK = (-17.0, -15.0, -5.0, 5.0, 15.0, 17.0)
    for x in XK:
        if d: kutia(q, R_(1.0, 1.0, x, 5.2), Y0, Y0 + 1.2, 'kap', 'kap'); kolona(q, (x, 5.2), Y0 + 1.2, 18.4, .74, 12, abak=1.35, hk=1.4)
        else: prosto(q, R_(.7, .7, x, 5.2), Y0, 18.4, 'kolona')
    e = (-19.5, 19.5, -1.0, 6.4); kutia(q, e, 18.4, 20.6, 'friz', 'pokriv', ('+x', '-x', '+z'), dolu='kap'); korniz(q, e, 20.6, YC, 1.0, 'korniz', 'kap', t(10) or 60, ('+x', '-x', '+z')); pokriv(q, (-20.5, 20.5, -1.0, 7.4), YC + .05, 'pokriv')
    ra = (-18.0, 18.0, -1.0, 1.8); kutia(q, ra, YC, YC + 5.6, 'atika', 'pokriv', ('+x', '-x', '+z')); korniz(q, ra, YC + 5.6, YC + 6.4, .5, 'korniz', 'kap', None, ('+x', '-x', '+z')); pokriv(q, (-18.5, 18.5, -1.0, 2.3), YC + 6.45, 'pokriv')
    for x in XK:
        kutia(q, R_(.7, .7, x, 5.0), YC, YC + 1.2, 'kap', 'kap'); figura(q, (x, 5.0), YC + 1.2, 3.6, 'statuya', 8 if d else 4, ryka=(.08, .25) if x in (-5.0, 5.0) else None)
    # ---- крайните павилиони
    for sg in (-1, 1):
        S = lambda a, c: tuple(sorted((sg * a, sg * c))); rv = (*S(47.5, 60.5), -1.0, 2.5)
        prosto(q, rv, Y0, Y0 + 21, 'pavil', ('+z',)); prosto(q, rv, Y0, Y0 + 21, 'zid', ('+x', '-x')); ev = (*S(47.5, 60.5), -1.0, 4.3)
        kutia(q, ev, Y0 + 18.6, Y0 + 20.4, 'friz', 'pokriv', ('+x', '-x', '+z'), dolu='kap'); korniz(q, ev, Y0 + 20.4, Y0 + 21.6, .8, 'korniz', 'kap', t(10) or 60, ('+x', '-x', '+z'))
        pr(q, (*S(47.5, 60.5), -1.0, 4.3), -.2, Y0 + 21.6, -.2, Y0 + 23.0, 'balust', t(10), ('+x', '-x', '+z')); pokriv(q, ev, Y0 + 21.6, 'pokriv')
        for x in (49.4, 50.9, 57.1, 58.6):
            if d: kutia(q, R_(.75, .75, sg * x, 3.4), Y0, Y0 + 5.8, 'rust', 'kap'); kolona(q, (sg * x, 3.4), Y0 + 5.8, Y0 + 18.6, .52, 10, abak=1.3, hk=1.0)
            else: prosto(q, R_(.55, .55, sg * x, 3.4), Y0, Y0 + 18.6, 'kolona')
        # фонтанът в ниша пред крилото
        fx = sg * 34.0; kutia(q, R_(3.6, .7, fx, .5), Y0, Y0 + 9.0, 'nisha', 'kap', ('+z', '+x', '-x')); konus(q, 3.2, Y0, 3.2, Y0 + .8, 16 if d else 8, 'kap', 0, 4, (fx, 4.0)); konus(q, 3.2, Y0 + .8, 2.8, Y0 + .8, 16 if d else 8, 'kap', 0, 4, (fx, 4.0)); konus(q, 2.8, Y0 + .6, 0, Y0 + .6, 16 if d else 8, 'voda', 0, 1, (fx, 4.0))
        kutia(q, R_(.9, .9, fx, 2.2), Y0, Y0 + 2.2, 'kap', 'kap'); figura(q, (fx, 2.2), Y0 + 2.2, 3.0, 'statuya', 8 if d else 4, sed=True)
        d and [konus(q, .12, Y0 + .6, 0, Y0 + 2.2, 4, 'voda', 0, 1, (fx + sg * a_, 4.6)) for a_ in (-1.4, 1.4)]
        # постаментите на лъвовете и бузите на стълбите
        kutia(q, (*S(18.3, 20.7), 13.0, 19.4), 0, 2.0, 'rust', 'kap'); d and kutia(q, (*S(18.0, 21.0), 12.8, 19.6), 0, .4, 'kap', 'kap')
        kutia(q, (*S(16.0, 17.4), 12.0, 20.0), 0, 1.1, 'rust', 'kap'); kutia(q, (*S(16.0, 17.4), 12.0, 16.0), 1.1, Y0 + .4, 'rust', 'kap')
        d and pr(q, (*S(21.5, 61.5), 11.4, 12.0), 0, Y0, 0, Y0 + 1.0, 'balust', 10, ('+z',))
    pas_stap(q, 0.0, 16.0, 12.0, 20.0, 10)
    # ---- земята
    rz = (-66.0, 66.0, -78.0, 38.0); prosto(q, rz, -.4, .02, 'kap'); pokriv(q, (-66.0, 66.0, -78.0, 30.0), .02, 'trotoar', t(7)); pokriv(q, (-66.0, 66.0, 30.0, 38.0), .03, 'asfalt', t(8))
lav(b, LAV[0], -19.5, 2.0, 15.8); lav(b, LAV[0], 19.5, 2.0, 15.8); lav(l, LAV[1], -19.5, 2.0, 15.8); lav(l, LAV[1], 19.5, 2.0, 15.8)
for x in (-58.0, -46.0, -34.0, 34.0, 46.0, 58.0): dyrvo(b, x, 27.0, 10.0 + random.uniform(-1, 1), .02)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((95, 55, 140), (0, 12, 0), 30, 1400, 900), 'lice': ((0, 3, 62), (0, 14, 0), 30, 1400, 900), 'lav': ((-10, 4.5, 27), (-19.5, 3.2, 15.8), 30, 1000, 800), 'otgore': ((-120, 120, -120), (0, 10, -20), 30, 1400, 900), 'portik': ((24, 10, 40), (0, 14, 3), 30, 1000, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
