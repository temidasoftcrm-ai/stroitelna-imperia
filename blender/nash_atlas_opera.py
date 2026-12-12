# Атлас за НАШАТА Опера в Сидни (11.12.2026): кремави плочки на ребра, стъклени стени, розов гранит. python3 nash_atlas_opera.py
from uni_atlas2 import *
R = dict(plochki=(0, 0, 1024, 768), rab=(1032, 0, 128, 256), vytre=(1168, 0, 128, 256), staklo=(1304, 0, 512, 512), granit=(1032, 520, 384, 248), terasa=(0, 776, 384, 384), stap=(392, 776, 256, 256), procep=(656, 776, 512, 128), foaye=(656, 912, 512, 160), voda=(1176, 784, 256, 256), lampa=(1440, 520, 64, 64), zelen=(1440, 592, 128, 128), hora=(1576, 520, 64, 64))
A = Atlas('opera', R, seed=1973); rnd = A.rnd; KR = np.array((236, 232, 220)); GR = np.array((188, 158, 142))
# черупката: v от петата към билото, u — ребрата; шеврони от лъскави плочки с матови кантове
w, h, d, g, dd, dg, _ = A.cell('plochki', t3(KR)); nr = 16; rw = w / nr
for i in range(nr):
    for j in range(-1, 14):
        y = j * 64; m = rnd.uniform(.94, 1.04); dd.polygon([(i * rw, y + 32), ((i + .5) * rw, y), ((i + 1) * rw, y + 32), ((i + 1) * rw, y + 92), ((i + .5) * rw, y + 60), (i * rw, y + 92)], fill=t3(KR, m)); [dd.line([(i * rw, y + 32 + k), ((i + .5) * rw, y + k), ((i + 1) * rw, y + 32 + k)], fill=t3(KR, m * .93), width=1) for k in range(10, 64, 10)]; dd.line([(i * rw, y + 32), ((i + .5) * rw, y), ((i + 1) * rw, y + 32)], fill=(206, 192, 166), width=6)
    dd.rectangle((i * rw - 4, 0, i * rw + 4, h), fill=(204, 190, 164)); dd.line((i * rw + 6, 0, i * rw + 6, h), fill=(168, 158, 140), width=2)
a = np.asarray(d).astype(np.float32) * (1 + rnd.normal(0, .012, (h, w, 1))); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.svetni(d, g, (0, 1), (1.0, .72), ((1, .95, .86), (.86, .90, 1.0)), base=.1); A.put('plochki', d, g)
w, h, d, g, dd, dg, _ = A.cell('rab', (214, 206, 188)); [dd.line((0, y, w, y), fill=(188, 178, 158), width=3) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.9, .8)); A.put('rab', d, g)
w, h, d, g, dd, dg, _ = A.cell('vytre', (178, 160, 140)); [dd.rectangle((x, 0, x + 8, h), fill=(146, 130, 112)) for x in range(0, w, 32)]; A.svetni(d, g, (0, 1), (1.3, 1.1)); A.put('vytre', d, g)
w, h, d, g, dd, dg, _ = A.cell('staklo', (70, 66, 62)); dg.rectangle((0, 0, w, h), fill=(255, 190, 104))      # топазено стъкло на бронзови ребра
for i in range(16):
    for j in range(12): s = rnd.uniform(.65, 1.35); dd.rectangle((i * 32 + 3, j * h / 12 + 3, i * 32 + 29, (j + 1) * h / 12), fill=t3((104, 84, 62), s)); dg.rectangle((i * 32 + 3, j * h / 12 + 3, i * 32 + 29, (j + 1) * h / 12), fill=t3((255, 188, 100), rnd.uniform(.65, 1.05)))
[(dd.rectangle((x - 3, 0, x + 3, h), fill=(150, 128, 96)), dg.rectangle((x - 3, 0, x + 3, h), fill=(80, 50, 22))) for x in range(0, w + 1, 32)]; [(dd.line((0, y, w, y), fill=(130, 110, 84), width=4), dg.line((0, y, w, y), fill=(90, 58, 26), width=4)) for y in np.arange(0, h, h / 12)]; A.put('staklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, GR, 64, 48, 5, 5, .84); A.svetni(d, g, (0, 1), (.8, .4)); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('terasa'); A.shum(d, GR * 1.05, 32, 48, 5, 4, .88); A.svetni(d, g, (0, 1), (.2, .2)); A.put('terasa', d, g)
w, h, d, g, dd, dg, _ = A.cell('stap'); A.shum(d, GR * 1.06, 256, 128, 2, 3, 1); dd = ImageDraw.Draw(d); [(dd.rectangle((0, y, w, y + 4), fill=t3(GR, .62)), dd.rectangle((0, y + 4, w, y + 7), fill=t3(GR, 1.2))) for y in range(0, h, 16)]; A.svetni(d, g, (0, 1), (.45, .45)); A.put('stap', d, g)
w, h, d, g, dd, dg, _ = A.cell('procep'); A.shum(d, GR, 64, 48, 5, 5, .86); dd = ImageDraw.Draw(d); [(dd.rectangle((0, y, w, y + 26), fill=(44, 46, 50)), dg.rectangle((0, y, w, y + 26), fill=(255, 200, 120)), [(dd.rectangle((x, y, x + 5, y + 26), fill=(120, 100, 76)), dg.rectangle((x, y, x + 5, y + 26), fill=(70, 46, 22))) for x in range(0, w, 32)]) for y in (20, 80)]; A.svetni(d, g, (0, 1), (.8, .5), maska=np.asarray(g).sum(2) < 60); A.put('procep', d, g)
w, h, d, g, dd, dg, _ = A.cell('foaye', (52, 50, 50)); dg.rectangle((0, 0, w, h), fill=(255, 206, 130)); [(q.rectangle((x, 0, x + 7, h), fill=c)) for q, c in ((dd, (150, 128, 96)), (dg, (80, 52, 24))) for x in range(0, w, 32)]; [q.rectangle((0, y, w, y + 8), fill=c) for q, c in ((dd, (170, 150, 120)), (dg, (90, 60, 30))) for y in (0, 76, h - 8)]; A.put('foaye', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((38, 96, 128)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * .35), 200, 340, fill=(96, 154, 178), width=2) for x, y, s in zip(rnd.uniform(0, w, 70), rnd.uniform(0, h, 70), rnd.uniform(14, 50, 70))]; g.paste((10, 34, 52), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampa', (250, 246, 230)); dg.rectangle((0, 0, w, h), fill=(255, 238, 196)); A.put('lampa', d, g)
w, h, d, g, dd, dg, _ = A.cell('zelen'); A.shum(d, np.array((72, 112, 58)), 8, 8, 14, 8, 1); A.put('zelen', d, g)
w, h, d, g, dd, dg, _ = A.cell('hora', (70, 74, 84)); A.put('hora', d, g)
A.zapishi(); webp('opera')
