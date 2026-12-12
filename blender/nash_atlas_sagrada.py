# Атлас за НАШАТА Саграда Фамилия (11.12.2026): пясъчник, кули с прорези, витражи, цветна керамика, бяло стъкло. python3 nash_atlas_sagrada.py
from uni_atlas3 import *
R = dict(kula=(0, 0, 384, 1024), evang=(392, 0, 320, 1024), zid=(720, 0, 512, 384), proz=(1240, 0, 256, 512), rojd=(720, 392, 512, 512), strasti=(1240, 520, 512, 384), slava=(1504, 0, 384, 384), manastir=(0, 1032, 768, 192), keram=(1504, 392, 128, 120), keram2=(1640, 392, 128, 120), bqlo=(1776, 392, 128, 120), kolona=(1760, 520, 96, 384), pokriv=(776, 912, 256, 256), ploch=(1040, 912, 256, 256), zelen=(1304, 912, 128, 128), kiparis=(1440, 912, 128, 128), zl=(1576, 912, 64, 64), kap=(1648, 912, 128, 128), vrata=(1784, 912, 192, 256), plod=(1304, 1048, 128, 128), plod2=(1440, 1048, 128, 128))
A = Atlas('sagrada', R, seed=1882); rnd = A.rnd; K = Kam(A, (204, 182, 148), ((1, .84, .58), (1, .80, .54))); T = K.T; ST = (52, 48, 48)
VC = ((60, 120, 210), (50, 160, 120), (230, 180, 60), (220, 90, 50), (150, 70, 160))
w, h, d, g, dd, dg = K.st('kula', 1.0, 16, 40, 5)      # камбанария: 6 вертикални ребра, между тях редица наклонени жалузи
for i in range(6):
    x = i * w / 6; dd.rectangle((x - 9, 0, x + 9, h), fill=t3(T, 1.12)); dd.line((x + 10, 0, x + 10, h), fill=t3(T, .55), width=4)
    for j in range(16):
        y = j * 64 + (i % 2) * 32
        if y < 40 or y > h - 120: continue
        dd.polygon([(x + 18, y + 10), (x + w / 12, y), (x + w / 6 - 16, y + 10), (x + w / 6 - 16, y + 48), (x + 18, y + 48)], fill=ST); dg.polygon([(x + 18, y + 10), (x + w / 12, y), (x + w / 6 - 16, y + 10), (x + w / 6 - 16, y + 48), (x + 18, y + 48)], fill=(190, 120, 50)); dd.polygon([(x + 16, y + 30), (x + w / 6 - 14, y + 22), (x + w / 6 - 14, y + 32), (x + 16, y + 40)], fill=t3(T, 1.06)); dd.rectangle((x + 14, y + 48, x + w / 6 - 12, y + 54), fill=t3(T, 1.18))
dd.rectangle((w - 9, 0, w, h), fill=t3(T, 1.12)); patina(A, d, 20); K.kr('kula', d, g, (1.0, .9))
w, h, d, g, dd, dg = K.st('evang', 1.03, 20, 50, 4)      # централни кули: триъгълни прозорци между наклонени ребра
for i in range(4):
    x = i * w / 4
    for j in range(13): y = j * 80; p = [(x + 16, y + 68), (x + w / 8, y + 8), (x + w / 4 - 12, y + 68)]; dd.polygon([(p[0][0] - 7, p[0][1] + 5), (p[1][0], p[1][1] - 10), (p[2][0] + 7, p[2][1] + 5)], fill=t3(T, 1.14)); dd.polygon(p, fill=(58, 62, 74)); dg.polygon(p, fill=t3((255, 206, 120), rnd.uniform(.7, 1.05)))
    dd.rectangle((x - 7, 0, x + 7, h), fill=t3(T, 1.15)); dd.line((x + 8, 0, x + 8, h), fill=t3(T, .6), width=3)
dd.rectangle((w - 7, 0, w, h), fill=t3(T, 1.15)); K.kr('evang', d, g, (1.0, 1.0))
w, h, d, g, dd, dg = K.st('zid', 1.0, 24, 64); patina(A, d, 20); K.kr('zid', d, g, (.8, .55))
w, h, d, g, dd, dg = K.st('proz', 1.0)      # прозорец: кръгла розета + три ланцета с витражи
dd.polygon(arka(24, 20, w - 24, h - 20, True), fill=t3(T, 1.12)); dd.polygon(arka(38, 42, w - 38, h - 20, True), fill=t3(T, .85)); c, cy, r = w / 2, 168, 48; dd.ellipse((c - r - 8, cy - r - 8, c + r + 8, cy + r + 8), fill=t3(T, 1.18))
for k in range(8): a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4; C_ = VC[k % 5]; p = [(c, cy), (c + r * math.cos(a0), cy + r * math.sin(a0)), (c + r * math.cos((a0 + a1) / 2), cy + r * math.sin((a0 + a1) / 2)), (c + r * math.cos(a1), cy + r * math.sin(a1))]; dd.polygon(p, fill=t3(C_, .5)); dg.polygon(p, fill=t3(C_, 1.2))
for i in range(3):
    a = 46 + i * 56; dd.polygon(arka(a, 250, a + 48, h - 34, True), fill=ST)
    for y in range(290, h - 36, 14): C_ = VC[int((y - 290) / 45 + i) % 5]; s = rnd.uniform(.7, 1.2); dd.rectangle((a + 3, y, a + 45, y + 11), fill=t3(C_, .45 * s)); dg.rectangle((a + 3, y, a + 45, y + 11), fill=t3(C_, 1.1 * s))
K.kr('proz', d, g, (.9, .8))
w, h, d, g, dd, dg = K.st('rojd', .96, 20, 50)      # фасада „Рождество“: гъсти органични релефи, ниши, фигури
def rj(dr):
    for _ in range(420): x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(6, 22); dr.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=int(rnd.integers(50, 215)))
    for k in range(5): dr.line([(x, 60 + k * 90 + 22 * math.sin(x / 40 + k)) for x in range(0, w + 8, 8)], fill=230, width=12)
    for y, hh in ((190, 84), (330, 96), (470, 104)): [chovek(dr, x + rnd.uniform(-6, 6), y, hh, rnd, 250) for x in range(40, w, 72)]
relef(d, rj, 3.4); K.kr('rojd', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('strasti', 1.06, 64, 128, 3)      # „Страсти“: голи ъглести стени с врати и групи
relef(d, lambda dr: ([dr.polygon([(x - 8, h), (x + 14, 30), (x + 26, 30), (x + 16, h)], fill=235) for x in range(30, w, 112)], [chovek(dr, x, 190, 84, rnd, 240) for x in (84, 110, 200, 226, 312, 338, 424, 450)]), 3.2); dd = ImageDraw.Draw(d)
for cx, W_ in ((w / 2, 46), (110, 32), (w - 110, 32)): dd.rectangle((cx - W_, 226, cx + W_, h), fill=(116, 96, 62)); dg.rectangle((cx - W_, 226, cx + W_, h), fill=(210, 150, 70)); [dd.line((cx - W_, y, cx + W_, y), fill=(84, 68, 44), width=2) for y in range(232, h, 9)]; dd.line((cx, 226, cx, h), fill=(40, 32, 22), width=4)
K.kr('strasti', d, g, (1.2, .9))
w, h, d, g, dd, dg = K.st('slava', 1.02, 24, 60)      # „Слава“: високи елипсовидни портали
for i in range(3): cx = (i + .5) * w / 3; [dd.ellipse((cx - 56 + k * 9, 40 + k * 18, cx + 56 - k * 9, 2 * h - 160 - k * 18), fill=t3(T, 1.14 if k % 2 == 0 else .74)) for k in range(4)]; dd.ellipse((cx - 22, 112, cx + 22, 2 * h - 232), fill=(98, 76, 50)); dg.ellipse((cx - 22, 112, cx + 22, 2 * h - 232), fill=(220, 150, 70))
K.kr('slava', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('manastir', 1.0, 20, 50)      # обиколният манастир: тройни прозорци
for i in range(6): cx = (i + .5) * w / 6; dd.polygon([(cx - 54, 60), (cx, 8), (cx + 54, 60)], fill=t3(T, 1.14)); dd.ellipse((cx - 13, 26, cx + 13, 52), fill=ST); dg.ellipse((cx - 13, 26, cx + 13, 52), fill=VC[i % 5]); [proz(dd, dg, cx + o - 12, 74, cx + o + 12, h - 34, T, ST, (255, 196, 110), 4, True) for o in (-32, 0, 32)]; dd.rectangle((cx + w / 12 - 8, 30, cx + w / 12 + 8, h), fill=t3(T, 1.12))
K.kr('manastir', d, g, (.9, .7))
def mozaika(n, cs, st=9):
    w, h, d, g, dd, dg, _ = A.cell(n); [dd.polygon([(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)), (x + st, y + rnd.uniform(-2, 2)), (x + st + rnd.uniform(-2, 2), y + st), (x, y + st)], fill=t3(cs[int(rnd.integers(0, len(cs)))], rnd.uniform(.8, 1.15))) for y in range(-2, h, st) for x in range(-2, w, st)]; a = np.asarray(d).astype(np.float32) * np.array((1, .9, .75)) * .95; g.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.put(n, d, g)
mozaika('keram', ((216, 64, 40), (236, 150, 50), (240, 226, 190))); mozaika('keram2', ((238, 196, 70), (244, 236, 214), (190, 60, 44))); mozaika('bqlo', ((244, 246, 248), (226, 234, 242), (212, 226, 238)), 16); mozaika('plod', ((220, 90, 40), (236, 140, 46), (200, 50, 40))); mozaika('plod2', ((110, 150, 60), (160, 180, 70), (90, 60, 120)))
w, h, d, g, dd, dg = K.st('kolona', 1.08, 200, 200, 3); kaneli(d, T, 4, .3); K.kr('kolona', d, g, (1.1, .9))
w, h, d, g, dd, dg = K.st('pokriv', .84, 32, 48, 6); K.kr('pokriv', d, g, (.3, .2))
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((164, 154, 138)), 32, 32, 6, 3, .87); A.svetni(d, g, (0, 1), (.18, .18)); A.put('ploch', d, g)
for n, c in (('zelen', (84, 120, 58)), ('kiparis', (46, 104, 62))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 14, 8, 1); n == 'kiparis' and A.svetni(d, g, (0, 1), (1.6, 1.4), ((.8, 1, .7),) * 2); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('zl', (236, 192, 84)); dg.rectangle((0, 0, w, h), fill=(240, 180, 80)); A.put('zl', d, g)
w, h, d, g, dd, dg = K.st('kap', 1.07, 64, 128); K.kr('kap', d, g, (.9, .8))
w, h, d, g, dd, dg = K.st('vrata', 1.0, 24, 64); proz(dd, dg, 40, 20, w - 40, h, T, (92, 110, 72), (200, 150, 80), 14, True); dd.line((w / 2, 60, w / 2, h), fill=(50, 56, 38), width=4); K.kr('vrata', d, g, (1, .8))
A.zapishi(); webp('sagrada')
