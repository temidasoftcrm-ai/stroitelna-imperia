# Атлас на НАШИЯ Сентрал Парк (12.12.2026, Ню Йорк, част 10): терасата Бетезда (пясъчник, плочките Минтън в аркадата), фонтанът с бронзовия ангел, езерото, алеите с шестоъгълни плочки,
#   шистовите скали, Bow Bridge (кремав чугун, решетка с кръгове — алфа), каменното мостче, лодки, пейки, лампи; дърветата — импостори от библиотеката (nash_darveta_imp.py).
#   python3 nash_atlas_sentral_park.py   → out/atlas_sentral_park.* (RGBA: алфа само за импосторите, балюстрадите и парапета)
from uni_atlas10b import *
IME = 'sentral_park'; DV = ['dab_1', 'dab_5', 'buk_0', 'varba_0', 'breza_2', 'dab_3']
R = {f'imp_{v}': (i * 260, 0, 256, 320) for i, v in enumerate(DV)}; R.update({f'imp_{v}_g': (i * 196, 328, 192, 192) for i, v in enumerate(DV)})
R.update(treva=(1564, 0, 256, 256), kap=(1828, 0, 128, 128), fener=(1964, 0, 32, 32), stvol=(2004, 0, 32, 32), pejka=(1964, 40, 64, 64), bronz=(1828, 136, 128, 184),
         plocha=(1180, 328, 256, 256), voda=(1444, 328, 256, 256), alea=(1708, 328, 128, 256), luch=(1844, 328, 128, 128), voda_f=(1844, 464, 128, 120),
         teraca_zid=(0, 592, 512, 192), arkada=(520, 592, 512, 192), svod=(1040, 592, 256, 128), vytre=(1304, 592, 128, 128), shist=(1440, 592, 256, 128), voda_pad=(1704, 592, 128, 128),
         lodka=(1840, 600, 128, 64), lodka_v=(1976, 600, 64, 64), chovek=(1840, 672, 64, 64),
         balust=(0, 792, 256, 64), breg=(264, 792, 256, 64), stapalo=(528, 792, 128, 64), most_bok=(664, 792, 512, 64), parapet=(1184, 792, 256, 64), most_pod=(1448, 792, 128, 128), fontan_kam=(1584, 792, 256, 160), kamak=(1848, 792, 128, 128),
         treva_g=(0, 928, 256, 256), panel=(264, 928, 256, 192), urna=(528, 928, 64, 64))
proveri(R); A = AtlasA(IME, R, seed=1873); rnd = A.rnd; LZ = ((1, .76, .44), (1, .86, .62)); SV = (255, 214, 150)
PS = (190, 160, 124); K = Kam(A, PS, LZ)      # пясъчникът на Бетезда
for v in DV: impostor(A, v, f'imp_{v}', f'imp_{v}_g')
treva(A, 'treva'); treva(A, 'treva_g', (88, 124, 60))
w, h, d, g, dd, dg = K.st('kap', 1.05, 16, 40, 4, .93); K.kr('kap', d, g, (.6, .5))
d_alea = alea(A, 'alea'); luch(A, 'luch', d_alea)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((176, 150, 122)), 16, 32, 6, 4, .85)       # долната тераса: пясъчникови плочи на шарка
[dd.rectangle((x, y, x + 128, y + 128), outline=(140, 116, 92), width=3) for x in (0, 128) for y in (0, 128)]; [dd.line((x, y, x + 128 * sx, y + 128), fill=(150, 126, 100), width=2) for x, y, sx in ((0, 0, 1), (128, 0, -1), (128, 128, 1), (256, 128, -1))]
A.svetni(d, g, (0, 1), (.18, .18), LZ); A.put('plocha', d, g)
voda(A, 'voda', (44, 72, 66), (4, 8, 14)); voda(A, 'voda_f', (86, 128, 132), (40, 90, 120))
w, h, d, g, dd, dg, _ = A.cell('voda_pad', (190, 214, 220)); a = np.zeros((h, w, 3), np.float32) + (176, 204, 212); xx = np.arange(w); a *= (1 + .18 * np.sin(xx / w * 2 * math.pi * 11) + .08 * np.sin(xx / w * 2 * math.pi * 29))[None, :, None]
d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); g.paste(Image.fromarray(np.clip(a * .9 * np.array((.7, .9, 1.1)), 0, 255).astype(np.uint8))); A.put('voda_pad', d, g)
w, h, d, g, dd, dg, _ = A.cell('bronz', (66, 84, 72)); A.shum(d, np.array((64, 86, 74)), 6, 6, 9, 6, 1.0); a = np.asarray(d).astype(np.float32); yy = np.mgrid[0:h, 0:w][0]; a *= (.8 + .45 * (1 - yy / h))[..., None]; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
A.svetni(d, g, (0, 1), (1.1, .5), ((1, .9, .7), (1, .9, .75)), base=.25); A.put('bronz', d, g)
# терасата
w, h, d, g, dd, dg = K.st('teraca_zid', 1.0, 24, 64, 5, .88); s = h / 6.0
for x in range(0, w, 128): dd.rectangle((x + 14, 1.2 * s, x + 114, 4.6 * s), outline=t3(PS, .74), width=3); relef(d, lambda dr: (dr.rectangle((x + 22, 1.4 * s, x + 106, 4.4 * s), fill=110), [dr.ellipse((x + 64 - 16 + j * 0, 2.2 * s, x + 64 + 16, 2.2 * s + 32), fill=200) for j in (0,)]), 2.4)
dd.rectangle((0, 0, w, .5 * s), fill=t3(PS, 1.12)); dd.rectangle((0, h - .45 * s, w, h), fill=t3(PS, .82)); patina(A, d, 14, (.86, .96)); K.kr('teraca_zid', d, g, (1.0, .55))
w, h, d, g, dd, dg = K.st('arkada', 1.04, 24, 64, 5, .88); s = h / 6.0       # над арките: фриз с релефи на птици и растения (Джейкъб Рей Моулд)
relef(d, lambda dr: (dr.rectangle((0, 0, w, .55 * s), fill=210), dr.rectangle((0, .7 * s, w, 1.25 * s), fill=150), [dr.ellipse((x - 14, .78 * s, x + 14, 1.18 * s), fill=235) for x in range(20, w, 48)], [dr.polygon([(x, 1.15 * s), (x + 10, .8 * s), (x + 20, 1.15 * s)], fill=200) for x in range(44, w, 48)]), 3.0)
patina(A, d, 10, (.88, .96)); K.kr('arkada', d, g, (1.35, .9))
w, h, d, g, dd, dg, _ = A.cell('svod', (180, 150, 110)); n_ = 16; c_ = [(178, 52, 40), (40, 70, 140), (210, 170, 70), (60, 120, 90), (236, 226, 200)]       # таванът от плочки Минтън
for i in range(w // n_):
    for j in range(h // n_):
        x, y = i * n_, j * n_; dd.rectangle((x, y, x + n_ - 1, y + n_ - 1), fill=c_[4]); k_ = (i + j) % 4; dd.polygon([(x + n_ / 2, y + 1), (x + n_ - 2, y + n_ / 2), (x + n_ / 2, y + n_ - 2), (x + 1, y + n_ / 2)], fill=c_[k_]); dd.ellipse((x + 5, y + 5, x + n_ - 6, y + n_ - 6), fill=c_[(k_ + 2) % 4])
a = np.asarray(d).astype(np.float32) * .85; d.paste(Image.fromarray(a.astype(np.uint8))); g.paste(Image.fromarray(np.clip(a * np.array((1.05, .8, .55)) * .95, 0, 255).astype(np.uint8))); A.put('svod', d, g)
w, h, d, g, dd, dg, _ = A.cell('vytre', (60, 52, 44)); dd.rectangle((24, 30, w - 24, h), fill=(40, 34, 30)); dg.rectangle((0, 0, w, h), fill=(150, 104, 56)); dg.rectangle((24, 30, w - 24, h), fill=(255, 200, 120)); A.put('vytre', d, g)
balust(A, 'balust', (200, 172, 136), LZ, (.7, .4)); w, h, d, g, dd, dg = K.st('stapalo', 1.02, 64, 64, 3, .9); dd.rectangle((0, 0, w, 6), fill=t3(PS, 1.2)); dd.rectangle((0, h - 5, w, h), fill=t3(PS, .7)); A.svetni(d, g, (0, 1), (.25, .25), LZ); A.put('stapalo', d, g)
w, h, d, g, dd, dg = K.st('panel', 1.0, 24, 64, 5, .9)       # резбованите панели по бузите на стълбищата
relef(d, lambda dr: (dr.rectangle((10, 10, w - 10, h - 10), fill=120), [dr.ellipse((x - 18, y - 18, x + 18, y + 18), fill=215) for x in (w * .25, w * .5, w * .75) for y in (h * .3, h * .7)], [dr.line((x, 16, x + 20, h - 16), fill=190, width=6) for x in range(30, w - 30, 36)]), 3.0)
K.kr('panel', d, g, (1.0, .7))
w, h, d, g, dd, dg = K.st('fontan_kam', .98, 20, 48, 5, .9); s = h / 5       # каменната чаша и пиедесталът
relef(d, lambda dr: (dr.rectangle((0, 0, w, .5 * s), fill=220), [dr.ellipse((x - 20, 1.2 * s, x + 20, 1.2 * s + 40), fill=210) for x in range(32, w, 64)], dr.rectangle((0, h - .6 * s, w, h), fill=180)), 2.8); K.kr('fontan_kam', d, g, (1.6, 1.0))
shist(A, 'shist'); kamak_red(A, 'breg', (112, 108, 100), 14, 30); kamak_red(A, 'kamak', (150, 142, 128), 18, 40)
# Bow Bridge: кремав чугун, страничната лента с вдлъбнати кръгове, решетката (алфа)
w, h, d, g, dd, dg, _ = A.cell('most_bok', (222, 214, 192)); A.shum(d, np.array((222, 214, 192)), 8, 32, 3, 2, .97)
[dd.ellipse((x - 18, h / 2 - 18, x + 18, h / 2 + 18), outline=(120, 116, 104), width=4) for x in range(24, w, 48)]; dd.rectangle((0, 0, w, 6), fill=(236, 230, 212)); dd.rectangle((0, h - 6, w, h), fill=(150, 144, 128)); A.put('most_bok', d, g)
balust(A, 'parapet', (226, 218, 196), None, ograda=True)
w, h, d, g, dd, dg, _ = A.cell('most_pod', (128, 104, 80)); A.shum(d, np.array((128, 104, 80)), 6, 128, 8, 4, .7); A.put('most_pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('urna', (60, 62, 60)); dd.ellipse((8, 4, w - 8, 30), fill=(70, 120, 60)); A.put('urna', d, g)
# дребни
w, h, d, g, dd, dg, _ = A.cell('pejka', (120, 90, 60)); [dd.line((0, y, w, y), fill=(84, 62, 42), width=2) for y in range(0, h, 9)]; dd.rectangle((0, 0, 6, h), fill=(40, 60, 46)); dd.rectangle((w - 6, 0, w, h), fill=(40, 60, 46)); A.put('pejka', d, g)
prosta(A, 'stvol', (36, 44, 40)); w, h, d, g, dd, dg, _ = A.cell('fener', (246, 238, 214)); dg.rectangle((0, 0, w, h), fill=(255, 222, 160)); A.put('fener', d, g)
w, h, d, g, dd, dg, _ = A.cell('lodka', (40, 92, 70)); dd.rectangle((0, 0, w, 14), fill=(232, 228, 214)); dd.rectangle((0, 14, w, 18), fill=(150, 40, 36)); A.put('lodka', d, g)
prosta(A, 'lodka_v', (156, 120, 80))
w, h, d, g, dd, dg, _ = A.cell('chovek', (60, 80, 140)); dd.rectangle((0, 0, w, 26), fill=(200, 160, 130)); dd.rectangle((0, 26, w, 44), fill=[(180, 60, 50), (230, 230, 220), (60, 110, 160)][int(rnd.integers(3))]); A.put('chovek', d, g)
A.zapishi(); webp(IME)
