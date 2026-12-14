# Атлас за НАШАТА „Lakeshore Tower“ (13.12.2026, Чикаго — по Willis/Sears Tower, без реални имена и лога): черна алуминиева обшивка, бронзово-тъмно стъкло,
#   черни вертикални мулиони (3 прозореца в ос 4,57 м), черни парапетни ленти на всеки етаж; технически пояси с жалузи; високо стъклено лоби; бели антени, червени светлини.
#   python3 nash_atlas_willis.py
from uni_atlas_ny import *
R = dict(fas=(0, 0, 1020, 1460), teh=(0, 1468, 1020, 184), lobi=(0, 1660, 1020, 368),
         alu=(1028, 0, 128, 128), krov=(1164, 0, 256, 256), krov_m=(1428, 0, 128, 128), antena=(1564, 0, 96, 512), avia=(1668, 0, 48, 48), stuklo=(1724, 0, 128, 128),
         trotoar=(1028, 264, 256, 256), asfalt=(1292, 264, 256, 256), granit=(1028, 528, 512, 128), dyrvo=(1556, 528, 128, 128), stvol=(1692, 528, 64, 64), kolona=(1764, 528, 96, 256))
A = Atlas('willis', R, seed=1973); rnd = A.rnd
CH, CHS, CHT = (30, 30, 32), (74, 74, 78), (14, 14, 16)          # черен алуминий: тяло, отблясък, сянка
STK = (58, 46, 36)                                                  # бронзово-тъмно стъкло
def alu_shum(d, k=2.5):
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; a += rnd.normal(0, k, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def mulion(dd, x, y0, y1, s=1.0):
    """Черен вертикален мулион: светъл ръб отляво, сянка отдясно."""
    dd.rectangle((x - 4 * s, y0, x + 4 * s, y1), fill=CH); dd.rectangle((x - 4 * s, y0, x - 2 * s, y1), fill=CHS); dd.rectangle((x + 4 * s, y0, x + 6 * s, y1), fill=CHT)
# --- фасадата: 5 оси по 4,57 м (по 3 прозореца) × 8 етажа по 4,09 м
w, h, d, g, dd, dg, _ = A.cell('fas', CH); OW, FH = w / 5, h / 8; PW = OW / 3; SP = FH * .24          # парапетната (черна) лента ≈ 1 м
for f in range(8):
    y = f * FH; y0, y1 = y + 6, y + FH - SP; tyma = rnd.random() < .12                                   # понякога цял тъмен етаж
    for i in range(15):
        x0, x1 = i * PW + 5, (i + 1) * PW - 5; s = rnd.uniform(.9, 1.1); a = np.linspace(1.25, .85, int(y1 - y0) + 1)
        for k, yy in enumerate(range(int(y0), int(y1))): dd.line((x0, yy, x1, yy), fill=t3(STK, s * a[k]))
        dd.polygon([(x0, y0), (x0 + (x1 - x0) * .7, y0), (x0, y0 + (y1 - y0) * .35)], fill=t3((84, 82, 86), s))                         # отражение на небето
        sh = (0, 0, 0, .2, .35, .6)[int(rnd.integers(0, 6))]
        if sh: dd.rectangle((x0, y0, x1, y0 + (y1 - y0) * sh), fill=t3((104, 92, 78), rnd.uniform(.85, 1.05)))                      # щори
        if not tyma and rnd.random() < .5:
            c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; k = rnd.uniform(.55, 1.0); dg.rectangle((x0, y0, x1, y1), fill=t3(c, k))
            if sh: dg.rectangle((x0, y0, x1, y0 + (y1 - y0) * sh), fill=t3(c, k * .5))
    dd.rectangle((0, y1, w, y + FH), fill=t3(CH, .9)); dd.line((0, y1 + 2, w, y1 + 2), fill=CHS, width=2); dd.line((0, y + FH - 2, w, y + FH - 2), fill=CHT, width=2)
    dd.rectangle((0, y, w, y0), fill=t3(CH, .85))
for i in range(16): mulion(dd, i * PW, 0, h, 1.8 if i % 3 == 0 else 1.0)
alu_shum(d); A.put('fas', d, g)
# --- технически етаж: черни жалузи, мулионите продължават; нощем почти тъмно
w, h, d, g, dd, dg, _ = A.cell('teh', t3(CH, .8)); PW = w / 15
for y in range(10, h - 8, 10): dd.rectangle((0, y, w, y + 4), fill=(52, 52, 56)); dd.line((0, y + 5, w, y + 5), fill=CHT, width=2)
dd.rectangle((0, 0, w, 6), fill=CH); dd.rectangle((0, h - 8, w, h), fill=CH)
for i in range(16): mulion(dd, i * PW, 0, h, 1.8 if i % 3 == 0 else 1.0)
alu_shum(d); A.put('teh', d, g)
# --- лобито: два етажа високо стъкло, светло вътре; врати в средата
w, h, d, g, dd, dg, _ = A.cell('lobi', CH); OW = w / 5
for i in range(10):
    x0, x1 = i * OW / 2 + 6, (i + 1) * OW / 2 - 6; dd.rectangle((x0, 40, x1, h), fill=t3((66, 62, 58), rnd.uniform(.9, 1.1))); dd.rectangle((x0, h * .55, x1, h), fill=(84, 78, 70))
    dd.polygon([(x0, 40), (x1, 40), (x0, 40 + (h - 40) * .3)], fill=(92, 92, 96)); dg.rectangle((x0, 40, x1, h), fill=t3((255, 232, 190), rnd.uniform(.7, .95)))
dd.rectangle((0, 0, w, 40), fill=t3(CH, .9)); dd.rectangle((0, h * .5, w, h * .5 + 6), fill=CH)
for x in (2 * OW + OW * .25, 2 * OW + OW * .75): dd.rectangle((x - 28, h * .55, x + 28, h), fill=(40, 38, 36)); dd.rectangle((x - 24, h * .58, x + 24, h), fill=(130, 124, 112)); dg.rectangle((x - 24, h * .58, x + 24, h), fill=(255, 238, 200))
for i in range(11): mulion(dd, i * OW / 2, 0, h, 1.6)
alu_shum(d); A.put('lobi', d, g)
# --- алуминий (ръбове, парапети), колони на лобито, покриви, машинни кутии
w, h, d, g, dd, dg, _ = A.cell('alu', CH); dd.rectangle((0, 0, w, 10), fill=CHS); alu_shum(d, 3); A.put('alu', d, g)
w, h, d, g, dd, dg, _ = A.cell('kolona', CH); dd.rectangle((0, 0, 20, h), fill=CHS); dd.rectangle((76, 0, w, h), fill=CHT); alu_shum(d); A.put('kolona', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov'); A.shum(d, np.array((92, 90, 88)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d)
for _ in range(10): x, y = rnd.uniform(0, w - 40), rnd.uniform(0, h - 28); dd.rectangle((x, y, x + 40, y + 28), fill=(64, 62, 60)); dd.rectangle((x + 4, y + 4, x + 18, y + 14), fill=(110, 108, 104))
A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov_m', (58, 58, 60)); [dd.line((0, y, w, y), fill=(40, 40, 42), width=3) for y in range(6, h, 10)]; A.put('krov_m', d, g)
# --- антената: бели сегменти, по-тъмни ръбове на решетката (u повтаря около мачтата)
w, h, d, g, dd, dg, _ = A.cell('antena', (226, 226, 222)); [dd.line((0, y, w, y), fill=(150, 150, 150), width=3) for y in range(0, h, 24)]
for y in range(0, h, 24): dd.line((0, y, w, y + 24), fill=(170, 170, 168), width=2); dd.line((w, y, 0, y + 24), fill=(170, 170, 168), width=2)
dd.rectangle((0, 0, 6, h), fill=(140, 140, 140)); A.svetni(d, g, (0, 1), (.03, .12), ((.8, .85, 1), (.8, .85, 1))); A.put('antena', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (200, 24, 18)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
# --- „Перваза“: стъклени кутии на 103-ия етаж (светли, със стоманени ръбове)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (120, 140, 156)); dd.rectangle((0, 0, w - 1, h - 1), outline=(60, 60, 64), width=6); dd.line((0, 0, w, h * .6), fill=(176, 196, 210), width=10)
dg.rectangle((6, 6, w - 6, h - 6), fill=(230, 220, 190)); A.put('stuklo', d, g)
# --- улицата: тротоар, асфалт, гранитен цокъл, дървета
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((164, 162, 156)), 48, 48, 3, 3, .86); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((62, 64, 68)), 8, 8, 3, 5, 1.0); dd = ImageDraw.Draw(d); [dd.rectangle((w / 2 - 3, y, w / 2 + 3, y + 40), fill=(220, 220, 214)) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((84, 80, 78)), 32, 64, 4, 3, .9); A.put('granit', d, g)
for n, c in (('dyrvo', (60, 100, 48)), ('stvol', (96, 76, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
A.zapishi(); webp('willis')
