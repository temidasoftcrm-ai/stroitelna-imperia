# Атлас за НАШАТА Голяма пирамида (11.12.2026): дълги ивици камък за стъпалата, пясък, входът с шевроните. python3 nash_atlas_piramida.py
from uni_atlas3 import *
R = dict(k0=(0, 0, 2048, 64), k1=(0, 72, 2048, 64), k2=(0, 144, 2048, 64), k3=(0, 216, 2048, 64), k4=(0, 288, 2048, 64), k5=(0, 360, 2048, 64), g0=(0, 432, 2048, 16), g1=(0, 456, 2048, 16), g2=(0, 480, 2048, 16), pyasak=(0, 512, 512, 512), skala=(520, 512, 256, 128), vhod=(784, 512, 256, 256), bazalt=(1048, 512, 256, 128), kap=(1312, 512, 64, 64), blok=(520, 648, 256, 128), pat=(1048, 648, 256, 128))
A = Atlas('piramida', R, seed=2560, fon=(196, 170, 128)); rnd = A.rnd; ZT = ((1, .82, .55), (1, .86, .62))
def kamyk(n, w, h, tone, sand):
    _, _, d, g, dd, dg, _ = A.cell(n); a = np.zeros((h, w, 3), np.float32); x = 0
    while x < w:
        bw = int(rnd.uniform(18, 46)); hh = h if h <= 16 else int(h * rnd.choice((1, .5, .5)))
        for y0 in ((0,) if hh == h else (0, h // 2)):
            c = np.array(tone) * rnd.uniform(.82, 1.1) + rnd.normal(0, 2, 3); a[y0:y0 + hh, x:x + bw] = c
            if h > 16: a[y0:y0 + 3, x:x + bw] *= 1.12; a[y0 + hh - 4:y0 + hh, x:x + bw] *= .72; a[y0:y0 + hh, x:x + 2] *= .62
        x += bw
    a += rnd.normal(0, 7, (h, w, 1)); bl = np.asarray(Image.fromarray(np.clip(rnd.normal(0, 1, (h // 4 + 1, w // 16 + 1)) * 60 + 128, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)[..., None] / 128 - 1; a *= 1 + .10 * bl
    if sand: v = (np.arange(h)[:, None, None] / h) ** 3; a = a * (1 - .3 * v) + np.array((218, 186, 132)) * .3 * v
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); g.paste(Image.fromarray(np.clip(a * np.array((1.0, .78, .52)) * .55, 0, 255).astype(np.uint8))); A.put(n, d, g)
for i in range(6): kamyk(f'k{i}', 2048, 64, (200 + 6 * (i % 3), 160 + 5 * (i % 2), 108), True)
for i in range(3): kamyk(f'g{i}', 2048, 16, (214, 184, 134), False)
w, h, d, g, dd, dg, _ = A.cell('pyasak'); a = np.zeros((h, w, 3), np.float32) + (212, 182, 132); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .05 * np.sin((xx * .9 + yy * .4 + 8 * np.sin(yy * .03)) * .22))[..., None]; a += rnd.normal(0, 5, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dg.rectangle((0, 0, w, h), fill=(40, 30, 20)); A.put('pyasak', d, g)
w, h, d, g, dd, dg, _ = A.cell('skala'); A.shum(d, np.array((176, 150, 110)), 16, 48, 9, 4, .9); dg.rectangle((0, 0, w, h), fill=(60, 44, 28)); A.put('skala', d, g)
w, h, d, g, dd, dg, _ = A.cell('blok'); A.shum(d, np.array((190, 166, 124)), 64, 128, 8, 4, .7); dg.rectangle((0, 0, w, h), fill=(80, 60, 36)); A.put('blok', d, g)
w, h, d, g, dd, dg, _ = A.cell('pat'); A.shum(d, np.array((150, 140, 126)), 32, 32, 4, 3, .9); dg.rectangle((0, 0, w, h), fill=(70, 56, 40)); A.put('pat', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod'); A.shum(d, np.array((190, 152, 104)), 32, 64, 6, 3, .8); dd = ImageDraw.Draw(d); dg.rectangle((0, 0, w, h), fill=(104, 64, 34))
for k in range(2): o = 26 * k; dd.polygon([(20 + o, 150 - o * .2), (128, 30 + o), (236 - o, 150 - o * .2), (236 - o, 170), (128, 50 + o), (20 + o, 170)], fill=(200 - 20 * k, 162 - 18 * k, 112 - 14 * k), outline=(120, 100, 70))
dd.rectangle((92, 150, 164, 250), fill=(26, 20, 16)); dg.rectangle((92, 150, 164, 250), fill=(255, 190, 110)); A.put('vhod', d, g)
w, h, d, g, dd, dg, _ = A.cell('bazalt'); A.shum(d, np.array((58, 58, 62)), 32, 48, 6, 3, .8); A.put('bazalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('kap', (110, 112, 116)); dg.rectangle((0, 0, w, h), fill=(255, 40, 30)); A.put('kap', d, g)
A.zapishi(); webp('piramida')
