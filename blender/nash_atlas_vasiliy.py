# Атлас за НАШИЯ храм „Св. Василий Блажени“ (11.12.2026): червена тухла с бяло, зелени покриви, деветте шарени купола. python3 nash_atlas_vasiliy.py
from uni_atlas3 import *
R = dict(arkada=(0, 0, 512, 384), galeria=(520, 0, 512, 320), kula=(1040, 0, 256, 512), golyama=(1304, 0, 256, 512), koko=(1568, 0, 256, 192), shatra=(1568, 200, 256, 512), pokriv=(520, 328, 256, 256), tuhla=(784, 328, 248, 256), k_zb=(0, 592, 256, 256), k_sb=(264, 592, 256, 256), k_rz=(528, 592, 256, 256), k_zh=(792, 592, 256, 256), k_tb=(1056, 592, 256, 256), k_cb=(1320, 592, 240, 256), zlato=(1832, 0, 128, 256), kap=(1832, 264, 128, 128), poyas=(0, 392, 512, 96), friz=(0, 496, 512, 88), ploch=(1832, 400, 200, 256), zl=(1968, 0, 64, 64), vrata=(1040, 520, 64, 64), stap=(1568, 720, 128, 128))
A = Atlas('vasiliy', R, seed=1561); rnd = A.rnd; CR = np.array((172, 66, 46)); BL = (236, 226, 206); ZE = np.array((58, 138, 100)); ST = (44, 46, 54); SV = (255, 200, 112); LZ = ((1, .84, .6), (1, .82, .58))
def cvetno(d, g, s, m=None):      # прожектор, който пази цвета на боята
    a = np.asarray(d).astype(np.float32) / 255; h = a.shape[0]; v = (1 - (np.arange(h) + .5) / h)[:, None, None]; f = np.clip(a ** 1.25 * np.array((1.0, .86, .66)) * (s[0] + (s[1] - s[0]) * v), 0, 1) * 255
    G = np.asarray(g).astype(np.float32).copy(); m = np.ones(G.shape[:2], bool) if m is None else m; G[m] = np.maximum(G[m], f[m]); g.paste(Image.fromarray(G.astype(np.uint8)))
def tu(n, k=1.0): w, h, d, g, _, dg, _n = A.cell(n); A.shum(d, CR * k, 8, 24, 7, 4, .84); return w, h, d, g, ImageDraw.Draw(d), dg
def kr(n, d, g, s=(1.0, .8)): cvetno(d, g, s, np.asarray(g).sum(2) < 60); A.put(n, d, g)
def ram(dd, x0, y0, x1, y1, t=7, c=BL): dd.rectangle((x0, y0, x1, y1), outline=c, width=t)
w, h, d, g, dd, dg = tu('arkada')        # долният пояс: бели арки, дълбоки ниши с прозорчета
for i in range(2):
    x = i * w / 2; dd.polygon(arka(x + 34, 60, x + w / 2 - 34, h - 24), fill=BL); dd.polygon(arka(x + 50, 78, x + w / 2 - 50, h - 24), fill=t3(CR, .62)); proz(dd, dg, x + w / 4 - 26, 160, x + w / 4 + 26, h - 80, BL, ST, SV, 8, pr=1, red=3); dd.rectangle((x - 15, 0, x + 15, h), fill=BL); dd.rectangle((x - 7, 16, x + 7, h - 30), fill=t3(CR)); [dd.rectangle((x - 15, y, x + 15, y + 8), fill=BL) for y in range(30, h, 48)]
dd.rectangle((w - 15, 0, w, h), fill=BL); dd.rectangle((0, 0, w, 16), fill=BL); [dd.rectangle((k, 22, k + 12, 38), fill=BL) for k in range(0, w, 24)]; dd.rectangle((0, h - 24, w, h), fill=(206, 196, 178)); kr('arkada', d, g)
w, h, d, g, dd, dg = tu('galeria', .96)       # галерията: редица арки с рисувани рамки
for i in range(4):
    x = i * w / 4; proz(dd, dg, x + 34, 74, x + w / 4 - 34, h - 76, BL, ST, SV, 10, pr=1, red=3); dd.rectangle((x - 8, 40, x + 8, h), fill=BL); dd.rectangle((x - 3, 50, x + 3, h - 8), fill=(206, 150, 60)); ram(dd, x + 22, h - 58, x + w / 4 - 22, h - 16, 5); dd.rectangle((x + 34, h - 48, x + w / 4 - 34, h - 26), fill=t3(ZE)); dd.polygon([(x + w / 8, 36), (x + w / 8 + 14, 50), (x + w / 8, 64), (x + w / 8 - 14, 50)], fill=(222, 170, 70))
dd.rectangle((0, 0, w, 12), fill=BL); dd.rectangle((0, 12, w, 22), fill=t3(ZE)); dd.rectangle((0, 22, w, 30), fill=BL); kr('galeria', d, g)
def kula(n, okno):        # страна от осмостен: бял кант, остра рамка, прозорец, пояси
    w, h, d, g, dd, dg = tu(n); [dd.rectangle((x, 0, x + 13, h), fill=BL) for x in (0, w - 14)]
    for y in (0, 150, h - 22): dd.rectangle((0, y, w, y + 20), fill=BL)
    [dd.polygon([(x, 52), (x + 14, 28), (x + 28, 52)], fill=BL) for x in range(18, w - 30, 32)]; [dd.ellipse((x, 70, x + 34, 104), outline=BL, width=7) for x in range(28, w - 50, 54)]; dd.rectangle((14, 120, w - 14, 134), fill=t3(ZE))
    if okno: dd.polygon([(34, 250), (w / 2, 176), (w - 34, 250)], fill=BL); dd.polygon([(56, 244), (w / 2, 196), (w - 56, 244)], fill=t3(CR, .8)); ram(dd, 44, 250, w - 44, h - 50, 9); proz(dd, dg, w / 2 - 34, 276, w / 2 + 34, h - 62, BL, ST, SV, 8, pr=1, red=5)
    else: ram(dd, 36, 190, w - 36, h - 44, 9); dd.polygon([(w / 2, 204), (w - 52, 340), (w / 2, h - 60), (52, 340)], fill=BL); dd.polygon([(w / 2, 232), (w - 72, 340), (w / 2, h - 88), (72, 340)], fill=t3(CR)); proz(dd, dg, w / 2 - 17, 290, w / 2 + 17, 390, BL, ST, SV, 6)
    kr(n, d, g, (1.1, .9))
kula('kula', True); kula('golyama', False)
w, h, d, g, dd, dg = tu('koko'); dd.rectangle((0, 0, w, h), fill=t3(ZE))
for k, f in enumerate((BL, t3(CR), BL, t3(ZE, 1.1), BL)): e = k * 17; dd.pieslice((e, e * 1.25, w - e, 2 * h - e * 1.25), 180, 360, fill=f)
dd.pieslice((86, 108, w - 86, 2 * h - 108), 180, 360, fill=t3(CR)); kr('koko', d, g)
w, h, d, g, dd, dg = tu('shatra', 1.02)       # шатрата: бели ръбове, стрели, малки прозорци
[dd.rectangle((x, 0, x + 12, h), fill=BL) for x in (0, w - 13)]; [(dd.line([(20, y), (w / 2, y - 60), (w - 20, y)], fill=BL, width=9), dd.line([(20, y + 16), (w / 2, y - 44), (w - 20, y + 16)], fill=t3(ZE), width=6), dd.ellipse((w / 2 - 12, y - 24, w / 2 + 12, y), fill=(226, 176, 72))) for y in range(90, h, 84)]; proz(dd, dg, w / 2 - 20, h - 96, w / 2 + 20, h - 22, BL, ST, SV, 8); kr('shatra', d, g, (1.1, .9))
w, h, d, g, dd, dg, _ = A.cell('pokriv', t3(ZE)); A.shum(d, ZE, 32, 32, 8, 3, .8); dd = ImageDraw.Draw(d); [(dd.rectangle((x, 0, x + 4, h), fill=t3(ZE, 1.3)), dd.line((x + 6, 0, x + 6, h), fill=t3(ZE, .6), width=2)) for x in range(0, w, 32)]; patina(A, d, 12, (.82, .97)); cvetno(d, g, (.4, .3)); A.put('pokriv', d, g)
w, h, d, g, dd, dg = tu('tuhla'); kr('tuhla', d, g)
def kup(n, f):
    w, h, d, g, dd, dg, _ = A.cell(n); f(dd, w, h); a = np.asarray(d).astype(np.float32) * (1 + rnd.normal(0, .018, (h, w, 1))); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); cvetno(d, g, (1.15, 1.0)); A.put(n, d, g)
def ivici(c1, c2, n=4, kant=None):
    def f(dd, w, h):
        b = w / n
        for i in range(n): dd.rectangle((i * b, 0, (i + .5) * b, h), fill=c1); dd.rectangle(((i + .5) * b, 0, (i + 1) * b, h), fill=c2); dd.line((i * b + 3, 0, i * b + 3, h), fill=t3(c1, 1.3), width=5); dd.line(((i + .5) * b - 3, 0, (i + .5) * b - 3, h), fill=t3(c1, .6), width=5); dd.line(((i + 1) * b - 3, 0, (i + 1) * b - 3, h), fill=t3(c2, .7), width=4)
    return f
def romb(c1, c2, c3, n=4, m=6):
    def f(dd, w, h):
        dd.rectangle((0, 0, w, h), fill=c1); a, b = w / n, h / m
        for j in range(m + 1):
            for i in range(-1, n + 1): x, y = (i + .5 * (j % 2) + .5) * a, (j + .5) * b; dd.polygon([(x, y - b), (x + a / 2, y), (x, y + b), (x - a / 2, y)], fill=c2 if j % 2 else c1, outline=c3); dd.polygon([(x, y - b * .6), (x + a * .28, y), (x, y + b * .1), (x - a * .28, y)], fill=t3(c2 if j % 2 else c1, 1.3)); dd.line([(x - a / 2, y), (x, y + b), (x + a / 2, y)], fill=t3(c1, .55), width=4)
    return f
def zig(c1, c2, n=4, m=8):
    def f(dd, w, h):
        dd.rectangle((0, 0, w, h), fill=c2); a, b = w / n, h / m
        for j in range(-1, m + 1): p = [(i * a / 2, (j + (i % 2) * .9) * b) for i in range(2 * n + 1)]; dd.polygon(p + [(x, y + b * .5) for x, y in p[::-1]], fill=c1)
    return f
kup('k_zb', ivici((46, 132, 78), (238, 226, 180))); kup('k_sb', ivici((40, 106, 190), (240, 240, 236))); kup('k_rz', romb((150, 48, 38), (56, 116, 70), (70, 30, 26))); kup('k_zh', romb((206, 170, 50), (84, 134, 58), (70, 80, 30), 4, 7)); kup('k_tb', zig((44, 140, 150), (240, 236, 222))); kup('k_cb', ivici((184, 54, 42), (240, 226, 196)))
w, h, d, g, dd, dg, _ = A.cell('zlato', (228, 176, 64)); [(dd.rectangle((x, 0, x + 4, h), fill=(255, 214, 110)), dd.line((x + 14, 0, x + 14, h), fill=(170, 120, 40), width=3)) for x in range(0, w, 16)]; A.svetni(d, g, (0, 1), (1.2, 1), LZ, base=.2); A.put('zlato', d, g)
w, h, d, g, dd, dg, _ = A.cell('kap', BL); A.shum(d, np.array(BL) * .97, 64, 64, 3, 2, .95); kr('kap', d, g, (.9, .8))
w, h, d, g, dd, dg = tu('poyas'); dd.rectangle((0, 0, w, 14), fill=BL); dd.rectangle((0, h - 14, w, h), fill=BL); [(dd.polygon([(x, 48), (x + 24, 22), (x + 48, 48), (x + 24, 74)], fill=BL), dd.polygon([(x + 10, 48), (x + 24, 34), (x + 38, 48), (x + 24, 62)], fill=t3(ZE) if (x // 64) % 2 else (222, 170, 66))) for x in range(8, w, 64)]; kr('poyas', d, g)
w, h, d, g, dd, dg = tu('friz'); dd.rectangle((0, 0, w, 20), fill=BL); dd.rectangle((0, 20, w, 30), fill=t3(ZE)); [dd.rectangle((x, 34, x + 16, 56), fill=BL) for x in range(0, w, 32)]; dd.rectangle((0, 62, w, 72), fill=BL); kr('friz', d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((132, 126, 120)), 16, 25, 8, 4, .8); A.svetni(d, g, (0, 1), (.2, .2)); A.put('ploch', d, g)
w, h, d, g, dd, dg, _ = A.cell('zl', (238, 190, 78)); dg.rectangle((0, 0, w, h), fill=(236, 172, 70)); A.put('zl', d, g)
w, h, d, g, dd, dg, _ = A.cell('vrata', (70, 46, 34)); dg.rectangle((0, 0, w, h), fill=(150, 92, 40)); dd.line((w / 2, 0, w / 2, h), fill=(30, 20, 16), width=4); A.put('vrata', d, g)
w, h, d, g, dd, dg, _ = A.cell('stap', (206, 196, 178)); [dd.rectangle((0, y, w, y + 4), fill=(130, 122, 108)) for y in range(0, h, 16)]; kr('stap', d, g, (.6, .6))
A.zapishi(); webp('vasiliy')
