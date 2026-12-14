# Атлас за НАШИЯ Гугенхайм (12.12.2026, Ню Йорк, част 9): топлобели бетонни ленти на спиралата, тъмни стъклени процепи между тях (нощем светят),
#   стъклен светлинник с ребра, стъклен партер, ниският блок и кулата отзад (решетка от варовикови плочи). Без надписи/лого.  python3 nash_atlas_guggenheim.py
from uni_atlas3 import *
R = dict(pas=(0, 0, 1024, 192), lenta=(0, 200, 1024, 128), strip=(0, 336, 1024, 64), staklo=(0, 408, 512, 256), kula=(520, 408, 504, 512), kupol=(1032, 0, 512, 512),
         mon=(1552, 0, 496, 160), sofit=(1552, 168, 256, 64), kap=(1816, 168, 128, 128), blok=(1032, 520, 512, 256), pokriv=(1552, 304, 256, 256), trotoar=(1816, 304, 224, 224),
         asfalt=(1552, 568, 256, 256), dyrvo=(1816, 536, 128, 128), stvol=(1952, 536, 64, 64), kula_str=(0, 928, 512, 512), vrata=(520, 928, 512, 160))
A = Atlas('guggenheim', R, seed=1959); rnd = A.rnd
LZ = ((1, .97, .90), (1, .98, .94))                                   # бяла прожекторна светлина
K = Kam(A, (230, 225, 212), LZ); T = K.T                                # топлобял боядисан бетон
KV = Kam(A, (204, 196, 178), LZ)                                        # варовикова решетка на кулата
ST = (46, 56, 66); SV = (255, 236, 196)
def beton(n, k=1.0):
    w, h, d, g, dd, dg = K.st(n, k, 400, 400, 2.2, 1.0); a = np.asarray(d).astype(np.float32)
    v = (np.arange(h) + .5) / h; a *= (1 - .10 * np.exp(-((1 - v) / .10)))[:, None, None]; a *= (1 - .05 * np.exp(-(v / .06)))[:, None, None]        # долният ръб по-тъмен, горният — сянка от козирката
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); return w, h, d, g, ImageDraw.Draw(d), dg
# лентата на ротондата: едва видими фуги, потеци под фугите
w, h, d, g, dd, dg = beton('pas'); [dd.line((x, 0, x, h), fill=t3(T, .9), width=2) for x in range(0, w, 128)]; patina(A, d, 16, (.95, .99), (3, 8)); K.kr('pas', d, g, (.5, .32))
w, h, d, g, dd, dg = beton('lenta', 1.01); [dd.line((x, 0, x, h), fill=t3(T, .92), width=2) for x in range(0, w, 170)]; patina(A, d, 8, (.95, .99), (3, 8)); K.kr('lenta', d, g, (.55, .4))
w, h, d, g, dd, dg = beton('mon', .99); [dd.line((x, 0, x, h), fill=t3(T, .92), width=2) for x in range(0, w, 124)]
for x in range(31, w, 62): dd.rectangle((x - 12, 58, x + 12, 104), fill=t3(T, .8)); dd.rectangle((x - 9, 61, x + 9, 101), fill=ST); rnd.random() < .7 and dg.rectangle((x - 9, 61, x + 9, 101), fill=t3(SV, .8))
K.kr('mon', d, g, (.5, .35))
# стъклените процепи: тъмно стъкло, тънки профили, вътре — светлата рампа
w, h, d, g, dd, dg, _ = A.cell('strip', ST); dd.rectangle((0, 0, w, 6), fill=(150, 150, 146)); dd.rectangle((0, h - 6, w, h), fill=(120, 120, 118)); [dd.line((x, 6, x, h - 6), fill=(96, 100, 104), width=3) for x in range(0, w, 32)]
a = np.asarray(d).astype(np.float32); a[8:h - 8] += np.linspace(14, 0, h - 16)[:, None, None]; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
dg.rectangle((0, 6, w, h - 6), fill=SV); [dg.line((x, 6, x, h - 6), fill=(70, 60, 44), width=3) for x in range(0, w, 32)]; A.put('strip', d, g)
w, h, d, g, dd, dg = K.st('sofit', .78, 64, 256, 2, 1.0); A.put('sofit', d, g)
w, h, d, g, dd, dg = K.st('kap', 1.04, 128, 128, 2, 1.0); K.kr('kap', d, g, (.45, .4))
# светлинникът: u — около, v — от ръба към върха; ребра по меридианите и пръстени
w, h, d, g, dd, dg, _ = A.cell('kupol', (120, 150, 168)); a = np.asarray(d).astype(np.float32); a += np.linspace(-18, 22, h)[::-1, None, None] * 0; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
for x in range(0, w + 1, 64): dd.line((x, 0, x, h), fill=(222, 220, 212), width=7)
for y in range(0, h, 72): dd.line((0, y, w, y), fill=(210, 208, 200), width=5)
dd.rectangle((0, h - 24, w, h), fill=t3(T, .96)); dg.rectangle((0, 0, w, h - 24), fill=(96, 88, 70)); [dg.line((x, 0, x, h), fill=(40, 34, 26), width=7) for x in range(0, w + 1, 64)]; A.put('kupol', d, g)
# партерът: стъклена стена с профили и светли витрини
w, h, d, g, dd, dg, _ = A.cell('staklo', (60, 72, 82)); dd.rectangle((0, 0, w, 14), fill=t3(T, .9))
for x in range(0, w, 64): dd.line((x, 14, x, h), fill=(150, 152, 150), width=4); dd.line((x + 32, 14, x + 32, h), fill=(110, 114, 116), width=2)
dd.line((0, h * .35, w, h * .35), fill=(140, 142, 140), width=3); dg.rectangle((0, 14, w, h), fill=(255, 226, 172)); [dg.line((x, 14, x, h), fill=(60, 50, 36), width=4) for x in range(0, w, 64)]
for x in range(0, w, 128): dd.rectangle((x + 20, int(h * .45), x + 44, h), fill=(84, 98, 108))
A.put('staklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('vrata', (60, 72, 82)); dd.rectangle((0, 0, w, 12), fill=t3(T, .9))
for x in range(0, w, 85): dd.rectangle((x + 6, 26, x + 79, h), fill=(84, 98, 108)); dd.line((x + 42, 26, x + 42, h), fill=(160, 160, 156), width=3); dd.rectangle((x + 6, 26, x + 79, h), outline=(160, 160, 156), width=3)
dg.rectangle((0, 12, w, h), fill=(255, 222, 160)); A.put('vrata', d, g)
# ниският блок: бели ленти с хоризонтални прозорци
w, h, d, g, dd, dg = beton('blok', 1.0)
for y0 in (52, 148): dd.rectangle((0, y0, w, y0 + 38), fill=ST); [dd.line((x, y0, x, y0 + 38), fill=(110, 112, 114), width=3) for x in range(0, w, 40)]; [dg.rectangle((x + 2, y0, x + 38, y0 + 38), fill=t3(SV, rnd.uniform(.5, 1))) for x in range(0, w, 40) if rnd.random() < .6]
K.kr('blok', d, g, (.9, .7))
# кулата: решетка от квадратни варовикови плочи, на всеки етаж ред тесни прозорци (лице) и почти глуха страна
def kula(n, gust):
    w, h, d, g, dd, dg = KV.st(n, 1.0, 32, 32, 3, .80); fh = h / 10
    for f in range(10):
        y = f * fh
        if f in (0, 9) or rnd.random() < gust:
            for x in range(8, w - 8, 32):
                if rnd.random() < .85: dd.rectangle((x + 3, y + 12, x + 27, y + fh - 10), fill=ST); rnd.random() < .5 and dg.rectangle((x + 3, y + 12, x + 27, y + fh - 10), fill=t3(SV, rnd.uniform(.5, .95)))
    KV.kr(n, d, g, (.85, .7))
kula('kula', .5); kula('kula_str', .15)
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((150, 150, 146)), 32, 64, 4, 3, .9); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('trotoar'); A.shum(d, np.array((176, 172, 164)), 28, 28, 4, 3, .86); A.svetni(d, g, (0, 1), (.15, .15), ((1, .85, .6), (1, .85, .6))); A.put('trotoar', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((60, 62, 66)), 8, 8, 3, 5, 1.0); A.svetni(d, g, (0, 1), (.08, .08), ((1, .85, .6), (1, .85, .6))); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyrvo'); A.shum(d, np.array((62, 100, 50)), 6, 6, 10, 10, 1.0); A.put('dyrvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('stvol', (80, 66, 54)); A.put('stvol', d, g)
A.zapishi(); webp('guggenheim')
