# Атлас за НАШАТА Света София, Истанбул (11.12.2026): розова мазилка, оловни куполи, минарета. python3 nash_atlas_sofia.py
from uni_atlas3 import *
R = dict(zid=(0, 0, 512, 512), okna=(520, 0, 512, 384), timpan=(1040, 0, 640, 448), baraban=(1688, 0, 128, 320), olovo=(520, 392, 384, 512), minar=(1824, 0, 128, 640), tuhla=(1688, 328, 128, 512), kap=(912, 456, 128, 128), friz=(912, 592, 512, 64), portal=(0, 520, 512, 320), grob=(912, 664, 256, 256), ploch=(1176, 664, 256, 256), treva=(1440, 456, 128, 128), dyrvo=(1440, 592, 128, 128), zl=(1576, 456, 64, 64), balkon=(1440, 728, 192, 96), kontra=(0, 848, 512, 512))
A = Atlas('sofia', R, seed=537); rnd = A.rnd; K = Kam(A, (204, 148, 118), ((1, .82, .56), (1, .80, .54))); T = K.T; OL = np.array((126, 136, 142)); ST = (50, 52, 58); SV = (255, 196, 108); BK = np.array((214, 200, 176))
def maz(n, k=1.0, pat=18):      # мазилка с петна и следи от тухла
    w, h, d, g, dd, dg = K.st(n, k, 12, 40, 3, .97); patina(A, d, pat, (.80, .97), (6, 30)); a = np.asarray(d).astype(np.float32); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); return w, h, d, g, ImageDraw.Draw(d), dg
w, h, d, g, dd, dg = maz('zid'); [dd.rectangle((0, y, w, y + 5), fill=t3(T, .84)) for y in (128, 256, 384)]; K.kr('zid', d, g, (.8, .45))
w, h, d, g, dd, dg = maz('okna')
for i in range(4): cx = (i + .5) * w / 4; proz(dd, dg, cx - 28, 60, cx + 28, 168, BK, ST, SV, 8, pr=2, red=3); proz(dd, dg, cx - 34, 214, cx + 34, h - 40, BK, ST, SV, 8, pr=2, red=4)
dd.rectangle((0, 190, w, 198), fill=t3(T, .8)); K.kr('okna', d, g, (.85, .5))
w, h, d, g, dd, dg = maz('timpan')       # тимпанът под голямата арка: 7 + 5 + 3 прозореца (UV: полукръг)
for k in range(4): dd.arc((6 + k * 9, 6 + k * 9, w - 6 - k * 9, 2 * h - 6 - k * 9), 180, 360, fill=t3(BK if k % 2 == 0 else T, .95), width=9)
for n, y0, y1, W_ in ((7, 290, 410, 470), (5, 150, 262, 360)): [proz(dd, dg, w / 2 - W_ / 2 + (i + .5) * W_ / n - 22, y0, w / 2 - W_ / 2 + (i + .5) * W_ / n + 22, y1, BK, ST, SV, 7, pr=1, red=4) for i in range(n)]
proz(dd, dg, w / 2 - 26, 60, w / 2 + 26, 128, BK, ST, SV, 7, pr=1, red=2); K.kr('timpan', d, g, (1, .8))
w, h, d, g, dd, dg = maz('baraban', 1.02, 3); proz(dd, dg, 34, 70, w - 34, h - 60, BK, ST, SV, 9, pr=1, red=4); [(dd.rectangle((x - 10, 20, x + 10, h), fill=t3(T, 1.12)), dd.line((x + 11, 20, x + 11, h), fill=t3(T, .6), width=4)) for x in (10, w - 12)]; dd.rectangle((0, 0, w, 20), fill=t3(OL, 1.1)); K.kr('baraban', d, g, (1.1, .9))
w, h, d, g, dd, dg, _ = A.cell('olovo'); A.shum(d, OL, 64, 32, 6, 3, .84); dd = ImageDraw.Draw(d); [(dd.rectangle((x, 0, x + 4, h), fill=t3(OL, 1.2)), dd.line((x + 6, 0, x + 6, h), fill=t3(OL, .66), width=2)) for x in range(0, w, 32)]; patina(A, d, 24, (.82, .97)); A.svetni(d, g, (0, 1), (.42, .25), ((1, .88, .7),) * 2); A.put('olovo', d, g)
w, h, d, g, dd, dg, _ = A.cell('minar'); A.shum(d, BK * 1.02, 20, 42, 4, 2, .88); kaneli(d, BK, 4, .18); dd = ImageDraw.Draw(d); [dd.rectangle((0, y, w, y + 9), fill=t3(BK, 1.12)) for y in (4, 320)]; A.svetni(d, g, (0, 1), (1.1, .8), K.LZ, base=.16); A.put('minar', d, g)
w, h, d, g, dd, dg, _ = A.cell('tuhla'); A.shum(d, np.array((176, 90, 66)), 10, 26, 8, 4, .82); A.svetni(d, g, (0, 1), (1.3, 1.0), K.LZ, base=.2); A.put('tuhla', d, g)
w, h, d, g, dd, dg, _ = A.cell('kap'); A.shum(d, BK, 64, 64, 3, 2, .93); K.kr('kap', d, g, (.9, .7))
w, h, d, g, dd, dg, _ = A.cell('friz'); A.shum(d, BK, 100, 200, 3, 2, .95); relef(d, lambda dr: (dr.rectangle((0, 0, w, 14), fill=250), [dr.rectangle((x, 24, x + 15, 48), fill=215) for x in range(0, w, 32)]), 2.6); K.kr('friz', d, g, (.9, .8))
w, h, d, g, dd, dg = maz('portal', 1, 10)
for i in range(3): cx = (i + .5) * w / 3; W_ = 46 if i == 1 else 34; y = 60 if i == 1 else 110; dd.rectangle((cx - W_ - 18, y - 24, cx + W_ + 18, h), fill=t3(BK, 1.02)); dd.rectangle((cx - W_, y, cx + W_, h), fill=(86, 62, 42)); dg.rectangle((cx - W_, y, cx + W_, h), fill=(200, 130, 60)); dd.line((cx, y, cx, h), fill=(50, 36, 26), width=4); [dd.rectangle((cx + s * W_ / 2 - 12, yy, cx + s * W_ / 2 + 12, yy + 40), outline=(150, 116, 70), width=4) for s in (-1, 1) for yy in range(y + 16, h - 40, 56)]
K.kr('portal', d, g, (1, .7))
w, h, d, g, dd, dg, _ = A.cell('grob'); A.shum(d, BK, 24, 60, 4, 2, .9); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 14), fill=t3(BK, 1.12)); proz(dd, dg, 88, 40, 168, 120, BK, ST, SV, 8, pr=2, red=2); dd.rectangle((76, 144, 180, h - 20), fill=t3(BK, 1.1)); dd.rectangle((88, 154, 168, h - 26), fill=ST); dg.rectangle((88, 154, 168, h - 26), fill=SV); [dd.line((x, 154, x, h - 26), fill=(170, 160, 140), width=3) for x in range(104, 168, 16)]; K.kr('grob', d, g, (1, .8))
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((150, 142, 130)), 32, 32, 6, 3, .87); A.svetni(d, g, (0, 1), (.18, .18)); A.put('ploch', d, g)
for n, c in (('treva', (86, 118, 58)), ('dyrvo', (50, 84, 46))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('zl', (236, 188, 78)); dg.rectangle((0, 0, w, h), fill=(236, 172, 70)); A.put('zl', d, g)
w, h, d, g, dd, dg, _ = A.cell('balkon', t3(BK, 1.04)); [dd.rectangle((x + 6, 14, x + 18, h - 22), fill=(120, 110, 96)) for x in range(0, w, 24)]; A.svetni(d, g, (0, 1), (1.2, 1.2), K.LZ, base=.2); A.put('balkon', d, g)
w, h, d, g, dd, dg = maz('kontra', .97, 22); [dd.rectangle((0, y, w, y + 8), fill=t3(T, .8)) for y in (170, 340)]; [proz(dd, dg, x - 12, y, x + 12, y + 56, BK, ST, SV, 5) for x in (170, 342) for y in (70, 240)]; K.kr('kontra', d, g, (.8, .5))
A.zapishi(); webp('sofia')
