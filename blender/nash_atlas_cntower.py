# Атлас за НАШАТА CN Tower (11.12.2026): бетон с канали, стъклени асансьори, остъклената шайба, бялото „хало“, антена. python3 nash_atlas_cntower.py
from uni_atlas3 import *
R = dict(beton=(0, 0, 256, 1024), krilo=(264, 0, 256, 1024), asans=(528, 0, 96, 1024), shayba=(632, 0, 512, 192), resto=(632, 200, 512, 160), halo=(632, 368, 512, 96), kupol=(632, 472, 256, 128), sky=(632, 744, 256, 128), antena=(1152, 0, 96, 512), antena_b=(1256, 0, 96, 512), dyno=(632, 608, 256, 128), osnova=(1152, 520, 512, 192), ploch=(1360, 0, 256, 256), treva=(1624, 0, 128, 128), dyrvo=(1760, 0, 128, 128), stvol=(1896, 0, 64, 64), avia=(1896, 72, 48, 48), kap=(1360, 264, 128, 128), pokriv=(1496, 264, 128, 128), stuklo=(1632, 136, 256, 256))
A = Atlas('cntower', R, seed=1976); rnd = A.rnd; T = np.array((204, 196, 182)); ZB = ((.75, .55, 1.0), (.95, .5, .9)); ZT = ((1, .9, .75), (1, .9, .75))
def bet(n, k=1.0, kan=8):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, T * k, 64, 999, 3, 2.2, .96); patina(A, d, 50, (.86, .97)); a = np.asarray(d).astype(np.float32); x = (np.arange(w) + .5) / w * kan; m = .95 + .10 * np.sin(x * 2 * math.pi) - .22 * (np.abs((x % 1) - .5) < .05); d.paste(Image.fromarray(np.clip(a * m[None, :, None], 0, 255).astype(np.uint8))); return w, h, d, g, ImageDraw.Draw(d), dg
w, h, d, g, dd, dg = bet('beton'); A.svetni(d, g, (0, 1), (.55, .25), ZB); A.put('beton', d, g)
w, h, d, g, dd, dg = bet('krilo', 1.02, 4); A.svetni(d, g, (0, 1), (.75, .35), ZB); A.put('krilo', d, g)
w, h, d, g, dd, dg, _ = A.cell('asans', (60, 76, 92)); [(dd.rectangle((0, y, w, y + 3), fill=(150, 160, 170)), dg.rectangle((0, y + 4, w, y + 30), fill=(120, 130, 170))) for y in range(0, h, 32)]; [dd.rectangle((x, 0, x + 5, h), fill=(170, 176, 182)) for x in (0, w // 2, w - 5)]; A.put('asans', d, g)
def okna(n, red, base=(226, 228, 228), ost=(70, 92, 110), sv=(255, 222, 160)):
    w, h, d, g, dd, dg, _ = A.cell(n, base); A.shum(d, np.array(base), 999, 999, 0, 1.5, 1); dd = ImageDraw.Draw(d)
    for y0, y1 in red: dd.rectangle((0, y0, w, y1), fill=ost); dg.rectangle((0, y0, w, y1), fill=sv); [(dd.line((x, y0, x, y1), fill=t3(base, .9), width=3), dg.line((x, y0, x, y1), fill=(90, 70, 40), width=3)) for x in range(0, w, 24)]; a = Image.new('RGBA', (w, y1 - y0), (0, 0, 0, 0)); q = ImageDraw.Draw(a); [q.polygon([(x, y1 - y0), (x + 30, y1 - y0), (x + 70, 0), (x + 40, 0)], fill=(200, 220, 240, 60)) for x in range(-40, w, 140)]; d.paste(Image.alpha_composite(d.crop((0, y0, w, y1)).convert('RGBA'), a).convert('RGB'), (0, y0))
    for y in range(0, h, 2): pass
    return w, h, d, g, dd, dg
w, h, d, g, dd, dg = okna('shayba', ((20, 70), (100, 170))); A.put('shayba', d, g)
w, h, d, g, dd, dg = okna('resto', ((14, 140),), (220, 222, 224), (52, 70, 90)); A.put('resto', d, g)
w, h, d, g, dd, dg, _ = A.cell('halo', (236, 238, 240)); A.shum(d, np.array((236, 238, 240)), 24, 64, 2, 1.4, .94); dg.rectangle((0, 0, w, h), fill=(150, 110, 220)); [dg.rectangle((x, 0, x + 14, h), fill=(240, 240, 255)) for x in range(0, w, 64)]; A.put('halo', d, g)
w, h, d, g, dd, dg, _ = A.cell('kupol', (210, 212, 214)); A.shum(d, np.array((210, 212, 214)), 16, 64, 3, 2, .9); A.svetni(d, g, (0, 1), (.3, .2), ZT); A.put('kupol', d, g)
w, h, d, g, dd, dg = okna('sky', ((30, 96),), (210, 212, 214)); A.put('sky', d, g)
for n, c in (('antena', (226, 228, 230)), ('antena_b', (204, 40, 36))): w, h, d, g, dd, dg, _ = A.cell(n, c); [dd.rectangle((0, y, w, y + 6), fill=t3(c, .8)) for y in range(0, h, 40)]; [dd.rectangle((x, 0, x + 4, h), fill=t3(c, 1.1)) for x in (0, w // 2, w - 4)]; A.svetni(d, g, (0, 1), (.6, .5), ZT if n == 'antena' else ((1, .2, .2),) * 2); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('dyno', (150, 150, 152)); [dd.line((x, 0, x, h), fill=(120, 120, 124), width=3) for x in range(0, w, 32)]; [dg.ellipse((x - 5, h / 2 - 5, x + 5, h / 2 + 5), fill=(255, 240, 200)) for x in range(16, w, 32)]; A.put('dyno', d, g)
w, h, d, g, dd, dg = okna('osnova', ((30, 170),), (186, 188, 190), (60, 80, 98)); A.put('osnova', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (90, 118, 140)); [dd.line((x, 0, x, h), fill=(170, 178, 186), width=3) for x in range(0, w, 32)]; [dd.line((0, y, w, y), fill=(170, 178, 186), width=3) for y in range(0, h, 32)]; dg.rectangle((0, 0, w, h), fill=(230, 200, 150)); A.put('stuklo', d, g)
for n, c, s_ in (('ploch', (180, 176, 168), .2), ('kap', (200, 198, 192), .3), ('pokriv', (120, 122, 124), .1)): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 32, 32, 5, 3, .9); A.svetni(d, g, (0, 1), (s_, s_), ZT); A.put(n, d, g)
for n, c in (('treva', (88, 130, 58)), ('dyrvo', (62, 106, 50)), ('stvol', (104, 80, 58))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (200, 24, 18)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('cntower')
