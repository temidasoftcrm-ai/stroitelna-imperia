# Атлас за НАШАТА „Prairie Exchange“ (13.12.2026, Чикаго — по сградата на борсата в края на LaSalle St, без реални имена и лога; арт деко 1930):
#   сив варовик, непрекъснати вертикални пиластри, тъмни вдлъбнати прозорци с метални парапетни пана (шеврони), каменна база, порталът с наш надпис,
#   двете релефни фигури (жътварка със сноп и сеяч с кош) около часовника, назъбени парапети, корона с високи прозорци, пирамидален покрив,
#   циферблат, алуминиевата статуя. Нощем: прозорци, осветен портал, корона и часовник.   python3 nash_atlas_board_of_trade.py
from uni_atlas_ny import *
R = dict(fas=(0, 0, 768, 1032), krona=(776, 0, 768, 360), baza=(776, 368, 768, 616), parapet=(776, 992, 768, 96), portal=(0, 1040, 640, 1000),
         sat=(1552, 0, 256, 256), krov_p=(1816, 0, 224, 224), kamak=(1552, 264, 128, 128), pil=(1688, 264, 64, 512), pokriv=(1760, 264, 128, 128),
         statuya=(1896, 264, 128, 128), avia=(1552, 400, 48, 48), trotoar=(1760, 400, 256, 256), asfalt=(1760, 664, 256, 256), dyrvo=(1552, 928, 128, 128),
         stvol=(1688, 928, 64, 64), zad=(776, 1096, 768, 512), lampa=(1552, 456, 48, 48))
A = Atlas('board_of_trade', R, seed=1930); rnd = A.rnd
K = np.array((176, 172, 162)); KM = Kam(A, K, ((1, .86, .62), (1, .9, .72)))          # варовик, топла прожекторна светлина
MET = (66, 70, 70); STK = (44, 52, 60)
def prozorec(dd, dg, x0, y0, x1, y1, pal=.45):
    dd.rectangle((x0, y0, x1, y1), fill=t3(STK, rnd.uniform(.85, 1.2))); dd.polygon([(x0, y0), (x0 + (x1 - x0) * .6, y0), (x0, y0 + (y1 - y0) * .4)], fill=t3(STK, 1.45))
    dd.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(96, 98, 96), width=3); dd.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(96, 98, 96), width=3)
    if rnd.random() < .3: dd.rectangle((x0, y0, x1, y0 + (y1 - y0) * rnd.uniform(.2, .5)), fill=t3((168, 160, 140), rnd.uniform(.8, 1)))
    if rnd.random() < pal: c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; dg.rectangle((x0, y0, x1, y1), fill=t3(c, rnd.uniform(.6, 1.0)))
def shevron(dd, x0, y0, x1, y1):
    """Метално парапетно пано с арт деко шеврони."""
    dd.rectangle((x0, y0, x1, y1), fill=MET); c = (x0 + x1) / 2
    for k in range(3): yy = y0 + (y1 - y0) * (.25 + .25 * k); dd.line((x0 + 4, yy + 8, c, yy - 6, x1 - 4, yy + 8), fill=(110, 112, 104), width=3)
# --- фасадата: 6 оси по 2,9 м × 6 етажа по 3,9 м; пиласт между всяка ос (широк на всеки 2)
w, h, d, g, dd, dg = KM.st('fas', 1.0, 28, 64); BW, FH = w / 6, h / 6
for i in range(6):
    x0, x1 = i * BW + BW * .2, (i + 1) * BW - BW * .2; dd.rectangle((x0 - 3, 0, x1 + 3, h), fill=t3(K, .62))           # вдлъбнатата вертикална ивица
    for f in range(6):
        yb = h - f * FH; prozorec(dd, dg, x0 + 4, yb - FH * .92, x1 - 4, yb - FH * .30); shevron(dd, x0 + 2, yb - FH * .27, x1 - 2, yb - FH * .03)
for i in range(7): x = i * BW; dd.line((x, 0, x, h), fill=t3(K, 1.12), width=3)
KM.kr('fas', d, g, (.35, .2))
# --- короната: високи тесни прозорци с наклонени каменни рамки (шеврони), между тях пиластри; свети отвътре и прожектори отвън
w, h, d, g, dd, dg = KM.st('krona', 1.06, 24, 64); BW = w / 6
for i in range(6):
    x0, x1 = i * BW + BW * .28, (i + 1) * BW - BW * .28; dd.rectangle((x0 - 6, h * .12, x1 + 6, h * .94), fill=t3(K, .72))
    dd.polygon([(x0, h * .30), ((x0 + x1) / 2, h * .16), (x1, h * .30), (x1, h * .9), (x0, h * .9)], fill=STK); dg.polygon([(x0, h * .30), ((x0 + x1) / 2, h * .16), (x1, h * .30), (x1, h * .9), (x0, h * .9)], fill=(255, 214, 150))
    for k in range(1, 4): y = h * (.3 + .15 * k); dd.line((x0, y, x1, y), fill=(96, 98, 96), width=3); dg.line((x0, y, x1, y), fill=(120, 96, 60), width=3)
dd.rectangle((0, 0, w, h * .06), fill=t3(K, 1.15)); dd.rectangle((0, h * .94, w, h), fill=t3(K, .85))
KM.kr('krona', d, g, (.9, .7))
# --- базата: 6 оси × 14 м (висок партер с бронзови витрини, полуетаж, каменен пояс)
w, h, d, g, dd, dg = KM.st('baza', .98, 32, 80); BW = w / 6; m = h / 14
for i in range(6):
    x0, x1 = i * BW + BW * .14, (i + 1) * BW - BW * .14
    dd.rectangle((x0 - 6, h - 7.2 * m, x1 + 6, h), fill=t3(K, .7)); dd.rectangle((x0, h - 6.8 * m, x1, h - .3 * m), fill=(92, 74, 46)); dd.rectangle((x0 + 6, h - 6.3 * m, x1 - 6, h - .5 * m), fill=(48, 54, 60))
    dg.rectangle((x0 + 6, h - 6.3 * m, x1 - 6, h - .5 * m), fill=t3((255, 220, 160), rnd.uniform(.7, .95)))
    for k in (1, 2): x = x0 + (x1 - x0) * k / 3; dd.line((x, h - 6.3 * m, x, h - .5 * m), fill=(140, 112, 70), width=4)
    dd.line((x0 + 6, h - 4.9 * m, x1 - 6, h - 4.9 * m), fill=(140, 112, 70), width=4); shevron(dd, x0 + 6, h - 8.6 * m, x1 - 6, h - 7.5 * m)
    prozorec(dd, dg, x0 + 10, h - 12.6 * m, x1 - 10, h - 8.9 * m, .5)
dd.rectangle((0, h - 13.4 * m, w, h - 13.0 * m), fill=t3(K, .78)); dd.rectangle((0, 0, w, .5 * m), fill=t3(K, 1.12)); dd.rectangle((0, h - .3 * m, w, h), fill=(96, 92, 86))
KM.kr('baza', d, g, (.75, .25))
# --- назъбеният арт деко парапет над отстъпите
w, h, d, g, dd, dg = KM.st('parapet', 1.05, 16, 48); BW = w / 6
for i in range(6):
    c = (i + .5) * BW
    for k, s in enumerate((.42, .3, .18)): dd.rectangle((c - BW * s, h * (.55 - .2 * k), c + BW * s, h), fill=t3(K, 1.0 + .04 * k))
    dd.rectangle((c - 4, h * .1, c + 4, h), fill=t3(K, .8))
dd.rectangle((0, h * .85, w, h), fill=t3(K, .9)); KM.kr('parapet', d, g, (.6, .5))
# --- порталът: 18 м × 28 м (входът 0–11 м, надписът, полето на часовника с двете фигури, фриз)
w, h, d, g, dd, dg = KM.st('portal', 1.04, 36, 90); m = h / 28; X = lambda xm: w / 2 + xm * w / 18; Yv = lambda ym: h - ym * m
dd.rectangle((X(-5.6), Yv(11.6), X(5.6), Yv(0)), fill=t3(K, .7))                                                  # рамката на входа
dd.rectangle((X(-5.0), Yv(11.0), X(5.0), Yv(0)), fill=(52, 50, 46)); dg.rectangle((X(-5.0), Yv(11.0), X(5.0), Yv(0)), fill=(255, 220, 160))
for xm in (-3.3, -1.1, 1.1, 3.3): dd.rectangle((X(xm) - 8, Yv(11.0), X(xm) + 8, Yv(0)), fill=(150, 120, 72)); dg.rectangle((X(xm) - 8, Yv(11.0), X(xm) + 8, Yv(0)), fill=(90, 64, 30))
dd.rectangle((X(-5.0), Yv(11.0), X(5.0), Yv(7.6)), fill=(70, 72, 70))                                              # решетката над вратите
for k in range(1, 12): x = X(-5 + 10 * k / 12); dd.line((x, Yv(11.0), x, Yv(7.6)), fill=(160, 132, 80), width=3)
for k in range(3): dd.line((X(-5), Yv(7.6 + 1.1 * k), X(5), Yv(7.6 + 1.1 * k)), fill=(160, 132, 80), width=3)
for xm in (-3.3, -1.1, 1.1, 3.3): dd.rectangle((X(xm - .9), Yv(7.0), X(xm + .9), Yv(.2)), fill=(110, 104, 92)); dg.rectangle((X(xm - .8), Yv(6.9), X(xm + .8), Yv(.3)), fill=(255, 236, 196))   # стъклените врати
nadpis(d, 'PRAIRIE EXCHANGE', (X(-7.6), Yv(14.0), X(7.6), Yv(12.4)), (70, 64, 56))                               # наш надпис
dd = ImageDraw.Draw(d); dd.rectangle((X(-7.6), Yv(27.2), X(7.6), Yv(14.6)), outline=t3(K, .75), width=6)          # полето на часовника
def figura_r(dr):      # двете фигури с качулки около часовника: вляво жътварка със сноп, вдясно сеяч с кош
    for s, snop in ((-1, True), (1, False)):
        cx, yb, H = X(s * 5.6), Yv(15.0), 10.5 * m
        dr.polygon([(cx - .9 * m, yb), (cx + .9 * m, yb), (cx + .7 * m, yb - H * .62), (cx + .55 * m, yb - H * .82), (cx - .55 * m, yb - H * .82), (cx - .7 * m, yb - H * .62)], fill=215)
        dr.ellipse((cx - .62 * m, yb - H * .98, cx + .62 * m, yb - H * .76), fill=232); dr.polygon([(cx - .7 * m, yb - H * .80), (cx, yb - H * 1.02), (cx + .7 * m, yb - H * .80)], fill=200)
        for k in range(5): dr.line((cx - .6 * m + k * .3 * m, yb, cx - .4 * m + k * .2 * m, yb - H * .6), fill=170, width=3)
        if snop:
            for k in range(7): a = -.5 + k / 6; dr.line((cx - s * .7 * m, yb - H * .45, cx - s * .7 * m + a * 1.3 * m, yb - H * .95), fill=245, width=5)
        else: dr.ellipse((cx - s * 1.1 * m - .7 * m, yb - H * .55, cx - s * 1.1 * m + .7 * m, yb - H * .35), fill=240)
    dr.ellipse((X(-3.6), Yv(24.1), X(3.6), Yv(16.9)), fill=110)                                                    # вдлъбнатина за часовника
    for k in range(9): x = X(-7.4 + 14.8 * k / 8); dr.polygon([(x - 14, Yv(27.0)), (x + 14, Yv(27.0)), (x, Yv(25.4))], fill=230)       # фриз: стилизирани класове
relef(d, figura_r, 3.0); dd = ImageDraw.Draw(d)
KM.kr('portal', d, g, (1.0, .7))
# --- циферблатът: светъл, римски знаци са само черти (без цифри), стрелки
w, h, d, g, dd, dg, _ = A.cell('sat', (60, 58, 52)); c = w / 2
dd.ellipse((8, 8, w - 8, h - 8), fill=(236, 230, 210)); dg.ellipse((8, 8, w - 8, h - 8), fill=(255, 244, 214)); dd.ellipse((8, 8, w - 8, h - 8), outline=(150, 120, 60), width=8)
for k in range(12): a = 2 * math.pi * k / 12; r0, r1 = c - 26, c - (44 if k % 3 == 0 else 34); dd.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + r1 * math.cos(a), c + r1 * math.sin(a)), fill=(40, 36, 30), width=7 if k % 3 == 0 else 4)
dd.line((c, c, c + 54 * math.cos(-2.2), c + 54 * math.sin(-2.2)), fill=(30, 28, 24), width=8); dd.line((c, c, c + 86 * math.cos(-.6), c + 86 * math.sin(-.6)), fill=(30, 28, 24), width=5)
A.put('sat', d, g)
# --- пирамидалният покрив: тъмен метал с вертикални шевове
w, h, d, g, dd, dg, _ = A.cell('krov_p', (88, 92, 90)); [dd.line((x, 0, x, h), fill=(64, 68, 66), width=3) for x in range(0, w, 16)]; [dd.line((x + 3, 0, x + 3, h), fill=(110, 114, 112), width=1) for x in range(0, w, 16)]
A.svetni(d, g, (0, 1), (.35, .08), ((.9, .9, 1), (.9, .9, 1))); A.put('krov_p', d, g)
# --- общи: камък, пиластър, покрив, алуминиева статуя, авиосветлина, лампа
w, h, d, g, dd, dg = KM.st('kamak', 1.0, 16, 40); KM.kr('kamak', d, g, (.4, .3))
w, h, d, g, dd, dg = KM.st('pil', 1.08, 40, 64); dd.line((w * .5, 0, w * .5, h), fill=t3(K, .84), width=3); dd.line((4, 0, 4, h), fill=t3(K, 1.18), width=3); KM.kr('pil', d, g, (.5, .3))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((106, 102, 96)), 64, 64, 2, 6, 1); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('statuya', (172, 176, 180)); a = np.asarray(d).astype(np.float32) + rnd.normal(0, 4, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); g.paste((150, 150, 160), (0, 0, w, h)); A.put('statuya', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (200, 24, 18)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampa', (240, 230, 200)); dg.rectangle((0, 0, w, h), fill=(255, 226, 170)); A.put('lampa', d, g)
# --- задното крило (1980): варовикови ленти и тъмно стъкло
w, h, d, g, dd, dg = KM.st('zad', .96, 24, 64); FH = h / 6
for f in range(6):
    yb = h - f * FH; dd.rectangle((0, yb - FH * .88, w, yb - FH * .32), fill=STK)
    for i in range(12):
        x0, x1 = i * w / 12 + 3, (i + 1) * w / 12 - 3; dd.line((x0 - 3, yb - FH * .88, x0 - 3, yb - FH * .32), fill=(120, 120, 116), width=4)
        if rnd.random() < .45: c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; dg.rectangle((x0, yb - FH * .88, x1, yb - FH * .32), fill=t3(c, rnd.uniform(.55, .95)))
KM.kr('zad', d, g, (.3, .2))
# --- улицата
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((164, 162, 156)), 48, 48, 3, 3, .86); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((62, 64, 68)), 8, 8, 3, 5, 1.0); dd = ImageDraw.Draw(d); [dd.rectangle((w / 2 - 3, y, w / 2 + 3, y + 40), fill=(220, 220, 214)) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
for n, c in (('dyrvo', (60, 100, 48)), ('stvol', (96, 76, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('board_of_trade')
