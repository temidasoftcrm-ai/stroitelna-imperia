# Атлас за НАШИЯ курорт „Metropolitan“ (по The Cosmopolitan, без имена и лога): тъмносиньо стъкло с бели извити балкони, LED колона с наш рисунък. python3 nash_atlas_cosmopolitan.py
from uni_vegas2 import *
A, rnd, K = vegas2('cosmopolitan', 2010, (40, 60, 90), .4, (236, 240, 244), dict(stuklo_b='e1', led='y1', podium2='e2'))
w, h, d, g, dd, dg, _ = A.cell('stuklo_b', (40, 62, 92))
for f in range(4):
    y = f * h / 4
    for i in range(12): x = i * w / 12; dd.rectangle((x + 2, y + 18, x + w / 12 - 2, y + h / 4 - 4), fill=t3((44, 66, 98), rnd.uniform(.8, 1.2))); rnd.random() < .45 and dg.rectangle((x + 3, y + 20, x + w / 12 - 3, y + h / 4 - 6), fill=t3((255, 230, 190), rnd.uniform(.4, .9)))
    dd.rectangle((0, y, w, y + 14), fill=(240, 242, 246)); dg.rectangle((0, y + 4, w, y + 8), fill=(120, 140, 180))
A.put('stuklo_b', d, g)
w, h, d, g, dd, dg, _ = A.cell('led', (10, 10, 20)); I = Image.new('RGB', (w, h)); di = ImageDraw.Draw(I)
for y in range(h): di.line((0, y, w, y), fill=t3((255 * (y / h), 60, 255 * (1 - y / h))))
for k in range(30): x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(6, 30); di.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=3)
pishi(di, 'METROPOLITAN', 'goth', w / 2, h / 2, w * .9, h * .1, (255, 255, 255)); g.paste(I); d.paste(Image.fromarray((np.asarray(I) * .7).astype(np.uint8))); A.put('led', d, g)
stuklo(A, 'podium2', (60, 70, 90), 10, 2, (200, 200, 210), .7)
A.zapishi(); webp('cosmopolitan')
