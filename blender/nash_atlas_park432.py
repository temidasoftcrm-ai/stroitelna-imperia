# Атлас за НАШИЯ 432 ПАРК АВЕНЮ (12.12.2026, Ню Йорк, част 10): бял бетон с еднакви квадратни прозорци 3 × 3 м (6 на етаж по страна, ос 4,75 м),
#   откритите технически етажи (тъмни, само бетонната решетка и машини), лобито, ниският подиум, площадът. Без надписи.   python3 nash_atlas_park432.py
from uni_atlas_ny import *
R = dict(fas=(0, 0, 1024, 2048), baza=(1032, 0, 1016, 512), tehn=(1032, 520, 1016, 340), podium=(1032, 868, 768, 256),
         krov=(1032, 1132, 256, 256), plaza=(1296, 1132, 256, 256), trotoar=(1560, 1132, 192, 192), asfalt=(1760, 1132, 256, 256),
         granit=(1032, 1396, 512, 128), dyrvo=(1552, 1396, 128, 128), stvol=(1688, 1396, 64, 64), avia=(1760, 1396, 64, 64), beton=(1832, 1396, 128, 128))
A = Atlas('park432', R, seed=2015); rnd = A.rnd
BET = (226, 224, 218)
def beton(d, k=3.0):
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; a += rnd.normal(0, k, (h, w, 1))
    a *= (1 - .025 * (np.sin(np.arange(h) / h * 60 + rnd.uniform(0, 6))[:, None, None] > .7)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def reshetka(n, nb, nf, kind='okno'):
    """Бетонна решетка nb оси × nf етажа; отвор 3,05 м в клетка 4,75 × 4,73 м. kind: okno | tehn | lobi."""
    w, h, d, g, dd, dg, _ = A.cell(n, BET); bw, fh = w / nb, h / nf; ow, oh = bw * 3.05 / 4.75, fh * 3.05 / 4.73
    for f in range(nf):
        for i in range(nb):
            x0 = i * bw + (bw - ow) / 2; y0 = f * fh + (fh - oh) / 2; x1, y1 = x0 + ow, y0 + oh
            if kind == 'tehn':        # открит двоен етаж: само бетонните колони (1,1 м), отвор през двете нива, вътре тъмно и машини
                if f: continue
                cw = bw * 1.1 / 4.75; x0, x1 = i * bw + cw / 2, (i + 1) * bw - cw / 2; y0, y1 = h * .07, h * .95
                dd.rectangle((x0, y0, x1, y1), fill=(22, 24, 28)); dd.rectangle((x0, y0, x1, y0 + 10), fill=(60, 62, 66))
                for _ in range(4): a = rnd.uniform(x0, x1 - 40); hh = rnd.uniform(30, 110); dd.rectangle((a, y1 - hh, a + rnd.uniform(24, 60), y1), fill=t3((52, 54, 58), rnd.uniform(.8, 1.2)))
                dd.rectangle((x0, y1 - 4, x1, y1), fill=(90, 90, 90)); continue
            if kind == 'lobi': y0 = f * fh + fh * .08; y1 = (f + 1) * fh
            s = rnd.uniform(.9, 1.1); gr = np.linspace(1.18, .86, int(y1 - y0) + 1)
            for k, yy in enumerate(range(int(y0), int(y1))): dd.line((x0, yy, x1, yy), fill=t3((70, 84, 98), s * gr[k]))
            dd.polygon([(x0, y0), (x0 + ow * .5, y0), (x0, y0 + oh * .4)], fill=t3((100, 116, 132), s))
            dd.rectangle((x0 - 3, y0 - 3, x1 + 3, y0), fill=(176, 174, 168)); dd.rectangle((x0 - 3, y0, x0, y1), fill=(196, 194, 188))       # сянка от дълбокия отвор
            dd.line((x0 + ow / 2, y0, x0 + ow / 2, y1), fill=(130, 136, 140), width=3)
            if kind == 'okno' and rnd.random() < .3: dd.rectangle((x0, y0, x0 + ow * rnd.uniform(.25, .5), y1), fill=t3((206, 196, 178), rnd.uniform(.85, 1)))   # завеси
            lit = rnd.random() < (.9 if kind == 'lobi' else .42)
            if lit: c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; dg.rectangle((x0, y0, x1, y1), fill=t3(c, rnd.uniform(.55, .95))); dg.line((x0 + ow / 2, y0, x0 + ow / 2, y1), fill=(0, 0, 0), width=3)
    beton(d); return w, h, d, g
w, h, d, g = reshetka('fas', 6, 13); A.put('fas', d, g)
w, h, d, g = reshetka('baza', 6, 3, 'lobi'); A.put('baza', d, g)
w, h, d, g = reshetka('tehn', 6, 2, 'tehn'); A.svetni(d, g, (0, 1), (.0, .06), ((.8, .9, 1), (.8, .9, 1))); A.put('tehn', d, g)
# --- подиумът: светъл варовик, големи витрини долу, прозорци горе (4 етажа)
w, h, d, g, dd, dg, _ = A.cell('podium'); A.shum(d, np.array((214, 206, 190)), 32, 96, 3, 2, .95); dd = ImageDraw.Draw(d); fh = h / 4
for i in range(8):
    x = i * w / 8; dd.rectangle((x + 10, h - fh * .95, x + w / 8 - 10, h), fill=(66, 78, 88)); dg.rectangle((x + 10, h - fh * .95, x + w / 8 - 10, h), fill=(255, 226, 180))
    for f in range(3): okno(dd, dg, rnd, x + 22, f * fh + fh * .22, x + w / 8 - 22, f * fh + fh * .82, ram=(200, 194, 180), krila=2, pal=.5)
A.put('podium', d, g)
w, h, d, g, dd, dg, _ = A.cell('beton', BET); beton(d); A.put('beton', d, g)
w, h, d, g, dd, dg, _ = A.cell('krov'); A.shum(d, np.array((150, 150, 146)), 32, 32, 4, 3, .9); dd = ImageDraw.Draw(d); [dd.rectangle((x, y, x + 40, y + 28), fill=(110, 110, 108)) for x, y in zip(rnd.uniform(0, w - 40, 8), rnd.uniform(0, h - 28, 8))]; A.put('krov', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((170, 168, 162)), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((98, 98, 100)), 32, 64, 4, 3, .9); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((168, 166, 160)), 48, 48, 3, 3, .86); A.svetni(d, g, (0, 1), (.12, .12)); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((66, 68, 72)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(220, 220, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.1, .1)); A.put('asfalt', d, g)
for n, c in (('dyrvo', (60, 104, 46)), ('stvol', (100, 78, 56))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('park432')
