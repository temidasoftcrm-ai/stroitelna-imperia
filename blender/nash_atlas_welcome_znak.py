# Атлас за НАШИЯ знак „WELCOME TO FABULOUS STRIP CITY“ (по прочутия знак на входа на Стрипа, но САМО с наш текст): ромбово табло, букви в бели кръгове,
#   ръкописно „to Fabulous“, голямо червено „STRIP CITY“, „NEVADA“, крушки по ръба (нощ), осмолъчна звезда; гърбът — „DRIVE CAREFULLY / COME BACK SOON“.
#   python3 nash_atlas_welcome_znak.py
from uni_vegas2 import *
A, rnd, K = vegas2('welcome_znak', 1959, (200, 200, 200), .3, (220, 220, 220), dict(znak='y1', zad='y2', kant='w1', zvezda='w2', stalb='z1'))
def tablo(n, lice):
    _, _, W, H = A.R[n]; w, h = 854, 488; d = Image.new('RGB', (w, h), (250, 248, 236)); g = Image.new('RGB', (w, h)); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g)
    X = lambda x: (x + 4.2) / 8.4 * w; Y = lambda y: (7.0 - y) / 4.8 * h; L = [(X(x), Y(y)) for x, y in ((-4.2, 4.6), (-2.4, 7.0), (2.4, 7.0), (4.2, 4.6), (2.4, 2.2), (-2.4, 2.2))]
    dd.polygon(L, outline=(240, 190, 40), width=22); dg.polygon(L, outline=(120, 90, 20), width=22)
    for (x0, y0), (x1, y1) in zip(L, L[1:] + L[:1]):      # крушките по ръба
        for t in np.linspace(0, 1, 14, endpoint=False): x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; dd.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 250, 220)); dg.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 236, 160))
    if lice:
        for i, ch in enumerate('WELCOME'):
            cx = X(-2.55 + i * .85); cy = Y(6.25); r = 34; dd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=(160, 160, 160), width=3); pishi(dd, ch, 'sans', cx, cy, 44, 40, (200, 30, 40)); pishi(dg, ch, 'sans', cx, cy, 44, 40, (255, 70, 80))
        pishi(dd, 'to Fabulous', 'script', w / 2, Y(5.35), w * .5, 56, (30, 70, 160)); pishi(dg, 'to Fabulous', 'script', w / 2, Y(5.35), w * .5, 56, (90, 170, 255))
        pishi(dd, 'STRIP CITY', 'sans', w / 2, Y(4.3), w * .72, 120, (210, 30, 40), 3, (120, 10, 20)); pishi(dg, 'STRIP CITY', 'sans', w / 2, Y(4.3), w * .72, 120, (255, 60, 70))
        pishi(dd, 'NEVADA', 'sans', w / 2, Y(3.05), w * .3, 44, (30, 70, 160)); pishi(dg, 'NEVADA', 'sans', w / 2, Y(3.05), w * .3, 44, (110, 180, 255))
    else:
        pishi(dd, 'DRIVE', 'sans', w / 2, Y(5.9), w * .4, 70, (210, 30, 40)); pishi(dd, 'CAREFULLY', 'sans', w / 2, Y(5.0), w * .6, 80, (210, 30, 40)); pishi(dd, 'COME BACK SOON', 'sans', w / 2, Y(3.6), w * .6, 70, (30, 70, 160))
        for t, y, c in (('DRIVE', 5.9, (255, 60, 70)), ('CAREFULLY', 5.0, (255, 60, 70)), ('COME BACK SOON', 3.6, (110, 180, 255))): pishi(dg, t, 'sans', w / 2, Y(y), w * (.4 if t == 'DRIVE' else .6), 70 if t != 'CAREFULLY' else 80, c)
    A.put(n, d.resize((W, H), Image.LANCZOS), g.resize((W, H), Image.LANCZOS))
tablo('znak', True); tablo('zad', False)
w, h, d, g, dd, dg, _ = A.cell('kant', (240, 190, 40)); [dd.ellipse((x - 5, h / 2 - 5, x + 5, h / 2 + 5), fill=(255, 250, 220)) for x in range(10, w, 20)]; [dg.ellipse((x - 6, h / 2 - 6, x + 6, h / 2 + 6), fill=(255, 236, 160)) for x in range(10, w, 20)]; A.put('kant', d, g)
w, h, d, g, dd, dg, _ = A.cell('zvezda', (230, 40, 40)); P_ = [(w / 2 + (w / 2 if k % 2 == 0 else w / 4.5) * math.cos(PI * k / 8 - PI / 2), h / 2 + (h / 2 if k % 2 == 0 else h / 4.5) * math.sin(PI * k / 8 - PI / 2)) for k in range(16)] if (PI := math.pi) else 0
dd.polygon(P_, fill=(240, 200, 40)); dg.rectangle((0, 0, w, h), fill=(255, 60, 40)); dg.polygon(P_, fill=(255, 230, 90)); A.put('zvezda', d, g)
w, h, d, g, dd, dg, _ = A.cell('stalb', (236, 236, 232)); [dd.line((0, y, w, y), fill=(200, 200, 196), width=2) for y in range(0, h, 20)]; A.svetni(d, g, (0, 1), (.4, .2)); A.put('stalb', d, g)
A.zapishi(); webp('welcome_znak')
