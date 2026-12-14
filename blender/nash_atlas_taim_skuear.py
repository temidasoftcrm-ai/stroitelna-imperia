# Атлас за НАШИЯ Тайм Скуеър (12.12.2026, Ню Йорк, част 9): огромни светещи табла/екрани — САМО наши измислени имена и продукти
#   (TEMIDA, ROAD 66, POP! WORLD TOUR, HAMI RUN, ATTIC 13, OATH OF ASH, THE LAST CONDOR, IMPERIA: WAR, TEMIDA POKER 3D, TIHA ZONA, DRAKO BOP,
#   CHASE THE SUNSET, измислените напитки ZORA FIZZ / NOVA FIZZ / BISTRA, мюзикълът THE LANTERN QUEEN), бягащата лента с новини, козирката с крушки,
#   вертикалната табела, фасадите (стъкло, тухла, тъмно стъкло, варовик), витрините, червените стъпала, такситата (жълти, без надписи).
#   Нощ: екраните светят с пълната си картина; денем са малко по-тъмни.   python3 nash_atlas_taim_skuear.py
from uni_atlas3 import *
from PIL import ImageFont
FD = '/usr/share/fonts/opentype/urw-base35/'; DJ = '/usr/share/fonts/truetype/dejavu/'
FN = dict(sans=FD + 'NimbusSans-Bold.otf', sansi=FD + 'NimbusSans-BoldItalic.otf', narrow=FD + 'NimbusSansNarrow-Bold.otf', goth=FD + 'URWGothic-Demi.otf', serif=FD + 'C059-Bold.otf',
          book=FD + 'URWBookman-Demi.otf', script=FD + 'Z003-MediumItalic.otf', dj=DJ + 'DejaVuSans-Bold.ttf', djc=DJ + 'DejaVuSansCondensed-Bold.ttf')
R = dict(r_temida=(0, 0, 384, 256), r_road66=(392, 0, 384, 256), r_pop=(784, 0, 384, 256), r_hami=(1176, 0, 384, 256), r_attic=(1568, 0, 384, 256), r_zora=(0, 264, 384, 256), r_bistra=(392, 264, 384, 256), r_kletva=(784, 264, 384, 256), r_kondor=(1176, 264, 384, 256), r_lantern=(1568, 264, 384, 256), r_sunset=(0, 528, 384, 256), r_drako=(392, 528, 384, 256), r_imperia=(784, 528, 384, 256), r_poker=(1176, 528, 384, 256), r_tiha=(1568, 528, 384, 256), r_cil=(0, 792, 1024, 160), lenta=(0, 960, 1024, 64), markiza=(0, 1032, 512, 96), r_mega=(1032, 792, 1016, 256), r_vert=(520, 1032, 96, 512), fas_st=(624, 1056, 512, 512), fas_tuh=(1144, 1056, 512, 512), fas_tym=(1664, 1056, 384, 512), fas_kam=(0, 1136, 512, 400), asfalt=(0, 1576, 256, 256), plocha=(264, 1576, 256, 256), trotoar=(528, 1576, 192, 192), stapala=(728, 1576, 256, 128), stapala_bok=(992, 1576, 128, 128), kabina=(1128, 1576, 256, 128), krov=(1392, 1576, 192, 192), metal=(1592, 1576, 128, 128), ramka=(1728, 1576, 64, 64), taksi=(1800, 1576, 128, 64), svetlo=(1936, 1576, 64, 64), zebra=(1728, 1648, 64, 64), topka=(1800, 1648, 128, 64), steklo_t=(1936, 1648, 64, 64), dyrvo=(0, 1840, 128, 128), stvol=(136, 1840, 64, 64), fener=(208, 1840, 32, 32), rezervoar=(248, 1840, 128, 128), avia=(384, 1840, 32, 32), krona=(424, 1840, 512, 96), vitrina=(944, 1840, 768, 160), farove=(1720, 1840, 64, 32), stopove=(1720, 1880, 64, 32), sax=(1792, 1840, 64, 64))
A = Atlas('taim_skuear', R, seed=1904); rnd = A.rnd
def font(k, s): return ImageFont.truetype(FN[k], int(s))
def gradient(w, h, c0, c1, gor=True):
    t = (np.arange(h) / max(1, h - 1))[:, None, None] if gor else (np.arange(w) / max(1, w - 1))[None, :, None]
    return Image.fromarray(np.broadcast_to(np.array(c0) * (1 - t) + np.array(c1) * t, (h, w, 3)).astype(np.uint8))
def pishi(dr, txt, k, cx, cy, maxw, maxh, fill, stroke=0, sf=(0, 0, 0)):
    """Текст, вписан в maxw × maxh, центриран в (cx, cy)."""
    s = maxh * 1.4
    while s > 6:
        f = font(k, s); bb = dr.textbbox((0, 0), txt, font=f, stroke_width=stroke)
        if bb[2] - bb[0] <= maxw and bb[3] - bb[1] <= maxh: break
        s *= .94
    dr.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
def reklama(n, c0, c1, redove, decor=None, den=.9, gor=True, ramka=(16, 16, 18)):
    """redove: [(текст, шрифт, дял от височината, цвят, контур)] — подредени отгоре надолу в средата на клетката."""
    _, _, w, h = R[n]; im = gradient(w, h, c0, c1, gor); dr = ImageDraw.Draw(im)
    if decor: decor(dr, w, h)
    tot = sum(r[2] for r in redove); y = h * (1 - tot) / 2
    for t, k, fr, col, st in redove: pishi(dr, t, k, w / 2, y + fr * h / 2, w * .9, fr * h * .86, col, st); y += fr * h
    dr.rectangle((0, 0, w - 1, h - 1), outline=ramka, width=3)
    a = np.asarray(im).astype(np.float32); A.put(n, Image.fromarray((a * den).astype(np.uint8)), Image.fromarray(np.clip(a * 1.05, 0, 255).astype(np.uint8)))
def kragove(cols, n, rr):
    def f(dr, w, h):
        for _ in range(n): x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(*rr); c = cols[int(rnd.integers(0, len(cols)))]; dr.ellipse((x - r, y - r, x + r, y + r), fill=c); dr.ellipse((x - r * .5, y - r * .6, x - r * .2, y - r * .3), fill=(255, 255, 255))
    return f
# ---------------- РЕКЛАМИТЕ (само наши имена) ----------------
reklama('r_temida', (8, 26, 74), (22, 66, 150), [('TEMIDA', 'goth', .5, (244, 204, 92), 0), ('SMART SOFTWARE FOR LAW', 'sans', .14, (236, 240, 255), 0)],
        lambda dr, w, h: [dr.ellipse((w / 2 - r, h * .42 - r, w / 2 + r, h * .42 + r), outline=(90, 120, 200), width=4) for r in (110, 140)])
reklama('r_road66', (255, 132, 40), (96, 26, 120), [('ROAD 66', 'sansi', .46, (255, 255, 255), 5), ('PLAY NOW', 'sans', .16, (255, 230, 60), 0)],
        lambda dr, w, h: (dr.ellipse((w * .62, h * .05, w * .95, h * .55), fill=(255, 200, 80)), dr.polygon([(w * .38, h), (w * .62, h), (w * .52, h * .55), (w * .48, h * .55)], fill=(50, 40, 60)), [dr.rectangle((w / 2 - 2, h * (.6 + .1 * k), w / 2 + 2, h * (.65 + .1 * k)), fill=(255, 255, 255)) for k in range(4)]))
reklama('r_pop', (40, 200, 232), (250, 90, 180), [('POP!', 'dj', .46, (255, 255, 255), 6), ('WORLD TOUR', 'sans', .2, (255, 236, 60), 3)], kragove([(255, 70, 90), (255, 200, 40), (90, 220, 120), (150, 110, 255)], 14, (12, 26)))
reklama('r_hami', (130, 214, 80), (26, 130, 60), [('HAMI RUN', 'sansi', .42, (255, 255, 255), 5), ('RUN! JUMP! SMILE!', 'sans', .15, (255, 240, 120), 0)],
        lambda dr, w, h: [dr.rectangle((x, y, x + rnd.uniform(30, 90), y + 5), fill=(220, 255, 180)) for x, y in zip(rnd.uniform(0, w, 12), rnd.uniform(0, h, 12))])
reklama('r_attic', (44, 12, 56), (8, 0, 14), [('ATTIC 13', 'serif', .44, (228, 34, 44), 0), ("DON'T GO UPSTAIRS", 'sans', .13, (200, 196, 210), 0)],
        lambda dr, w, h: (dr.polygon([(w * .3, h * .3), (w / 2, h * .02), (w * .7, h * .3)], outline=(120, 90, 140), width=3), dr.rectangle((w * .47, h * .12, w * .53, h * .24), fill=(255, 210, 100))))
reklama('r_zora', (0, 156, 168), (0, 64, 108), [('Zora', 'script', .5, (255, 150, 40), 0), ('FIZZ  ·  ICE COLD', 'sans', .15, (255, 255, 255), 0)], kragove([(150, 230, 240), (200, 250, 255)], 30, (2, 7)))
reklama('r_bistra', (214, 240, 255), (90, 170, 230), [('BISTRA', 'goth', .42, (18, 66, 150), 0), ('MOUNTAIN WATER', 'sans', .15, (18, 66, 150), 0)],
        lambda dr, w, h: dr.polygon([(0, h), (w * .25, h * .55), (w * .4, h * .75), (w * .62, h * .45), (w, h)], fill=(176, 214, 240)))
reklama('r_kletva', (30, 18, 14), (126, 40, 8), [('OATH OF ASH', 'serif', .4, (246, 176, 62), 0), ('KLETVA OT PEPEL', 'sans', .15, (255, 226, 190), 0)], kragove([(255, 140, 30), (255, 200, 60)], 40, (1, 4)))
reklama('r_kondor', (110, 184, 240), (244, 204, 150), [('THE LAST', 'sans', .2, (70, 40, 20), 0), ('CONDOR', 'serif', .4, (70, 40, 20), 0)],
        lambda dr, w, h: [dr.line((x - 30, y - 10, x, y, x + 30, y - 10), fill=(40, 30, 30), width=5) for x, y in ((w * .12, h * .1), (w * .88, h * .14), (w * .8, h * .06))])
reklama('r_lantern', (64, 0, 44), (150, 22, 62), [('THE LANTERN', 'book', .28, (250, 210, 110), 0), ('QUEEN', 'book', .3, (250, 210, 110), 0), ('A NEW MUSICAL', 'sans', .12, (255, 255, 255), 0)],
        lambda dr, w, h: [dr.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=(150 + r // 3, 40 + r // 4, 70)) for r in range(160, 20, -20)])
reklama('r_sunset', (255, 178, 62), (204, 40, 96), [('CHASE THE', 'sansi', .2, (255, 255, 255), 3), ('SUNSET', 'sansi', .4, (255, 255, 255), 4)],
        lambda dr, w, h: (dr.ellipse((w * .3, h * .45, w * .7, h * 1.2), fill=(255, 226, 120)), [dr.rectangle((0, h * (.75 + .06 * k), w, h * (.77 + .06 * k)), fill=(204, 60, 110)) for k in range(4)]))
reklama('r_drako', (44, 166, 96), (10, 60, 40), [('DRAKO BOP', 'dj', .4, (255, 222, 60), 4), ('THE MUSICAL', 'sans', .15, (255, 255, 255), 0)], kragove([(255, 120, 40), (255, 210, 60)], 10, (8, 16)))
reklama('r_imperia', (66, 64, 74), (18, 18, 24), [('IMPERIA: WAR', 'sans', .38, (226, 44, 40), 0), ('BUILD · CONQUER · RULE', 'sans', .13, (230, 230, 236), 0)],
        lambda dr, w, h: [dr.line((0, h * k / 10, w, h * k / 10 + 40), fill=(80, 78, 88), width=2) for k in range(10)])
reklama('r_poker', (0, 100, 56), (0, 38, 20), [('TEMIDA', 'sans', .22, (255, 255, 255), 0), ('POKER 3D', 'sans', .34, (255, 214, 80), 0), ('♠  ♥  ♦  ♣', 'dj', .16, (255, 255, 255), 0)])
reklama('r_tiha', (60, 72, 74), (14, 18, 22), [('TIHA ZONA', 'narrow', .42, (196, 232, 196), 0), ('SILENT ZONE', 'sans', .14, (160, 170, 170), 0)],
        lambda dr, w, h: [dr.ellipse((x - 80, y - 20, x + 80, y + 20), fill=(90, 100, 102)) for x, y in zip(rnd.uniform(0, w, 8), rnd.uniform(h * .6, h, 8))])
reklama('r_mega', (30, 10, 90), (200, 30, 140), [('NOVA FIZZ', 'sansi', .5, (120, 255, 240), 5), ('TASTE THE NIGHT', 'sans', .2, (255, 255, 255), 0)],
        lambda dr, w, h: [dr.ellipse((x - r, y - r, x + r, y + r), outline=(140, 255, 240), width=3) for x, y, r in zip(rnd.uniform(0, w, 30), rnd.uniform(0, h, 30), rnd.uniform(4, 14, 30))], gor=False)
reklama('r_cil', (10, 40, 120), (60, 20, 140), [('TEMIDA SOFT  ★  AI THAT WORKS FOR YOU  ★  ROAD 66  ★', 'dj', .5, (255, 255, 255), 0)], gor=False)
reklama('lenta', (6, 6, 8), (6, 6, 8), [('TEMIDA NEWS  •  ROAD 66 No.1 THIS WEEK  •  HAMI RUN OUT NOW  •  ATTIC 13 OPENS FRIDAY  •  POP! WORLD TOUR  •', 'djc', .8, (255, 150, 30), 0)], den=1.0)
# козирката на театъра: бял светещ панел, черни букви, крушки по ръба
_, _, w, h = R['markiza']; im = Image.new('RGB', (w, h), (242, 238, 226)); dr = ImageDraw.Draw(im); dr.rectangle((0, 0, w, 14), fill=(170, 20, 30)); dr.rectangle((0, h - 14, w, h), fill=(170, 20, 30))
pishi(dr, 'DRAKO BOP  ·  TONIGHT 8 PM', 'sans', w / 2, h / 2, w * .9, h * .5, (20, 20, 24))
gl = im.copy(); dg = ImageDraw.Draw(gl)
for x in range(6, w, 14):
    for y in (7, h - 7): dr.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 236, 150)); dg.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 250, 200))
A.put('markiza', Image.fromarray((np.asarray(im) * .92).astype(np.uint8)), gl)
# вертикалната табела TEMIDA (букви една под друга, червен неон, крушки)
_, _, w, h = R['r_vert']; im = Image.new('RGB', (w, h), (24, 14, 18)); dr = ImageDraw.Draw(im)
for k, ch in enumerate('TEMIDA'): pishi(dr, ch, 'sans', w / 2, (k + .5) * h / 6, w * .8, h / 6 * .8, (255, 60, 70), 2, (255, 200, 200))
for y in range(6, h, 16): [dr.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 230, 150)) for x in (6, w - 6)]
A.put('r_vert', Image.fromarray((np.asarray(im) * .92).astype(np.uint8)), im)
# ---------------- ФАСАДИ ----------------
SV = ((255, 232, 180), (255, 244, 220), (230, 238, 255))
def fas_okna(n, osn, st, bays, fl, ramk, sv=.45, mx=6, my=8, ln=None):
    w, h, d, g, dd, dg, _ = A.cell(n, osn); A.shum(d, np.array(osn), 16, 32, 3, 2, .97); dd = ImageDraw.Draw(d); bw, fh = w / bays, h / fl
    for f in range(fl):
        for i in range(bays):
            x0, y0, x1, y1 = i * bw + mx, f * fh + my, (i + 1) * bw - mx, (f + 1) * fh - my * .6; dd.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=ramk); dd.rectangle((x0, y0, x1, y1), fill=t3(st, rnd.uniform(.88, 1.12)))
            dd.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=ramk, width=2)
            if rnd.random() < sv: dg.rectangle((x0, y0, x1, y1), fill=t3(SV[int(rnd.integers(0, 3))], rnd.uniform(.5, .95)))
        if ln: dd.rectangle((0, f * fh, w, f * fh + 4), fill=ln)
    A.put(n, d, g)
fas_okna('fas_tuh', (150, 78, 58), (54, 62, 72), 6, 8, (226, 220, 206), .4, 14, 10)
fas_okna('fas_kam', (206, 196, 176), (58, 64, 72), 4, 6, (176, 166, 150), .35, 16, 12, (186, 176, 158))
w, h, d, g, dd, dg, _ = A.cell('fas_st', (110, 140, 168)); bw, fh = w / 12, h / 8      # синкаво стъкло, тънки рамки
for f in range(8):
    for i in range(12): dd.rectangle((i * bw + 2, f * fh + 5, (i + 1) * bw - 2, (f + 1) * fh - 3), fill=t3((96, 128, 160), rnd.uniform(.88, 1.12))); rnd.random() < .45 and dg.rectangle((i * bw + 3, f * fh + 6, (i + 1) * bw - 3, (f + 1) * fh - 4), fill=t3(SV[int(rnd.integers(0, 3))], rnd.uniform(.4, .9)))
    dd.rectangle((0, f * fh, w, f * fh + 4), fill=(170, 184, 196))
[dd.line((i * bw, 0, i * bw, h), fill=(186, 198, 208), width=3) for i in range(13)]; A.put('fas_st', d, g)
w, h, d, g, dd, dg, _ = A.cell('fas_tym', (40, 46, 56)); bw, fh = w / 8, h / 8
for f in range(8):
    for i in range(8): dd.rectangle((i * bw + 3, f * fh + 6, (i + 1) * bw - 3, (f + 1) * fh - 4), fill=t3((52, 60, 74), rnd.uniform(.85, 1.15))); rnd.random() < .5 and dg.rectangle((i * bw + 4, f * fh + 7, (i + 1) * bw - 4, (f + 1) * fh - 5), fill=t3(SV[int(rnd.integers(0, 3))], rnd.uniform(.4, .9)))
    dd.rectangle((0, f * fh, w, f * fh + 5), fill=(90, 96, 104))
A.put('fas_tym', d, g)
w, h, d, g, dd, dg, _ = A.cell('vitrina', (36, 36, 40)); bw = w / 8      # партерни витрини: стъкло, светли интериори, малки неутрални табели
for i in range(8):
    x0 = i * bw + 8; dd.rectangle((x0, h * .3, x0 + bw - 16, h - 4), fill=(70, 84, 96)); dg.rectangle((x0, h * .3, x0 + bw - 16, h - 4), fill=t3((255, 226, 170), rnd.uniform(.75, 1)))
    c = [(200, 40, 50), (30, 110, 190), (240, 180, 40), (40, 160, 110), (180, 60, 160)][i % 5]; dd.rectangle((x0, h * .06, x0 + bw - 16, h * .24), fill=c); dg.rectangle((x0, h * .06, x0 + bw - 16, h * .24), fill=t3(c, 1.3))
A.put('vitrina', d, g)
w, h, d, g, dd, dg, _ = A.cell('krona', (190, 186, 176)); [dd.rectangle((x, 20, x + 20, h - 10), fill=(150, 146, 136)) for x in range(6, w, 32)]; dd.rectangle((0, 0, w, 12), fill=(214, 210, 200)); A.svetni(d, g, (0, 1), (.5, .5), ((1, .95, .85),) * 2); A.put('krona', d, g)
# ---------------- УЛИЦА, ПЛОЩАД, ДРЕБНИ ----------------
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((58, 60, 64)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(222, 222, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.14, .14)); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((104, 104, 108)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d)
[dd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(150, 152, 158)) for x in range(32, w, 64) for y in range(32, h, 64)]; A.svetni(d, g, (0, 1), (.3, .3), ((1, .9, .8),) * 2); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((160, 156, 150)), 24, 24, 4, 3, .88); A.svetni(d, g, (0, 1), (.22, .22)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('zebra', (58, 60, 64)); [dd.rectangle((x, 0, x + 8, h), fill=(232, 232, 226)) for x in range(4, w, 16)]; A.put('zebra', d, g)
w, h, d, g, dd, dg, _ = A.cell('stapala', (200, 26, 36)); dd.rectangle((0, 0, w, 10), fill=(240, 90, 90)); g.paste((255, 40, 50), (0, 0, w, h)); ImageDraw.Draw(g).rectangle((0, 0, w, 10), fill=(255, 150, 150)); A.put('stapala', d, g)
w, h, d, g, dd, dg, _ = A.cell('stapala_bok', (150, 20, 28)); g.paste((200, 30, 36), (0, 0, w, h)); A.put('stapala_bok', d, g)
w, h, d, g, dd, dg, _ = A.cell('kabina', (80, 104, 120)); [dd.line((x, 0, x, h), fill=(200, 204, 208), width=4) for x in range(0, w, 32)]; g.paste((255, 226, 180), (0, 0, w, h)); A.put('kabina', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov'); A.shum(d, np.array((118, 116, 112)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d); [dd.rectangle((x, y, x + 24, y + 18), fill=(90, 90, 92)) for x, y in zip(rnd.uniform(0, w - 24, 8), rnd.uniform(0, h - 18, 8))]; A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('metal', (150, 154, 160)); [dd.line((0, y, w, y), fill=(120, 124, 130), width=3) for y in range(0, h, 16)]; A.put('metal', d, g)
w, h, d, g, dd, dg, _ = A.cell('ramka', (30, 30, 34)); A.put('ramka', d, g)
w, h, d, g, dd, dg, _ = A.cell('taksi', (246, 196, 30)); dd.rectangle((0, h * .2, w, h * .55), fill=(40, 46, 56)); dd.rectangle((0, h * .9, w, h), fill=(30, 30, 30)); [dd.ellipse((x - 9, h * .62, x + 9, h), fill=(24, 24, 24)) for x in (w * .2, w * .8)]; A.put('taksi', d, g)
w, h, d, g, dd, dg, _ = A.cell('farove', (240, 240, 230)); g.paste((255, 250, 220), (0, 0, w, h)); A.put('farove', d, g)
w, h, d, g, dd, dg, _ = A.cell('stopove', (180, 20, 20)); g.paste((255, 30, 20), (0, 0, w, h)); A.put('stopove', d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (250, 246, 236)); g.paste((255, 240, 210), (0, 0, w, h)); A.put('svetlo', d, g)
w, h, d, g, dd, dg, _ = A.cell('topka', (220, 226, 236)); [dd.rectangle((x, y, x + 6, y + 6), fill=[(255, 80, 80), (80, 160, 255), (255, 230, 90)][(x // 8 + y // 8) % 3]) for x in range(0, w, 8) for y in range(0, h, 8)]; g.paste((255, 250, 240), (0, 0, w, h)); A.put('topka', d, g)
w, h, d, g, dd, dg, _ = A.cell('steklo_t', (60, 70, 80)); A.put('steklo_t', d, g)
w, h, d, g, dd, dg, _ = A.cell('rezervoar', (120, 86, 60)); [dd.line((x, 0, x, h), fill=(96, 66, 46), width=2) for x in range(0, w, 10)]; [dd.line((0, y, w, y), fill=(60, 60, 64), width=3) for y in (20, 60, 100)]; A.put('rezervoar', d, g)
for n, c in (('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 244, 224)); g.paste((255, 232, 180), (0, 0, w, h)); A.put('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); g.paste((255, 30, 20), (0, 0, w, h)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('sax', (60, 60, 66)); A.put('sax', d, g)
A.zapishi(); webp('taim_skuear')
