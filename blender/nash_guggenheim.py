# НАШИЯТ ГУГЕНХАЙМ (12.12.2026, Ню Йорк, част 9): бялата спирала (обърнат зикурат — всяка лента по-широка и наклонена навън), стъклените процепи между лентите,
#   светлинникът с ребра отгоре; отдясно малката ротонда, отдолу дългата хоризонтална лента над стъкления партер, отзад ниският правоъгълен блок и по-високата кула.
#   Лице към +Z (Пето авеню). Ротондата ~28 м (светлинникът до ~30,5 м). Без надписи/лого.   ./uni.sh guggenheim
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('guggenheim', seed=1959, grub=.85); b, l = B(), B(); PI = math.pi
def seg(q, c, r0, y0, r1, y1, n, cell, reps=1): vyrt(q, c, [(r0, y0), (r1, y1)], n, cell, reps)
def stadion(x0, x1, z0, z1, n=10):
    """Контур с полукръгли краища (по X), подреден като rect()."""
    R = (z1 - z0) / 2; zc = (z0 + z1) / 2; p = [(x1 - R + R * math.cos(-PI / 2 + PI * k / n), zc + R * math.sin(-PI / 2 + PI * k / n)) for k in range(n + 1)] + [(x0 + R + R * math.cos(PI / 2 + PI * k / n), zc + R * math.sin(PI / 2 + PI * k / n)) for k in range(n + 1)]
    return sam_orient(p)
CR = (-11.0, -8.0); CM = (15.0, -6.0); YL = 7.6      # центровете на ротондите, горе на дългата лента
for q in (b, l):
    d = q is b; n = 96 if d else 24; nm = 48 if d else 16
    # ---- голямата ротонда: профил отдолу нагоре, отвън навътре
    seg(q, CR, 12.0, 0, 12.0, 3.8, n // 2, 'staklo', 8 if d else 4); seg(q, CR, 12.0, 3.8, 12.0, YL, n // 2, 'pas', 4)
    seg(q, CR, 12.0, YL, 14.4, YL, n, 'sofit', 6)
    for i in range(4):
        yb = YL + 5.2 * i; yt = yb + 3.9; rb = 14.4 + 1.2 * i; rt = rb + .9; rw = rt - 1.3
        seg(q, CR, rb, yb, rt, yt, n, 'pas', 6)
        if i < 3: seg(q, CR, rt, yt, rw, yt, n, 'kap', 6); seg(q, CR, rw, yt, rw, yt + 1.3, n, 'strip', 4); seg(q, CR, rw, yt + 1.3, rb + 1.2, yt + 1.3, n, 'sofit', 6)
    yt = YL + 5.2 * 3 + 3.9; rt = 14.4 + 3.6 + .9
    seg(q, CR, rt, yt, rt - .5, yt, n, 'kap', 6); seg(q, CR, rt - .5, yt, rt - .5, yt - .6, n, 'kap', 6); seg(q, CR, rt - .5, yt - .6, 9.8, yt - .6, n, 'pokriv', 12)
    seg(q, CR, 9.8, yt - .6, 9.8, yt + .3, nm, 'kap', 4); seg(q, CR, 9.8, yt + .3, 9.4, yt + .3, nm, 'kap', 4)
    prof = [(9.4, yt + .3), (9.0, yt + 1.2), (7.9, yt + 2.1), (6.1, yt + 2.8), (3.6, yt + 3.25), (0, yt + 3.4)]; vyrt(q, CR, prof if d else prof[::2] + [prof[-1]], nm, 'kupol', 3)
    # ---- малката ротонда
    seg(q, CM, 8.0, 0, 8.0, 3.8, nm // 2, 'staklo', 6 if d else 3); seg(q, CM, 8.0, 3.8, 8.0, YL, nm // 2, 'pas', 2)
    seg(q, CM, 8.0, YL, 9.0, YL, nm, 'sofit', 3); seg(q, CM, 9.0, YL, 9.5, 11.2, nm, 'mon', 2); seg(q, CM, 9.5, 11.2, 8.4, 11.2, nm, 'kap', 3); seg(q, CM, 8.4, 11.2, 8.4, 12.4, nm, 'strip', 2)
    seg(q, CM, 8.4, 12.4, 9.4, 12.4, nm, 'sofit', 3); seg(q, CM, 9.4, 12.4, 9.9, 15.6, nm, 'pas', 3); seg(q, CM, 9.9, 15.6, 9.4, 15.6, nm, 'kap', 3); seg(q, CM, 9.4, 15.6, 5.2, 15.6, nm, 'pokriv', 6)
    seg(q, CM, 5.2, 15.6, 5.2, 16.1, nm // 2, 'kap', 2); vyrt(q, CM, [(5.0, 16.1), (4.2, 16.8), (2.4, 17.3), (0, 17.45)] if d else [(5.0, 16.1), (2.4, 17.3), (0, 17.45)], nm // 2, 'kupol', 2)
    # ---- дългата лента над стъкления партер
    LB = stadion(-27.0, 27.5, -6.0, 8.0, 10 if d else 4); loft(q, lambda y: LB, [3.8, YL], 'lenta', YL - 3.8, kapak='pokriv', W=30, dolu='sofit')
    GL = stadion(-24.0, 25.0, -4.0, 5.2, 8 if d else 3); loft(q, lambda y: GL, [0, 3.8], 'staklo', 3.8, W=8)
    if d: q.q([(-6, 0, 5.3), (6, 0, 5.3), (6, 3.2, 5.3), (-6, 3.2, 5.3)], 'vrata')
    # ---- отзад: ниският правоъгълен блок и кулата
    r = (3.0, 30.0, -30.0, -12.0); [stena(q, r, sd, 0, 13.0, 'blok', 1, 1, 24, 13.0, sluch=False) for sd in ALL]; pokriv(q, r, 13.0, 'pokriv'); d and bord(q, r, 13.0, .9, 'kap', .4)
    r = (2.0, 28.0, -42.0, -30.0); [stena(q, r, sd, 0, 36.0, 'kula' if sd in ('+z', '-x') else 'kula_str', 1, 1, 24, 36.0, sluch=False) for sd in ALL]; pokriv(q, r, 36.0, 'pokriv'); bord(q, r, 36.0, 1.2, 'kap', .5)
    d and kutia(q, (10.0, 20.0, -40.0, -33.0), 36.0, 39.0, 'kula_str', 'pokriv')
    # ---- земята: тротоарът по Пето авеню, платното
    rz = (-38.0, 38.0, -46.0, 24.0); prosto(q, rz, -.4, .02, 'kap'); pokriv(q, (-38.0, 38.0, -46.0, 16.0), .02, 'trotoar', 6 if d else None); pokriv(q, (-38.0, 38.0, 16.0, 24.0), .03, 'asfalt', 8 if d else None)
for x in (-34.0, -21.0, 21.5, 34.0): dyrvo(b, x, 13.6, 9.5 + random.uniform(-.8, .8), .02)
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((62, 38, 98), (-2, 13, -10), 32, 1200, 1000), 'lice': ((6, 1.7, 46), (-8, 17, -8), 24, 1000, 1100), 'otgore': ((-80, 95, 70), (0, 10, -10), 32, 1200, 1000), 'otzad': ((70, 50, -110), (0, 14, -14), 30, 1200, 1000), 'spirala': ((-30, 30, 40), (-11, 20, -8), 30, 1000, 1000)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.2)
