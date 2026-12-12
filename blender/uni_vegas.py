# uni_vegas.py — общ атлас за курортите във Вегас (11.12.2026): стъклени фасади в цвят, корони, подиум, площад, палми, вода, фонтани. Без имена и лога.
from uni_atlas3 import *
def vegas_atlas(ime, seed, fas_col, fas_sv=.5, bandi=(214, 216, 212), extra=None, krem=False):
    R = dict(fas=(0, 0, 640, 768), krona=(648, 0, 512, 128), podium=(648, 136, 512, 256), vhod=(648, 400, 512, 192), pokriv=(1168, 0, 256, 256), plaza=(1168, 264, 256, 256), voda=(1432, 0, 256, 256), treva=(1432, 264, 128, 128), palma=(1568, 264, 128, 128), stvol=(1696, 264, 64, 64), fontan=(1768, 264, 64, 64), zlato=(1696, 336, 64, 64), svetlo=(1768, 336, 64, 64), kiparis=(1432, 400, 128, 128), asf=(1568, 400, 256, 256), skala=(1168, 528, 256, 256), bial=(1832, 264, 128, 128), keremida=(1432, 664, 256, 192), fas2=(0, 776, 640, 768), kolona=(648, 600, 128, 512), fronton=(784, 600, 512, 160), statuya=(1832, 400, 128, 128))
    if extra: R.update(extra)
    A = Atlas(ime, R, seed=seed); rnd = A.rnd; F = np.array(fas_col)
    def fasada(n, col, lenti=True, krem_=False):
        w, h, d, g, dd, dg, _ = A.cell(n, t3(col)); fh = h / 4
        for f in range(4):
            y = f * fh
            for i in range(16):
                x = i * w / 16; s = rnd.uniform(.86, 1.14)
                if krem_: dd.rectangle((x + 10, y + 26, x + w / 16 - 10, y + fh - 14), fill=t3((70, 84, 96), s)); rnd.random() < fas_sv and dg.rectangle((x + 11, y + 28, x + w / 16 - 11, y + fh - 16), fill=t3((255, 220, 160), rnd.uniform(.5, .9)))
                else: dd.rectangle((x + 2, y + 14, x + w / 16 - 2, y + fh - 4), fill=t3(col, s)); rnd.random() < fas_sv and dg.rectangle((x + 3, y + 16, x + w / 16 - 3, y + fh - 6), fill=t3(((255, 226, 170), (255, 240, 210), (230, 236, 255))[int(rnd.integers(0, 3))], rnd.uniform(.4, .85)))
            if lenti: dd.rectangle((0, y, w, y + (10 if not krem_ else 20)), fill=bandi)
        if not krem_: [dd.line((x, 0, x, h), fill=t3(col, 1.3), width=2) for x in np.arange(0, w, w / 16)]
        A.put(n, d, g)
    if krem: w, h, d, g, dd, dg, _ = A.cell('fas'); A.shum(d, np.array(fas_col), 32, 64, 3, 2, .97); A.put('fas', d, g); fasada('fas', fas_col, True, True) if False else None
    fasada('fas', fas_col, True, krem); fasada('fas2', t3(fas_col, .9), True, krem)
    w, h, d, g, dd, dg, _ = A.cell('krona', bandi); [dd.rectangle((x + 6, 30, x + 26, h - 30), fill=t3(bandi, .8)) for x in range(0, w, 32)]; dd.rectangle((0, 0, w, 14), fill=t3(bandi, 1.05)); A.svetni(d, g, (0, 1), (1, 1), ((1, .95, .85),) * 2, base=.3); A.put('krona', d, g)
    w, h, d, g, dd, dg, _ = A.cell('podium', (216, 200, 170)); [dd.rectangle((x + 8, 60, x + 56, h - 30), fill=(150, 120, 80)) for x in range(0, w, 64)]; [dg.rectangle((x + 8, 60, x + 56, h - 30), fill=(255, 200, 120)) for x in range(0, w, 64)]; dd.rectangle((0, 0, w, 36), fill=(196, 160, 90)); dg.rectangle((0, 8, w, 28), fill=(255, 200, 110)); A.put('podium', d, g)
    w, h, d, g, dd, dg, _ = A.cell('vhod', (210, 190, 150)); dd.rectangle((40, 40, w - 40, h), fill=(80, 70, 60)); dg.rectangle((40, 40, w - 40, h), fill=(255, 210, 140)); dd.rectangle((0, 0, w, 30), fill=(200, 160, 80)); dg.rectangle((0, 0, w, 30), fill=(255, 230, 160)); [dd.line((x, 40, x, h), fill=(210, 190, 150), width=6) for x in range(40, w - 39, 54)]; A.put('vhod', d, g)
    for n, c in (('pokriv', (150, 150, 148)), ('plaza', (200, 188, 168)), ('asf', (84, 84, 88))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 32, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (.15, .15)); A.put(n, d, g)
    w, h, d, g, dd, dg, _ = A.cell('skala'); A.shum(d, np.array((150, 116, 90)), 20, 30, 14, 8, .85); A.svetni(d, g, (0, 1), (.2, .2)); A.put('skala', d, g)
    w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((40, 120, 150)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * .3), 200, 340, fill=(110, 180, 200), width=2) for x, y, s in zip(rnd.uniform(0, w, 50), rnd.uniform(0, h, 50), rnd.uniform(14, 40, 50))]; g.paste((20, 70, 110), (0, 0, w, h)); A.put('voda', d, g)
    for n, c in (('treva', (84, 132, 56)), ('palma', (66, 112, 48)), ('stvol', (120, 96, 66)), ('kiparis', (36, 72, 40))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
    w, h, d, g, dd, dg, _ = A.cell('fontan', (236, 244, 250)); dg.rectangle((0, 0, w, h), fill=(200, 230, 255)); A.put('fontan', d, g)
    w, h, d, g, dd, dg, _ = A.cell('zlato', (206, 168, 76)); dg.rectangle((0, 0, w, h), fill=(170, 130, 60)); A.put('zlato', d, g)
    w, h, d, g, dd, dg, _ = A.cell('svetlo', (250, 246, 236)); dg.rectangle((0, 0, w, h), fill=(255, 240, 210)); A.put('svetlo', d, g)
    w, h, d, g, dd, dg, _ = A.cell('bial', (236, 232, 222)); A.svetni(d, g, (0, 1), (.7, .6)); A.put('bial', d, g)
    w, h, d, g, dd, dg, _ = A.cell('statuya', (224, 220, 210)); A.svetni(d, g, (0, 1), (.6, .5)); A.put('statuya', d, g)
    w, h, d, g, dd, dg, _ = A.cell('keremida', (178, 96, 66)); [dd.line((0, y, w, y), fill=(130, 66, 44), width=4) for y in range(0, h, 14)]; [dd.line((x, 0, x, h), fill=(156, 82, 56), width=2) for x in range(0, w, 12)]; A.svetni(d, g, (0, 1), (.3, .25)); A.put('keremida', d, g)
    K = Kam(A, (226, 220, 206), ((1, .93, .8), (1, .95, .86)))
    w, h, d, g, dd, dg = K.st('kolona', 1.04, 400, 400, 1); kaneli(d, K.T, 7, .26); K.kr('kolona', d, g, (1.0, .9))
    w, h, d, g, dd, dg = K.st('fronton', 1.0, 300, 300, 1); relef(d, lambda dr: (dr.polygon([(0, h), (w / 2, 0), (w, h)], fill=245), dr.polygon([(60, h - 14), (w / 2, 26), (w - 60, h - 14)], fill=110), tylpa(dr, w, h, h - 18, 90, 9, rnd)), 3); K.kr('fronton', d, g, (1, .9))
    return A, rnd, K
