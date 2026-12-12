# Атлас за НАШИЯ Сфинкс (11.12.2026): пластове варовик по тялото, гърбът, лицето, немесът на ивици, скалата на ямата. python3 nash_atlas_sfinks.py
from uni_atlas3 import *
R = dict(telo=(0, 0, 1024, 320), grb=(0, 328, 512, 512), lice=(520, 328, 256, 256), nemes=(784, 328, 256, 256), skala=(1032, 0, 512, 192), pyasak=(1048, 200, 496, 496), pod=(1552, 0, 256, 256), blok=(1552, 264, 256, 128), kap=(1816, 0, 64, 64))
A = Atlas('sfinks', R, seed=2500, fon=(196, 170, 128)); rnd = A.rnd
def plast(w, h, n, tone, sk):
    a = np.zeros((h, w, 3), np.float32) + tone; y = np.arange(h); b = rnd.normal(0, 1, n + 1); band = np.repeat(b, h // n + 1)[:h]; a *= (1 + .04 * band)[:, None, None]
    ed = (y % (h // n) < 2); a[ed] *= .88; nz = np.asarray(Image.fromarray(np.clip(rnd.normal(128, 50, (h // 6 + 1, w // 10 + 1)), 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)[..., None] / 128 - 1
    a *= 1 + sk * nz; a += rnd.normal(0, 5, (h, w, 1)); return a
def lepi(n, a, nosht=.42):
    w, h, d, g, dd, dg, _ = A.cell(n); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); g.paste(Image.fromarray(np.clip(a * np.array((1, .76, .48)) * nosht, 0, 255).astype(np.uint8))); A.put(n, d, g)
lepi('telo', plast(1024, 320, 22, (200, 166, 116), .16)); lepi('grb', plast(512, 512, 6, (206, 176, 126), .18)); lepi('lice', plast(256, 256, 3, (206, 172, 124), .06), .5)
a = plast(256, 256, 3, (198, 166, 118), .08); y = np.arange(256); a[(y // 16) % 2 == 0] *= .86; lepi('nemes', a, .5)
lepi('skala', plast(512, 192, 9, (184, 152, 106), .2), .3); lepi('blok', plast(256, 128, 4, (196, 168, 122), .12), .35)
w, h, d, g, dd, dg, _ = A.cell('pyasak'); a = np.zeros((h, w, 3), np.float32) + (212, 182, 132); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .05 * np.sin((xx * .9 + yy * .4 + 8 * np.sin(yy * .03)) * .22))[..., None]; a += rnd.normal(0, 5, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dg.rectangle((0, 0, w, h), fill=(40, 30, 20)); A.put('pyasak', d, g)
w, h, d, g, dd, dg, _ = A.cell('pod'); A.shum(d, np.array((190, 164, 120)), 32, 64, 6, 3, .85); dg.rectangle((0, 0, w, h), fill=(60, 42, 26)); A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('kap', (110, 112, 116)); A.put('kap', d, g)
A.zapishi(); webp('sfinks')
