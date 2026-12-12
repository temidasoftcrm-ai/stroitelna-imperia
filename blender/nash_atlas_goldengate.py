# Атлас за НАШИЯ Голдън Гейт (11.12.2026): международен оранжев, кулите с ниши, решетката на платното, пътят, кабелите. python3 nash_atlas_goldengate.py
from uni_atlas3 import *
R = dict(kula=(0, 0, 256, 1024), kula_s=(264, 0, 128, 1024), rigel=(400, 0, 512, 128), resetka=(400, 136, 512, 128), pat=(400, 272, 512, 256), dyno=(920, 0, 256, 128), kabel=(920, 136, 64, 256), beton=(992, 136, 256, 256), skala=(1184, 0, 256, 128), treva=(1256, 136, 256, 256), voda=(400, 536, 512, 512), avia=(1448, 0, 48, 48), parapet=(920, 400, 512, 64), lampa=(1504, 0, 48, 48))
A = Atlas('goldengate', R, seed=1937, fon=(192, 54, 44)); rnd = A.rnd; OR = np.array((190, 58, 44)); SV = ((1, .45, .3), (1, .5, .35))
def oranzh(n, k=1.0):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, OR * k, 999, 999, 0, 2.5, 1); a = np.asarray(d).astype(np.float32); nz = np.asarray(Image.fromarray(np.clip(rnd.normal(128, 40, (h // 8 + 1, w // 8 + 1)), 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)[..., None] / 128 - 1; a *= 1 + .05 * nz; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); return w, h, d, g, ImageDraw.Draw(d), dg
w, h, d, g, dd, dg = oranzh('kula')
for x0, x1 in ((24, 112), (144, 232)):
    for y0 in range(16, h, 128): dd.rectangle((x0, y0, x1, y0 + 100), fill=t3(OR, .80)); dd.rectangle((x0, y0, x1, y0 + 6), fill=t3(OR, .62)); dd.rectangle((x0, y0, x0 + 5, y0 + 100), fill=t3(OR, .7))
A.svetni(d, g, (0, 1), (.85, .45), SV); A.put('kula', d, g)
w, h, d, g, dd, dg = oranzh('kula_s', .9); [dd.rectangle((20, y0, w - 20, y0 + 100), fill=t3(OR, .76)) for y0 in range(16, h, 128)]; A.svetni(d, g, (0, 1), (.85, .45), SV); A.put('kula_s', d, g)
w, h, d, g, dd, dg = oranzh('rigel'); [dd.rectangle((x, 20, x + 40, h - 20), fill=t3(OR, .74)) for x in range(18, w, 64)]; dd.rectangle((0, 0, w, 8), fill=t3(OR, 1.1)); A.svetni(d, g, (0, 1), (.7, .7), SV); A.put('rigel', d, g)
w, h, d, g, dd, dg = oranzh('resetka', .95); dd.rectangle((0, 0, w, 14), fill=t3(OR, .9)); dd.rectangle((0, h - 14, w, h), fill=t3(OR, .9))
for x in range(0, w, 64): dd.line((x, 14, x + 32, h - 14), fill=t3(OR, .7), width=7); dd.line((x + 32, h - 14, x + 64, 14), fill=t3(OR, .7), width=7); dd.line((x, 14, x, h - 14), fill=t3(OR, .82), width=5)
a = np.asarray(d).astype(np.float32); m = np.asarray(d).sum(2) > np.sum(OR) * .96; a[m] *= .55; d.paste(Image.fromarray(a.astype(np.uint8))); A.put('resetka', d, g)
w, h, d, g, dd, dg, _ = A.cell('pat'); A.shum(d, np.array((62, 62, 64)), 999, 999, 0, 6, 1); dd = ImageDraw.Draw(d)
for k in range(1, 6): x = w * k / 6; [dd.rectangle((x - 2, y, x + 2, y + 24), fill=(220, 220, 214)) for y in range(0, h, 48)]
dd.rectangle((w // 2 - 4, 0, w // 2 + 4, h), fill=(230, 190, 40)); A.put('pat', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyno', (150, 46, 36)); [dd.line((x, 0, x, h), fill=(110, 34, 28), width=6) for x in range(0, w, 32)]; A.put('dyno', d, g)
w, h, d, g, dd, dg = oranzh('kabel', 1.05); [dd.line((0, y, w, y), fill=t3(OR, .85), width=2) for y in range(0, h, 8)]; A.put('kabel', d, g)
w, h, d, g, dd, dg = oranzh('parapet', 1.0); dd.rectangle((0, 0, w, 10), fill=t3(OR, 1.1)); [dd.rectangle((x, 12, x + 3, h), fill=t3(OR, .7)) for x in range(0, w, 10)]; [dg.ellipse((x - 4, 2, x + 4, 10), fill=(255, 200, 120)) for x in range(32, w, 128)]; A.put('parapet', d, g)
w, h, d, g, dd, dg, _ = A.cell('beton'); A.shum(d, np.array((172, 170, 164)), 32, 64, 5, 3, .9); A.put('beton', d, g)
w, h, d, g, dd, dg, _ = A.cell('skala'); A.shum(d, np.array((120, 112, 100)), 16, 32, 12, 5, .9); A.put('skala', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((96, 118, 62)), 8, 8, 12, 7, 1); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); a = np.zeros((h, w, 3), np.float32) + (46, 82, 104); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .06 * np.sin(xx * .15 + 3 * np.sin(yy * .05)) * np.sin(yy * .11))[..., None]; d.paste(Image.fromarray(a.astype(np.uint8))); dg.rectangle((0, 0, w, h), fill=(6, 10, 18)); A.put('voda', d, g)
for n, c, s_ in (('avia', (200, 24, 18), (255, 30, 20)), ('lampa', (230, 220, 190), (255, 190, 100))): w, h, d, g, dd, dg, _ = A.cell(n, c); dg.rectangle((0, 0, w, h), fill=s_); A.put(n, d, g)
A.zapishi(); webp('goldengate')
