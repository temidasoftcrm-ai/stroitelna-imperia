# Атлас за НАШЕТО Дуомо (11.12.2026, Флоренция): многоцветен мрамор (бял, зелен, розов), фасадата с розетата, барабанът с окулуси, керемидите на купола, камбанарията, баптистерият. python3 nash_atlas_duomo.py
from uni_atlas3 import *
R = dict(mramor=(0, 0, 512, 512), fasada=(520, 0, 640, 768), baraban=(1168, 0, 512, 384), keremida=(1168, 392, 256, 256), kampanila=(0, 776, 384, 768), baptisteri=(392, 776, 512, 512), fener=(1432, 392, 128, 128), plocha=(1688, 0, 256, 256), zlato=(1568, 392, 64, 64), kap=(1640, 392, 128, 128), tribuna=(912, 776, 512, 384), pokriv=(1432, 528, 256, 192), dyrvo=(1696, 264, 128, 128), stvol=(1832, 264, 64, 64))
A = Atlas('duomo', R, seed=1436); rnd = A.rnd; W_ = (232, 228, 216); GR = (62, 92, 74); RZ = (206, 150, 140); SV = (255, 206, 130)
K = Kam(A, W_, ((1, .9, .72), (1, .92, .8)))
def panel(dd, x0, y0, x1, y1, c=GR, t=8): dd.rectangle((x0, y0, x1, y1), fill=c); dd.rectangle((x0 + t, y0 + t, x1 - t, y1 - t), fill=W_)
w, h, d, g, dd, dg = K.st('mramor', 1.0, 64, 128, 3, .99)         # стената на кораба: правоъгълни зелени рамки, розови ивици, готически прозорец
for i in range(2):
    x = i * w / 2; panel(dd, x + 14, 20, x + w / 2 - 14, 230); panel(dd, x + 14, 260, x + w / 2 - 14, 480, RZ); dd.rectangle((x, 0, x + 10, h), fill=GR); proz(dd, dg, x + w / 4 - 22, 60, x + w / 4 + 22, 200, W_, sv=SV, t=8, ostra=True, pr=1)
dd.rectangle((0, 240, w, 252), fill=GR); K.kr('mramor', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('fasada', 1.0, 64, 128, 3, .99); cx = w / 2      # фасадата: 3 портала, розета, ниши, зелено-розови рамки
for x0 in range(0, w, 80): panel(dd, x0 + 6, 300, x0 + 74, 500, RZ if (x0 // 80) % 2 else GR, 6)
for xc, ww, hh in ((cx, 90, 260), (cx - 200, 56, 180), (cx + 200, 56, 180)): dd.polygon(arka(xc - ww - 16, h - hh - 16, xc + ww + 16, h), fill=GR); dd.polygon(arka(xc - ww, h - hh, xc + ww, h), fill=(84, 64, 46)); dg.polygon(arka(xc - ww, h - hh, xc + ww, h), fill=(140, 100, 60)); dd.polygon([(xc - ww - 20, h - hh - 30), (xc, h - hh - 110), (xc + ww + 20, h - hh - 30)], fill=RZ)
r0 = 70; dd.ellipse((cx - r0 - 14, 150 - r0 - 14, cx + r0 + 14, 150 + r0 + 14), fill=GR); dd.ellipse((cx - r0, 150 - r0, cx + r0, 150 + r0), fill=(70, 80, 110)); dg.ellipse((cx - r0, 150 - r0, cx + r0, 150 + r0), fill=(255, 190, 120))
for k in range(16): a = k * math.pi / 8; dd.line((cx, 150, cx + r0 * math.cos(a), 150 + r0 * math.sin(a)), fill=W_, width=4)
for x in (60, w - 60): [dd.rectangle((x - 18, y, x + 18, y + 60), fill=GR) for y in (40, 140, 240)]
[dd.rectangle((x - 9, 0, x + 9, h), fill=GR) for x in (0, 130, w - 130, w)]; dd.rectangle((0, 280, w, 292), fill=GR); K.kr('fasada', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('baraban', 1.0, 64, 128, 3, .99)      # барабанът: окулуси, зелени рамки
for i in range(2): x = (i + .5) * w / 2; dd.rectangle((x - 120, 40, x + 120, h - 40), fill=GR); dd.rectangle((x - 110, 50, x + 110, h - 50), fill=W_); dd.ellipse((x - 70, h / 2 - 70, x + 70, h / 2 + 70), fill=GR); dd.ellipse((x - 54, h / 2 - 54, x + 54, h / 2 + 54), fill=(60, 64, 80)); dg.ellipse((x - 54, h / 2 - 54, x + 54, h / 2 + 54), fill=SV)
dd.rectangle((0, 0, w, 20), fill=t3(W_, 1.04)); dd.rectangle((0, h - 22, w, h), fill=GR); K.kr('baraban', d, g, (.9, .8))
w, h, d, g, dd, dg = K.st('tribuna', 1.0, 64, 128, 3, .99); [(panel(dd, x + 10, 30, x + w / 4 - 10, h - 30, GR if i % 2 else RZ), proz(dd, dg, x + w / 8 - 16, 80, x + w / 8 + 16, 260, W_, sv=SV, t=6, ostra=True)) for i, x in enumerate(np.arange(0, w, w / 4))]; K.kr('tribuna', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('kampanila', 1.0, 64, 128, 3, .99)      # камбанарията: 5 пояса, отгоре високи готически прозорци
bands = [(0, 230), (230, 380), (380, 500), (500, 620), (620, 768)]
for j, (y0, y1) in enumerate(bands):
    dd.rectangle((0, y0, w, y0 + 12), fill=RZ if j % 2 else GR)
    if j == 0: proz(dd, dg, w / 2 - 50, 40, w / 2 + 50, 200, W_, sv=SV, t=10, ostra=True, pr=2, red=1)
    elif j == 1: [proz(dd, dg, x - 30, y0 + 30, x + 30, y1 - 20, W_, sv=SV, t=8, ostra=True, pr=1) for x in (w / 3, 2 * w / 3)]
    else: [panel(dd, x + 6, y0 + 22, x + w / 6 - 6, y1 - 10, GR if (k + j) % 2 else RZ, 5) for k, x in enumerate(np.arange(0, w, w / 6))]
[dd.rectangle((x - 12, 0, x + 12, h), fill=W_) for x in (0, w)]; K.kr('kampanila', d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('baptisteri', 1.0, 64, 128, 3, .99)
for i in range(3): x0 = i * w / 3; panel(dd, x0 + 6, 300, x0 + w / 3 - 6, h - 10, GR, 7); dd.polygon(arka(x0 + 30, 40, x0 + w / 3 - 30, 280), fill=GR); dd.polygon(arka(x0 + 40, 50, x0 + w / 3 - 40, 280), fill=W_); proz(dd, dg, x0 + w / 6 - 18, 110, x0 + w / 6 + 18, 230, W_, sv=SV, t=6)
dd.rectangle((0, 286, w, 298), fill=GR); [dd.rectangle((x - 12, 0, x + 12, h), fill=GR) for x in (0, w)]; K.kr('baptisteri', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('fener', 1.06, 64, 128, 3, .99); K.kr('fener', d, g, (1.2, 1.1))
w, h, d, g, dd, dg = K.st('kap', 1.02, 64, 128, 3, .99); K.kr('kap', d, g, (.7, .6))
w, h, d, g, dd, dg, _ = A.cell('keremida', (184, 92, 58)); a = np.asarray(d).astype(np.float32); a += rnd.normal(0, 8, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dd = ImageDraw.Draw(d); [dd.line((0, y, w, y), fill=(140, 66, 40), width=3) for y in range(0, h, 12)]; [dd.line((x, 0, x, h), fill=(160, 78, 50), width=2) for x in range(0, w, 10)]; A.svetni(d, g, (0, 1), (.25, .2)); A.put('keremida', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv', (170, 88, 58)); [dd.line((0, y, w, y), fill=(128, 62, 40), width=3) for y in range(0, h, 12)]; A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((168, 160, 148)), 24, 40, 6, 4, .86); A.svetni(d, g, (0, 1), (.15, .15)); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('zlato', (214, 172, 74)); dg.rectangle((0, 0, w, h), fill=(170, 130, 60)); A.put('zlato', d, g)
for n, c in (('dyrvo', (60, 104, 50)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('duomo')
