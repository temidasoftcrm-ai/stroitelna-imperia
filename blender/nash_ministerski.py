# НАШИЯТ МИНИСТЕРСКИ СЪВЕТ (12.12.2026, София, Ларгото — източното крило): неокласика от 50-те, светъл варовик; фасада 110 м към +Z, 26 м, ъглови ризалити 28 м,
#   централен обем 34 м с колонада от 8 колони в голям ордер над рустиран партер с три портала, атика с релефи (без надписи и знамена).
#   ./uni.sh ministerski
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('ministerski', seed=1956, grub=.8); b, l = B(), B()
X, Z, H, HE, HC, E = 55.0, 20.0, 26.0, 28.0, 34.0, 9.0      # полудължина, полудълбочина, корпус, ризалити, център, ширина на ризалита
def venec(q, r, y, o=.9, sides=ALL):      # корниз: наклон, лице, горна плоча навътре
    pr(q, r, 0, y, o, y + .8, 'kap', None, sides); pr(q, r, o, y + .8, o, y + 1.4, 'kap', None, sides); pr(q, r, o, y + 1.4, 0, y + 1.4, 'kap', None, sides)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    # корпусът
    r = (-X, X, -Z, Z)
    for a0, a1 in ((E, X - 16), (X + 16, 2 * X - E)): stena(q, r, '+z', 0, H, 'fas', 4, 1, 7.6, H, sluch=False, a0=a0, a1=a1)
    for sd in ('+x', '-x', '-z'): stena(q, r, sd, 0, H, 'fas', 4, 1, 7.6, H, sluch=False)
    venec(q, r, H); pokriv(q, r, H + 1.4, 'pokriv', F(22, None))
    if d:
        pr(q, r, 0, 7.2, .35, 7.6, 'kap', None, ('+x', '-x', '-z'))
        for x0, x1 in ((-X + E, -16.0), (16.0, X - E)): pr(q, (x0, x1, -Z, Z), 0, 7.2, .35, 7.6, 'kap', None, ('+z',))
    # ъгловите ризалити
    for s in (-1, 1):
        re = (-X - .6, -X + E, Z - 6, Z + 1.5) if s < 0 else (X - E, X + .6, Z - 6, Z + 1.5)
        stena(q, re, '+z', 0, HE, 'ugal', 1, 1, E + .6, HE, sluch=False); [stena(q, re, sd, 0, HE, 'glad', 2, 1, 4, 8, sluch=False) for sd in ('+x', '-x', '-z')]
        venec(q, re, HE, .7); pokriv(q, re, HE + 1.4, 'pokriv')
        d and pr(q, re, 0, 7.2, .35, 7.6, 'kap', None, ('+z', '+x', '-x'))
    # централният обем
    rc = (-16.0, 16.0, -8.0, Z + 4)
    stena(q, rc, '+x', 0, HC, 'glad', 2, 1, 4, 8, sluch=False, a1=4.0); stena(q, rc, '+x', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False, a0=4.0)
    stena(q, rc, '-x', 0, HC, 'glad', 2, 1, 4, 8, sluch=False, a0=Z + 4 + 8 - 4.0); stena(q, rc, '-x', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False, a1=Z + 4 + 8 - 4.0)
    stena(q, rc, '-z', H + 1.4, HC, 'glad', 2, 1, 4, 8, sluch=False)
    venec(q, rc, HC, .8); pokriv(q, rc, HC + 1.4, 'pokriv', F(16, None))
    if d:
        stena(b, rc, '+z', 0, 7, 'parter', 1, 1, 32, 7, sluch=False); stena(b, rc, '+z', 31, HC, 'atika', 1, 1, 32, 3, sluch=False)
        stena(b, (-16.0, 16.0, Z - 8, Z + 1), '+z', 7, 29, 'centar', 1, 1, 32, 22, sluch=False); pokriv(b, (-16.0, 16.0, Z + 1, Z + 4), 7, 'plocha')
        prosto(b, (-16.5, -16.0, Z + 1, Z + 4), 7, 29, 'kap', ('+x',)); prosto(b, (16.0, 16.5, Z + 1, Z + 4), 7, 29, 'kap', ('-x',))
        for k in range(8): kolona(b, (-14.0 + 4 * k, Z + 2.6), 7, 29, .8, 10, 'kolona', 'kap')
        kutia(b, (-16.3, 16.3, Z + 1, Z + 4.4), 29, 31, 'kap', 'kap', ('+z', '+x', '-x'), dolu='kap')
        pr(b, (-16.0, 16.0, -8, Z + 4), 0, 6.6, .4, 7.0, 'kap', None, ('+z',))
        kutia(b, (-12.0, 12.0, Z + 4, Z + 6.4), 0, .35, 'plocha', 'plocha', ('+z', '+x', '-x')); kutia(b, (-12.0, 12.0, Z + 4, Z + 5.2), .35, .7, 'plocha', 'plocha', ('+z', '+x', '-x'))
    else: stena(l, rc, '+z', 0, HC, 'kolonada', 1, 1, 32, HC, sluch=False)
    # площадът
    rp = (-85.0, 85.0, -45.0, 80.0); prosto(q, rp, -.4, .02, 'kaldaram'); pokriv(q, rp, .02, 'kaldaram', F(10, 42)); pokriv(q, (-40.0, 40.0, Z + 4, Z + 18), .05, 'plocha', F(8, None))
    if d:
        for x in range(-75, 76, 25): konus(b, .14, 0, .1, 5, 4, 'kap', 0, 1, (x, Z + 22)); kupol(b, (x, Z + 22), .4, 5, .8, 5, 'fener', 1, SFERA[::2])
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((55, 38, 175), (0, 14, 10), 32, 1400, 800), 'centar': ((16, 10, 68), (0, 19, 22), 30, 1200, 800), 'otgore': ((-140, 130, -150), (0, 8, 0), 30, 1400, 800), 'dalech': ((180, 230, 300), (0, 0, 0), 32, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'centar', 'dalech'], None, sila=1.1)
