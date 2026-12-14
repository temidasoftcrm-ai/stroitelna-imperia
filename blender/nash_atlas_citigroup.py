# Атлас за НАШИЯ СИТИГРУП (601 Лексингтън, 12.12.2026, Ню Йорк, част 10): бяла алуминиева обвивка с хоризонтални ленти прозорци,
#   короната (жалузи вместо стъкло), наклоненият на 45° покрив с ребра, колоните, ядрото, таванът под кулата, ниската сграда с атриума,
#   църквата от сив гранит със стъклена цепнатина, площадът и потопеният площад. Без надписи и без лого.   python3 nash_atlas_citigroup.py
from uni_atlas_ny import *
R = dict(fas=(0, 0, 768, 1008), krona=(0, 1048, 1024, 336), nisko=(0, 1392, 768, 384),
         kos=(776, 0, 512, 512), kolona=(1296, 0, 256, 512), jadro=(1560, 0, 224, 392), dolu=(1792, 0, 224, 224),
         crkva=(776, 520, 512, 256), crkva_krov=(1296, 520, 256, 256), crkva_st=(1560, 528, 128, 256), krov=(1768, 528, 256, 256),
         plaza=(776, 784, 256, 256), trotoar=(1040, 784, 192, 192), asfalt=(1240, 784, 256, 256), granit=(1504, 792, 256, 128), stapala=(1504, 928, 256, 128),
         dyrvo=(1768, 792, 128, 128), stvol=(1904, 792, 64, 64), stuklo=(1040, 1064, 256, 256))
A = Atlas('citigroup', R, seed=1977); rnd = A.rnd
AL, ALS, STK = (222, 224, 224), (180, 184, 188), (74, 88, 102)          # алуминий, сянка, стъкло
def alum(d, k=2.0):
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; a += rnd.normal(0, k, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def lenti(n, nf, pw, svetlo=True, zhaluzi=False):
    """Клетка с nf етажа: алуминиеви ленти и непрекъсната лента прозорци (от .30 до .74 от етажа), панели по pw px."""
    w, h, d, g, dd, dg, _ = A.cell(n, AL); fh = h / nf
    for f in range(nf):
        y = f * fh; y0, y1 = y + .30 * fh, y + .74 * fh
        for x in range(0, w, int(pw)):
            if zhaluzi:
                dd.rectangle((x, y0, x + pw, y1), fill=(118, 124, 128)); [dd.line((x, yy, x + pw, yy), fill=(150, 156, 160), width=2) for yy in np.arange(y0 + 3, y1, 7)]
                continue
            s = rnd.uniform(.92, 1.08); gr = np.linspace(1.15, .9, int(y1 - y0) + 1)
            for k, yy in enumerate(range(int(y0), int(y1))): dd.line((x, yy, x + pw, yy), fill=t3(STK, s * gr[k]))
            if svetlo and rnd.random() < .5: dg.rectangle((x + 2, y0 + 2, x + pw - 2, y1 - 2), fill=t3(NOSHT[int(rnd.integers(0, len(NOSHT)))], rnd.uniform(.55, .95)))
            if rnd.random() < .25: dd.rectangle((x + 2, y0, x + pw - 2, y0 + (y1 - y0) * rnd.uniform(.2, .6)), fill=(170, 176, 178))      # щори
        for x in range(0, w + 1, int(pw)): dd.line((x, y0, x, y1), fill=(196, 200, 202), width=3); dg.line((x, y0, x, y1), fill=(0, 0, 0), width=3)
        dd.line((0, y1 + 1, w, y1 + 1), fill=ALS, width=4); dd.line((0, y0 - 2, w, y0 - 2), fill=(240, 242, 242), width=2)
        for x in range(0, w, int(pw * 2)): dd.line((x, y1 + 5, x, y + fh + .30 * fh - 3), fill=(208, 210, 212), width=1)    # фуги на панелите
    alum(d); return w, h, d, g
# --- фасадата: 4 оси × 8 етажа (24 × 31,4 м), панел 1,5 м
w, h, d, g = lenti('fas', 8, 768 / 16); A.put('fas', d, g)
# --- короната (технически, жалузи): цялата страна 47,9 м × 4 етажа
w, h, d, g = lenti('krona', 4, 1024 / 32, svetlo=False, zhaluzi=True); A.svetni(d, g, (0, 1), (.05, .14), ((.85, .9, 1), (.85, .9, 1))); A.put('krona', d, g)
# --- ниската сграда: 4 оси × 3 етажа
w, h, d, g = lenti('nisko', 3, 768 / 16); A.put('nisko', d, g)
# --- наклоненият покрив: алуминиеви ребра по наклона, хоризонтални фуги; нощем — слабо осветен отдолу
w, h, d, g, dd, dg, _ = A.cell('kos', (206, 210, 212))
for x in range(0, w, 16): dd.rectangle((x, 0, x + 5, h), fill=(232, 234, 236)); dd.line((x + 6, 0, x + 6, h), fill=(170, 174, 178), width=2)
for y in range(0, h, 128): dd.line((0, y, w, y), fill=(160, 164, 168), width=3)
alum(d); A.svetni(d, g, (0, 1), (.28, .04), ((.9, .94, 1), (.9, .94, 1))); A.put('kos', d, g)
# --- колоната (7,3 × 34,7 м): гладък алуминий, хоризонтални фуги, тъмни ръбове
w, h, d, g, dd, dg, _ = A.cell('kolona', (226, 228, 228))
for y in range(0, h, 30): dd.line((0, y, w, y), fill=(196, 198, 200), width=2)
dd.rectangle((0, 0, 6, h), fill=ALS); dd.rectangle((w - 6, 0, w, h), fill=ALS); alum(d); A.svetni(d, g, (0, 1), (.45, .08), ((1, .9, .75), (1, .9, .75))); A.put('kolona', d, g)
# --- ядрото под кулата: долу стъклено лоби (8 м), горе алуминий
w, h, d, g, dd, dg, _ = A.cell('jadro', (214, 216, 216)); yl = h * (1 - 8 / 34.7)
dd.rectangle((0, yl, w, h), fill=(70, 82, 92)); dg.rectangle((0, yl, w, h), fill=(255, 226, 180))
for x in range(0, w + 1, 28): dd.line((x, yl, x, h), fill=(200, 204, 206), width=3); dg.line((x, yl, x, h), fill=(0, 0, 0), width=3)
for y in range(0, int(yl), 24): dd.line((0, y, w, y), fill=(190, 192, 194), width=2)
dd.rectangle((0, yl - 6, w, yl), fill=ALS); alum(d); A.put('jadro', d, g)
w, h, d, g, dd, dg, _ = A.cell('dolu', (196, 198, 198))
for x in range(0, w, 28): dd.line((x, 0, x, h), fill=(170, 172, 174), width=2)
for x, y in ((56, 56), (168, 56), (56, 168), (168, 168)): dd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(240, 240, 232)); dg.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 236, 200))
A.put('dolu', d, g)
# --- църквата: сив гранит на големи блокове, по-тъмен покрив, стъклената цепнатина (топла светлина нощем)
w, h, d, g, dd, dg, _ = A.cell('crkva'); A.shum(d, np.array((160, 158, 154)), 32, 96, 5, 2.5, .9); dd = ImageDraw.Draw(d)
dd.rectangle((0, h - 70, w, h), fill=(128, 126, 122))
for x in (60, 196, 332, 448): dd.rectangle((x, h - 64, x + 36, h), fill=(64, 72, 80)); dg.rectangle((x, h - 64, x + 36, h), fill=(255, 214, 150))   # входове/прозорци долу
A.svetni(d, g, (0, 1), (.4, .15)); A.put('crkva', d, g)
w, h, d, g, dd, dg, _ = A.cell('crkva_krov'); A.shum(d, np.array((120, 120, 118)), 32, 64, 4, 2.5, .9); A.put('crkva_krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('crkva_st', (70, 84, 96))
for y in range(0, h, 32): dd.line((0, y, w, y), fill=(160, 166, 170), width=3)
for x in (0, 64, 127): dd.line((x, 0, x, h), fill=(160, 166, 170), width=3)
g.paste((255, 206, 140), (0, 0, w, h)); A.put('crkva_st', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (120, 150, 166))
for x in range(0, w, 32): dd.line((x, 0, x, h), fill=(200, 210, 214), width=3)
for y in range(0, h, 32): dd.line((0, y, w, y), fill=(200, 210, 214), width=3)
g.paste((200, 220, 240), (0, 0, w, h)); A.put('stuklo', d, g)
# --- покрив, земя
w, h, d, g, dd, dg, _ = A.cell('krov'); A.shum(d, np.array((150, 150, 148)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d); [dd.rectangle((x, y, x + 36, y + 24), fill=(112, 112, 110)) for x, y in zip(rnd.uniform(0, w - 36, 9), rnd.uniform(0, h - 24, 9))]; A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((176, 172, 166)), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((128, 126, 124)), 32, 64, 4, 3, .9); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('stapala', (150, 148, 144)); [(dd.rectangle((0, y, w, y + 5), fill=(96, 94, 92)), dd.line((0, y + 6, w, y + 6), fill=(200, 198, 194), width=2)) for y in range(0, h, 16)]; A.put('stapala', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((168, 166, 160)), 48, 48, 3, 3, .86); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((66, 68, 72)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(220, 220, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
for n, c in (('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('citigroup')
