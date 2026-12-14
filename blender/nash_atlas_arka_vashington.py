# Атлас на НАШАТА арка на Вашингтон Скуеър (12.12.2026, Ню Йорк, част 10): бял мрамор, пиластри с панели, крилатите победи в пазвите, касетиран свод с розети,
#   фриз с венци и звезди, корниз със зъбци, атикът с надпис (юг — цитатът на Вашингтон, север — посвещението); площадът с гранитни кръгове, фонтанът, моравите;
#   дърветата — импостори от библиотеката (nash_darveta_imp.py). Нощем — прожектори отдолу (топло бяло), лампите по площада.
#   python3 nash_atlas_arka_vashington.py
from uni_atlas10b import *
IME = 'arka_vashington'; DV = ['dab_1', 'dab_5', 'buk_0', 'breza_2', 'dab_3']
R = {f'imp_{v}': (i * 260, 0, 256, 320) for i, v in enumerate(DV)}; R.update({f'imp_{v}_g': (i * 196, 328, 192, 192) for i, v in enumerate(DV)})
R.update(lice=(0, 528, 640, 520), strana=(648, 528, 168, 520), svod=(824, 528, 384, 192), friz=(824, 728, 640, 48), korniz=(824, 784, 384, 64), atik_j=(0, 1056, 640, 136), atik_s=(0, 1200, 640, 136),
         atik_b=(648, 1056, 168, 136), kap=(1300, 0, 128, 128), figura=(1436, 0, 128, 160), cokal=(1216, 528, 384, 64), pod=(1572, 0, 256, 256), krag=(1300, 264, 256, 256), treva=(1564, 264, 256, 256),
         alea=(1836, 0, 128, 256), luch=(1836, 264, 128, 128), voda=(1608, 528, 256, 256), fontan=(1872, 528, 64, 128), fener=(1944, 528, 32, 32), stvol=(1984, 528, 32, 32), pejka=(1944, 568, 64, 64),
         ograda=(1216, 600, 256, 64), arhiv=(1480, 600, 64, 256), klyuch=(1552, 792, 96, 128), bronz=(1656, 792, 128, 128))
proveri(R); A = AtlasA(IME, R, seed=1892); rnd = A.rnd; LZ = ((1, .93, .80), (1, .96, .9)); T = (232, 228, 218); K = Kam(A, T, LZ)
for v in DV: impostor(A, v, f'imp_{v}', f'imp_{v}_g')
def kr(n, d, g, sila=(1.15, .7)): K.kr(n, d, g, sila)
# лицето: целият фасад 19 × 15,4 м (от цокъла до архитрава); геометрията изрязва отвора
w, h, d, g, dd, dg = K.st('lice', 1.0, 20, 52, 3.5, .93); s = w / 19.0; py = lambda m: h - (m - 1.6) * s; px = lambda m: (m + 9.5) * s
def f(dr):
    for sx in (-1, 1):
        xa, xb = sorted((sx * 9.5, sx * 4.55)); dr.rectangle((px(xa) + 8, py(9.2), px(xb) - 8, py(2.2)), fill=40); dr.rectangle((px(xa) + 18, py(9.0), px(xb) - 18, py(2.4)), fill=70)      # панелът на пилона
        for x in (xa + .35, xb - .35): dr.rectangle((px(x) - .35 * s, py(16.9), px(x) + .35 * s, py(1.7)), fill=150)      # пиластрите
        dr.rectangle((px(xa), py(10.3), px(xb), py(9.6)), fill=200)      # импостът
        vx, vy = px(sx * 6.6), py(14.6); chovek(dr, vx, vy + 1.6 * s, 3.0 * s, rnd, 225)
        for k in range(5): dr.polygon([(vx, vy - .3 * s), (vx - sx * (2.2 - k * .3) * s, vy - (1.9 - k * .25) * s), (vx - sx * (2.0 - k * .3) * s, vy - (1.2 - k * .25) * s)], fill=215 - k * 10)
        dr.line((vx + sx * .4 * s, vy - .4 * s, vx + sx * 1.9 * s, vy - 1.6 * s), fill=230, width=int(.18 * s))      # венец/тръба
    for k, R_a in enumerate((5.45, 5.0, 4.6)): dr.arc((px(-R_a), py(9.75 + R_a), px(R_a), py(9.75 - R_a)), 180, 360, fill=(215, 160, 235)[k], width=int(.35 * s))
    dr.polygon([(px(-.55), py(15.5)), (px(.55), py(15.5)), (px(.4), py(14.1)), (px(-.4), py(14.1))], fill=240)      # ключът
relef(d, f, 2.6); patina(A, d, 18, (.9, .98)); kr('lice', d, g, (1.3, .75))
w, h, d, g, dd, dg = K.st('strana', 1.0, 20, 52, 3.5, .93); s = w / 4.4; py = lambda m: h - (m - 1.6) * s
relef(d, lambda dr: (dr.rectangle((14, py(15.8), w - 14, py(10.8)), fill=45), dr.rectangle((14, py(9.2), w - 14, py(2.2)), fill=45), dr.rectangle((0, py(10.3), w, py(9.6)), fill=200)), 2.6); kr('strana', d, g, (1.3, .75))
w, h, d, g, dd, dg = K.st('svod', .94, 32, 32, 2.5, .95); n_ = 6; c_ = w / n_
def f(dr):
    for i in range(n_):
        for j in range(3): x, y = i * c_, j * h / 3; dr.rectangle((x + 4, y + 4, x + c_ - 4, y + h / 3 - 4), fill=30); dr.rectangle((x + 12, y + 12, x + c_ - 12, y + h / 3 - 12), fill=60); dr.ellipse((x + c_ / 2 - 14, y + h / 6 - 14, x + c_ / 2 + 14, y + h / 6 + 14), fill=230)
relef(d, f, 2.8); kr('svod', d, g, (1.4, 1.4))
w, h, d, g, dd, dg = K.st('friz', 1.0, 48, 64, 3, .97); relef(d, lambda dr: ([dr.ellipse((x - 14, 8, x + 14, h - 8), outline=225, width=5) for x in range(40, w, 80)], [dr.regular_polygon((x, h / 2, 9), 5, fill=230) for x in range(80, w, 80)]), 2.6); kr('friz', d, g)
w, h, d, g, dd, dg = K.st('korniz', 1.03, 64, 64, 3, .97); relef(d, lambda dr: (dr.rectangle((0, 0, w, 18), fill=245), [dr.rectangle((x + 2, 24, x + 10, 40), fill=225) for x in range(0, w, 16)], dr.rectangle((0, 46, w, h), fill=200)), 2.4); kr('korniz', d, g)
for n, tx in (('atik_j', 'LET US RAISE A STANDARD TO WHICH THE WISE AND THE HONEST CAN REPAIR · THE EVENT IS IN THE HAND OF GOD · WASHINGTON'), ('atik_s', 'TO COMMEMORATE THE CENTENNIAL OF THE INAUGURATION OF GEORGE WASHINGTON AS FIRST PRESIDENT OF THE UNITED STATES')):
    w, h, d, g, dd, dg = K.st(n, 1.0, 34, 64, 3, .95); dd.rectangle((24, 22, w - 24, h - 22), outline=t3(T, .8), width=3); words = tx.split(' '); m = len(words) // 2
    nadpis(d, ' '.join(words[:m]), (40, 32, w - 40, 64), (110, 104, 96)); nadpis(d, ' '.join(words[m:]), (40, 72, w - 40, 104), (110, 104, 96)); kr(n, d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('atik_b', 1.0, 34, 64, 3, .95); dd.rectangle((14, 22, w - 14, h - 22), outline=t3(T, .8), width=3); kr('atik_b', d, g, (1.0, .8))
w, h, d, g, dd, dg = K.st('kap', 1.02, 32, 48, 3, .95); kr('kap', d, g)
w, h, d, g, dd, dg = K.st('figura', .86, 128, 128, 3, .98); relef(d, lambda dr: [dr.line((x, 0, x + rnd.uniform(-6, 6), h), fill=int(rnd.integers(80, 130)), width=int(rnd.integers(3, 7))) for x in range(0, w, 12)], 1.6, 2.0); kr('figura', d, g, (1.4, 1.0))
w, h, d, g, dd, dg = K.st('cokal', .9, 64, 96, 3, .93); dd.rectangle((0, 0, w, 10), fill=t3(T, 1.05)); kr('cokal', d, g, (.9, .9))
w, h, d, g, dd, dg = K.st('arhiv', 1.04, 64, 64, 3, .97); relef(d, lambda dr: (dr.rectangle((0, 0, 20, h), fill=240), dr.rectangle((26, 0, 34, h), fill=170), [dr.ellipse((38, y, 60, y + 22), fill=225) for y in range(0, h, 26)]), 2.6); kr('arhiv', d, g)
w, h, d, g, dd, dg = K.st('klyuch', 1.06, 64, 64, 3, .97); relef(d, lambda dr: (dr.polygon([(8, 0), (w - 8, 0), (w - 20, h), (20, h)], fill=230), dr.ellipse((w / 2 - 22, h * .3, w / 2 + 22, h * .65), fill=250)), 2.6); kr('klyuch', d, g)
# площадът
GR = (176, 172, 166)
w, h, d, g, dd, dg, _ = A.cell('pod'); A.shum(d, np.array(GR), 32, 64, 5, 4, .85); A.svetni(d, g, (0, 1), (.15, .15), LZ); A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('krag'); A.shum(d, np.array(GR), 16, 32, 5, 4, .85); [dd.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), outline=(136, 132, 128), width=4) for r in range(20, 128, 22)]; A.svetni(d, g, (0, 1), (.15, .15), LZ); A.put('krag', d, g)
treva(A, 'treva'); luch(A, 'luch', alea(A, 'alea', (150, 146, 140), False))
voda(A, 'voda', (110, 150, 160), (30, 70, 100))
w, h, d, g, dd, dg, _ = A.cell('fontan', (236, 244, 248)); a = np.zeros((h, w, 3), np.float32) + (226, 238, 244); a *= (1 + .1 * np.sin(np.arange(w) / w * 2 * math.pi * 5))[None, :, None]; a = np.clip(a, 0, 255); d.paste(Image.fromarray(a.astype(np.uint8))); g.paste(Image.fromarray((a * np.array((.6, .8, 1.0))).astype(np.uint8))); A.put('fontan', d, g)
w, h, d, g, dd, dg, _ = A.cell('pejka', (70, 96, 70)); [dd.line((0, y, w, y), fill=(52, 72, 52), width=2) for y in range(0, h, 9)]; A.put('pejka', d, g)
prosta(A, 'stvol', (36, 40, 38)); w, h, d, g, dd, dg, _ = A.cell('fener', (246, 240, 220)); dg.rectangle((0, 0, w, h), fill=(255, 226, 170)); A.put('fener', d, g)
balust(A, 'ograda', (40, 44, 42), None, ograda=True)
w, h, d, g, dd, dg, _ = A.cell('bronz', (70, 86, 76)); A.shum(d, np.array((70, 86, 76)), 6, 6, 8, 6, 1.0); A.put('bronz', d, g)
A.zapishi(); webp(IME)
