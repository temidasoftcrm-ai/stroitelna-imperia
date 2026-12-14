# НАШАТА СИЙГРАМ (12.12.2026, Ню Йорк, част 10; 1958): 157 м, кулата 5 × 3 оси по 8,46 м (42,3 × 25,4 м), отдръпната ~30 м от Парк авеню,
#   тъмен бронз и бронзово стъкло, вертикални I-профили на всеки 1,41 м (геометрия на LOD0), стъклено лоби в средните оси, свободни колони отпред и отстрани,
#   технически етажи с бронзови жалузи горе; отзад „гръбнакът“ (3 оси) по цялата височина и ниският заден блок с крилата; площадът — розов гранит, зелен мрамор, два басейна.
#   Ориентация: Парк авеню (запад) → +Z.   ./uni.sh seagram
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('seagram', seed=1958, grub=.45, metal=.15); b, l = B(), B(); PI = math.pi
BAY, FH, YL, YK, H = 8.46, 3.75, 7.2, 142.2, 157.0
TX, TZ0, TZ1 = 2.5 * BAY, -3 * BAY, 0.0                   # кулата: x ±21,15, z −25,38…0
rT = (-TX, TX, TZ0, TZ1); rS = (-1.5 * BAY, 1.5 * BAY, TZ0 - BAY, TZ0)   # кула, гръбнак
rB = (-TX, TX, -51.0, TZ0); rW = [(-30.5, -TX, -51.0, TZ0), (TX, 30.5, -51.0, TZ0)]
HB, HW = YL + 10 * FH, YL + 4 * FH                         # задният блок (10 ет.) и крилата (4 ет.)
FAS = lambda q, r, sd, y0, y1, c='fas', fl=8, fh=FH, **k: stena(q, r, sd, y0, y1, c, 3, fl, BAY, fh, sluch=False, **k)
def kula(q, d):
    ZAD = ((0, BAY, 0), (4 * BAY, 5 * BAY, 1))                            # отзад: само крайните оси (средните — гръбнакът)
    for sd in ('+z', '+x', '-x'): FAS(q, rT, sd, YL, YK); FAS(q, rT, sd, YK, H, 'krona', 1, H - YK)
    for a0, a1, b0 in ZAD: FAS(q, rT, '-z', HB, YK, a0=a0, a1=a1, b0=b0); FAS(q, rT, '-z', YK, H, 'krona', 1, H - YK, a0=a0, a1=a1, b0=b0)
    for sd in ('+x', '-z', '-x'): FAS(q, rS, sd, HB, YK, b0=0); FAS(q, rS, sd, YK, H, 'krona', 1, H - YK, b0=0)
    pokriv(q, rT, H, 'krov', 12 if d else None); pokriv(q, rS, H, 'krov')
    pokriv(q, rT, YL, 'tavan', BAY if d else None, dolu=True)                # светещият таван над откритата част
    rL = (-1.5 * BAY, 1.5 * BAY, TZ0, -BAY)                                  # стъкленото лоби: средните 3 оси, 2 оси навътре
    for sd in ('+z', '+x', '-x'): stena(q, rL, sd, .6, YL, 'lobi', 3, 1, BAY, YL - .6, sluch=False)
    for a0, a1, b0 in ((0, BAY, 0), (4 * BAY, 5 * BAY, 1)): stena(q, rB, '+z', .6, YL, 'lobi', 3, 1, BAY, YL - .6, sluch=False, a0=a0, a1=a1, b0=b0)
    if d:
        bord(q, rT, H, .5, 'bronz', .3); bord(q, rS, H, .5, 'bronz', .3)
        kutia(q, R_(9.0, 5.0, 0, TZ0 + 4), H, H + 4.5, 'krona', 'krov')         # машинното на покрива (ниско, едва се вижда)
        for r, sds, y0 in ((rT, ('+z', '+x', '-x'), YL), (rS, ('+x', '-z', '-x'), HB)):    # I-профилите: на всеки модул 1,41 м
            for sd in sds:
                L = strana(r, sd)[3]; n = round(L / (BAY / 6))
                for k in range(1, n): w_, dep = (.16, .32) if k % 6 else (.3, .45); rebro(q, r, sd, L * k / n - w_, L * k / n + w_, y0, H, dep, 'bronz')
        for sd in ('+z', '+x', '-x'): L = strana(rT, sd)[3]; rebro(q, rT, sd, 0, .45, YL, H, .45, 'bronz'); rebro(q, rT, sd, L - .45, L, YL, H, .45, 'bronz')
        # колоните на кулата (бронзова обшивка) по мрежата на осите, извън лобито
        for i in range(6):
            for j in range(3):
                x, z = -TX + i * BAY, -j * BAY
                if 1 <= i <= 4 and j >= 1: continue
                kutia(q, R_(.5, .5, x + (.5 if i == 0 else -.5 if i == 5 else 0), z - (.5 if j == 0 else 0)), .6, YL, 'kolona', 'bronz')
def zadni(q, d):
    for sd in ('+x', '-x'): FAS(q, rB, sd, HW, HB)
    stena(q, rB, '-z', 0, YL, 'lobi', 3, 1, BAY, YL, sluch=False); FAS(q, rB, '-z', YL, HB)
    pokriv(q, rB, HB, 'krov'); d and bord(q, rB, HB, .5, 'bronz', .3)
    for r, s in zip(rW, ('-x', '+x')):
        for sd in (s, '-z', '+z'): stena(q, r, sd, 0, YL, 'lobi', 3, 1, BAY, YL, sluch=False); FAS(q, r, sd, YL, HW)
        pokriv(q, r, HW, 'krov'); d and bord(q, r, HW, .5, 'bronz', .3)
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c
    kula(q, d); zadni(q, d)
    # площадът: гранитен цокъл (3 стъпала, 0,6 м), розов гранит, парапети от зелен мрамор, двата басейна
    rp = (-30.5, 30.5, TZ0, 30.5); prosto(q, rp, -.4, .6, 'granit', ('+z', '+x', '-x')); pokriv(q, rp, .6, 'plaza', F(BAY, None))
    for s in (-1, 1):
        rv = (min(s * 5.5, s * 24.0), max(s * 5.5, s * 24.0), 7.0, 21.0)
        bord(q, rv, .6, .45, 'mramor', .5); pokriv(q, (rv[0] + .5, rv[1] - .5, rv[2] + .5, rv[3] - .5), .95, 'voda', F(6, None))
        d and [fontan(q, x, z, 2.2, .95, .18) for x in (s * 10, s * 14.75, s * 19.5) for z in (11.5, 16.5)]
        rm = (min(s * 26.0, s * 29.5), max(s * 26.0, s * 29.5), -1.0, 27.0); kutia(q, rm, .6, 1.2, 'mramor', 'mramor')     # ниските мраморни парапети-пейки
    # тротоар и Парк авеню, страничните тротоари с дървета
    pokriv(q, (-46.0, 46.0, 30.5, 36.0), .15, 'trotoar', F(6, None)); pokriv(q, (-46.0, 46.0, 36.0, 58.0), .02, 'asfalt', F(22, None))
    for s in (-1, 1): pokriv(q, (min(s * 30.5, s * 36.0), max(s * 30.5, s * 36.0), -51.0, 30.5), .15, 'trotoar', F(6, None))
    if d:
        for s in (-1, 1):
            for z in (-44.0, -30.0, -16.0, -2.0, 12.0, 25.0): dyrvo(q, s * 34.2, z, random.uniform(7.5, 9.0), .15)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((140, 60, 230), (0, 80, -12), 45, 800, 1300), 'osnova': ((38, 9, 74), (0, 9, 0), 26, 900, 1300), 'plosht': ((-10, 6, 58), (0, 14, -10), 24, 1400, 900),
         'varh': ((70, 150, 80), (0, 145, -12), 34, 900, 1300), 'zad': ((-150, 60, -200), (0, 70, -25), 30, 900, 1300), 'otgore': ((200, 320, 260), (0, 60, -10), 30, 1400, 900)}
    snimki(o0, o1, V, ['cyala', 'osnova'], None, sila=1.1)
