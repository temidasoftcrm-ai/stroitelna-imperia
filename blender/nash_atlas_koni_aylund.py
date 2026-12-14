# Атлас (RGBA, решетките с алфа) за НАШИЯ Кони Айлънд (12.12.2026, част 10): колело в ретро стил, дървено влакче, кула-парашут, дъсчена алея, плаж, павилиони.
#   САМО наши имена: TEMIDA STAR WHEEL, THE THUNDER, HAMI'S HOTDOGS, SUGAR CLOUD, POP! ARCADE, LUCKY RING TOSS, DRAKO BOP ICE CREAM, SKY DROP.
#   Нощ: крушки по колелото, влакчето и кулата, неонови табели, фенери по алеята.   python3 nash_atlas_koni_aylund.py
import math
from uni_atlas10v import *
R = dict(disk=(0, 0, 1024, 1024), resh=(1032, 0, 512, 512), bent=(1552, 0, 256, 304), kula=(1816, 0, 224, 512), relsi=(1552, 312, 256, 64), koloseg=(1552, 384, 256, 120),
         s_kolelo=(1032, 520, 512, 128), s_thunder=(1552, 520, 488, 128), s_hotdog=(1032, 656, 512, 128), s_zahar=(1552, 656, 488, 128), s_arcade=(1032, 792, 512, 128), s_igri=(1552, 792, 488, 128),
         s_sladol=(1032, 928, 512, 96), krushki=(1552, 928, 256, 32), s_kula=(1552, 968, 256, 56), fener=(1816, 928, 32, 32), byalo=(1856, 928, 64, 96), cherven=(1928, 928, 48, 48), stvol=(1984, 928, 48, 48),
         duski=(0, 1032, 256, 256), pyasak=(264, 1032, 256, 256), voda=(528, 1032, 256, 256), plocha=(792, 1032, 256, 256), fas_pav=(1056, 1032, 512, 256), fas_arcade=(1576, 1032, 464, 256),
         tenta=(0, 1296, 256, 128), parapet=(264, 1296, 512, 64), pilon=(264, 1368, 256, 56), kabina=(784, 1296, 512, 128), krov_kab=(784, 1432, 512, 32), vagon=(1304, 1296, 256, 96), sedalka=(1304, 1400, 128, 64),
         stena=(1568, 1296, 256, 256), krov=(1832, 1296, 128, 128), beton=(1832, 1432, 128, 96), obruch=(264, 1432, 64, 96),
         chadyr=(0, 1560, 256, 128), glavina=(264, 1560, 256, 128), greda=(528, 1560, 64, 256), stanc=(600, 1560, 512, 192), spasitel=(1120, 1560, 128, 128), dyrvo=(1256, 1560, 128, 128), treva=(1392, 1560, 128, 128))
A = Atlas('koni_aylund', R, seed=1927, alfa=True, fon=(120, 120, 118)); rnd = A.rnd
KR = (240, 236, 226); KR0 = KR + (0,)      # кремаво бяло (колелото, решетката на влакчето)
CV = ((255, 214, 150), (255, 120, 190), (120, 230, 255), (255, 250, 230))      # цветове на крушките нощем
def gotovo(n, d, g): A.put(n, d.convert('RGBA') if d.mode != 'RGBA' else d, g)
# ---------------- КОЛЕЛОТО: решетъчен диск с алфа (1024 px = Ø44 м, 23,3 px/м) ----------------
w, h, d, g, dd, dg, _ = A.cell('disk', KR0); C = 512; S = 512 / 22.0; P_ = lambda r, a: (C + r * S * math.cos(a), C - r * S * math.sin(a))
def kryg(r, wd, col=KR, n=180):
    pts = [P_(r, 2 * math.pi * k / n) for k in range(n + 1)]; dd.line(pts, fill=col + (255,), width=int(wd * S))
def zigzag(r0, r1, n, wd, col=KR):
    for k in range(n): a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + .5) / n; lin(dd, P_(r0, a0), P_(r1, a1), wd * S, col); lin(dd, P_(r1, a1), P_(r0, a0 + 2 * math.pi / n), wd * S, col)
kryg(21.5, .55); kryg(20.0, .38); zigzag(20.0, 21.5, 48, .18)      # външният обръч с ферма
kryg(12.6, .42); kryg(11.6, .3); zigzag(11.6, 12.6, 32, .15)      # вътрешният обръч
kryg(2.7, .5)
for k in range(16):      # спиците — звезда от два изместени реда
    a = 2 * math.pi * k / 16; lin(dd, P_(2.7, a), P_(20.0, a + .2), .34 * S, KR); lin(dd, P_(2.7, a), P_(20.0, a - .2), .34 * S, KR); lin(dd, P_(11.6, a + 2 * math.pi / 32), P_(20.0, a + 2 * math.pi / 32), .22 * S, KR)
TEAL = (92, 176, 168)
for k in range(16):      # извитите релси на люлеещите се кабини (S-образни, двойни)
    a = 2 * math.pi * (k + .5) / 16; L = [P_(12.6 + 7.4 * t, a + .26 * math.sin(math.pi * t) * (1 if k % 2 else -1)) for t in np.linspace(0, 1, 16)]
    for o in (-.45, .45): dd.line([(x + o * S * math.cos(a), y - o * S * math.sin(a)) for x, y in L], fill=TEAL + (255,), width=int(.24 * S))
# нощ: крушки по обръчите и спиците + бледо осветена решетка
def kr(p, r, c): dg.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=c)
for k in range(144): a = 2 * math.pi * k / 144; kr(P_(21.5, a), 5, CV[k % 2 * 3]); k % 2 or kr(P_(20.0, a), 4.2, CV[1])
for k in range(96): a = 2 * math.pi * k / 96; kr(P_(12.6, a), 4.2, CV[2])
for k in range(16):
    a = 2 * math.pi * k / 16
    for t in np.linspace(.08, .95, 11): r = 2.7 + 17.3 * t; kr(P_(r, a + .2 * t), 3.8, CV[(k % 4 == 0) * 1 + 3 * (k % 4 != 0)]); kr(P_(r, a - .2 * t), 3.8, CV[3 if k % 2 else 1])
al = np.asarray(d)[..., 3] > 100; G = np.asarray(g).astype(np.float32); G[al & (G.sum(2) < 30)] = (40, 34, 30); g.paste(Image.fromarray(G.astype(np.uint8))); gotovo('disk', d, g)
# ---------------- ВЛАКЧЕТО: бяла дървена решетка (6 × 6 м), рамка-„бент“ (5 × 6 м), червени релси с крушки, коловоз ----------------
w, h, d, g, dd, dg, _ = A.cell('resh', KR0); px = w / 6
for x in (0, w / 2, w): lin(dd, (x, 0), (x, h), .32 * px, KR)
for y in np.arange(0, h + 1, h / 4): lin(dd, (0, y), (w, y), .2 * px, t3(KR, .93))
for x0 in (0, w / 2):
    for y0 in (0, h / 2): lin(dd, (x0, y0), (x0 + w / 2, y0 + h / 2), .16 * px, t3(KR, .97)); lin(dd, (x0 + w / 2, y0), (x0, y0 + h / 2), .16 * px, t3(KR, .9))
a = np.asarray(d).astype(np.float32); a[..., :3] *= (.9 + .1 * rnd.random((h, w, 1))); d = Image.fromarray(a.astype(np.uint8)); gotovo('resh', d, g)
w, h, d, g, dd, dg, _ = A.cell('bent', KR0); px = w / 5
for x in (.3 * px, w - .3 * px): lin(dd, (x, 0), (x, h), .36 * px, KR)
lin(dd, (0, 3), (w, 3), .3 * px, KR); lin(dd, (0, h / 2), (w, h / 2), .2 * px, t3(KR, .92)); lin(dd, (0, 0), (w, h / 2), .16 * px, t3(KR, .95)); lin(dd, (w, h / 2), (0, h), .16 * px, t3(KR, .95)); lin(dd, (w / 2, 0), (w / 2, h), .2 * px, t3(KR, .9)); gotovo('bent', d, g)
w, h, d, g, dd, dg, _ = A.cell('relsi', (186, 34, 32)); dd.rectangle((0, 0, w, 9), fill=(246, 242, 232, 255)); dd.rectangle((0, h - 7, w, h), fill=(120, 24, 22, 255))
for x in range(0, w, 26): dd.line((x, 10, x, h - 8), fill=(160, 28, 26, 255), width=3); dd.ellipse((x + 9, 24, x + 17, 32), fill=(255, 236, 190, 255)); dg.ellipse((x + 7, 22, x + 19, 34), fill=CV[0] if x % 52 else CV[1])
gotovo('relsi', d, g)
w, h, d, g, dd, dg, _ = A.cell('koloseg', (96, 74, 54)); A.shum(d, np.array((104, 80, 58)), 8, 256, 6, 3, 1); dd = ImageDraw.Draw(d)
for x in range(0, w, 14): dd.rectangle((x, 6, x + 8, h - 6), fill=(70, 52, 38, 255))
for y in (30, h - 30): dd.rectangle((0, y - 4, w, y + 4), fill=(186, 188, 192, 255)); dd.line((0, y - 4, w, y - 4), fill=(236, 238, 240, 255), width=2)
dd.rectangle((0, h / 2 - 3, w, h / 2 + 3), fill=(60, 60, 64, 255)); [dd.rectangle((0, y, w, y + 5), fill=(186, 34, 32, 255)) for y in (0, h - 5)]; gotovo('koloseg', d, g)
# ---------------- КУЛАТА-ПАРАШУТ: червена стоманена решетка (лице × 10 м) ----------------
RD = (196, 42, 38); w, h, d, g, dd, dg, _ = A.cell('kula', RD + (0,)); px = h / 10
for x in (7, w - 7): lin(dd, (x, 0), (x, h), 14, RD)
for y in np.arange(0, h + 1, h / 4): lin(dd, (0, y), (w, y), 8, t3(RD, .9))
for y in np.arange(0, h, h / 4): lin(dd, (0, y), (w, y + h / 4), 6, t3(RD, 1.05)); lin(dd, (w, y), (0, y + h / 4), 6, t3(RD, .85))
al = np.asarray(d)[..., 3] > 100; G = np.asarray(g).copy(); G[al] = (46, 8, 8); g.paste(Image.fromarray(G)); gotovo('kula', d, g)
w, h, d, g, dd, dg, _ = A.cell('greda', RD); [dd.line((x, 0, x, h), fill=t3(RD, k) + (255,), width=5) for x, k in ((3, 1.25), (32, .78), (60, 1.2))]; [dd.ellipse((14, y - 3, 20, y + 3), fill=t3(RD, 1.3) + (255,)) for y in range(8, h, 22)]; dg.rectangle((0, 0, w, h), fill=(40, 6, 6)); gotovo('greda', d, g)
# ---------------- ТАБЕЛИТЕ (само наши имена) ----------------
neon(A, 's_kolelo', [('TEMIDA', 'goth', .34, (255, 214, 90), (255, 226, 120)), ('STAR WHEEL', 'goth', .42, (255, 255, 255), (255, 120, 200))], (32, 60, 120))
neon(A, 's_thunder', [('THE THUNDER', 'sansi', .58, (255, 226, 60), (255, 236, 90)), ('WOODEN COASTER', 'sans', .2, (255, 255, 255), (130, 230, 255))], (150, 24, 26))
neon(A, 's_hotdog', [("HAMI'S HOTDOGS", 'book', .54, (255, 230, 70), (255, 210, 80)), ('SINCE 2026', 'sans', .2, (255, 255, 255), (255, 140, 110))], (176, 30, 34))
neon(A, 's_zahar', [('SUGAR CLOUD', 'script', .58, (255, 110, 180), (255, 120, 210)), ('COTTON CANDY', 'sans', .2, (60, 120, 200), (140, 220, 255))], (250, 236, 244))
neon(A, 's_arcade', [('POP! ARCADE', 'dj', .6, (255, 236, 60), (90, 240, 255)), ('GAMES  -  PRIZES  -  FUN', 'sans', .18, (255, 255, 255), (255, 120, 210))], (40, 26, 90))
neon(A, 's_igri', [('LUCKY RING TOSS', 'sans', .5, (30, 40, 70), (255, 230, 90)), ('WIN A PRIZE!', 'sansi', .22, (200, 30, 40), (255, 110, 110))], (255, 214, 60))
neon(A, 's_sladol', [('DRAKO BOP', 'dj', .5, (255, 255, 255), (130, 255, 170)), ('ICE CREAM', 'sans', .26, (255, 236, 120), (255, 160, 220))], (40, 150, 110))
neon(A, 's_kula', [('SKY DROP', 'sans', .7, (255, 255, 255), (255, 90, 80))], (150, 24, 26), krushki=False)
w, h, d, g, dd, dg, _ = A.cell('krushki', (60, 58, 56)); [(dd.ellipse((x + 4, 8, x + 20, 24), fill=(250, 240, 214, 255)), dg.ellipse((x + 2, 6, x + 22, 26), fill=CV[(x // 32) % 4])) for x in range(0, w, 32)]; gotovo('krushki', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); gotovo('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('byalo', KR); A.shum(d, np.array(KR), 999, 999, 0, 1.6, 1); dd = ImageDraw.Draw(d); [dd.line((x, 0, x, h), fill=t3(KR, .84) + (255,), width=2) for x in (0, 32)]; gotovo('byalo', d, g)
w, h, d, g, dd, dg, _ = A.cell('cherven', (190, 40, 36)); dg.rectangle((0, 0, w, h), fill=(150, 30, 26)); gotovo('cherven', d, g)
# ---------------- АЛЕЯТА, ПЛАЖЪТ, ВОДАТА, ПЛОЩАДЪТ ----------------
w, h, d, g, dd, dg, _ = A.cell('duski'); a = np.zeros((h, w, 3), np.float32); nb = 16
for i in range(nb):      # дъски напряко (по u) — 16 на клетка (8 м → 0,5 м дъска)
    y0 = i * h // nb; a[y0:y0 + h // nb] = np.array((150, 116, 82)) * rnd.uniform(.82, 1.08); a[y0:y0 + 2] *= .55
a += rnd.normal(0, 5, (h, w, 1)); a *= (.94 + .06 * np.sin(np.arange(w) / 3.1))[None, :, None]; d = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dd = ImageDraw.Draw(d)
[dd.point((x, y), fill=(60, 50, 40)) for x in range(10, w, 64) for y in range(8, h, 16)]; gotovo('duski', d, g)
w, h, d, g, dd, dg, _ = A.cell('pyasak'); a = np.zeros((h, w, 3), np.float32); a[:] = (222, 200, 156); a += rnd.normal(0, 7, (h, w, 1)); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .012 * np.sin(xx / 9 + 3 * np.sin(yy / 23)))[..., None]; a += rnd.normal(0, 4, (h, w, 1)); d = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); gotovo('pyasak', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); a = np.zeros((h, w, 3), np.float32); a[:] = (46, 104, 128); a += rnd.normal(0, 3, (h, w, 1)); a += (14 * np.sin(yy / 6 + 2 * np.sin(xx / 30)))[..., None]; d = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dd = ImageDraw.Draw(d)
[dd.arc((x, y, x + s, y + s * .3), 200, 340, fill=(150, 196, 210), width=2) for x, y, s in zip(rnd.uniform(0, w, 60), rnd.uniform(0, h, 60), rnd.uniform(14, 40, 60))]; g.paste((8, 22, 40), (0, 0, w, h)); gotovo('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((170, 164, 154)), 32, 32, 5, 3, .86); d = d.convert('RGB'); dd = ImageDraw.Draw(d); [dd.line((x, 0, x, h), fill=(140, 134, 126), width=2) for x in range(0, w, 32)]; gotovo('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((88, 130, 62)), 8, 8, 12, 7, 1); gotovo('treva', d, g)
for n, c in (('dyrvo', (66, 110, 50)), ('stvol', (104, 80, 58)), ('beton', (172, 168, 160)), ('krov', (90, 92, 98))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8 if n in ('dyrvo', 'stvol') else 32, 8 if n in ('dyrvo', 'stvol') else 64, 10 if n == 'dyrvo' else 4, 4, 1 if n in ('dyrvo', 'stvol') else .9); gotovo(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('pilon', (112, 90, 66)); A.shum(d, np.array((118, 94, 70)), 4, 256, 6, 4, 1); d = d.convert('RGBA'); dd = ImageDraw.Draw(d); [dd.rectangle((x, 0, x + 18, h), fill=(84, 66, 50, 255)) for x in range(0, w, 64)]; gotovo('pilon', d, g)
w, h, d, g, dd, dg, _ = A.cell('parapet', (230, 226, 218, 0)); [dd.rectangle((0, y, w, y + 6), fill=(236, 232, 222, 255)) for y in (0, 26)]; [dd.rectangle((x, 0, x + 7, h), fill=(226, 222, 212, 255)) for x in range(0, w, 32)]; [dd.rectangle((x, 0, x + 11, h), fill=(70, 74, 78, 255)) for x in range(0, w, 256)]; gotovo('parapet', d, g)
# ---------------- ПАВИЛИОНИТЕ ----------------
w, h, d, g, dd, dg, _ = A.cell('stena', (238, 226, 196)); a = np.asarray(d).astype(np.float32); a[..., :3] *= (.95 + .05 * ((np.arange(w) // 16) % 2))[None, :, None]; d = Image.fromarray(a.astype(np.uint8)); dd = ImageDraw.Draw(d); dd.rectangle((0, h - 40, w, h), fill=(40, 110, 150, 255)); dd.rectangle((0, h - 44, w, h - 40), fill=(250, 250, 250, 255)); gotovo('stena', d, g)
def front(n, col, ots, arc=False):
    w, h, d, g, dd, dg, _ = A.cell(n, (238, 226, 196)); dd.rectangle((0, h - 34, w, h), fill=col + (255,)); dd.rectangle((0, 0, w, 14), fill=col + (255,))
    for x0, x1 in ots:
        dd.rectangle((x0, 38, x1, h - 60), fill=(48, 40, 36, 255)); dg.rectangle((x0, 38, x1, h - 60), fill=(255, 214, 150))
        for i in range(4): xx = x0 + 6 + i * (x1 - x0 - 12) / 4; c = tuple(int(v) for v in rnd.integers(60, 255, 3)); dd.rectangle((xx, h - 120, xx + (x1 - x0 - 12) / 4 - 8, h - 66), fill=c + (255,)); dg.rectangle((xx, h - 120, xx + (x1 - x0 - 12) / 4 - 8, h - 66), fill=t3(c, 1.1))
        dd.rectangle((x0 - 6, h - 64, x1 + 6, h - 52), fill=(250, 250, 250, 255)); dd.rectangle((x0, 44, x1, 74), fill=(250, 240, 210, 255)); [dd.rectangle((x0 + 8 + k * 34, 50, x0 + 34 + k * 34, 54 + (k % 3) * 6), fill=(60, 60, 60, 255)) for k in range(int((x1 - x0 - 16) / 34))]
    gotovo(n, d, g)
front('fas_pav', (40, 110, 150), ((40, 230), (282, 472)))
w, h, d, g, dd, dg, _ = A.cell('fas_arcade', (70, 40, 120)); dd.rectangle((0, h - 30, w, h), fill=(30, 20, 60, 255))
for i in range(5):
    x0 = 14 + i * 90; dd.rectangle((x0, 60, x0 + 74, h - 30), fill=(26, 20, 40, 255)); dd.pieslice((x0, 30, x0 + 74, 90), 180, 360, fill=(26, 20, 40, 255)); dg.rectangle((x0, 60, x0 + 74, h - 30), fill=(70, 40, 120)); dg.pieslice((x0, 30, x0 + 74, 90), 180, 360, fill=(70, 40, 120))
    for j in range(2): c = ((255, 60, 160), (60, 220, 255), (255, 220, 60), (120, 255, 120))[(i + j) % 4]; xx = x0 + 8 + j * 34; dd.rectangle((xx, 120, xx + 26, h - 32), fill=(40, 40, 50, 255)); dd.rectangle((xx + 3, 126, xx + 23, 150), fill=c + (255,)); dg.rectangle((xx + 3, 126, xx + 23, 150), fill=c)
    [(dd.ellipse((x0 - 4 + k * 16, 20, x0 + 4 + k * 16, 28), fill=(255, 236, 190, 255)), dg.ellipse((x0 - 5 + k * 16, 19, x0 + 5 + k * 16, 29), fill=CV[k % 3])) for k in range(6)]
gotovo('fas_arcade', d, g)
w, h, d, g, dd, dg, _ = A.cell('tenta', (250, 250, 250)); [dd.rectangle((x, 0, x + 31, h), fill=c + (255,)) for x, c in zip(range(0, w, 32), [(200, 34, 40), (250, 250, 250)] * 8)]; [dd.pieslice((x, h - 30, x + 32, h + 2), 0, 180, fill=(200, 34, 40, 255) if (x // 32) % 2 == 0 else (250, 250, 250, 255)) for x in range(0, w, 32)]; gotovo('tenta', d, g)
w, h, d, g, dd, dg, _ = A.cell('stanc', (150, 24, 26)); dd.rectangle((0, 0, w, 24), fill=(246, 242, 232, 255)); dd.rectangle((0, h - 24, w, h), fill=(246, 242, 232, 255))
for i in range(8): x0 = 10 + i * 63; dd.rectangle((x0, 40, x0 + 48, h - 40), fill=(40, 30, 28, 255)); dg.rectangle((x0, 40, x0 + 48, h - 40), fill=(255, 210, 140)); dd.line((x0 + 24, 40, x0 + 24, h - 40), fill=(246, 242, 232, 255), width=3)
krushki_ramka(dd, dg, w, h, 12, 22, r=3); gotovo('stanc', d, g)
# ---------------- КАБИНИ, ВАГОНЧЕТА, ГЛАВИНА, ЧАДЪРИ ----------------
KC = ((206, 48, 52), (52, 104, 190), (240, 186, 40), (60, 160, 92))
w, h, d, g, dd, dg, _ = A.cell('kabina', (0, 0, 0))
for i, c in enumerate(KC):
    x0 = i * 128; dd.rectangle((x0, 0, x0 + 127, h), fill=c + (255,)); dd.rectangle((x0 + 14, 22, x0 + 113, 74), fill=(40, 46, 56, 255)); dg.rectangle((x0 + 14, 22, x0 + 113, 74), fill=(120, 96, 60))
    for k in range(1, 6): dd.line((x0 + 14 + k * 16.5, 22, x0 + 14 + k * 16.5, 74), fill=(230, 230, 230, 255), width=3)
    dd.rectangle((x0, 0, x0 + 127, 8), fill=(250, 250, 250, 255)); dd.rectangle((x0, h - 10, x0 + 127, h), fill=t3(c, .6) + (255,)); dd.rectangle((x0, 84, x0 + 127, 90), fill=(250, 250, 250, 255))
gotovo('kabina', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov_kab', (0, 0, 0)); [dd.rectangle((i * 128, 0, i * 128 + 127, h), fill=t3(c, .85) + (255,)) for i, c in enumerate(KC)]; gotovo('krov_kab', d, g)
w, h, d, g, dd, dg, _ = A.cell('vagon', (0, 0, 0))
for i, c in enumerate(((200, 30, 36), (30, 60, 150))): x0 = i * 128; dd.rectangle((x0, 0, x0 + 127, h), fill=c + (255,)); dd.rectangle((x0, 30, x0 + 127, 44), fill=(250, 220, 70, 255)); dd.rectangle((x0, 0, x0 + 127, 6), fill=(60, 60, 64, 255)); [dd.ellipse((x0 + x, 64, x0 + x + 20, 84), fill=(40, 40, 44, 255)) for x in (16, 92)]; dg.rectangle((x0, 30, x0 + 127, 44), fill=(200, 160, 60))
gotovo('vagon', d, g)
w, h, d, g, dd, dg, _ = A.cell('sedalka', (40, 36, 34)); [dd.rectangle((0, y, w, y + 14), fill=(120, 30, 30, 255)) for y in range(4, h, 22)]; gotovo('sedalka', d, g)
w, h, d, g, dd, dg, _ = A.cell('glavina', KR); [(dd.ellipse((x + 10, 40, x + 34, 64), fill=t3(KR, .7) + (255,)), dd.ellipse((x + 14, 44, x + 30, 60), fill=t3(KR, .95) + (255,))) for x in range(0, w, 43)]; dd.rectangle((0, 90, w, 104), fill=(206, 48, 52, 255)); dg.rectangle((0, 90, w, 104), fill=(255, 120, 190)); gotovo('glavina', d, g)
w, h, d, g, dd, dg, _ = A.cell('chadyr', (0, 0, 0)); [dd.rectangle((x, 0, x + 31, h), fill=c + (255,)) for x, c in zip(range(0, w, 32), [(230, 60, 60), (250, 250, 250), (40, 120, 200), (250, 250, 250), (250, 200, 40), (250, 250, 250), (60, 170, 110), (250, 250, 250)])]; gotovo('chadyr', d, g)
w, h, d, g, dd, dg, _ = A.cell('spasitel', (236, 232, 222)); dd.rectangle((0, 0, w, 30), fill=(200, 40, 40, 255)); dd.rectangle((14, 44, w - 14, 90), fill=(60, 70, 80, 255)); gotovo('spasitel', d, g)
w, h, d, g, dd, dg, _ = A.cell('obruch', KR); [dd.line((0, y, w, y), fill=t3(KR, .82) + (255,), width=2) for y in (0, h - 1)]
for y in (16, 48, 80):
    for x in (8, 24, 40, 56): dd.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 244, 214, 255)); dg.ellipse((x - 6, y - 6, x + 6, y + 6), fill=CV[(y // 32) % 2 * 1 + 3 * (y // 32 != 1)])
gotovo('obruch', d, g)
A.zapishi(); webp('koni_aylund')
