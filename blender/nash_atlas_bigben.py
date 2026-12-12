# Атлас за НАШИЯ Биг Бен (11.12.2026): меден варовик с готическа украса, циферблат, черно-златен покрив. python3 nash_atlas_bigben.py
from uni_atlas3 import *
R = dict(stvol=(0, 0, 512, 1024), chas=(520, 0, 512, 512), ram=(520, 520, 512, 504), kambana=(1040, 0, 512, 384), pokriv=(1040, 392, 384, 512), kula=(1560, 0, 96, 1024), osnova=(0, 1032, 512, 448), friz=(520, 1032, 512, 96), feneri=(1040, 912, 256, 256), zlato=(1664, 0, 64, 64), kap=(1664, 72, 128, 128), chern=(1664, 208, 128, 128), ploch=(1664, 344, 256, 256), svod=(1304, 912, 128, 128), strelka=(1664, 608, 64, 64), treva=(1664, 680, 128, 128), kyrt=(1440, 392, 112, 256))
A = Atlas('bigben', R, seed=1859); rnd = A.rnd; K = Kam(A, (206, 178, 128), ((1.0, 0.80, 0.46), (1.0, 0.80, 0.48))); T = K.T; AU = (232, 182, 72); C = np.array((58, 62, 70)); SV = (255, 206, 120)
def pan(dr, x0, y0, x1, y1, n, f=70):      # ослепителни готически пана
    b = (x1 - x0) / n; [(dr.rectangle((x0 + i * b, y0, x0 + (i + 1) * b, y1), fill=200), dr.polygon(arka(x0 + i * b + b * .16, y0 + b * .2, x0 + (i + 1) * b - b * .16, y1 - 4, True), fill=f)) for i in range(n)]
w, h, d, g, dd, dg = K.st('stvol', 1.0, 24, 60); H = h / 4      # 4 етажа пана × 3 прозоречни оси между вертикални ребра
relef(d, lambda dr: ([(pan(dr, 0, f * H + 46, w, (f + 1) * H - 4, 9), dr.rectangle((0, f * H, w, f * H + 12), fill=250), [dr.ellipse((x + 5, f * H + 17, x + 25, f * H + 39), fill=230) for x in range(0, w, 30)]) for f in range(4)], [dr.rectangle((i * w / 3 - 12, 0, i * w / 3 + 12, h), fill=250) for i in range(4)]), 3.0)
for f in range(4):
    for i in range(3): cx = (i + .5) * w / 3; proz(dd, dg, cx - 15, f * H + 88, cx + 15, (f + 1) * H - 34, T, (44, 46, 52), SV, 4, True, red=4)
patina(A, d, 30, (0.84, 0.97)); K.kr('stvol', d, g, (0.85, 0.75))
# циферблатът
w, h, d, g, dd, dg, _ = A.cell('chas', t3(AU)); c = w / 2; dg.rectangle((0, 0, w, h), fill=(170, 124, 48))
for q in (dd, dg):
    n_ = q is dg
    for r, f in ((250, (30, 46, 92)), (238, AU), (228, (28, 34, 52)), (220, (244, 240, 222)), (178, (28, 34, 52)), (174, (244, 240, 222)), (74, AU), (68, (238, 230, 204))): q.ellipse((c - r, c - r, c + r, c + r), fill=t3(f, 1) if not n_ else ((255, 246, 208) if sum(f) > 600 else t3(f, 0.7)))
    for i in range(60): a = i * math.pi / 30; q.line((c + 208 * math.sin(a), c - 208 * math.cos(a), c + 219 * math.sin(a), c - 219 * math.cos(a)), fill=(28, 34, 52), width=6 if i % 5 == 0 else 3)
    for i in range(24): a = i * math.pi / 12; q.line((c + 76 * math.sin(a), c - 76 * math.cos(a), c + 172 * math.sin(a), c - 172 * math.cos(a)), fill=(120, 116, 108), width=2)
    for r in (106, 140): q.ellipse((c - r, c - r, c + r, c + r), outline=(120, 116, 108), width=2)
F = ImageFont.truetype(SH.replace('Sans-Bold', 'Serif-Bold'), 30)
for i, s in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
    m = Image.new('L', (90, 50)); ImageDraw.Draw(m).text((45, 25), s, font=F, fill=255, anchor='mm'); m = m.rotate(-i * 30, expand=True, resample=Image.BICUBIC); a = i * math.pi / 6; x, y = int(c + 199 * math.sin(a) * .98 - m.width / 2), int(c - 199 * math.cos(a) * .98 - m.height / 2)
    for im in (d, g): im.paste((24, 30, 48), (x, y), m)
A.put('chas', d, g)
# полето около циферблата
w, h, d, g, dd, dg = K.st('ram', 1.04, 30, 60); relef(d, lambda dr: (ramka(dr, w, h, 18), pan(dr, 24, h - 74, w - 24, h - 24, 14), pan(dr, 24, 24, w - 24, 70, 14)), 3.0); dd = ImageDraw.Draw(d)
for x, y in ((104, 112), (w - 104, 112), (104, h - 122), (w - 104, h - 122)):
    for q in (dd, dg): q.ellipse((x - 34, y - 34, x + 34, y + 34), fill=AU); q.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(36, 56, 108)); q.polygon([(x, y - 20), (x + 8, y), (x, y + 20), (x - 8, y)], fill=AU)
for q in (dd, dg): q.rectangle((24, h - 98, w - 24, h - 80), fill=(36, 56, 108)); [q.rectangle((x, h - 94, x + 9, h - 84), fill=AU) for x in range(32, w - 34, 17)]
K.kr('ram', d, g, (1.1, 1.0))
w, h, d, g, dd, dg = K.st('kambana', 1.04, 24, 60)
for i in range(7): x = i * w / 7; proz(dd, dg, x + 13, 70, x + w / 7 - 13, h - 40, T, (34, 34, 38), (128, 160, 92), 7, True); [dd.line((x + 13, y, x + w / 7 - 13, y), fill=(84, 80, 74), width=5) for y in range(150, h - 40, 22)]
dd.rectangle((0, 0, w, 24), fill=t3(T, 1.16)); [(dd.ellipse((x, 28, x + 18, 46), fill=AU), dg.ellipse((x, 28, x + 18, 46), fill=AU)) for x in range(4, w, 30)]; K.kr('kambana', d, g, (1.2, 1.0))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, C, 32, 32, 5, 3, 0.7); dd = ImageDraw.Draw(d)      # чугунени плочи със златни кантове
for y in range(0, h, 64): [(dd.ellipse((x + 12, y + 22, x + 36, y + 46), outline=t3(C, 1.6), width=3), dd.rectangle((x, y, x + 3, y + 64), fill=t3(C, 1.45))) for x in range(0, w, 48)]; dd.rectangle((0, y, w, y + 5), fill=t3(AU, .85)); dg.rectangle((0, y, w, y + 5), fill=(150, 108, 38))
A.svetni(d, g, (0, 1), (0.7, 0.5), ((.8, 1, .75),) * 2, np.asarray(g).sum(2) < 60); A.put('pokriv', d, g)
w, h, d, g, dd, dg = K.st('kula', 1.08, 24, 48); relef(d, lambda dr: [(pan(dr, 6, y + 26, w - 6, y + 124, 2), dr.rectangle((0, y, w, y + 12), fill=250)) for y in range(0, h, 128)], 3.0); K.kr('kula', d, g, (0.9, 0.8))
w, h, d, g, dd, dg = K.st('osnova', 0.98, 28, 64, 6); relef(d, lambda dr: (dr.rectangle((0, 0, w, 14), fill=245), pan(dr, 0, 30, w, 120, 12), dr.rectangle((0, 126, w, 138), fill=240), dr.rectangle((0, h - 60, w, h - 46), fill=230)), 3.0); [proz(dd, dg, x - 34, 170, x + 34, h - 76, T, (44, 46, 52), SV, 8, True, pr=1, red=4) for x in (90, 256, 422)]; patina(A, d, 14); K.kr('osnova', d, g, (0.9, 0.7))
w, h, d, g, dd, dg = K.st('friz', 1.06, 120, 200); relef(d, lambda dr: (dr.rectangle((0, 0, w, 16), fill=250), dr.rectangle((0, h - 12, w, h), fill=230), [(dr.ellipse((x + 4, 26, x + 44, 70), fill=220), dr.ellipse((x + 15, 37, x + 33, 59), fill=60)) for x in range(0, w, 48)]), 3); K.kr('friz', d, g, (1, .9))
w, h, d, g, dd, dg, _ = A.cell('feneri', t3(C)); [proz(dd, dg, x + 8, 40, x + 56, h - 30, AU, (206, 200, 160), (255, 240, 190), 5, True, red=3) for x in range(0, w, 64)]; [q.rectangle((0, y, w, y + 12), fill=AU) for q in (dd, dg) for y in (8, h - 20)]; A.put('feneri', d, g)
w, h, d, g, dd, dg, _ = A.cell('zlato', AU); dg.rectangle((0, 0, w, h), fill=(216, 156, 58)); A.put('zlato', d, g)
w, h, d, g, dd, dg = K.st('kap', 1.06, 64, 128); K.kr('kap', d, g, (.8, .7))
w, h, d, g, dd, dg, _ = A.cell('chern'); A.shum(d, C, 32, 64, 4, 3, .8); A.svetni(d, g, (0, 1), (.5, .5)); A.put('chern', d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((158, 150, 138)), 32, 32, 6, 3, 0.86); A.svetni(d, g, (0, 1), (.2, .2)); A.put('ploch', d, g)
w, h, d, g, dd, dg = K.st('svod', .8, 32, 64); K.kr('svod', d, g, (1, 1))
w, h, d, g, dd, dg, _ = A.cell('strelka', (26, 40, 84)); dg.rectangle((0, 0, w, h), fill=(16, 22, 44)); A.put('strelka', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((82, 112, 56)), 8, 8, 10, 7, 1); A.put('treva', d, g)
w, h, d, g, dd, dg = K.st('kyrt', 1.06, 24, 48); relef(d, lambda dr: pan(dr, 6, 10, w - 6, h - 6, 2), 3.0); K.kr('kyrt', d, g, (1, .9))
A.zapishi(); webp('bigben')
