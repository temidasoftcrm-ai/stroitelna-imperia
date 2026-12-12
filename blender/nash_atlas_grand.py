# Атлас за НАШАТА гара Гранд Сентръл (11.12.2026): топъл варовик, бронзови прозорци, зелен меден покрив, часовникът. python3 nash_atlas_grand.py
from uni_atlas2 import *
R = dict(zid=(0, 0, 640, 900), svod=(648, 0, 192, 192), kolona=(848, 0, 192, 768), prozor=(1048, 0, 320, 576), prozor2=(1376, 0, 320, 480), kap=(648, 200, 128, 128), figura=(648, 336, 128, 128), friz=(648, 776, 512, 96), korniz=(0, 908, 512, 110), atik=(520, 908, 640, 200), med=(1168, 584, 448, 384), chasovnik=(1704, 0, 320, 320), vrata=(1168, 976, 512, 240), rust=(0, 1116, 512, 320), oberliht=(1704, 328, 256, 256), pokriv=(1704, 592, 256, 256), stapala=(1688, 856, 128, 128), bronz=(1688, 992, 128, 128), kartush=(520, 1224, 384, 256), malko=(912, 1224, 256, 256), lampi=(1824, 856, 128, 64), pano=(648, 480, 190, 190))
A = Atlas('grand', R, seed=1913); rnd = A.rnd; T = np.array((206, 184, 152)); M = np.array((114, 140, 124)); LZ = ((1.0, 0.80, 0.50), (1.0, 0.76, 0.46))
def st(n, k=1.0, red=32, blok=80, sm=5): w, h, d, g, _, dg, _n = A.cell(n); A.shum(d, T * k, red, blok, sm, 1.8, 0.88); return w, h, d, g, dg
def kr(n, d, g, s=(0.85, 0.5)): A.svetni(d, g, (0, 1), s, LZ, base=0.16); A.put(n, d, g)
w, h, d, g, dg = st('zid'); patina(A, d, 24); kr('zid', d, g, (0.9, 0.45))
w, h, d, g, dg = st('svod', 0.96, 48, 96); kr('svod', d, g, (1.3, 1.2))
w, h, d, g, dg = st('kolona', 1.06, 190, 400, 4); kaneli(d, T, 8, 0.40); patina(A, d, 10); kr('kolona', d, g, (1.2, 0.7))
for n, k in (('kap', 1.04), ('pano', 1.0)): w, h, d, g, dg = st(n, k, 64, 128); kr(n, d, g, (0.8, 0.7))
w, h, d, g, dg = st('figura', 1.02, 128, 128, 3); relef(d, lambda dr: [dr.line((x, 0, x + rnd.uniform(-5, 5), h), fill=int(rnd.integers(80, 125)), width=int(rnd.integers(3, 7))) for x in range(0, w, 14)], 1.6, 2.2); kr('figura', d, g, (1.0, 0.9))
# огромните арки: бронзова решетка (UV: целият отвор)
for n, nx, ny, niv in (('prozor', 8, 13, (0.30, 0.62)), ('prozor2', 6, 10, (0.38,))):
    w, h, d, g, dd, dg, _ = A.cell(n, (46, 58, 62)); [dd.rectangle((i * w / nx, j * h / ny, (i + 1) * w / nx, (j + 1) * h / ny), fill=t3((54, 68, 74), rnd.uniform(0.7, 1.35))) for i in range(nx) for j in range(ny)]; dg.rectangle((0, 0, w, h), fill=(255, 198, 112)); [dg.rectangle((i * w / nx, j * h / ny, (i + 1) * w / nx, (j + 1) * h / ny), fill=t3((255, 198, 112), rnd.uniform(0.72, 1.05))) for i in range(nx) for j in range(ny)]
    B1, B2 = (104, 88, 58), (60, 42, 20)
    for q, c in ((dd, B1), (dg, B2)):
        [q.line((i * w / nx, 0, i * w / nx, h), fill=c, width=5) for i in range(nx + 1)]; [q.line((0, j * h / ny, w, j * h / ny), fill=c, width=4) for j in range(ny + 1)]; [q.rectangle((i * w - 8, 0, i * w + 8, h), fill=t3(c, 1.2)) for i in (0.28, 0.72)]; [q.rectangle((0, (1 - v) * h - 10, w, (1 - v) * h + 10), fill=t3(c, 1.25)) for v in niv]
    A.put(n, d, g)
w, h, d, g, dg = st('friz', 1.02, 200, 256); relef(d, lambda dr: (dr.rectangle((0, 0, w, 10), fill=235), dr.rectangle((0, h - 14, w, h), fill=230), [(dr.ellipse((x - 18, 26, x + 18, 72), fill=215), dr.arc((x - 64, 8, x + 64, 66), 20, 160, fill=200, width=10)) for x in range(64, w, 128)])); kr('friz', d, g)
w, h, d, g, dg = st('korniz', 1.06, 200, 200); relef(d, lambda dr: (dr.rectangle((0, 0, w, 30), fill=250), dr.rectangle((0, 36, w, 44), fill=190), [dr.rectangle((x + 4, 60, x + 22, 92), fill=230) for x in range(0, w, 32)], [dr.rectangle((x + 1, 98, x + 8, 108), fill=200) for x in range(0, w, 16)])); kr('korniz', d, g)
w, h, d, g, dg = st('atik', 1.0, 40, 90); relef(d, lambda dr: (dr.rectangle((0, 0, w, 26), fill=240), dr.rectangle((0, h - 24, w, h), fill=220), [(dr.rectangle((x + 14, 44, x + 146, h - 40), fill=120), dr.rectangle((x + 24, 54, x + 136, h - 50), fill=80)) for x in range(0, w, 160)])); patina(A, d, 12); kr('atik', d, g, (0.6, 0.4))
w, h, d, g, dd, dg, _ = A.cell('med', tuple(int(v) for v in M)); [(dd.rectangle((i * 32, 0, i * 32 + 31, h), fill=t3(M, rnd.uniform(0.86, 1.10))), dd.rectangle((i * 32, 0, i * 32 + 4, h), fill=t3(M, 1.28)), dd.line((i * 32 + 6, 0, i * 32 + 6, h), fill=t3(M, 0.62), width=3)) for i in range(14)]; [dd.line((i * 32, y, i * 32 + 31, y), fill=t3(M, 0.72), width=3) for i in range(14) for y in range(int(rnd.integers(0, 90)), h, 96)]; patina(A, d, 30, (0.8, 0.97)); A.svetni(d, g, (0, 1), (0.10, 0.06), ((0.8, 1, 0.85),) * 2); A.put('med', d, g)
# часовникът: млечно-синьо стъкло, златни римски деления
w, h, d, g, dd, dg, _ = A.cell('chasovnik', (34, 62, 92)); c = w / 2
for q, K in ((dd, 1.0), (dg, 1.0)):
    for r, f in ((158, (176, 142, 72)), (146, (40, 78, 112)), (104, (214, 156, 70)), (96, (232, 214, 168)), (44, (206, 120, 48)), (38, (238, 196, 104))): q.ellipse((c - r, c - r, c + r, c + r), fill=t3(f, K))
    for i in range(12): a = i * math.pi / 6; q.line((c + 110 * math.sin(a), c - 110 * math.cos(a), c + 140 * math.sin(a), c - 140 * math.cos(a)), fill=(248, 226, 160), width=12 if i % 3 == 0 else 7)
    for i in range(24): a = i * math.pi / 12; q.line((c + 44 * math.sin(a), c - 44 * math.cos(a), c + 92 * math.sin(a), c - 92 * math.cos(a)), fill=(212, 150, 72), width=3)
    for L, a, wd in ((78, 5.2, 14), (126, 0.9, 10)): q.line((c, c, c + L * math.sin(a), c - L * math.cos(a)), fill=(30, 34, 44), width=wd)
A.put('chasovnik', d, g)
w, h, d, g, dg = st('vrata', 1.0, 40, 90); dd = ImageDraw.Draw(d)        # партер: 4 бронзови входа с козирка
for i in range(4):
    a, b = (i + 0.10) * w / 4, (i + 0.90) * w / 4; dd.rectangle((a, 50, b, h), fill=(86, 70, 44)); [(dd.rectangle((a + 6 + k * (b - a - 12) / 3, 58, a + (k + 1) * (b - a - 12) / 3, h - 4), fill=(62, 74, 78)), dg.rectangle((a + 6 + k * (b - a - 12) / 3, 58, a + (k + 1) * (b - a - 12) / 3, h - 4), fill=(255, 210, 134))) for k in range(3)]; dd.rectangle((a, 110, b, 118), fill=(150, 122, 70)); dg.rectangle((a, 110, b, 118), fill=(90, 66, 30))
A.put('vrata', d, g)
w, h, d, g, dg = st('rust', 0.98, 64, 170, 6); dd = ImageDraw.Draw(d); [dd.rectangle((0, y, w, y + 6), fill=t3(T, 0.62)) for y in range(0, h, 64)]; [dd.rectangle((x + (y // 64 % 2) * 85, y, x + (y // 64 % 2) * 85 + 5, y + 64), fill=t3(T, 0.66)) for y in range(0, h, 64) for x in range(0, w, 170)]; patina(A, d, 10); kr('rust', d, g, (0.9, 0.7))
w, h, d, g, dd, dg, _ = A.cell('oberliht', (84, 104, 108)); dg.rectangle((0, 0, w, h), fill=(150, 118, 70)); [(q.line((x, 0, x, h), fill=c, width=5), q.line((0, x, w, x), fill=c, width=3)) for q, c in ((dd, (70, 92, 82)), (dg, (40, 32, 18))) for x in range(0, w + 1, 32)]; A.put('oberliht', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((128, 120, 110)), 64, 64, 4, 5, 0.9); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('stapala', t3(T, 0.94)); [dd.rectangle((0, k, w, k + 5), fill=t3(T, 0.66)) for k in range(0, h, 16)]; kr('stapala', d, g, (0.4, 0.4))
w, h, d, g, dd, dg, _ = A.cell('bronz', (96, 80, 52)); [dd.line((0, k, w, k), fill=(122, 102, 66), width=4) for k in range(0, h, 24)]; A.put('bronz', d, g)
w, h, d, g, dg = st('kartush', 1.0, 300, 400); relef(d, lambda dr: (ramka(dr, w, h, 12), dr.ellipse((w / 2 - 56, 40, w / 2 + 56, 190), fill=235), dr.ellipse((w / 2 - 38, 58, w / 2 + 38, 172), fill=130), [dr.arc((w / 2 + s * 100 - 74, 60 + k * 18, w / 2 + s * 100 + 74, 190 + k * 12), 10, 170, fill=215 - k * 14, width=12) for s in (-1, 1) for k in range(4)])); kr('kartush', d, g)
w, h, d, g, dg = st('malko', 1.0, 64, 120); dd = ImageDraw.Draw(d); dd.rectangle((62, 20, w - 62, h - 24), fill=t3(T, 1.14)); dd.rectangle((78, 36, w - 78, h - 30), fill=(50, 62, 68)); dg.rectangle((78, 36, w - 78, h - 30), fill=(250, 190, 108)); [(dd.line((78, y, w - 78, y), fill=(110, 92, 60), width=5), dg.line((78, y, w - 78, y), fill=(60, 44, 20), width=5)) for y in range(36, h - 30, 48)]; dd.line((w / 2, 36, w / 2, h - 30), fill=(110, 92, 60), width=5); A.svetni(d, g, (0, 1), (0.7, 0.5), LZ, base=0.16); A.put('malko', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampi', (255, 226, 170)); dg.rectangle((0, 0, w, h), fill=(255, 220, 150)); A.put('lampi', d, g)
A.zapishi(); webp('grand')
