# Атлас за НАШИТЕ кули Петронас (11.12.2026): неръждаеми ленти и тъмно стъкло, мостът, подиумът, водното огледало. python3 nash_atlas_petronas.py
from uni_atlas2 import *
R = dict(fas=(0, 0, 768, 1088), stoman=(776, 0, 256, 128), shpil=(776, 136, 128, 256), most=(776, 400, 512, 160), podium=(1040, 0, 768, 352), oberl=(776, 568, 256, 256), plaza=(1040, 568, 256, 256), voda=(1304, 568, 256, 256), treva=(1568, 568, 128, 128), dyrvo=(1704, 568, 96, 128), pokriv=(1568, 704, 128, 128), vhod=(0, 1096, 768, 256), granit=(1304, 400, 256, 128), avia=(1704, 704, 48, 48), svetlo=(1760, 704, 48, 48))
A = Atlas('petronas', R, seed=88); rnd = A.rnd; ST = np.array((196, 202, 208)); SL = ((0.92, 0.96, 1.0), (0.92, 0.96, 1.0))
w, h, d, g, dd, dg, _ = A.cell('fas', tuple(int(v) for v in ST)); fh = h / 16          # 16 етажа × 12 оси
for f in range(16):
    y = h - (f + 1) * fh
    for k, c in ((0, 0.70), (3, 1.0), (6, 1.22), (10, 1.28), (14, 1.08), (18, 0.82)): dd.rectangle((0, y + k, w, y + k + 4), fill=t3(ST, c))           # тръбният сенник
    dd.rectangle((0, y + 22, w, y + 25), fill=(40, 50, 56)); dd.rectangle((0, y + 26, w, y + 54), fill=(46, 66, 72)); dd.rectangle((0, y + 54, w, y + fh), fill=t3(ST, 0.92)); dd.rectangle((0, y + 57, w, y + 60), fill=t3(ST, 1.15))
    for i in range(24):
        a, b = i * 32 + 2, i * 32 + 30; dd.rectangle((a, y + 27, b, y + 53), fill=t3((48, 72, 80), rnd.uniform(0.7, 1.4))); dd.polygon([(a, y + 53), (a + 16, y + 27), (b, y + 27), (a + 14, y + 53)], fill=t3((72, 98, 108), rnd.uniform(0.8, 1.2)))
        if rnd.random() < 0.55: dg.rectangle((a, y + 27, b, y + 53), fill=t3(((255, 226, 170), (240, 244, 255), (255, 206, 130))[int(rnd.integers(0, 3))], rnd.uniform(0.55, 1.0)))
    dg.rectangle((0, y + 4, w, y + 14), fill=(112, 120, 132)); dg.rectangle((0, y + 55, w, y + 62), fill=(66, 72, 82))
A.put('fas', d, g)
w, h, d, g, dd, dg, _ = A.cell('stoman', t3(ST)); [dd.rectangle((0, y, w, y + 8), fill=t3(ST, k)) for y, k in zip(range(0, h, 8), np.tile((1.2, 1.1, 0.95, 0.8), 4))]; A.svetni(d, g, (0, 1), (0.75, 0.75), SL); A.put('stoman', d, g)
w, h, d, g, dd, dg, _ = A.cell('shpil', t3(ST, 1.05)); [dd.line((x, 0, x, h), fill=t3(ST, 0.8 if x % 32 else 1.25), width=4) for x in range(0, w, 16)]; A.svetni(d, g, (0, 1), (1.0, 1.1), SL, base=0.2); A.put('shpil', d, g)
w, h, d, g, dd, dg, _ = A.cell('most', t3(ST, 1.02))       # два етажа остъклен мост
for y in (18, 90): dd.rectangle((0, y, w, y + 50), fill=(52, 74, 82)); dg.rectangle((0, y, w, y + 50), fill=(255, 232, 180)); [(dd.line((x, y, x + 16, y + 50), fill=t3(ST, 1.1), width=4), dd.line((x, y, x, y + 50), fill=t3(ST, 0.9), width=5), dg.line((x, y, x, y + 50), fill=(90, 84, 66), width=5)) for x in range(0, w + 1, 32)]
A.svetni(d, g, (0, 1), (0.5, 0.5), SL, np.asarray(d).sum(2) > 420); A.put('most', d, g)
w, h, d, g, dd, dg, _ = A.cell('podium', (152, 140, 128))       # подиум: гранитни и стоманени ленти, 6 ет.
for f in range(6):
    y = h - (f + 1) * h / 6; dd.rectangle((0, y, w, y + 18), fill=t3((172, 158, 142), rnd.uniform(0.95, 1.05))); dd.rectangle((0, y + 18, w, y + 23), fill=t3(ST, 1.1))
    for i in range(16): a = i * 48; s = rnd.uniform(0.7, 1.35); dd.rectangle((a + 3, y + 24, a + 45, y + h / 6 - 3), fill=t3((48, 66, 74), s)); rnd.random() < (1 if f == 0 else 0.6) and dg.rectangle((a + 3, y + 24, a + 45, y + h / 6 - 3), fill=t3((255, 212, 140), rnd.uniform(0.6, 1.0)))
A.put('podium', d, g)
w, h, d, g, dd, dg, _ = A.cell('oberl', (78, 108, 118)); dg.rectangle((0, 0, w, h), fill=(170, 160, 120)); [(q.line((x, 0, x, h), fill=c, width=5), q.line((0, x, w, x), fill=c, width=5)) for q, c in ((dd, t3(ST)), (dg, (50, 48, 40))) for x in range(0, w + 1, 32)]; A.put('oberl', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((178, 168, 154)), 32, 32, 6, 2, 0.88); dd = ImageDraw.Draw(d); [dd.rectangle((0, y, w, y + 9), fill=(138, 118, 104)) for y in (0, 128)]; A.svetni(d, g, (0, 1), (0.18, 0.18)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((62, 122, 142)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * 0.35), 200, 340, fill=(120, 178, 192), width=2) for x, y, s in zip(rnd.uniform(0, w, 60), rnd.uniform(0, h, 60), rnd.uniform(14, 50, 60))]; g.paste((20, 70, 96), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((78, 112, 52)), 8, 8, 12, 7, 1); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyrvo'); A.shum(d, np.array((56, 92, 42)), 8, 8, 20, 10, 1); A.put('dyrvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((150, 148, 146)), 32, 32, 4, 4, 0.92); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((166, 150, 136)), 32, 64, 5, 4, 0.9); A.svetni(d, g, (0, 1), (0.5, 0.3)); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod', (58, 82, 90)); dg.rectangle((0, 0, w, h), fill=(255, 220, 150)); [(q.line((x, 0, x, h), fill=c, width=6)) for q, c in ((dd, t3(ST)), (dg, (90, 78, 54))) for x in range(0, w + 1, 48)]; [(q.line((0, y, w, y), fill=c, width=6)) for q, c in ((dd, t3(ST)), (dg, (90, 78, 54))) for y in range(0, h, 64)]; A.put('vhod', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (240, 240, 236)); dg.rectangle((0, 0, w, h), fill=(255, 244, 214)); A.put('svetlo', d, g)
A.zapishi(); webp('petronas')
