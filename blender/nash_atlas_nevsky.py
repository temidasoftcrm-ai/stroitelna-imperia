# Атлас за НАШИЯ храм „Св. Александър Невски“ (11.12.2026): бял камък, златни и зелени куполи, бифори, мозайки. python3 nash_atlas_nevsky.py
from uni_atlas3 import *
R = dict(okna=(0, 0, 768, 384), gorni=(776, 0, 512, 320), baraban=(1296, 0, 256, 512), kamb=(1560, 0, 256, 384), zid=(0, 392, 512, 384), zlato=(520, 392, 256, 384), med=(784, 328, 504, 384), portal=(0, 784, 512, 320), golyam=(520, 784, 384, 384), kap=(1824, 0, 128, 128), friz=(0, 1112, 512, 72), sokyl=(912, 720, 376, 120), mozayka=(912, 848, 256, 256), ploch=(1296, 520, 256, 256), stap=(1824, 136, 128, 128), zl=(1824, 272, 64, 64), kol=(1560, 392, 96, 256), vrata=(1664, 392, 192, 256))
A = Atlas('nevsky', R, seed=1912); rnd = A.rnd; K = Kam(A, (206, 194, 170), ((1.0, 0.86, 0.62), (1.0, 0.84, 0.6))); T = K.T; G = np.array((92, 142, 118)); Z = np.array((224, 172, 62)); SV = (255, 206, 124)
def lenti(dd, w, h, st=48): [dd.rectangle((0, y, w, y + 5), fill=t3(T, 0.86)) for y in range(st, h, st)]      # хоризонталните ивици на зида
def bifora(dd, dg, cx, y0, y1, w, n=2):
    dd.polygon(arka(cx - w / 2 - 10, y0 - 12, cx + w / 2 + 10, y1 + 4), fill=t3(T, 1.12)); dd.line(arka(cx - w / 2 - 10, y0 - 12, cx + w / 2 + 10, y1 + 4), fill=t3(T, 0.68), width=3); dd.polygon(arka(cx - w / 2, y0, cx + w / 2, y1), fill=t3(T, 0.9)); b = w / n
    for k in range(n): x = cx - w / 2 + k * b; proz(dd, dg, x + 4, y0 + w * 0.30, x + b - 4, y1, t3(T), (46, 54, 64), SV, 0, pr=1, red=3)
    dd.ellipse((cx - w * 0.11, y0 + w * 0.06, cx + w * 0.11, y0 + w * 0.28), fill=(46, 54, 64)); dg.ellipse((cx - w * 0.11, y0 + w * 0.06, cx + w * 0.11, y0 + w * 0.28), fill=SV); dd.rectangle((cx - w / 2 - 16, y1, cx + w / 2 + 16, y1 + 10), fill=t3(T, 1.16)); dd.rectangle((cx - w / 2 - 16, y1 + 10, cx + w / 2 + 16, y1 + 13), fill=t3(T, 0.62))
w, h, d, g, dd, dg = K.st('okna', 1.0, 24, 72); lenti(dd, w, h)             # 4 оси: нисък кораб
for i in range(4): bifora(dd, dg, (i + 0.5) * w / 4, 92, 290, 92); dd.rectangle((i * w / 4 - 9, 0, i * w / 4 + 9, h), fill=t3(T, 1.1)); dd.line((i * w / 4 + 10, 0, i * w / 4 + 10, h), fill=t3(T, 0.66), width=3)
patina(A, d, 16); K.kr('okna', d, g)
w, h, d, g, dd, dg = K.st('gorni', 1.0, 24, 72); lenti(dd, w, h)
for i in range(4): proz(dd, dg, (i + 0.5) * w / 4 - 26, 70, (i + 0.5) * w / 4 + 26, 250, T, (46, 54, 64), SV, 9, pr=1, red=4)
K.kr('gorni', d, g)
w, h, d, g, dd, dg = K.st('baraban', 1.04, 24, 64)
for i in range(1): proz(dd, dg, w / 2 - 50, 96, w / 2 + 50, h - 70, T, (46, 54, 64), SV, 18, pr=1, red=6); [(dd.rectangle((x - 13, 130, x + 13, h - 60), fill=t3(T, 1.16)), dd.line((x + 14, 130, x + 14, h - 60), fill=t3(T, 0.6), width=4), dd.rectangle((x - 20, 110, x + 20, 132), fill=t3(T, 1.2))) for x in (14, w - 14)]
dd.rectangle((0, h - 52, w, h - 40), fill=t3(T, 0.7)); dd.rectangle((0, 0, w, 30), fill=t3(T, 1.18)); [dd.rectangle((x, 32, x + 14, 50), fill=t3(T, 0.7)) for x in range(4, w, 28)]; K.kr('baraban', d, g, (0.9, 0.7))
w, h, d, g, dd, dg = K.st('kamb', 1.04, 24, 64); proz(dd, dg, 50, 50, w - 50, h - 40, T, (40, 38, 40), (120, 84, 40), 16); B_ = (150, 112, 54); dd.polygon([(w / 2 - 46, 250), (w / 2 - 26, 200), (w / 2 - 24, 150), (w / 2 + 24, 150), (w / 2 + 26, 200), (w / 2 + 46, 250)], fill=B_); dg.polygon([(w / 2 - 46, 250), (w / 2 - 26, 200), (w / 2 - 24, 150), (w / 2 + 24, 150), (w / 2 + 26, 200), (w / 2 + 46, 250)], fill=(230, 170, 80)); [dd.rectangle((x - 12, 70, x + 12, h), fill=t3(T, 1.15)) for x in (12, w - 12)]; K.kr('kamb', d, g, (1.0, 0.8))
w, h, d, g, dd, dg = K.st('zid', 1.0, 24, 72); lenti(dd, w, h); patina(A, d, 14); K.kr('zid', d, g)
def rebra(n, C, st, sv, k=1.25):
    w, h, d, g, dd, dg, _ = A.cell(n, t3(C)); A.shum(d, C, 48, st, 7, 3, 0.86); dd = ImageDraw.Draw(d); [(dd.rectangle((x, 0, x + 5, h), fill=t3(C, k)), dd.line((x + 7, 0, x + 7, h), fill=t3(C, 0.62), width=3)) for x in range(0, w, st)]; patina(A, d, 16, (0.84, 0.97)); A.svetni(d, g, (0, 1), sv, ((1, 0.84, 0.5),) * 2); A.put(n, d, g)
rebra('zlato', Z, 32, (1.2, 0.8), 1.2); rebra('med', G, 36, (0.22, 0.14))
w, h, d, g, dd, dg = K.st('portal', 1.02, 24, 64)          # трите входа
for i in range(3):
    cx = (i + 0.5) * w / 3; dd.polygon(arka(cx - 70, 40, cx + 70, h), fill=t3(T, 1.14)); dd.polygon(arka(cx - 56, 56, cx + 56, h), fill=t3(T, 0.8)); proz(dd, dg, cx - 44, 70, cx + 44, h, T, (88, 58, 34), (200, 130, 60), 4); dd.rectangle((cx - 44, 146, cx + 44, 154), fill=(190, 150, 70)); dd.pieslice((cx - 40, 74, cx + 40, 154), 180, 360, fill=(60, 92, 150)); dg.pieslice((cx - 40, 74, cx + 40, 154), 180, 360, fill=(110, 150, 220)); dd.ellipse((cx - 13, 88, cx + 13, 114), fill=(236, 190, 90)); dg.ellipse((cx - 13, 88, cx + 13, 114), fill=(255, 220, 130)); dd.line((cx, 156, cx, h), fill=(50, 32, 20), width=4)
K.kr('portal', d, g, (1.0, 0.8))
w, h, d, g, dd, dg = K.st('golyam', 1.02, 24, 64); dd.polygon(arka(24, 14, w - 24, h), fill=t3(T, 1.14)); dd.polygon(arka(44, 34, w - 44, h), fill=t3(T, 0.84)); dd.line(arka(44, 34, w - 44, h), fill=t3(T, 0.6), width=4)        # голямата арка с три прозореца
for k, (a, b, y) in enumerate(((70, 134, 170), (146, 238, 96), (250, 314, 170))): proz(dd, dg, a, y, b, h - 46, T, (46, 54, 64), SV, 8, pr=1, red=5)
K.kr('golyam', d, g, (0.9, 0.7))
w, h, d, g, dd, dg = K.st('friz', 1.06, 100, 200); relef(d, lambda dr: (dr.rectangle((0, 0, w, 16), fill=245), [(dr.ellipse((x + 3, 22, x + 29, 62), fill=210), dr.ellipse((x + 9, 30, x + 23, 70), fill=50)) for x in range(0, w, 32)])); K.kr('friz', d, g)
w, h, d, g, dd, dg = K.st('sokyl', 0.72, 40, 94, 7); K.kr('sokyl', d, g, (0.6, 0.4))
w, h, d, g, dd, dg = K.st('kap', 1.06, 64, 128); K.kr('kap', d, g)
w, h, d, g, dd, dg, _ = A.cell('mozayka', (204, 158, 62)); A.shum(d, np.array((208, 162, 66)), 6, 6, 12, 8, 0.9); dd = ImageDraw.Draw(d); dd.ellipse((w / 2 - 40, 30, w / 2 + 40, 110), fill=(240, 206, 110)); dd.ellipse((w / 2 - 22, 46, w / 2 + 22, 98), fill=(196, 142, 104)); dd.polygon([(w / 2 - 70, h), (w / 2 - 46, 112), (w / 2 + 46, 112), (w / 2 + 70, h)], fill=(60, 84, 140)); dd.polygon([(w / 2 - 26, h), (w / 2 - 20, 112), (w / 2 + 20, 112), (w / 2 + 26, h)], fill=(160, 50, 44)); A.svetni(d, g, (0, 1), (1.0, 1.0), ((1, .9, .7),) * 2); A.put('mozayka', d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((168, 158, 142)), 32, 32, 6, 3, 0.86); A.svetni(d, g, (0, 1), (0.16, 0.16)); A.put('ploch', d, g)
w, h, d, g, dd, dg = K.st('stap', 0.92, 200, 200); [dd.rectangle((0, y, w, y + 4), fill=t3(T, 0.6)) for y in range(0, h, 16)]; K.kr('stap', d, g, (0.5, 0.5))
w, h, d, g, dd, dg, _ = A.cell('zl', (236, 186, 74)); dg.rectangle((0, 0, w, h), fill=(236, 170, 70)); A.put('zl', d, g)
w, h, d, g, dd, dg = K.st('kol', 1.08, 300, 300, 3); kaneli(d, T, 4, 0.3); K.kr('kol', d, g, (1, 0.8))
w, h, d, g, dd, dg = K.st('vrata', 1.0, 24, 64); proz(dd, dg, 44, 50, w - 44, h, T, (88, 58, 34), (200, 130, 60), 12); dd.line((w / 2, 60, w / 2, h), fill=(50, 32, 20), width=4); K.kr('vrata', d, g, (0.9, 0.7))
A.zapishi(); webp('nevsky')
