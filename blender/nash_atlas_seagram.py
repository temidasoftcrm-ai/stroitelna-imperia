# Атлас за НАШАТА Сийграм (12.12.2026, Ню Йорк, част 10): тъмен бронз и бронзово стъкло, I-профилите на всеки модул (1,41 м), щорите в три положения,
#   бронзовите жалузи на техническата корона, стъкленото лоби, светещият таван под кулата, площадът с розов гранит и зелен мрамор, басейните.
#   Без надписи и без лого.   python3 nash_atlas_seagram.py
from uni_atlas_ny import *
R = dict(fas=(0, 0, 1016, 1200), krona=(0, 1208, 1016, 560), lobi=(0, 1776, 1016, 272),
         bronz=(1024, 0, 128, 128), tavan=(1160, 0, 256, 256), kolona=(1424, 0, 120, 256), krov=(1552, 0, 256, 256), trotoar=(1816, 0, 192, 192),
         plaza=(1024, 264, 256, 256), mramor=(1288, 264, 256, 128), voda=(1288, 400, 128, 128), dyrvo=(1424, 400, 128, 128), asfalt=(1560, 264, 256, 256),
         stvol=(1824, 200, 64, 64), fontan=(1896, 200, 64, 64), granit=(1024, 536, 512, 120), zad=(1544, 536, 384, 256))
A = Atlas('seagram', R, seed=1958); rnd = A.rnd
BR, BRS, BRT = (78, 58, 40), (138, 104, 70), (46, 34, 24)          # бронз, отблясък, сянка
STK = (96, 82, 70)                                                   # бронзово (розово-кафяво) стъкло
def bronz_shum(d, c, k=3.0):
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; a += rnd.normal(0, k, (h, w, 1)); a *= (1 + .04 * np.sin(np.arange(w) / w * 40)[None, :, None])
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def iprofil(dd, x, y0, y1, s=1.0):
    """Вертикален I-профил: тъмно тяло, светъл ръб отляво (светлина), сянка отдясно."""
    dd.rectangle((x - 4 * s, y0, x + 4 * s, y1), fill=BR); dd.rectangle((x - 4 * s, y0, x - 2 * s, y1), fill=BRS); dd.rectangle((x + 4 * s, y0, x + 7 * s, y1), fill=BRT)
# --- фасадата: 3 оси (по 6 модула по 1,41 м) × 8 етажа по 3,75 м; ~40 px/м
w, h, d, g, dd, dg, _ = A.cell('fas', BR); MW, FH = w / 18, h / 8
for f in range(8):
    y = f * FH; y0, y1 = y + .40 * FH / 3.75, y + FH - .78 * FH / 3.75          # стъклото между парапета и тавана
    for i in range(18):
        x0, x1 = i * MW + 4, (i + 1) * MW - 4; s = rnd.uniform(.92, 1.08)
        a = np.linspace(1.10, .88, int(y1 - y0) + 1)
        for k, yy in enumerate(range(int(y0), int(y1))): dd.line((x0, yy, x1, yy), fill=t3(STK, s * a[k]))
        dd.polygon([(x0, y0), (x0 + (x1 - x0) * .6, y0), (x0, y0 + (y1 - y0) * .45)], fill=t3(STK, s * 1.18))           # отблясък
        sh = (0, 0, 0, 0, .25, .33, .5, 1.0)[int(rnd.integers(0, 8))]                                                                   # щорите: горе / половин / долу
        if sh: dd.rectangle((x0, y0, x1, y0 + (y1 - y0) * sh), fill=t3((136, 120, 100), rnd.uniform(.9, 1.05)))
        if rnd.random() < .55:
            c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; k = rnd.uniform(.6, 1.0); dg.rectangle((x0, y0, x1, y1), fill=t3(c, k))
            if sh: dg.rectangle((x0, y0, x1, y0 + (y1 - y0) * sh), fill=t3(c, k * .55))
    dd.rectangle((0, y1, w, y + FH), fill=t3(BR, .82)); dd.rectangle((0, y, w, y0), fill=t3(BR, .82))                          # бронзовите парапетни панели
    dd.line((0, y1 + 2, w, y1 + 2), fill=BRS, width=2); dd.line((0, y0 - 2, w, y0 - 2), fill=BRT, width=2)
for i in range(19): iprofil(dd, i * MW, 0, h, 1.5 if i % 6 == 0 else 1.0)
bronz_shum(d, BR, 2.0); A.put('fas', d, g)
# --- короната: бронзови жалузи (технически етажи), профилите продължават; нощем едва светят
w, h, d, g, dd, dg, _ = A.cell('krona', t3(BR, .8)); MW = w / 18
for y in range(18, h, 9): dd.rectangle((0, y, w, y + 4), fill=t3(BRS, .78)); dd.line((0, y + 5, w, y + 5), fill=BRT, width=2)
dd.rectangle((0, 0, w, 16), fill=t3(BRS, .9)); dd.rectangle((0, 16, w, 20), fill=BRT)
for i in range(19): iprofil(dd, i * MW, 16, h, 1.5 if i % 6 == 0 else 1.0)
bronz_shum(d, BR, 2.0); A.svetni(d, g, (0, 1), (.10, .03), ((1, .82, .6), (1, .82, .6))); A.put('krona', d, g)
# --- лобито: високо прозрачно стъкло в бронзови рамки, светло вътре
w, h, d, g, dd, dg, _ = A.cell('lobi', (60, 52, 44)); MW = w / 18
for i in range(18):
    x0, x1 = i * MW + 3, (i + 1) * MW - 3; dd.rectangle((x0, 14, x1, h), fill=t3((70, 70, 66), rnd.uniform(.9, 1.1))); dd.rectangle((x0, h * .45, x1, h), fill=(84, 80, 74))
    dg.rectangle((x0, 14, x1, h), fill=t3((255, 232, 190), rnd.uniform(.75, .95)))
for i in range(19): iprofil(dd, i * MW, 0, h, .8)
for x in (6 * MW + MW * .5, 9 * MW, 12 * MW - MW * .5): dd.rectangle((x - 22, h * .3, x + 22, h), fill=(52, 46, 38)); dd.rectangle((x - 18, h * .34, x + 18, h), fill=(120, 116, 106)); dg.rectangle((x - 18, h * .34, x + 18, h), fill=(255, 238, 200))   # въртящи се врати
dd.rectangle((0, 0, w, 14), fill=BRS); A.put('lobi', d, g)
# --- бронз (ребра, ръбове), колоните, таванът под кулата (светещ)
w, h, d, g, dd, dg, _ = A.cell('bronz', BR); bronz_shum(d, BR, 3); A.put('bronz', d, g)
w, h, d, g, dd, dg, _ = A.cell('kolona', BR); dd.rectangle((0, 0, 30, h), fill=BRS); dd.rectangle((90, 0, w, h), fill=BRT); bronz_shum(d, BR, 2); A.put('kolona', d, g)
w, h, d, g, dd, dg, _ = A.cell('tavan', (206, 200, 188))
for x in range(0, w, 32): dd.line((x, 0, x, h), fill=(170, 164, 152), width=2)
for y in range(0, h, 32): dd.line((0, y, w, y), fill=(170, 164, 152), width=2)
g.paste((236, 220, 188), (0, 0, w, h)); A.put('tavan', d, g)
# --- покривът, задната стена без прозорци (към съседите)
w, h, d, g, dd, dg, _ = A.cell('krov'); A.shum(d, np.array((96, 92, 88)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d); [dd.rectangle((x, y, x + 36, y + 24), fill=(70, 66, 62)) for x, y in zip(rnd.uniform(0, w - 36, 9), rnd.uniform(0, h - 24, 9))]; A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('zad'); A.shum(d, np.array((120, 104, 88)), 16, 48, 4, 2, .93); A.put('zad', d, g)
# --- площадът: розов гранит на големи плочи, зелен мрамор на парапетите, вода, тротоар, асфалт
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((184, 160, 150)), 64, 64, 4, 3, .9); A.svetni(d, g, (0, 1), (.14, .14)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((150, 128, 120)), 32, 64, 4, 3, .9); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('mramor', (64, 92, 76)); a = np.asarray(d).astype(np.float32) + rnd.normal(0, 5, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dd = ImageDraw.Draw(d)
for _ in range(30): x0, y0 = rnd.uniform(0, w), rnd.uniform(0, h); dd.line((x0, y0, x0 + rnd.uniform(-50, 50), y0 + rnd.uniform(-20, 20)), fill=(150, 176, 160), width=1)
dd.rectangle((0, 0, w, 10), fill=(110, 140, 122)); A.put('mramor', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((56, 92, 100)), 128, 128, 1, 4, 1); g.paste((60, 120, 150), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('fontan', (236, 244, 250)); dg.rectangle((0, 0, w, h), fill=(200, 230, 255)); A.put('fontan', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((168, 166, 160)), 48, 48, 3, 3, .86); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((66, 68, 72)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(220, 220, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
for n, c in (('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('seagram')
