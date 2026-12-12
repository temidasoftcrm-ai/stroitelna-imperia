# Атлас за НАШИЯ курорт „Езерото“ v2 (по Bellagio, без имена и лога): по-реалистична кремава фасада (пиластри, корнизи, прозорци със зеленикаво стъкло), горни етажи с арки, италиански аркади, балюстрада, теракота. python3 nash_atlas_bellagio.py
from uni_vegas import *
EX = dict(fasg=(1160, 864, 640, 256), arkadi=(1160, 1128, 640, 256), balust=(1808, 864, 232, 96), shtuk=(1808, 968, 232, 232))
A, rnd, K = vegas_atlas('bellagio', 1998, (222, 204, 174), .5, (236, 224, 200), EX, krem=True)
KR = np.array((226, 212, 186)); ST = (78, 102, 104); SV = (255, 214, 150)
def shtukatura(n, k=1.0): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, KR * k, 8, 16, 3, 2.4, .99); patina(A, d, 14, (.9, .97)); return w, h, d, g, ImageDraw.Draw(d), dg
# fas: 24 м × 12 м = 8 оси × 4 етажа; двойки прозорци, пиластри между осите, тънък корниз на всеки 4 етажа
w, h, d, g, dd, dg = shtukatura('fas'); fh, bw = h / 4, w / 8
for f in range(4):
    y = f * fh
    for i in range(8):
        x = i * bw; s = rnd.uniform(.9, 1.1)
        for o in (.18, .54): x0, x1 = x + bw * o, x + bw * (o + .28); dd.rectangle((x0 - 3, y + 30, x1 + 3, y + fh - 18), fill=t3(KR, 1.08)); dd.rectangle((x0, y + 34, x1, y + fh - 22), fill=t3(ST, s)); dd.line((x0, y + 34, x1, y + 34), fill=t3(ST, .6), width=3); rnd.random() < .5 and dg.rectangle((x0, y + 34, x1, y + fh - 22), fill=t3(SV, rnd.uniform(.45, .9)))
        dd.rectangle((x + bw * .42 - 1, y + 30, x + bw * .54 - 1, y + fh - 18), fill=t3(KR, .97))
    dd.line((0, y + fh - 14, w, y + fh - 14), fill=t3(KR, 1.12), width=4); dd.line((0, y + fh - 10, w, y + fh - 10), fill=t3(KR, .82), width=2)
for i in range(9): x = i * bw; dd.rectangle((x - 5, 0, x + 5, h), fill=t3(KR, 1.06)); dd.line((x + 6, 0, x + 6, h), fill=t3(KR, .8), width=2)
dd.rectangle((0, 0, w, 7), fill=t3(KR, 1.14)); dd.line((0, 8, w, 8), fill=t3(KR, .72), width=3); A.put('fas', d, g)
# fasg: най-горните етажи — арки, балкони, тежък корниз
w, h, d, g, dd, dg = shtukatura('fasg', 1.02); bw = w / 8
for i in range(8):
    cx = (i + .5) * bw; proz(dd, dg, cx - 22, 70, cx + 22, 190, KR, ST, SV, 6, False, 1, 1); dd.rectangle((cx - 30, 192, cx + 30, 204), fill=t3(KR, 1.12)); [dd.line((cx + o, 204, cx + o, 232), fill=t3(KR, 1.1), width=3) for o in range(-26, 27, 9)]; dd.rectangle((cx - 30, 232, cx + 30, 238), fill=t3(KR, 1.12))
for i in range(9): x = i * bw; dd.rectangle((x - 7, 40, x + 7, h), fill=t3(KR, 1.08))
dd.rectangle((0, 0, w, 26), fill=t3(KR, 1.14)); [dd.rectangle((x, 26, x + 8, 38), fill=t3(KR, 1.05)) for x in range(0, w, 20)]; dd.line((0, 40, w, 40), fill=t3(KR, .7), width=3); A.svetni(d, g, (0, 1), (.0, .9), ((1, .9, .7),) * 2, np.asarray(g).sum(2) < 60, base=.05); A.put('fasg', d, g)
# arkadi: италианският подиум — арки, колонки, жълтеникава светлина
w, h, d, g, dd, dg = shtukatura('arkadi', 1.0)
for i in range(6): cx = (i + .5) * w / 6; dd.polygon(arka(cx - 38, 70, cx + 38, h), fill=t3(KR, 1.1)); dd.polygon(arka(cx - 30, 78, cx + 30, h), fill=(70, 60, 50)); dg.polygon(arka(cx - 30, 78, cx + 30, h), fill=(255, 200, 120)); proz(dd, dg, cx - 12, 16, cx + 12, 54, KR, ST, SV, 4)
dd.rectangle((0, 58, w, 66), fill=t3(KR, 1.12)); A.put('arkadi', d, g)
w, h, d, g, dd, dg = shtukatura('balust', 1.06); [dd.ellipse((x + 3, 18, x + 13, h - 14), fill=t3(KR, .82)) for x in range(0, w, 16)]; dd.rectangle((0, 0, w, 14), fill=t3(KR, 1.14)); dd.rectangle((0, h - 12, w, h), fill=t3(KR, 1.1)); A.put('balust', d, g)
w, h, d, g, dd, dg = shtukatura('shtuk'); A.svetni(d, g, (0, 1), (.4, .3)); A.put('shtuk', d, g)
A.zapishi(); webp('bellagio')
