# Атлас за НАШИЯ One WTC (11.12.2026): стъклена стена (огледално синьо), призматичните перки на подиума, входът, короната, иглата. python3 nash_atlas_onewtc.py
from uni_atlas2 import *
R = dict(fas=(0, 0, 768, 1024), pod=(776, 0, 512, 512), vhod=(776, 520, 512, 160), korona=(776, 688, 512, 128), igla=(1296, 0, 128, 512), plaza=(1432, 0, 256, 256), treva=(1432, 264, 128, 128), dyrvo=(1568, 264, 128, 128), stvol=(1696, 264, 64, 64), avia=(1768, 264, 64, 64), svetlo=(1432, 400, 64, 64), krov=(1296, 520, 256, 256), voda=(1560, 400, 128, 128), granit=(1560, 536, 256, 128), stoman=(1696, 400, 128, 128))
A = Atlas('onewtc', R, seed=1776); rnd = A.rnd
# fas: 61 м × 40 м (10 етажа); модул 1,52 м → 40 колонки; небето се отразява — по-светло горе
w, h, d, g, dd, dg, _ = A.cell('fas'); a = np.zeros((h, w, 3), np.float32); gr = np.ones((h, 1))
a[:] = np.array((96, 132, 168)) * gr[..., None]; a += rnd.normal(0, 3, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dd = ImageDraw.Draw(d)
fh, mw = h / 10, w / 40
for f in range(10):
    y = f * fh
    for i in range(40):
        x = i * mw; s = rnd.uniform(.9, 1.1); dd.rectangle((x + 2, y + 6, x + mw - 2, y + fh - 4), fill=t3((88, 124, 160), s))
        if rnd.random() < .32: dg.rectangle((x + 3, y + 8, x + mw - 3, y + fh - 6), fill=t3(((255, 236, 200), (236, 244, 255), (255, 222, 170))[int(rnd.integers(0, 3))], rnd.uniform(.35, .8)))
    dd.rectangle((0, y, w, y + 5), fill=(150, 168, 184)); dg.rectangle((0, y, w, y + 5), fill=(8, 10, 12))
for i in range(41): x = i * mw; dd.rectangle((x - 1.5, 0, x + 1.5, h), fill=(176, 192, 206))
A.put('fas', d, g)
# pod: подиумът — вертикални призматични стъклени перки (сребристи), нощем светят бяло
w, h, d, g, dd, dg, _ = A.cell('pod', (112, 124, 136))
for x in range(0, w, 16): dd.rectangle((x, 0, x + 6, h), fill=(214, 222, 228)); dd.rectangle((x + 7, 0, x + 12, h), fill=(84, 98, 112)); dg.rectangle((x, 0, x + 7, h), fill=(150, 170, 200))
for y in range(0, h, 64): dd.line((0, y, w, y), fill=(120, 128, 136), width=2)
A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod', (70, 84, 96))      # лоби: високо стъкло + метални рамки
[(dd.rectangle((x + 4, 18, x + 60, h), fill=(54, 74, 92)), dg.rectangle((x + 4, 18, x + 60, h), fill=(255, 232, 186))) for x in range(0, w, 64)]; dd.rectangle((0, 0, w, 14), fill=(190, 198, 204)); [dd.line((x, 0, x, h), fill=(190, 198, 204), width=4) for x in range(0, w, 64)]; A.put('vhod', d, g)
w, h, d, g, dd, dg, _ = A.cell('korona', (132, 150, 166)); [dd.rectangle((x, 0, x + 22, h), fill=(110, 140, 166)) for x in range(0, w, 26)]; dd.rectangle((0, 0, w, 8), fill=(200, 208, 214)); g.paste((170, 190, 220), (0, 0, w, h)); A.put('korona', d, g)
w, h, d, g, dd, dg, _ = A.cell('igla', (190, 194, 198)); [dd.rectangle((0, y, w, y + 6), fill=(150, 154, 160)) for y in range(0, h, 32)]; [dd.line((x, 0, x, h), fill=(160, 164, 170), width=3) for x in range(0, w, 32)]; g.paste((120, 130, 150), (0, 0, w, h)); A.put('igla', d, g)
w, h, d, g, dd, dg, _ = A.cell('stoman', (170, 176, 182)); [dd.line((0, y, w, y), fill=(130, 136, 142), width=3) for y in range(0, h, 16)]; A.put('stoman', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov', (120, 124, 128)); A.shum(d, np.array((122, 126, 130)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d); [dd.rectangle((x, y, x + 40, y + 28), fill=(96, 100, 104)) for x, y in zip(rnd.uniform(0, w - 40, 10), rnd.uniform(0, h - 28, 10))]; A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((178, 172, 162)), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.18, .18)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((96, 98, 102)), 32, 64, 4, 3, .9); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((40, 70, 92)), 128, 128, 1, 4, 1); g.paste((20, 50, 80), (0, 0, w, h)); A.put('voda', d, g)
for n, c in (('treva', (86, 130, 58)), ('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (244, 244, 240)); dg.rectangle((0, 0, w, h), fill=(240, 246, 255)); A.put('svetlo', d, g)
A.zapishi(); webp('onewtc')
