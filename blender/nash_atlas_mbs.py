# Атлас за НАШИЯ Marina Bay Sands (11.12.2026): хотелските фасади (ленти балкони), торцове, корпусът на „кораба“, палубата, басейнът, подиумът. python3 nash_atlas_mbs.py
from uni_atlas2 import *
R = dict(fas=(0, 0, 640, 768), torec=(648, 0, 384, 768), korab=(1040, 0, 512, 128), paluba=(1040, 136, 256, 256), basein=(1304, 136, 256, 128), voda=(1304, 272, 256, 256), stuklo=(1040, 400, 256, 192), pokriv=(1560, 0, 256, 256), plaza=(1560, 264, 256, 256), treva=(1040, 600, 128, 128), dyrvo=(1176, 600, 128, 128), stvol=(1312, 600, 64, 64), palma=(1384, 600, 128, 128), beton=(1560, 528, 256, 128), svetlo=(1520, 600, 32, 32))
A = Atlas('mbs', R, seed=2010); rnd = A.rnd
w, h, d, g, dd, dg, _ = A.cell('fas', (150, 156, 160)); fh = h / 5     # 38 м × 15 м (5 етажа): стъклени ленти и бели плочи
for f in range(5):
    y = f * fh
    for i in range(16):
        x = i * w / 16; s = rnd.uniform(.85, 1.15); dd.rectangle((x + 2, y + 30, x + w / 16 - 2, y + fh - 4), fill=t3((86, 112, 128), s))
        if rnd.random() < .5: dg.rectangle((x + 3, y + 32, x + w / 16 - 3, y + fh - 6), fill=t3(((255, 226, 170), (255, 240, 210), (230, 236, 255))[int(rnd.integers(0, 3))], rnd.uniform(.4, .85)))
    dd.rectangle((0, y, w, y + 28), fill=(214, 216, 214)); dd.line((0, y + 28, w, y + 28), fill=(120, 126, 130), width=3)
[dd.line((x, 0, x, h), fill=(190, 196, 200), width=3) for x in np.arange(0, w, w / 16)]; A.put('fas', d, g)
w, h, d, g, dd, dg, _ = A.cell('torec'); A.shum(d, np.array((206, 204, 198)), 32, 64, 3, 2, .96); dd = ImageDraw.Draw(d); fh = h / 5
for f in range(5): y = f * fh; [(dd.rectangle((x - 6, y + 40, x + 6, y + fh - 20), fill=(84, 104, 118)), rnd.random() < .5 and dg.rectangle((x - 5, y + 42, x + 5, y + fh - 22), fill=(255, 224, 170))) for x in np.arange(24, w, 48)]
A.svetni(d, g, (0, 1), (.25, .2)); A.put('torec', d, g)
w, h, d, g, dd, dg, _ = A.cell('korab', (198, 202, 204)); [dd.line((0, y, w, y), fill=(150, 156, 162), width=4) for y in range(0, h, 32)]; [dd.line((x, 0, x, h), fill=(176, 180, 184), width=2) for x in range(0, w, 64)]; dg.rectangle((0, h - 20, w, h - 8), fill=(170, 210, 255)); A.put('korab', d, g)
w, h, d, g, dd, dg, _ = A.cell('paluba'); A.shum(d, np.array((168, 128, 92)), 16, 96, 8, 4, .86); A.svetni(d, g, (0, 1), (.15, .15)); A.put('paluba', d, g)
w, h, d, g, dd, dg, _ = A.cell('basein', (40, 150, 196)); dd.rectangle((0, 0, w, 12), fill=(230, 230, 226)); [dd.line((0, y, w, y), fill=(70, 176, 214), width=2) for y in range(20, h, 18)]; g.paste((20, 110, 170), (0, 0, w, h)); A.put('basein', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((42, 96, 118)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * .3), 200, 340, fill=(96, 150, 170), width=2) for x, y, s in zip(rnd.uniform(0, w, 50), rnd.uniform(0, h, 50), rnd.uniform(14, 40, 50))]; g.paste((10, 30, 50), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (90, 116, 132)); [(dd.rectangle((x + 3, 8, x + 29, h), fill=(70, 98, 118)), dg.rectangle((x + 3, 8, x + 29, h), fill=(255, 226, 176))) for x in range(0, w, 32)]; dd.rectangle((0, 0, w, 8), fill=(214, 216, 214)); dd.rectangle((0, h // 2 - 3, w, h // 2 + 3), fill=(214, 216, 214)); A.put('stuklo', d, g)
for n, c in (('pokriv', (150, 152, 150)), ('plaza', (188, 180, 166)), ('beton', (176, 174, 168))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put(n, d, g)
for n, c in (('treva', (86, 132, 58)), ('dyrvo', (56, 104, 46)), ('stvol', (104, 80, 58)), ('palma', (66, 112, 48))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (244, 244, 240)); dg.rectangle((0, 0, w, h), fill=(240, 246, 255)); A.put('svetlo', d, g)
A.zapishi(); webp('mbs')
