# НАШИЯТ МЕТРОПОЛИТЪН МУЗЕЙ (12.12.2026, част 9): бозарт фасадата към 5-о авеню (+Z), ~140 м. В средата (64 м) три големи арки, 4 двойки коринтски колони,
#   над всяка двойка — издаден антаблемент и недовършен каменен блок; атиката; отзад трите ниски купола на Голямата зала. Крилата с двойни пиластри и крайни павилиони,
#   широките стъпала, гранитните фонтани на площада, дърветата. Задните крила — опростени блокове със светлинници.   ./uni.sh met_muzei
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('met_muzei', seed=1902, grub=.8); b, l = B(), B(); PI = math.pi
Y0, YE = 3.6, 21.5; rc = (-32.0, 32.0, -40.0, 0.0); PX = (-22.5, -7.5, 7.5, 22.5)
for q in (b, l):
    d = q is b; t = (lambda a: a) if d else (lambda a: None)
    # ---- подиумът, задните крила
    kutia(q, (-72.0, 72.0, -114.0, 6.0), 0, Y0, 'rust', 'ploch'); d and pokriv(q, (-72.0, 72.0, -6.0, 6.0), Y0 + .01, 'ploch', 12)
    rz = (-70.0, 70.0, -112.0, -40.0); [stena(q, rz, sd, Y0, Y0 + 16, 'zad', 4, 1, 6.0, 16, sluch=False) for sd in ('+x', '-x', '-z')]; pokriv(q, rz, Y0 + 16, 'pokriv', t(20)); d and bord(q, rz, Y0 + 16, .8, 'kap', .4)
    [pokriv(q, (x - 9, x + 9, -100.0, -56.0), Y0 + 16.05, 'oberl') for x in (-46.0, 46.0)]
    # ---- крилата и крайните им павилиони
    for sg in (-1, 1):
        S = lambda a, c: tuple(sorted((sg * a, sg * c))); rw = (*S(32.0, 70.0), -60.0, -4.0)
        for sd in ('+z', '+x' if sg > 0 else '-x'): stena(q, rw, sd, Y0, Y0 + 18, 'krilo', 4, 1, 7.5, 18, sluch=False)
        korniz(q, rw, Y0 + 18, Y0 + 19.2, .8, 'korniz', 'kap', t(12) or 60); pr(q, rw, -.2, Y0 + 19.2, -.2, Y0 + 20.2, 'kap', None); pokriv(q, rw, Y0 + 19.2, 'pokriv', t(20))
        rv = (*S(61.0, 70.5), -4.0, -1.0); prosto(q, rv, Y0, Y0 + 18, 'pavil', ('+z',)); prosto(q, rv, Y0, Y0 + 18, 'zid', ('+x', '-x')); korniz(q, rv, Y0 + 18, Y0 + 19.4, .8, 'korniz', 'kap', None, ('+x', '-x', '+z')); pokriv(q, (rv[0] - .8, rv[1] + .8, rv[2], rv[3] + .8), Y0 + 19.45, 'pokriv')
        # фонтанът: гранитен басейн със струи
        fx = sg * 54.0; kutia(q, R_(7.0, 3.0, fx, 14.0), 0, .7, 'granit', 'granit'); pokriv(q, R_(6.4, 2.4, fx, 14.0), .72, 'voda')
        d and [konus(q, .14, .72, 0, 2.6, 4, 'voda', 0, 1, (fx + a_, 14.0)) for a_ in (-4.5, -1.5, 1.5, 4.5)]
        kutia(q, (*S(40.0, 42.0), 6.0, 20.0), 0, Y0 * .5, 'rust', 'kap')         # бузите на стълбите
    # ---- централната част: три арки
    ots = [(17.0 + 15 * k, 5.0, Y0 + 11.0, Y0) for k in range(3)]; arkada(q, rc, '+z', Y0, YE, ots, 'zid', 14, 12 if d else 4, 1.6, 'svod', 'vrata')
    d and [arhivolt(q, rc, '+z', 17.0 + 15 * k, Y0 + 11.0, 5.0, 5.7, .35, 12, 'kap') for k in range(3)]
    for sd in ('+x', '-x', '-z'): stena(q, rc, sd, Y0, YE, 'zid', 1, 1, 14, YE - Y0, sluch=False)
    pr(q, rc, .2, YE, .2, YE + 1.5, 'friz', t(12)); korniz(q, rc, YE + 1.5, YE + 3.1, 1.0, 'korniz', 'kap', t(12) or 64, o=.2); pokriv(q, rc, YE + 3.1, 'pokriv', t(16))
    ra = (-32.0, 32.0, -3.0, .6); kutia(q, ra, YE + 3.1, YE + 7.6, 'atika', 'pokriv', ('+x', '-x', '+z')); korniz(q, ra, YE + 7.6, YE + 8.2, .4, 'korniz', 'kap', None, ('+x', '-x', '+z')); pokriv(q, (-32.4, 32.4, -3.0, 1.0), YE + 8.25, 'pokriv')
    for px in PX:
        e = (px - 2.8, px + 2.8, 0.0, 4.8); kutia(q, e, YE, YE + 1.5, 'friz', 'pokriv', ('+x', '-x', '+z'), dolu='kap'); korniz(q, e, YE + 1.5, YE + 3.1, .8, 'korniz', 'kap', None, ('+x', '-x', '+z')); pokriv(q, (e[0] - .8, e[1] + .8, e[2], e[3] + .8), YE + 3.15, 'pokriv')
        kutia(q, (px - 2.3, px + 2.3, .8, 4.2), YE + 3.1, YE + 8.6, 'blok', 'blok', ('+x', '-x', '+z', '-z'))
        for o in (-1.35, 1.35):
            if d: kutia(q, R_(1.15, 1.15, px + o, 3.2), Y0, Y0 + 1.8, 'kap', 'kap'); kolona(q, (px + o, 3.2), Y0 + 1.8, YE, .82, 12, abak=1.35, hk=1.5)
            else: prosto(q, R_(.75, .75, px + o, 3.2), Y0, YE, 'kolona')
    # трите ниски купола на Голямата зала
    for x in (-15.0, 0.0, 15.0):
        c = (x, -20.0); konus(q, 6.0, YE + 3.1, 6.0, YE + 4.6, 16 if d else 8, 'zid', 0, 4, c); kupol(q, c, 6.2, YE + 4.6, 3.0, 16 if d else 8, 'kupol', 4, SFERA if d else SFERA[::2])
        d and (konus(q, 1.0, YE + 7.4, 1.0, YE + 8.4, 8, 'oberl', 0, 1, c), kupol(q, c, 1.2, YE + 8.4, .6, 8, 'kupol', 1, SFERA[::2]))
    # ---- стъпалата
    if d:
        for k in range(14): y = Y0 - (k + 1) * Y0 / 15; kutia(b, (-40.0, 40.0, 5.9, 6.0 + (k + 1)), max(0, y - .4), y + Y0 / 15, 'stap', 'stap', ('+z',))
    else: q.q([(-40.0, 0, 20.0), (40.0, 0, 20.0), (40.0, Y0, 6.0), (-40.0, Y0, 6.0)], 'stap')
    # ---- площадът и улицата
    rg = (-74.0, 74.0, -116.0, 38.0); prosto(q, rg, -.4, .02, 'kap'); pokriv(q, (-74.0, 74.0, -116.0, 30.0), .02, 'ploch', t(8)); pokriv(q, (-74.0, 74.0, 30.0, 38.0), .03, 'asfalt', t(8))
for sg in (-1, 1):
    for x in (44.0, 50.0, 58.0, 64.0, 70.0): dyrvo(b, sg * x, 8.8 if x > 45 else 23.0, 8.0 + random.uniform(-.6, .6), .02)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((100, 55, 150), (0, 12, -6), 30, 1400, 900), 'lice': ((0, 3, 75), (0, 15, 0), 30, 1400, 900), 'kolonada': ((30, 8, 34), (0, 16, 2), 28, 1000, 900), 'fontan': ((80, 10, 40), (54, 2, 14), 30, 1000, 800), 'otgore': ((-130, 130, -140), (0, 8, -40), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
