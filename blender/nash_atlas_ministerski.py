# Атлас за НАШИЯ Министерски съвет (12.12.2026, София, Ларгото): светъл варовик, рустиран партер, пиластри в голям ордер, прозорци с фронтони, колонада и атика в центъра. python3 nash_atlas_ministerski.py
from uni_atlas3 import *
R = dict(fas=(0, 0, 768, 656), ugal=(776, 0, 232, 704), centar=(1016, 0, 512, 352), parter=(1016, 360, 512, 112), atika=(1016, 480, 512, 48), kolonada=(1536, 0, 504, 544), kolona=(0, 664, 128, 512), kap=(136, 664, 128, 128), glad=(272, 664, 256, 256), pokriv=(1400, 712, 256, 256), plocha=(800, 712, 256, 256), kaldaram=(1064, 712, 256, 256), fener=(1328, 712, 64, 64))
A = Atlas('ministerski', R, seed=1956); rnd = A.rnd; K = Kam(A, (220, 212, 194), ((1, .9, .72), (1, .93, .82))); T = K.T; SV = (255, 214, 150); ST = (56, 64, 74)
def okno(dd, dg, x0, y0, x1, y1, t=5, fr=None):
    """Правоъгълен прозорец: каменна рамка, стъкло, кръстат дървен переплет; fr = 'tri' фронтон, 'gor' корниз; нощем свети 4 от 5."""
    dd.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), fill=t3(T, 1.12)); dd.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), outline=t3(T, .72), width=1); dd.rectangle((x0, y0, x1, y1), fill=ST)
    on = rnd.random() < .8; on and dg.rectangle((x0, y0, x1, y1), fill=t3(SV, rnd.uniform(.65, 1)))
    xm, ym = (x0 + x1) / 2, y0 + (y1 - y0) * .32; dd.line((xm, y0, xm, y1), fill=t3(T, .92), width=2); dd.line((x0, ym, x1, ym), fill=t3(T, .92), width=2)
    on and (dg.line((xm, y0, xm, y1), fill=(60, 40, 20), width=2), dg.line((x0, ym, x1, ym), fill=(60, 40, 20), width=2))
    dd.rectangle((x0 - t - 3, y1 + t, x1 + t + 3, y1 + t + 4), fill=t3(T, 1.14))          # перваз
    if fr == 'tri': dd.polygon([(x0 - t - 5, y0 - t - 2), ((x0 + x1) / 2, y0 - t - (x1 - x0) * .42), (x1 + t + 5, y0 - t - 2)], fill=t3(T, 1.14), outline=t3(T, .7))
    if fr == 'gor': dd.rectangle((x0 - t - 5, y0 - t - 8, x1 + t + 5, y0 - t - 1), fill=t3(T, 1.14), outline=t3(T, .75))
ETAZHI = [7.4 + 3.3 * k for k in range(5)]                                # горните етажи (долу на прозореца + 0.9 м)
def gorni(dd, dg, w, py, xs, hw, s, poyas=True, frizi=True):
    for k, fb in enumerate(ETAZHI):
        top = fb + (2.3 if k == 4 else 2.8)
        for cx in xs: okno(dd, dg, cx - hw, py(top), cx + hw, py(fb + .9), max(4, int(s * .2)), 'tri' if k == 0 else ('gor' if k < 4 else None))
    if poyas: dd.rectangle((0, py(7.6), w, py(7.2)), fill=t3(T, 1.12))
    if frizi:
        dd.rectangle((0, 0, w, py(24.0)), fill=t3(T, 1.06)); dd.rectangle((0, py(24.9), w, py(24.6)), fill=t3(T, .86)); [dd.rectangle((x, py(24.6), x + 5, py(24.2)), fill=t3(T, 1.16)) for x in range(0, w, 11)]
        dd.rectangle((0, py(24.2), w, py(24.0)), fill=t3(T, .8))
def rust(dd, w, y0, y1, st): [dd.line((0, y, w, y), fill=t3(T, .76), width=2) for y in np.arange(y0, y1, st)]
# главната фасада: 4 оси × 26 м (рустиран партер, 5 етажа, пиластри между осите, фриз)
w, h, d, g, dd, dg = K.st('fas', 1.0, 16, 40, 5, .93); s = h / 26; py = lambda m: (26 - m) * s
rust(dd, w, py(7.2) + 8, h, 15); B4 = w / 4
for i in range(4): cx = (i + .5) * B4; proz(dd, dg, cx - 22, py(5.0), cx + 22, py(1.0), T, st=ST, sv=SV, t=6, pr=1, red=1)
gorni(dd, dg, w, py, [(i + .5) * B4 for i in range(4)], 18, s)
for i in range(5): x = i * B4; dd.rectangle((x - 13, py(23.9), x + 13, py(7.6)), fill=t3(T, 1.07)); dd.line((x + 13, py(23.9), x + 13, py(7.6)), fill=t3(T, .78), width=2); dd.rectangle((x - 17, py(24.0), x + 17, py(23.4)), fill=t3(T, 1.15)); dd.rectangle((x - 16, py(8.2), x + 16, py(7.6)), fill=t3(T, 1.1))
patina(A, d, 14, (.9, .97)); K.kr('fas', d, g, (.95, .7))
# ъгловите ризалити: една широка ос, ъглови квадри, атика с релеф (28 м)
w, h, d, g, dd, dg = K.st('ugal', 1.03, 16, 40, 5, .93); s = h / 28; py = lambda m: (28 - m) * s
rust(dd, w, py(7.2) + 8, h, 15); proz(dd, dg, w / 2 - 34, py(5.6), w / 2 + 34, py(.9), T, st=ST, sv=SV, t=7, pr=2, red=1)
gorni(dd, dg, w, py, [w / 2], 30, s)
dd.rectangle((0, 0, w, py(26.0)), fill=t3(T, 1.04)); dd.rectangle((0, py(26.0), w, py(25.8)), fill=t3(T, .8))
relef(d, lambda dr: (dr.rectangle((30, 8, w - 30, py(26.2)), fill=150), dr.ellipse((w / 2 - 18, 10, w / 2 + 18, py(26.4)), fill=230), [dr.line((50 + k * 10, py(26.4) - 6, w / 2 - 22, 22), fill=200, width=3) for k in range(3)], [dr.line((w - 50 - k * 10, py(26.4) - 6, w / 2 + 22, 22), fill=200, width=3) for k in range(3)]))
for k, y in enumerate(np.arange(py(25.8), py(7.6), 15)): q_ = 30 if k % 2 else 20; [dd.rectangle(bx, fill=t3(T, 1.1 if k % 2 else 1.04), outline=t3(T, .8)) for bx in ((0, y, q_, y + 13), (w - 1 - q_, y, w - 1, y + 13))]
patina(A, d, 6, (.9, .97)); K.kr('ugal', d, g, (1.0, .75))
# лоджията зад колонадата (32 × 22 м, от 7 до 29 м): в сянка, 7 оси между колоните
w, h, d, g, dd, dg = K.st('centar', .86, 12, 30, 4, .93); s = h / 22; py = lambda m: (29 - m) * s; X = lambda x: (x + 16) * w / 32
for k, fb in enumerate(ETAZHI + [24.0]):
    for j in range(7):
        cx = X(-12 + 4 * j); ww = 16 if j != 3 or k else 22; okno(dd, dg, cx - ww / 2 * 1.4, py(fb + (2.9 if k == 0 else 2.4)), cx + ww / 2 * 1.4, py(fb + .9), 3, 'gor' if k == 0 else None)
dd.rectangle((0, py(7.9), w, py(7.0)), fill=t3(T, .95))
K.kr('centar', d, g, (.8, .9))
# партерът под колонадата: рустика, три портала, прозорци между тях
w, h, d, g, dd, dg = K.st('parter', .98, 9, 30, 5, .93); s = h / 7; py = lambda m: (7 - m) * s; X = lambda x: (x + 16) * w / 32
rust(dd, w, 4, h, 9)
for x in (-8, 0, 8): proz(dd, dg, X(x) - 22, py(5.4), X(x) + 22, h, T, st=(74, 54, 40), sv=SV, t=6, pr=1)
for x in (-12, -4, 4, 12): proz(dd, dg, X(x) - 10, py(4.4), X(x) + 10, py(1.4), T, st=ST, sv=SV, t=4, pr=1)
dd.rectangle((0, 0, w, 6), fill=t3(T, 1.12)); K.kr('parter', d, g, (1.1, 1.0))
# атиката над колонадата: каменни табла с релеф (без надписи)
w, h, d, g, dd, dg = K.st('atika', 1.06, 12, 30, 4, .95); X = lambda x: (x + 16) * w / 32
def at(dr):
    for j in range(8): x0, x1 = X(-16 + 4 * j) + 6, X(-12 + 4 * j) - 6; dr.rectangle((x0, 8, x1, h - 8), fill=140); dr.ellipse(((x0 + x1) / 2 - 10, h / 2 - 10, (x0 + x1) / 2 + 10, h / 2 + 10), fill=220)
relef(d, at); dd.rectangle((0, h - 4, w, h), fill=t3(T, .8)); K.kr('atika', d, g, (1.0, 1.0))
# колона с канелюри
w, h, d, g, dd, dg = K.st('kolona', 1.08, 64, 128, 3, .98); kaneli(d, T, 10, .26); K.kr('kolona', d, g, (1.15, .95))
w, h, d, g, dd, dg = K.st('kap', 1.1, 16, 48, 4, .95); K.kr('kap', d, g, (.9, .8))
# странична стена 8 × 8 м: 2 × 2 прозореца
w, h, d, g, dd, dg = K.st('glad', .98, 16, 40, 5, .93); s = h / 8
for cx in (w / 4, 3 * w / 4):
    for yb in (1.0, 5.0): okno(dd, dg, cx - 20, h - (yb + 2.0) * s, cx + 20, h - yb * s, 5, 'gor')
K.kr('glad', d, g, (.9, .8))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((128, 130, 132)), 32, 64, 4, 3, .9); [dd.line((x, 0, x, h), fill=(110, 112, 114), width=2) for x in range(0, w, 32)]; A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((196, 190, 178)), 32, 32, 4, 3, .88); A.svetni(d, g, (0, 1), (.2, .2)); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('kaldaram'); A.shum(d, np.array((150, 146, 140)), 10, 14, 10, 6, .75); A.svetni(d, g, (0, 1), (.15, .15)); A.put('kaldaram', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 226, 160)); A.put('fener', d, g)
# LOD1: цялото централно лице (0–34 м) нарисувано от готовите клетки — партер, лоджия в сянка, колони, архитрав, атика
def sloji(I, den):
    c = lambda n: I.crop((R[n][0], R[n][1], R[n][0] + R[n][2], R[n][1] + R[n][3])); W, Hh = R['kolonada'][2:]; s = Hh / 34; o = Image.new('RGB', (W, Hh))
    o.paste(c('parter').resize((W, round(7 * s))), (0, Hh - round(7 * s))); lo = c('centar').resize((W, round(22 * s))); lo = Image.fromarray((np.asarray(lo) * (.62 if den else 1)).astype(np.uint8)); o.paste(lo, (0, round(5 * s)))
    o.paste(c('kap').resize((W, round(2 * s))), (0, round(3 * s))); o.paste(c('atika').resize((W, round(3 * s))), (0, 0)); cw = round(1.6 * W / 32)
    for k in range(8): x = round((k * 4 + 2) * W / 32 - cw / 2); o.paste(c('kolona').resize((cw, round(22 * s))), (x, round(5 * s))); o.paste(c('kap').resize((cw + 8, 8)), (x - 4, round(5 * s)))
    return o
A.put('kolonada', sloji(A.D, True), sloji(A.N, False))
A.zapishi(); webp('ministerski')
