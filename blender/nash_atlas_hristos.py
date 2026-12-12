# Атлас за НАШИЯ Христос Спасителя (11.12.2026): мозайка от сапунен камък, лицето, бетонът на пиедестала, скалата, гората, терасата. python3 nash_atlas_hristos.py
from uni_atlas3 import *
R = dict(kamen=(0, 0, 512, 512), lice=(520, 0, 256, 256), pied=(784, 0, 256, 256), pied_v=(1048, 0, 256, 256), skala=(0, 520, 512, 256), gora=(520, 264, 256, 256), ploch=(784, 264, 256, 256), parapet=(1048, 264, 512, 64), stypki=(1048, 336, 256, 128), dyrvo=(1312, 0, 128, 128), stvol=(1448, 0, 64, 64), lampa=(1520, 0, 48, 48))
A = Atlas('hristos', R, seed=1931, fon=(200, 200, 190)); rnd = A.rnd; SV = ((.85, .92, 1), (.95, .97, 1))
def mozayka(n, tone, k=1.0, nosht=.95):
    w, h, d, g, dd, dg, _ = A.cell(n); a = np.zeros((h, w, 3), np.float32) + tone; s = 4
    for y in range(0, h, s):
        for x in range(-(y // s % 2) * s // 2, w, s): a[y:y + s, max(0, x):x + s] *= rnd.uniform(.965, 1.03)
    a[::s] *= .965; a[:, ::s] *= .97; nz = np.asarray(Image.fromarray(np.clip(rnd.normal(128, 50, (h // 16 + 1, w // 16 + 1)), 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)[..., None] / 128 - 1; a *= k * (1 + .07 * nz)
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); g.paste(Image.fromarray(np.clip(a * np.array((.86, .92, 1.05)) * nosht, 0, 255).astype(np.uint8))); A.put(n, d, g)
mozayka('kamen', (208, 206, 194)); mozayka('lice', (212, 208, 196), 1.0)
w, h, d, g, dd, dg, _ = A.cell('pied'); A.shum(d, np.array((196, 192, 182)), 32, 64, 4, 2.5, .9); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 14), fill=(214, 210, 200)); [dd.rectangle((x, 30, x + 10, h - 30), fill=(176, 172, 162)) for x in (30, w - 40)]; A.svetni(d, g, (0, 1), (.8, .7), SV); A.put('pied', d, g)
w, h, d, g, dd, dg, _ = A.cell('pied_v'); A.shum(d, np.array((196, 192, 182)), 32, 64, 4, 2.5, .9); dd = ImageDraw.Draw(d); dd.rectangle((88, 110, 168, h), fill=(110, 84, 60)); dd.polygon([(80, 110), (128, 70), (176, 110)], fill=(184, 180, 170)); dd.line((128, 130, 128, 200), fill=(220, 190, 90), width=5); dd.line((108, 150, 148, 150), fill=(220, 190, 90), width=5); dg.rectangle((88, 110, 168, h), fill=(255, 200, 130)); A.svetni(d, g, (0, 1), (.8, .7), SV, np.asarray(g).sum(2) < 30); A.put('pied_v', d, g)
w, h, d, g, dd, dg, _ = A.cell('skala'); A.shum(d, np.array((112, 108, 100)), 16, 40, 12, 6, .88); a = np.asarray(d).astype(np.float32); y = np.arange(h)[:, None, None] / h; a *= .9 + .2 * y; d.paste(Image.fromarray(a.astype(np.uint8))); A.put('skala', d, g)
for n, c in (('gora', (58, 96, 46)), ('dyrvo', (54, 100, 44)), ('stvol', (92, 72, 52))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 14, 8, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('ploch'); A.shum(d, np.array((186, 180, 168)), 32, 32, 6, 3, .86); dg.rectangle((0, 0, w, h), fill=(50, 48, 46)); A.put('ploch', d, g)
w, h, d, g, dd, dg, _ = A.cell('parapet', (190, 186, 176)); dd.rectangle((0, 0, w, 10), fill=(210, 206, 196)); [dd.rectangle((x, 14, x + 6, h), fill=(150, 146, 138)) for x in range(0, w, 24)]; [dg.ellipse((x - 4, 2, x + 4, 10), fill=(255, 220, 160)) for x in range(64, w, 128)]; A.put('parapet', d, g)
w, h, d, g, dd, dg, _ = A.cell('stypki', (180, 176, 166)); [dd.rectangle((0, y, w, y + 3), fill=(130, 126, 118)) for y in range(0, h, 16)]; A.put('stypki', d, g)
w, h, d, g, dd, dg, _ = A.cell('lampa', (230, 225, 210)); dg.rectangle((0, 0, w, h), fill=(255, 230, 180)); A.put('lampa', d, g)
A.zapishi(); webp('hristos')
