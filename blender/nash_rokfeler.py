# НАШИЯТ 30 РОКФЕЛЕР ПЛАЗА (11.12.2026) вместо Meshy assets/heavy/lm/rockefeller2.glb: 259 м, 66 ет., тънка плоча по X с отстъпи в двата края и по дългите страни.
# Вход към +X (площадът). Без надписи.  blender -b --factory-startup --python nash_rokfeler.py -- [--render]
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uni_geo as U
from uni_geo import *
U.nachalo('rokfeler', seed=30); b, l = B(), B(); BAY, FH = 2.85, 3.75
def telo(r, y0, y1, sides=ALL, cell='fas', bays=12, fl=24, kr=True, pil=True):
    for sd in sides:
        for q in (b, l): stena(q, r, sd, y0, y1, cell, bays, fl, BAY, FH)
        L = strana(r, sd)[3]; n = max(1, round(L / BAY)); bw = L / n
        if pil:
            for k in range(n + 1): hi = 2.2 if k % 2 == 0 else 1.2; rebro(b, r, sd, max(0, k * bw - 0.5), min(L, k * bw + 0.5), y0, y1 + hi, 0.42, 'pil', 'kamak')
        if kr: stena(b, r, sd, y1 - 3.2, y1, 'vrah', 12, 1, BAY, 3.2, off=0.12, sluch=False)
    for q in (b, l): pokriv(q, r, y1, 'pokriv')
    bord(b, r, y1, 1.1, 'kamak')
RX = lambda x0, x1, hz, cz=0.0: (x0, x1, cz - hz, cz + hz)
# ---- ниската част
def niska(r, y1, zel=False):
    for sd in ALL:
        for q in (b, l): stena(q, r, sd, 0, 14, 'baza', 4, 1, 5.7, 14)
        if y1 > 14.5:
            for q in (b, l): stena(q, r, sd, 14, y1, 'niska', 6, 12, BAY, FH)
            L = strana(r, sd)[3]; n = round(L / BAY); [rebro(b, r, sd, max(0, k * L / n - 0.5), min(L, k * L / n + 0.5), 14, y1 + 1.1, 0.35, 'pil', 'kamak') for k in range(0, n + 1)]
    for q in (b, l): pokriv(q, r, y1, 'terasa')
    bord(b, r, y1, 1.2, 'kamak')
niska(RX(-63, -26, 25.5), 40); niska(RX(-26, 46, 21.5), 33.0); niska(RX(46, 60, 19.0), 24)
for x0, x1, z, y in ((-30 + 8, 42, 18.6, 33), (48, 58, 14.5, 24), (48, 58, -14.5, 24), (-22, 42, -18.6, 33)):     # градините по покрива
    n = 3 if x1 - x0 > 20 else 1
    for i in range(n): a, c = x0 + (x1 - x0) * i / n + 1, x0 + (x1 - x0) * (i + 1) / n - 1; kutia(b, RX(a, c, 1.5, z), y, y + 0.8, 'kamak', 'gradina')
# ---- кулата: по-високото е по-тясно; страничните ризалити също се отдръпват
for x0, x1, hz, y1 in ((-51.3, 51.3, 13.2, 118), (-45.6, 47.0, 14.6, 158), (-42.0, 42.6, 12.2, 196), (-37.0, 38.0, 13.6, 222), (-32.5, 33.5, 11.4, 243)): telo(RX(x0, x1, hz), 33 if y1 < 200 else 60, y1)
telo(RX(-24.2, 25.7, 12.8), 120, 254.5)
for x0, x1, hz, y1 in ((-34.2, -17.1, 17.1, 106), (-11.4, 14.2, 18.5, 136), (20.0, 37.1, 17.1, 92), (-14.2, 17.1, 15.4, 212)): telo(RX(x0, x1, hz), 33, y1, sides=('+z', '-z', '+x', '-x'))
# ---- покривът: наблюдателната площадка със стъклени парапети, машинно
for q in (b, l): kutia(q, RX(-15, 16, 8.2), 254.5, 259.5, 'pano', 'terasa')
bord(b, RX(-15, 16, 8.2), 259.5, 1.6, 'stuklo', 0.15, 0.1); bord(b, RX(-24.2, 25.7, 12.8), 255.6, 1.5, 'stuklo', 0.15, -0.6)
kutia(b, RX(-6, 5, 4.2), 259.5, 263.2, 'metal', 'pokriv'); kutia(b, RX(9, 13, 3), 259.5, 261.8, 'metal', 'pokriv')
for x, z, h in ((-13, 5, 9), (-12, -5, 7), (14.5, -5, 11), (7, 0, 8), (-3, 3, 12), (2, -2, 9)): konus(b, 0.18, 259.5, 0.05, 259.5 + h + 3, 4, 'metal', c=(x, z))
kutia(b, R_(0.35, 0.35, -3, 3), 274.3, 275.0, 'avia', 'avia')
# ---- порталът към площада (+X) и козирки по дългите страни
r = RX(-60, 60, 19.0); L = 38.0; rebro(b, r, '+x', L / 2 - 9, L / 2 + 9, 0, 25.5, 1.3, 'kamak', 'kamak', 'portal')
for q in (l,): q.q([P(r, '+x', L / 2 - 9, 0, 0.2), P(r, '+x', L / 2 + 9, 0, 0.2), P(r, '+x', L / 2 + 9, 23.9, 0.2), P(r, '+x', L / 2 - 9, 23.9, 0.2)], 'portal')
for x in (-12, 22):
    for s in (1, -1): kutia(b, (x - 5, x + 5, *sorted((s * 21.5, s * 24.6))), 4.9, 5.7, 'metal', 'pokriv', dolu='metal')
for x, z, hx, hz, y, h in ((-50, 18, 6, 3, 40, 3.5), (-54, -17, 4, 4, 40, 3), (-38, -19, 5, 3, 40, 2.8), (-40, 18.5, 3.5, 3.5, 40, 4.5)): kutia(b, R_(hx, hz, x, z), y, y + h, 'metal', 'pokriv')
o0, o1 = kraj(b, l)
if '--render' in ARGV:
    V = {'cyala': ((330, 190, 330), (0, 126, 0), 46, 700, 1300), 'cyala2': ((-330, 240, 300), (0, 122, 0), 46, 700, 1300), 'korona': ((95, 285, 95), (0, 236, 0), 36, 900, 1300), 'ploshtad': ((165, 8, 34), (30, 108, 0), 24, 900, 1300), 'sreda': ((110, 75, 120), (10, 55, 0), 34, 900, 1300), 'vhod': ((106, 14, 26), (58, 14, 0), 34, 900, 1300)}
    snimki(o0, o1, V, ['cyala', 'korona'], ('rockefeller2', 259 / 1.9, 0.95 * 259 / 1.9, ['cyala']), sila=1.2)
