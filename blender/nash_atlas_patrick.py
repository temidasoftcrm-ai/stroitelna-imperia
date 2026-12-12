# Атлас за НАШАТА катедрала „Св. Патрик“, Ню Йорк (11.12.2026): бял мрамор, шиферен покрив, ажурни шпилове (клетките са по nash_atlas_notredame.py). python3 nash_atlas_patrick.py
from uni_atlas3 import *
R = dict(gorni=(0, 0, 256, 512), tribuna=(264, 0, 256, 384), nef=(528, 0, 256, 448), kula=(792, 0, 448, 768), portal=(1248, 0, 512, 512), dvoen=(0, 520, 512, 512), rozeta=(1248, 520, 448, 448), krale=(0, 1040, 768, 112), arkatura=(776, 776, 464, 256), olovo=(528, 456, 256, 312), kontra=(1768, 0, 128, 512), kap=(1904, 0, 128, 128), friz=(776, 1040, 464, 72), balust=(776, 1120, 464, 64), igla=(1704, 520, 128, 448), zid=(0, 1160, 512, 384), fronton=(520, 1192, 384, 288), ploch=(1840, 520, 200, 256), figura=(1904, 136, 128, 128), vitraj=(912, 1192, 224, 288), patina=(1904, 272, 128, 128), shpil=(0, 1560, 256, 480), osmo=(264, 1560, 192, 400), treva=(464, 1560, 128, 128), dyrvo=(600, 1560, 128, 128))
A = Atlas('patrick', R, seed=1879); rnd = A.rnd; K = Kam(A, (196, 192, 182), ((1.0, 0.92, 0.78), (0.96, 0.92, 0.86))); T = K.T; OL = np.array((84, 92, 100)); ST = (46, 50, 66)
VC = ((70, 90, 190), (190, 60, 60), (230, 170, 70), (90, 60, 160), (70, 150, 130))
def vitr(dd, dg, x0, y0, x1, y1, n=2, pat=True):      # готически прозорец: n ланцета + розетка, витражи нощем
    W = x1 - x0; dd.polygon(arka(x0 - 9, y0 - 12, x1 + 9, y1, True), fill=t3(T, 1.15)); dd.line(arka(x0 - 9, y0 - 12, x1 + 9, y1, True), fill=t3(T, .6), width=3); dd.polygon(arka(x0, y0, x1, y1, True), fill=t3(T, .84)); b = W / n; yl = y0 + W * .72
    for i in range(n):
        a, c = x0 + i * b + 5, x0 + (i + 1) * b - 5; dd.polygon(arka(a, yl, c, y1, True), fill=ST)
        dg.polygon(arka(a, yl, c, y1, True), fill=(255, 190, 110))
        for y in range(int(yl + b * .8), int(y1), 16): [dg.rectangle((a + 2 + k * (c - a) / 2, y, a + (k + 1) * (c - a) / 2 - 1, y + 13), fill=t3(VC[int(rnd.integers(0, 5))], rnd.uniform(.8, 1.2))) for k in range(2)]; dd.line((a, y, c, y), fill=(70, 70, 84), width=2)
    r = W * .20; cx, cy = (x0 + x1) / 2, y0 + W * .50
    for q, f in ((dd, ST), (dg, (90, 110, 220))): q.ellipse((cx - r, cy - r, cx + r, cy + r), fill=f)
    [dd.line((cx, cy, cx + r * math.cos(k * math.pi / 3), cy + r * math.sin(k * math.pi / 3)), fill=t3(T, .9), width=3) for k in range(6)]
w, h, d, g, dd, dg = K.st('gorni', 1.0); vitr(dd, dg, 44, 60, w - 44, h - 40); patina(A, d, 8); K.kr('gorni', d, g, (.6, .6))
w, h, d, g, dd, dg = K.st('tribuna', 1.0); vitr(dd, dg, 52, 50, w - 52, h - 70, 2); patina(A, d, 6); K.kr('tribuna', d, g, (.7, .5))
w, h, d, g, dd, dg = K.st('nef', 1.0); dd.polygon([(20, 110), (w / 2, 8), (w - 20, 110)], fill=t3(T, 1.14)); dd.polygon([(44, 106), (w / 2, 26), (w - 44, 106)], fill=t3(T, .86)); vitr(dd, dg, 44, 86, w - 44, h - 110, 3); dd.rectangle((0, h - 46, w, h - 38), fill=t3(T, 1.15)); dd.rectangle((0, h - 38, w, h - 33), fill=t3(T, .6)); patina(A, d, 8); K.kr('nef', d, g, (.8, .5))
w, h, d, g, dd, dg = K.st('kula', 1.0)      # кулите: два високи отвора с жалузи
relef(d, lambda dr: ([dr.polygon(arka(x - 92 + k * 12, 40 + k * 16, x + 92 - k * 12, h - 50, True), fill=235 - 45 * (k % 2) - k * 18) for x in (w * .27, w * .73) for k in range(4)], [dr.rectangle((x - 9, 0, x + 9, h), fill=240) for x in (8, w / 2, w - 8)], dr.rectangle((0, h - 34, w, h - 18), fill=240)), 3.2); dd = ImageDraw.Draw(d)
for x in (w * .27, w * .73):
    dd.polygon(arka(x - 52, 108, x + 52, h - 52, True), fill=(40, 40, 46)); dg.polygon(arka(x - 52, 108, x + 52, h - 52, True), fill=(120, 80, 36)); dd.rectangle((x - 5, 150, x + 5, h - 52), fill=t3(T, 1.05)); [dd.line((x - 52, y, x + 52, y + 5), fill=(96, 92, 88), width=7) for y in range(210, h - 60, 30)]
patina(A, d, 20); K.kr('kula', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('portal', 1.0)      # портал: вложени заострени архиволти, тимпан с фигури, две врати, редица светци
def prt(dr):
    for k in range(6): dr.polygon(arka(36 + k * 17, 18 + k * 22, w - 36 - k * 17, h, True), fill=240 if k % 2 == 0 else 110)
    [dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=245) for k in (1, 3) for x, y in arka(44 + k * 17, 30 + k * 22, w - 44 - k * 17, h - 190, True, 16)]
    dr.polygon(arka(140, 150, w - 140, 330, True), fill=80); chovek(dr, w / 2, 262, 96, rnd, 240); [chovek(dr, w / 2 + x, 262, 58, rnd, 225) for x in (-58, 58)]; dr.rectangle((140, 264, w - 140, 272), fill=240); tylpa_x(dr, 146, w - 146, 322, 46, 9)
    [chovek(dr, x, 452, 112, rnd, 235) for x in (54, 88, 122, w - 122, w - 88, w - 54)]; dr.rectangle((30, 456, 138, h), fill=200); dr.rectangle((w - 138, 456, w - 30, h), fill=200)
def tylpa_x(dr, a, c, y, hh, n): [chovek(dr, a + (i + .5) * (c - a) / n, y, hh * rnd.uniform(.9, 1.04), rnd) for i in range(n)]
relef(d, prt, 3.4); dd = ImageDraw.Draw(d)
for a, c in ((146, w / 2 - 9), (w / 2 + 9, w - 146)): dd.rectangle((a, 330, c, h), fill=(104, 64, 38)); dg.rectangle((a, 330, c, h), fill=(150, 86, 36)); [dd.line((x, 330, x, h), fill=(66, 40, 26), width=3) for x in np.arange(a, c, 20)]; [dd.arc((x - 22, y - 22, x + 22, y + 22), 0, 360, fill=(52, 46, 44), width=4) for x in (a + 26, c - 26) for y in (376, 440)]
K.kr('portal', d, g, (1.3, .9))
w, h, d, g, dd, dg = K.st('dvoen', 1.0); dd.polygon(arka(40, 30, w - 40, h - 40), fill=t3(T, 1.12)); dd.line(arka(40, 30, w - 40, h - 40), fill=t3(T, .62), width=5); dd.polygon(arka(58, 50, w - 58, h - 40), fill=t3(T, .88)); [vitr(dd, dg, x, 190, x + 150, h - 46, 2) for x in (86, w - 236)]; r = 44
for q, f in ((dd, ST), (dg, (110, 120, 230))): q.ellipse((w / 2 - r, 90, w / 2 + r, 90 + 2 * r), fill=f)
[dd.line((w / 2, 134, w / 2 + r * math.cos(k * math.pi / 4), 134 + r * math.sin(k * math.pi / 4)), fill=t3(T, .95), width=5) for k in range(8)]; patina(A, d, 14); K.kr('dvoen', d, g, (.9, .7))
w, h, d, g, dd, dg = K.st('rozeta', 1.04); c = w / 2; dd.ellipse((4, 4, w - 4, h - 4), fill=t3(T, 1.14)); dd.ellipse((16, 16, w - 16, h - 16), fill=ST); dg.ellipse((16, 16, w - 16, h - 16), fill=(60, 50, 130))
for r0, r1, n in ((60, 120, 12), (126, 206, 24)):
    for k in range(n): a0, a1 = 2 * math.pi * (k + .1) / n, 2 * math.pi * (k + .9) / n; p = [(c + r0 * math.cos(a0), c + r0 * math.sin(a0)), (c + r1 * math.cos(a0), c + r1 * math.sin(a0)), (c + r1 * 1.02 * math.cos((a0 + a1) / 2), c + r1 * 1.02 * math.sin((a0 + a1) / 2)), (c + r1 * math.cos(a1), c + r1 * math.sin(a1)), (c + r0 * math.cos(a1), c + r0 * math.sin(a1))]; C_ = VC[(k * 2 + n // 12) % 5]; dg.polygon(p, fill=t3(C_, 1.25)); dd.polygon(p, fill=t3(C_, .42))
for k in range(12): a = 2 * math.pi * k / 12; dd.line((c + 40 * math.cos(a), c + 40 * math.sin(a), c + 120 * math.cos(a), c + 120 * math.sin(a)), fill=t3(T, 1.08), width=6)
for k in range(24): a = 2 * math.pi * k / 24; dd.line((c + 124 * math.cos(a), c + 124 * math.sin(a), c + 208 * math.cos(a), c + 208 * math.sin(a)), fill=t3(T, 1.08), width=6)
for r_ in (44, 123, 208): dd.ellipse((c - r_, c - r_, c + r_, c + r_), outline=t3(T, 1.12), width=8); dg.ellipse((c - r_, c - r_, c + r_, c + r_), outline=(60, 44, 24), width=8)
dd.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(150, 80, 60)); dg.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(255, 190, 90)); m = (np.hypot(*(np.mgrid[0:h, 0:w] - c)) > 216); A.svetni(d, g, (0, 1), (.9, .9), K.LZ, m, base=.12); A.put('rozeta', d, g)
w, h, d, g, dd, dg = K.st('krale', 1.0, 112, 300); relef(d, lambda dr: [(dr.rectangle((x + 2, 12, x + 30, h - 10), fill=30), dr.rectangle((x - 3, 4, x + 3, h), fill=230), chovek(dr, x + 16, h - 12, 82, rnd, 240)) for x in range(0, w, 32)], 3.2); K.kr('krale', d, g, (1.2, 1.0))
w, h, d, g, dd, dg = K.st('arkatura', 1.04); n = 8; b_ = w / n
for i in range(n): dd.polygon(arka(i * b_ + 7, 30, (i + 1) * b_ - 7, h - 10, True), fill=(62, 60, 62)); dg.polygon(arka(i * b_ + 7, 30, (i + 1) * b_ - 7, h - 10, True), fill=(140, 96, 48)); dd.line((i * b_ + b_ / 2, 60, i * b_ + b_ / 2, h - 10), fill=t3(T, 1.08), width=5); dd.line((i * b_, 30, i * b_, h), fill=t3(T, 1.16), width=8)
K.kr('arkatura', d, g, (1.2, 1.0))
w, h, d, g, dd, dg, _ = A.cell('olovo', t3(OL)); A.shum(d, OL, 78, 32, 6, 3, .85); dd = ImageDraw.Draw(d); [(dd.rectangle((x, 0, x + 4, h), fill=t3(OL, 1.22)), dd.line((x + 6, 0, x + 6, h), fill=t3(OL, .65), width=2)) for x in range(0, w, 32)]; patina(A, d, 14, (.84, .97)); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 12), fill=t3(OL, 1.15)); A.svetni(d, g, (0, 1), (.16, .1)); A.put('olovo', d, g)
w, h, d, g, dd, dg = K.st('kontra', 1.0, 24, 64); patina(A, d, 8); dd = ImageDraw.Draw(d); [(dd.rectangle((0, y, w, y + 8), fill=t3(T, 1.16)), dd.rectangle((0, y + 8, w, y + 12), fill=t3(T, .6))) for y in (120, 300)]; K.kr('kontra', d, g, (1.0, .6))
w, h, d, g, dd, dg = K.st('kap', 1.05, 64, 128); K.kr('kap', d, g, (.8, .7))
w, h, d, g, dd, dg = K.st('friz', 1.04, 100, 200); relef(d, lambda dr: (dr.rectangle((0, 0, w, 14), fill=250), [dr.ellipse((x + 3, 22, x + 26, 60), fill=225) for x in range(0, w, 29)]), 3); K.kr('friz', d, g, (1, .8))
w, h, d, g, dd, dg = K.st('balust', 1.06, 100, 200); [dd.ellipse((x + 5, 14, x + 25, 48), fill=(84, 80, 76)) for x in range(0, w, 29)]; dd.rectangle((0, 0, w, 8), fill=t3(T, 1.18)); K.kr('balust', d, g, (1, .9))
w, h, d, g, dd, dg, _ = A.cell('igla', t3(OL, .95)); relef(d, lambda dr: ([dr.rectangle((x - 5, 0, x + 5, h), fill=240) for x in (4, w - 4)], [dr.polygon(arka(24, y + 10, w - 24, y + 90, True), fill=30) for y in range(0, h, 112)]), 3); A.svetni(d, g, (0, 1), (.8, .7), ((1, .86, .6),) * 2); A.put('igla', d, g)
w, h, d, g, dd, dg = K.st('zid', 1.0); patina(A, d, 16); K.kr('zid', d, g, (.8, .5))
w, h, d, g, dd, dg = K.st('fronton', 1.0); relef(d, lambda dr: (dr.polygon([(0, h), (w / 2, 0), (w, h)], fill=240), dr.polygon([(26, h - 12), (w / 2, 34), (w - 26, h - 12)], fill=90), dr.ellipse((w / 2 - 50, 128, w / 2 + 50, 228), fill=230)), 3)
dd = ImageDraw.Draw(d)
for q, f in ((dd, ST), (dg, (150, 110, 220))): q.ellipse((w / 2 - 38, 140, w / 2 + 38, 216), fill=f)
[dd.line((w / 2, 178, w / 2 + 38 * math.cos(k * math.pi / 3), 178 + 38 * math.sin(k * math.pi / 3)), fill=t3(T), width=5) for k in range(6)]; K.kr('fronton', d, g, (.8, .7))
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((166, 158, 144)), 32, 32, 6, 3, .86); A.svetni(d, g, (0, 1), (.16, .16)); A.put('ploch', d, g)
w, h, d, g, dd, dg = K.st('figura', 1.02, 128, 128, 3); K.kr('figura', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('vitraj', 1.0); vitr(dd, dg, 40, 40, w - 40, h - 16, 2); K.kr('vitraj', d, g, (.8, .6))
w, h, d, g, dd, dg, _ = A.cell('patina'); A.shum(d, np.array((108, 146, 128)), 64, 64, 4, 5, .9); A.svetni(d, g, (0, 1), (.7, .7), ((1, .86, .6),) * 2); A.put('patina', d, g)
w, h, d, g, dd, dg = K.st('shpil', 1.02, 30, 64)      # ажурният шпил: ребра, розетки, пояси
relef(d, lambda dr: ([dr.rectangle((x - 9, 0, x + 9, h), fill=245) for x in (4, w - 4)], [(dr.rectangle((0, y, w, y + 10), fill=240), dr.ellipse((w / 2 - 44, y + 22, w / 2 + 44, y + 78), fill=220), dr.ellipse((w / 2 - 28, y + 32, w / 2 + 28, y + 68), fill=20)) for y in range(0, h, 96)]), 3.2); K.kr('shpil', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('osmo', 1.02); dd.polygon([(16, 110), (w / 2, 6), (w - 16, 110)], fill=t3(T, 1.14)); dd.polygon([(40, 104), (w / 2, 34), (w - 40, 104)], fill=t3(T, .8)); proz(dd, dg, 54, 84, w - 54, h - 40, T, (42, 42, 50), (150, 110, 64), 11, True, pr=1); [dd.line((54, y, w - 54, y + 5), fill=(100, 98, 96), width=6) for y in range(190, h - 44, 26)]; [dd.rectangle((x, 0, x + 12, h), fill=t3(T, 1.12)) for x in (0, w - 13)]; K.kr('osmo', d, g, (1.1, 1.0))
for n, c in (('treva', (80, 116, 56)), ('dyrvo', (58, 96, 46))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('patrick')
