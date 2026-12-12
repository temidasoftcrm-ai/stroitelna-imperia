# НАШИЯТ ГОЛДЪН ГЕЙТ (11.12.2026) вместо assets/heavy/lm/goldengate.glb: висящ мост по Z, кулите 227 м на z = ±400, платното на 67 м, главните кабели, окачвачите, анкерите и бреговете в краищата; водата на y = 0.
#   ./uni.sh goldengate
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo4 import *
U.nachalo('goldengate', seed=1937, grub=.6); b, l = B(), B()
ZT, ZE, YD, YT, XC = 400, 640, 67.0, 227.0, 17.0
cx = lambda z: 13.0 + (XC - 13.0) * min(1, abs(z) / ZT) if abs(z) <= ZT else XC; YK = YT - 4
def cy(z):      # височина на кабела
    a = abs(z)
    if a <= ZT: return YD + 6 + (YK - YD - 6) * (a / ZT) ** 2
    t = (a - ZT) / (ZE - ZT); return YK + (YD + 9 - YK) * t - 14 * t * (1 - t)
for q in (b, l):
    d = q is b; S = 32 if d else 160
    for z0 in range(-ZE, ZE, S):
        z1 = z0 + S; r = (-12.6, 12.6, z0, z1)
        q.q([(-12.6, YD - 7.6, z1), (-12.6, YD - 7.6, z0), (-12.6, YD, z0), (-12.6, YD, z1)], 'resetka'); q.q([(12.6, YD - 7.6, z0), (12.6, YD - 7.6, z1), (12.6, YD, z1), (12.6, YD, z0)], 'resetka')
        q.q([(-12.6, YD - 7.6, z0), (12.6, YD - 7.6, z0), (12.6, YD - 7.6, z1), (-12.6, YD - 7.6, z1)], 'dyno'); q.q([(-12.6, YD + .6, z1), (12.6, YD + .6, z1), (12.6, YD + .6, z0), (-12.6, YD + .6, z0)], 'pat')
        if d:
            for x, s in ((-12.6, -1), (12.6, 1)): q.q([(x, YD + .6, z1 if s < 0 else z0), (x, YD + .6, z0 if s < 0 else z1), (x, YD + 1.8, z0 if s < 0 else z1), (x, YD + 1.8, z1 if s < 0 else z0)], 'parapet')
    # кулите
    for zc in (-ZT, ZT):
        for sx in (-1, 1):
            xs = sx * XC; sek = [(0, 62, 4.4, 10.5), (62, 110, 4, 9), (110, 150, 3.6, 8), (150, 190, 3.3, 7), (190, YT, 3, 6.2)]
            for y0, y1, hx, hz in (sek if d else [(0, YT, 3.8, 8)]): kutia(q, (xs - hx, xs + hx, zc - hz, zc + hz), y0, y1, 'kula', 'kula_s')
            if d: kutia(q, (xs - 2.2, xs + 2.2, zc - 4.5, zc + 4.5), YT, YT + 3.5, 'kula_s', 'kula_s'); konus(q, .8, YT + 3.5, .8, YT + 5, 5, 'avia', 0, 1, (xs, zc))
        for y0, y1 in ((62, 67), (98, 106), (136, 142), (172, 178), (208, 214), (YT - 6, YT)) if d else ((136, 142), (YT - 6, YT)): kutia(q, (-XC + 4, XC - 4, zc - 4, zc + 4), y0, y1, 'rigel', 'kula_s')
        kutia(q, (-28, 28, zc - 22, zc + 22), -2, 8, 'beton', 'beton') if d else kutia(q, (-28, 28, zc - 22, zc + 22), -2, 8, 'beton', 'beton')
    # кабелите
    Z = [z for z in range(-ZE, ZE + 1, 20 if d else 80)]; Z = sorted(set(Z + [-ZT, ZT]))
    for sx in (-1, 1): trba(q, [(sx * cx(z), cy(z), z) for z in Z], .7, 6 if d else 4, 'kabel', kap=False, up=(1, 0, 0))
    if d:
        for z in range(-ZE + 15, ZE, 15):
            if abs(abs(z) - ZT) < 8: continue
            for sx in (-1, 1): x = sx * cx(z); y1 = cy(z) - .5; greda(q, (x, YD + .6, z), (x, y1, z), .18, 'kabel', h=.18)
    # анкери и брегове
    for s in (-1, 1):
        kutia(q, (-24, 24, *sorted((s * (ZE - 20), s * (ZE + 30)))), -2, YD + 12, 'beton', 'beton')
        kutia(q, (-90, 90, *sorted((s * (ZE - 40), s * (ZE + 120)))), -2, 30, 'skala', 'treva')
        kutia(q, (-14, 14, *sorted((s * (ZE + 30), s * (ZE + 120)))), 30, YD + .6, 'beton', 'pat')
    pokriv(q, (-140, 140, -ZE - 120, ZE + 120), 0, 'voda', 120 if d else None)
if True:
    for z in range(-ZE + 40, ZE, 80):
        for sx in (-1, 1): konus(b, .35, YD + 1.8, .35, YD + 2.6, 4, 'lampa', 0, 1, (sx * 13.2, z))
o0, o1 = kraj(b, l, 40)
if '--render' in ARGV:
    V = {'cyala': ((700, 260, 720), (0, 100, 0), 30, 1400, 800), 'kula': ((90, 150, 520), (0, 150, 400), 30, 900, 1300), 'pat': ((0, 76, 300), (0, 80, 0), 36, 1200, 900), 'otdolu': ((60, 8, 200), (0, 90, 400), 32, 1000, 1000), 'kray': ((260, 120, 900), (0, 70, 560), 32, 1200, 900)}
    snimki(o0, o1, V, ['cyala', 'kula'], ('goldengate', 1.0, 0, ['cyala']), sila=1.3)
