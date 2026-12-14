# Атлас за НАШЕТО седалище на ООН (12.12.2026, Ню Йорк, част 9): зелено-синкавото стъкло на Секретариата, решетките на техническите етажи,
#   белият мрамор на тесните страни, Генералната асамблея (камък, стъклен северен фасад, покрив, купол), конферентната сграда, площадът, пилоните с неутрални флагове.
#   Без знамена на реални държави и без лого.   python3 nash_atlas_oon.py
from uni_atlas3 import *
R = dict(stuklo=(0, 0, 768, 512), resh=(0, 520, 768, 128), lobi=(0, 656, 768, 160), krona=(0, 824, 768, 128), mramor=(776, 0, 384, 384), ga_zid=(776, 392, 512, 256),
         ga_stuklo=(1168, 0, 512, 384), ga_krov=(1296, 392, 256, 256), kupol=(1560, 392, 256, 128), konf=(0, 960, 768, 160), krov=(1688, 0, 256, 256), plocha=(776, 656, 256, 256),
         treva=(1040, 656, 128, 128), asfalt=(1176, 656, 256, 256), voda=(1040, 792, 128, 128), dyrvo=(1440, 656, 128, 128), stvol=(1576, 656, 64, 64), pilon=(1648, 656, 64, 64),
         flagi=(1440, 792, 512, 64), fener=(1720, 656, 32, 32), granit=(1560, 528, 256, 120), fontan=(1760, 656, 64, 64), bord=(776, 928, 512, 32))
A = Atlas('oon', R, seed=1952); rnd = A.rnd
SV = ((236, 246, 255), (255, 244, 214), (220, 240, 232))
# --- стъклото на Секретариата: 8 оси × 4 етажа (22 м × 14,6 м); зелено-синкаво, тънки алуминиеви вертикали, тъмни парапетни ленти
w, h, d, g, dd, dg, _ = A.cell('stuklo', (78, 128, 122)); fh, bw = h / 4, w / 8
a = np.asarray(d).astype(np.float32); yy = np.arange(h)[:, None, None] / h; a = a * (1.08 - .12 * yy) + rnd.normal(0, 2.5, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dd = ImageDraw.Draw(d)
for f in range(4):
    y = f * fh
    for i in range(8):
        for j in range(2):
            x = i * bw + j * bw / 2; s = rnd.uniform(.9, 1.1); dd.rectangle((x + 2, y + 6, x + bw / 2 - 2, y + fh * .74), fill=t3((70, 122, 118), s))
            dd.rectangle((x + 2, y + fh * .74, x + bw / 2 - 2, y + fh - 3), fill=t3((52, 92, 92), s))       # парапетът (непрозрачно стъкло)
            if rnd.random() < .45: dg.rectangle((x + 3, y + 8, x + bw / 2 - 3, y + fh * .72), fill=t3(SV[int(rnd.integers(0, 3))], rnd.uniform(.45, .9)))
    dd.rectangle((0, y, w, y + 4), fill=(150, 176, 172))
for i in range(17): x = i * bw / 2; dd.rectangle((x - 1.5, 0, x + 1.5, h), fill=(186, 200, 198))
A.put('stuklo', d, g)
# --- решетките на техническите етажи (2 етажа): хоризонтални жалузи, тъмни; нощем почти не светят
w, h, d, g, dd, dg, _ = A.cell('resh', (64, 72, 72))
for y in range(0, h, 6): dd.rectangle((0, y, w, y + 3), fill=(112, 124, 122))
for x in range(0, w, 48): dd.rectangle((x, 0, x + 3, h), fill=(150, 160, 158))
dd.rectangle((0, 0, w, 6), fill=(170, 182, 180)); dd.rectangle((0, h - 6, w, h), fill=(170, 182, 180)); A.svetni(d, g, (0, 1), (.12, .05), ((.8, .9, 1), (.8, .9, 1))); A.put('resh', d, g)
# --- лобито (партер 7,3 м): тъмно стъкло между колони, топла светлина нощем
w, h, d, g, dd, dg, _ = A.cell('lobi', (60, 70, 74)); bw = w / 8
for i in range(8): x = i * bw; dd.rectangle((x + 10, 18, x + bw - 10, h), fill=(46, 66, 74)); dg.rectangle((x + 10, 18, x + bw - 10, h), fill=(255, 222, 168)); dd.line((x + bw / 2, 18, x + bw / 2, h), fill=(120, 130, 132), width=3)
for i in range(9): dd.rectangle((i * bw - 5, 0, i * bw + 5, h), fill=(196, 198, 194))
dd.rectangle((0, 0, w, 16), fill=(210, 212, 206)); A.put('lobi', d, g)
# --- короната: най-горната решетка (техника), по-светла
w, h, d, g, dd, dg, _ = A.cell('krona', (96, 108, 108))
for y in range(0, h, 5): dd.rectangle((0, y, w, y + 2), fill=(146, 158, 156))
for x in range(0, w, 32): dd.rectangle((x, 0, x + 4, h), fill=(176, 186, 184))
dd.rectangle((0, 0, w, 8), fill=(214, 216, 210)); A.svetni(d, g, (0, 1), (.25, .35), ((.85, .92, 1), (.85, .92, 1))); A.put('krona', d, g)
# --- белият мрамор (22 × 22 м): големи плочи, едва видими фуги, леки жилки
K = Kam(A, (232, 232, 226), ((.9, .94, 1), (.95, .97, 1)))
w, h, d, g, dd, dg = K.st('mramor', 1.0, 48, 96, 3, .975)
for _ in range(40): x0, y0 = rnd.uniform(0, w), rnd.uniform(0, h); dd.line((x0, y0, x0 + rnd.uniform(-40, 40), y0 + rnd.uniform(10, 50)), fill=(214, 214, 208), width=1)
K.kr('mramor', d, g, (.55, .25))
# --- Генералната асамблея: светъл камък с тесни вертикални фуги; северната стъклена стена
w, h, d, g, dd, dg = K.st('ga_zid', .97, 32, 128, 3, .97)
for x in range(0, w, 64): dd.line((x, 0, x, h), fill=(206, 206, 198), width=2)
dd.rectangle((0, 0, w, 6), fill=(244, 244, 238)); K.kr('ga_zid', d, g, (.6, .2))
w, h, d, g, dd, dg, _ = A.cell('ga_stuklo', (80, 104, 112)); bw = w / 12
for i in range(12):
    for f in range(6): y = f * h / 6; dd.rectangle((i * bw + 3, y + 3, (i + 1) * bw - 3, y + h / 6 - 3), fill=t3((70, 104, 118), rnd.uniform(.9, 1.1))); dg.rectangle((i * bw + 3, y + 3, (i + 1) * bw - 3, y + h / 6 - 3), fill=t3((255, 226, 176), rnd.uniform(.55, .9)))
[dd.rectangle((i * bw - 2, 0, i * bw + 2, h), fill=(200, 204, 204)) for i in range(13)]; A.put('ga_stuklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('ga_krov'); A.shum(d, np.array((170, 176, 178)), 32, 32, 3, 2, .96); dd = ImageDraw.Draw(d); [dd.line((x, 0, x, h), fill=(140, 146, 150), width=2) for x in range(0, w, 16)]; A.put('ga_krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('kupol', (176, 186, 184)); [dd.line((x, 0, x, h), fill=(130, 140, 140), width=3) for x in range(0, w, 16)]; [dd.line((0, y, w, y), fill=(150, 160, 160), width=2) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.4, .2), ((.85, .92, 1),) * 2); A.put('kupol', d, g)
# --- конферентната сграда: 3 етажа с ленти прозорци
w, h, d, g, dd, dg, _ = A.cell('konf', (220, 220, 214)); fh = h / 3
for f in range(3):
    y = f * fh + fh * .22; dd.rectangle((0, y, w, y + fh * .58), fill=(70, 100, 104))
    for x in range(0, w, 32): dd.line((x, y, x, y + fh * .58), fill=(170, 180, 180), width=2); rnd.random() < .6 and dg.rectangle((x + 2, y + 2, x + 30, y + fh * .58 - 2), fill=t3((255, 236, 200), rnd.uniform(.5, .9)))
A.put('konf', d, g)
# --- земя
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((190, 186, 176)), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.16, .16)); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((120, 118, 116)), 24, 48, 4, 3, .9); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('bord', (200, 198, 190)); A.put('bord', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((66, 68, 72)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(220, 220, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((48, 110, 136)), 128, 128, 1, 4, 1); g.paste((30, 90, 140), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('fontan', (236, 244, 250)); dg.rectangle((0, 0, w, h), fill=(200, 230, 255)); A.put('fontan', d, g)
for n, c in (('treva', (84, 132, 58)), ('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('pilon', (206, 210, 214)); [dd.line((x, 0, x, h), fill=(170, 176, 180), width=4) for x in (16, 48)]; dg.rectangle((0, 0, w, h), fill=(60, 64, 70)); A.put('pilon', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 244, 224)); dg.rectangle((0, 0, w, h), fill=(255, 230, 170)); A.put('fener', d, g)
# --- неутралните флагове: 8 едноцветни полета (пастелни, без символи) — нощем леко осветени отдолу
w, h, d, g, dd, dg, _ = A.cell('flagi'); FC = [(240, 240, 234), (120, 170, 216), (96, 170, 156), (224, 196, 120), (196, 204, 210), (150, 190, 226), (232, 220, 196), (170, 200, 170)]
for i, c in enumerate(FC): dd.rectangle((i * 64, 0, i * 64 + 63, h), fill=c); dd.line((i * 64, 0, i * 64, h), fill=t3(c, .8), width=3); dg.rectangle((i * 64, 0, i * 64 + 63, h), fill=t3(c, .35))
A.put('flagi', d, g)
A.zapishi(); webp('oon')
