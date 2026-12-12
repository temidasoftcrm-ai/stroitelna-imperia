# Атлас (RGBA) за НАШАТА Токийска кула (11.12.2026): оранжева и бяла решетка, двете площадки, сградата в основата. python3 nash_atlas_tokio.py
from uni_atlas3 import *
R = dict(resh_o=(0, 0, 512, 512), resh_b=(520, 0, 512, 512), tqlo_o=(1040, 0, 256, 512), tqlo_b=(1304, 0, 256, 512), ferma=(0, 520, 512, 160), ograda=(0, 688, 512, 72), paluba=(520, 520, 512, 224), kragla=(1040, 520, 512, 224), greda_o=(1568, 0, 64, 512), greda_b=(1640, 0, 64, 512), byalo=(1712, 0, 128, 128), oranzh=(1712, 136, 128, 128), pod=(1712, 272, 128, 128), stan=(0, 768, 768, 384), pokriv=(776, 752, 256, 256), ploch=(1040, 752, 256, 256), treva=(1304, 752, 128, 128), dyrvo=(1440, 752, 128, 128), stvol=(1848, 0, 64, 64), avia=(1848, 72, 48, 48), asansyor=(1576, 520, 192, 384), antena_o=(1776, 520, 96, 384), antena_b=(1880, 520, 96, 384), beton=(1712, 408, 128, 104), klima=(1304, 888, 128, 96), vhod=(776, 1016, 256, 136))
A = Atlas('tokio', R, seed=1958, alfa=True, fon=(150, 70, 40)); rnd = A.rnd; O, W_ = np.array((226, 74, 28)), np.array((232, 230, 224)); ZO, ZB = ((1.0, .52, .20), (1.0, .56, .24)), ((1.0, .88, .66), (1.0, .90, .70))
fa = lambda c, k=1.0: t3(c, k) + (255,)
def sv(d, g, C, k=(1.2, 1.1)): m = (np.asarray(d)[..., 3] > 100) & (np.asarray(g).sum(2) < 60); A.svetni(d, g, (0, 1), k, ZO if C is O else ZB, m, .42)
def panel(n, C, nh=1, deb=22, ram=26):      # решетъчно поле: рамка, голям кръст, вторична мрежа
    w, h, d, g, dd, dg, _ = A.cell(n, t3(C) + (0,)); H = h / nh
    for j in range(nh):
        y0 = j * H; L = lambda a, c, wd, k: dd.line((a[0] * w, y0 + a[1] * H, c[0] * w, y0 + c[1] * H), fill=fa(C, k), width=wd)
        for a, c in (((0, .5), (.5, 0)), ((.5, 0), (1, .5)), ((1, .5), (.5, 1)), ((.5, 1), (0, .5))): L(a, c, 11, .84)
        for a, c in (((.25, .25), (.25, 0)), ((.75, .25), (.75, 0)), ((.25, .75), (.25, 1)), ((.75, .75), (.75, 1)), ((0, .25), (.25, .25)), ((.75, .25), (1, .25)), ((0, .75), (.25, .75)), ((.75, .75), (1, .75))): L(a, c, 7, .78)
        L((0, 0), (1, 1), deb, 1.0); L((0, 1), (1, 0), deb, 1.05); L((0, .5), (1, .5), 14, .95); dd.rectangle((0, y0, w, y0 + 12), fill=fa(C, 1.08)); dd.rectangle((0, y0 + H - 13, w, y0 + H), fill=fa(C, .9)); dd.rectangle((w / 2 - 30, y0 + H / 2 - 30, w / 2 + 30, y0 + H / 2 + 30), fill=fa(C, 1.02)); [dd.ellipse((w / 2 + p * 18 - 3, y0 + H / 2 + r * 18 - 3, w / 2 + p * 18 + 3, y0 + H / 2 + r * 18 + 3), fill=fa(C, .7)) for p in (-1, 0, 1) for r in (-1, 0, 1)]
    [dd.rectangle((x, 0, x + ram, h), fill=fa(C, k)) for x, k in ((0, 1.06), (w - ram - 1, .94))]; [dd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=fa(C, .72)) for x in (12, w - 14) for y in range(10, h, 22)]
    sv(d, g, C); A.put(n, d, g)
panel('resh_o', O); panel('resh_b', W_); panel('tqlo_o', O, 2, 18, 22); panel('tqlo_b', W_, 2, 18, 22)
for n, C in (('greda_o', O), ('greda_b', W_)): w, h, d, g, dd, dg, _ = A.cell(n, t3(C)); [dd.line((x, 0, x, h), fill=fa(C, k), width=7) for x, k in ((4, 1.14), (32, .84), (60, 1.14))]; [dd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=fa(C, .74)) for x in (16, 48) for y in range(8, h, 18)]; sv(d, g, C); A.put(n, d, g)
for n, C in (('antena_o', O), ('antena_b', W_)): w, h, d, g, dd, dg, _ = A.cell(n, t3(C)); [dd.rectangle((0, y, w, y + 7), fill=fa(C, .76)) for y in range(0, h, 32)]; [dd.rectangle((x, 0, x + 5, h), fill=fa(C, 1.12)) for x in (0, 46, 90)]; [dd.rectangle((x, y + 11, x + 20, y + 26), fill=fa(C, .9)) for x in (14, 60) for y in range(0, h, 32)]; sv(d, g, C); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('ferma', t3(O) + (0,)); [dd.rectangle((0, y, w, y + 20), fill=fa(O, k)) for y, k in ((0, 1.1), (h - 21, .95))]
for i in range(8): x = i * w / 8; dd.line((x, 20, x + w / 16, h - 20), fill=fa(O, .95), width=12); dd.line((x + w / 16, h - 20, x + w / 8, 20), fill=fa(O, .95), width=12); dd.rectangle((x - 5, 0, x + 5, h), fill=fa(O, 1.05))
sv(d, g, O); A.put('ferma', d, g)
w, h, d, g, dd, dg, _ = A.cell('ograda', t3(W_) + (0,)); [dd.rectangle((0, y, w, y + 7), fill=fa(W_, 1.0)) for y in (0, 30, h - 9)]; [dd.line((x, 0, x, h), fill=fa(W_, .92), width=6) for x in range(0, w + 1, 32)]; sv(d, g, W_, (.9, .9)); A.put('ograda', d, g)
def etaji(n, et):      # бяла площадка с остъклени етажи
    w, h, d, g, dd, dg, _ = A.cell(n, t3(W_))
    for k in range(et):
        y0 = 22 + k * (h - 30) / et; y1 = y0 + (h - 30) / et * .62; dd.rectangle((0, y0, w, y1), fill=(48, 62, 78, 255)); dg.rectangle((0, y0, w, y1), fill=(255, 226, 160)); [(dd.rectangle((x - 2, y0, x + 3, y1), fill=fa(W_, .96)), dg.rectangle((x - 2, y0, x + 3, y1), fill=(120, 96, 60))) for x in range(0, w + 1, 32)]; dd.line((0, y1 + 3, w, y1 + 3), fill=fa(W_, .68), width=4); dd.line((0, y0 - 4, w, y0 - 4), fill=fa(W_, .8), width=3)
        a = Image.new('RGBA', (w, int(y1 - y0)), (0, 0, 0, 0)); q = ImageDraw.Draw(a); [q.polygon([(x, y1 - y0), (x + 22, y1 - y0), (x + 60, 0), (x + 38, 0)], fill=(170, 200, 226, 70)) for x in range(-20, w, 128)]; d.alpha_composite(a, (0, int(y0)))
    sv(d, g, W_, (.95, .85)); A.put(n, d, g)
etaji('paluba', 2); etaji('kragla', 2)
for n, C in (('byalo', W_), ('oranzh', O)): w, h, d, g, dd, dg, _ = A.cell(n, t3(C)); [dd.line((k, 0, k, h), fill=fa(C, .9), width=2) for k in range(0, w, 32)]; sv(d, g, C, (.9, .9)); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('pod', (150, 146, 140)); [dd.line((0, k, w, k), fill=(120, 116, 112, 255), width=3) for k in range(0, h, 16)]; g.paste((90, 60, 36), (0, 0, w, h)); A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('asansyor', (196, 192, 186)); [(dd.rectangle((x, 0, x + 44, h), fill=(70, 84, 98, 255)), [(dg.rectangle((x, y, x + 44, y + 40), fill=(210, 170, 110)), dd.rectangle((x, y + 42, x + 44, y + 47), fill=(200, 196, 190, 255))) for y in range(0, h, 48)]) for x in (12, 74, 136)]; A.put('asansyor', d, g)
w, h, d, g, dd, dg, _ = A.cell('stan', (206, 202, 194)); A.shum(d, np.array((206, 200, 190)), 48, 96, 3, 2, .95); dd = ImageDraw.Draw(d)      # сградата: 4 етажа ленти прозорци
for k in range(4):
    y0 = 24 + k * 90
    for i in range(12): x = i * w / 12; c = (56, 70, 84, 255) if rnd.random() < .8 else (84, 100, 112, 255); dd.rectangle((x + 4, y0, x + w / 12 - 4, y0 + 56), fill=c); rnd.random() < .78 and dg.rectangle((x + 4, y0, x + w / 12 - 4, y0 + 56), fill=t3((255, 222, 160), rnd.uniform(.6, 1)))
    dd.rectangle((0, y0 + 64, w, y0 + 70), fill=(150, 146, 138, 255)); dd.rectangle((0, y0 - 12, w, y0 - 6), fill=(222, 218, 210, 255))
[dd.rectangle((x - 7, 0, x + 7, h), fill=(216, 212, 204, 255)) for x in range(0, w + 1, 192)]; A.svetni(d, g, (0, 1), (.3, .2), ZB, np.asarray(g).sum(2) < 60); A.put('stan', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod', (206, 60, 34)); dd.rectangle((0, 0, w, 30), fill=fa(W_)); F = ImageFont.truetype(SH, 20); dd.text((w / 2, 15), 'TOKYO  TOWER', font=F, fill=(200, 50, 26, 255), anchor='mm'); [(dd.rectangle((x + 6, 42, x + 58, h), fill=(60, 78, 92, 255)), dg.rectangle((x + 6, 42, x + 58, h), fill=(255, 226, 160))) for x in range(0, w, 64)]; dg.rectangle((0, 0, w, 30), fill=(255, 236, 200)); dg.text((w / 2, 15), 'TOKYO  TOWER', font=F, fill=(220, 50, 20), anchor='mm'); A.put('vhod', d, g)
for n, c, r_, s_ in (('pokriv', (150, 150, 148), 32, .1), ('ploch', (170, 164, 154), 32, .2), ('beton', (186, 182, 174), 200, .6)): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), r_, 32, 4, 3, .9); A.svetni(d, g, (0, 1), (s_, s_), ZB); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('klima', (176, 180, 182)); [dd.ellipse((x, 14, x + 48, 62), fill=(80, 84, 88, 255)) for x in (10, 70)]; [dd.line((0, y, w, y), fill=(140, 144, 146, 255), width=3) for y in range(70, h, 8)]; A.put('klima', d, g)
for n, c in (('treva', (88, 130, 58)), ('dyrvo', (62, 106, 50)), ('stvol', (104, 80, 58))): w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(c), 8, 8, 12, 7, 1); A.put(n, d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (200, 24, 18)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
A.zapishi(); webp('tokio')
