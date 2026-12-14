# Атлас на НАШЕТО Ларго (12.12.2026, София): Партийният дом (partien_dom), Министерският съвет (ms_largo; самостоятелният ministerski v1 е ТОП и заключен — не се пипа), Президентството (prezidentstvo), ЦУМ (tsum),
#   стъклените куполи над Сердика (serdika_kupoli) и сглобката (largo) — един общ атлас 2048², всички сгради го делят (един материал в сглобката).
#   python3 nash_atlas_largo.py [име]   → out/atlas_<име>.* (по подразбиране largo; nash_atlas_<сграда>.py викат този с името си)
#   Нощ (по снимката на потребителя): топла жълта светлина отдолу нагоре по колоните и корнизите, малко светнали прозорци, кулата осветена, шпилът тъмен.
import sys
from uni_atlas3 import *
IME = sys.argv[1] if len(sys.argv) > 1 else 'largo'
R = dict(ugal=(0, 0, 216, 644), fas=(224, 0, 696, 598), ms_ugal=(928, 0, 272, 570), kolonada=(1208, 0, 440, 468), ms_fas=(0, 652, 552, 458), pr_fas=(560, 652, 552, 458), kolona=(1120, 652, 96, 384), tsum_fas=(1224, 652, 552, 390), centar=(0, 1118, 512, 354), shpil=(520, 1118, 32, 256), med=(560, 1118, 288, 294), asfalt=(856, 1118, 288, 294), glad=(1152, 1118, 216, 220), pokriv=(1376, 1118, 216, 220), plocha=(1600, 1118, 216, 220), kaldaram=(1824, 1118, 216, 220), stuklo=(0, 1480, 216, 220), kula1=(224, 1480, 408, 196), kula2=(640, 1480, 224, 160), ms_rust=(872, 1480, 272, 160), ms_ark=(1152, 1480, 552, 160), pr_parter=(0, 1708, 552, 160), ms_vytre=(560, 1708, 128, 128), kap=(696, 1708, 128, 128), treva=(832, 1708, 128, 128), dyrvo=(968, 1708, 128, 128), tsum_vitr=(1104, 1708, 552, 114), parter=(0, 1876, 512, 112), svod=(520, 1876, 96, 96), chasovnik=(624, 1876, 96, 96), cvetya=(728, 1876, 64, 64), atika=(800, 1876, 512, 48), fener=(1320, 1876, 32, 32), stvol=(1360, 1876, 32, 32))
A = Atlas(IME, R, seed=1956); rnd = A.rnd
LZ = ((1, .74, .40), (1, .84, .58))                                 # натриева светлина: долу по-жълта
K = Kam(A, (222, 214, 196), LZ); T = K.T                              # варовик
KG = Kam(A, (118, 106, 98), LZ)                                       # тъмен гранит (партерите)
SV = (255, 206, 130); ST = (52, 60, 72); ON = .35
def okno(dd, dg, x0, y0, x1, y1, t=5, fr=None, T_=None, on=None):
    T_ = T if T_ is None else T_; dd.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), fill=t3(T_, 1.1)); dd.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), outline=t3(T_, .72), width=1); dd.rectangle((x0, y0, x1, y1), fill=ST)
    on = rnd.random() < (ON if on is None else on); on and dg.rectangle((x0, y0, x1, y1), fill=t3(SV, rnd.uniform(.6, 1)))
    xm, ym = (x0 + x1) / 2, y0 + (y1 - y0) * .32; dd.line((xm, y0, xm, y1), fill=t3(T_, .92), width=2); dd.line((x0, ym, x1, ym), fill=t3(T_, .92), width=2)
    on and (dg.line((xm, y0, xm, y1), fill=(60, 40, 20), width=2), dg.line((x0, ym, x1, ym), fill=(60, 40, 20), width=2))
    dd.rectangle((x0 - t - 3, y1 + t, x1 + t + 3, y1 + t + 4), fill=t3(T_, 1.14))
    if fr == 'tri': dd.polygon([(x0 - t - 5, y0 - t - 2), ((x0 + x1) / 2, y0 - t - (x1 - x0) * .42), (x1 + t + 5, y0 - t - 2)], fill=t3(T_, 1.14), outline=t3(T_, .7))
    if fr == 'gor': dd.rectangle((x0 - t - 5, y0 - t - 8, x1 + t + 5, y0 - t - 1), fill=t3(T_, 1.14), outline=t3(T_, .75))
def rust(dd, w, y0, y1, st, T_=None): [dd.line((0, y, w, y), fill=t3(T if T_ is None else T_, .74), width=2) for y in np.arange(y0, y1, st)]
def friz(dd, w, py, y0, y1):      # фриз с корниз и зъбци между y0 и y1 (м)
    dd.rectangle((0, py(y1), w, py(y0)), fill=t3(T, 1.06)); dd.rectangle((0, py(y1 - .3), w, py(y1 - .6)), fill=t3(T, .84)); [dd.rectangle((x, py(y1 - .6), x + 5, py(y1 - 1.0)), fill=t3(T, 1.16)) for x in range(0, w, 11)]; dd.rectangle((0, py(y0 + .2), w, py(y0)), fill=t3(T, .8))
def polukolona(dd, x, ya, yb, r, s):      # полуколона в голям ордер: светлосянка, канелюри, капител, база
    for k in range(-r, r + 1): c = 1.12 - .28 * (k / r) ** 2 + (.05 if k < 0 else -.04); dd.line((x + k, ya, x + k, yb), fill=t3(T, c))
    [dd.line((x + k, ya + 6, x + k, yb - 6), fill=t3(T, .86), width=1) for k in range(-r + 3, r - 2, 5)]
    dd.rectangle((x - r - 5, ya - .5 * s, x + r + 5, ya), fill=t3(T, 1.15)); dd.rectangle((x - r - 3, ya, x + r + 3, ya + .35 * s), fill=t3(T, 1.06)); dd.rectangle((x - r - 4, yb - .4 * s, x + r + 4, yb), fill=t3(T, 1.1))
def etazhi(y0, y1, n): h = (y1 - y0) / n; return [y0 + h * k for k in range(n)], h
# ---------------- ПАРТИЙНИЯТ ДОМ ----------------
w, h, d, g, dd, dg = K.st('fas', 1.0, 18, 46, 5, .93); s = h / 26; py = lambda m: (26 - m) * s; B4 = w / 4
a = np.asarray(d).astype(np.float32); a[int(py(7.4)):] = KG.T + A.rnd.normal(0, 4, a[int(py(7.4)):].shape[:2] + (1,)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
rust(dd, w, py(7.4) + 10, h, 17, KG.T)
for i in range(4): cx = (i + .5) * B4; proz(dd, dg, cx - 24, py(5.0), cx + 24, py(1.0), KG.T, st=ST, sv=SV, t=7, pr=1, red=1)
fl, fh = etazhi(7.6, 23.8, 5)
for k, fb in enumerate(fl):
    for i in range(4): cx = (i + .5) * B4; okno(dd, dg, cx - 20, py(fb + fh - .6), cx + 20, py(fb + .9), 5, 'tri' if k == 0 else ('gor' if k < 4 else None))
dd.rectangle((0, py(7.8), w, py(7.4)), fill=t3(T, 1.12)); friz(dd, w, py, 23.8, 26)
for i in range(5): x = i * B4; dd.rectangle((x - 14, py(23.8), x + 14, py(7.8)), fill=t3(T, 1.07)); dd.line((x + 14, py(23.8), x + 14, py(7.8)), fill=t3(T, .78), width=2); dd.rectangle((x - 18, py(24.0), x + 18, py(23.4)), fill=t3(T, 1.15))
patina(A, d, 12, (.9, .97)); K.kr('fas', d, g, (1.25, .75))
w, h, d, g, dd, dg = K.st('ugal', 1.03, 18, 46, 5, .93); s = h / 28; py = lambda m: (28 - m) * s
a = np.asarray(d).astype(np.float32); a[int(py(7.4)):] = KG.T + A.rnd.normal(0, 4, a[int(py(7.4)):].shape[:2] + (1,)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); rust(dd, w, py(7.4) + 10, h, 17, KG.T)
proz(dd, dg, w / 2 - 38, py(5.6), w / 2 + 38, py(.9), KG.T, st=ST, sv=SV, t=8, pr=2, red=1)
for k, fb in enumerate(fl): okno(dd, dg, w / 2 - 32, py(fb + fh - .6), w / 2 + 32, py(fb + .9), 6, 'tri' if k == 0 else ('gor' if k < 4 else None))
dd.rectangle((0, py(7.8), w, py(7.4)), fill=t3(T, 1.12)); friz(dd, w, py, 23.8, 26); dd.rectangle((0, 0, w, py(26.0)), fill=t3(T, 1.04))
relef(d, lambda dr: (dr.rectangle((30, 8, w - 30, py(26.2)), fill=150), dr.ellipse((w / 2 - 20, 10, w / 2 + 20, py(26.4)), fill=230)))
for k, y in enumerate(np.arange(py(25.8), py(7.8), 17)): q_ = 34 if k % 2 else 22; [dd.rectangle(bx, fill=t3(T, 1.1 if k % 2 else 1.04), outline=t3(T, .8)) for bx in ((0, y, q_, y + 15), (w - 1 - q_, y, w - 1, y + 15))]
K.kr('ugal', d, g, (1.3, .8))
w, h, d, g, dd, dg = K.st('centar', .84, 14, 34, 4, .93); s = h / 22; py = lambda m: (29 - m) * s; X = lambda x: (x + 16) * w / 32     # лоджията зад 6-те колони
fl2, fh2 = etazhi(7.6, 27.0, 6)
for k, fb in enumerate(fl2):
    for j in range(5): cx = X(-11.2 + 5.6 * j); okno(dd, dg, cx - 20, py(fb + fh2 - .5), cx + 20, py(fb + .7), 4, 'gor' if k == 0 else None, on=.5)
K.kr('centar', d, g, (1.0, 1.0))
w, h, d, g, dd, dg = KG.st('parter', 1.0, 10, 34, 5, .93); s = h / 7; py = lambda m: (7 - m) * s; X = lambda x: (x + 16) * w / 32
rust(dd, w, 4, h, 10, KG.T)
for x in (-5.6, 0, 5.6): proz(dd, dg, X(x) - 26, py(5.4), X(x) + 26, h, KG.T, st=(74, 54, 40), sv=SV, t=7, pr=1, sramka=1.5)
dd.rectangle((0, 0, w, 7), fill=t3(T, 1.12)); KG.kr('parter', d, g, (1.4, 1.1))
w, h, d, g, dd, dg = K.st('atika', 1.06, 12, 30, 4, .95); X = lambda x: (x + 16) * w / 32
relef(d, lambda dr: [(dr.rectangle((X(-16 + 6.4 * j) + 8, 8, X(-9.6 + 6.4 * j) - 8, h - 8), fill=140), dr.ellipse(((X(-16 + 6.4 * j) + X(-9.6 + 6.4 * j)) / 2 - 10, h / 2 - 10, (X(-16 + 6.4 * j) + X(-9.6 + 6.4 * j)) / 2 + 10, h / 2 + 10), fill=220)) for j in range(5)])
dd.rectangle((0, h - 4, w, h), fill=t3(T, .8)); K.kr('atika', d, g, (1.2, 1.2))
w, h, d, g, dd, dg = K.st('kolona', 1.08, 64, 96, 3, .98); kaneli(d, T, 10, .26); K.kr('kolona', d, g, (1.5, 1.0))
# кулата: две нива с колони и прозорци
for n, m_, osi, hh in (('kula1', 6.0, 3, 8.6), ('kula2', 5.0, 2, 7.0)):
    w, h, d, g, dd, dg = K.st(n, 1.04, 14, 34, 4, .95); s = h / hh; py = lambda m: (hh - m) * s; bw = w / osi
    for i in range(osi):
        cx = (i + .5) * bw; okno(dd, dg, cx - bw * .2, py(hh - 2.2), cx + bw * .2, py(1.0), 5, None, on=.0)
        for e in (0, 1): polukolona(dd, i * bw + (e * bw), py(hh - 1.4), py(.4), 10, s)
    friz(dd, w, py, hh - 1.4, hh); dd.rectangle((0, py(.4), w, h), fill=t3(T, 1.1)); K.kr(n, d, g, (1.4, 1.2))
w, h, d, g, dd, dg, _ = A.cell('shpil', (70, 74, 80)); [dd.line((0, y, w, y), fill=(58, 62, 66), width=2) for y in range(0, h, 12)]; dd.line((w / 2, 0, w / 2, h), fill=(110, 112, 116), width=3); A.put('shpil', d, g)
# LOD1: централното лице (0–34 м)
def sloji(I, den):
    c = lambda n: I.crop((R[n][0], R[n][1], R[n][0] + R[n][2], R[n][1] + R[n][3])); W, Hh = R['kolonada'][2:]; s = Hh / 34; o = Image.new('RGB', (W, Hh))
    o.paste(c('parter').resize((W, round(7 * s))), (0, Hh - round(7 * s))); lo = c('centar').resize((W, round(22 * s))); lo = Image.fromarray((np.asarray(lo) * (.62 if den else .8)).astype(np.uint8)); o.paste(lo, (0, round(5 * s)))
    o.paste(c('kap').resize((W, round(2 * s))), (0, round(3 * s))); o.paste(c('atika').resize((W, round(3 * s))), (0, 0)); cw = round(2.0 * W / 32)
    for k in range(6): x = round((2 + 5.6 * k) * W / 32 - cw / 2); o.paste(c('kolona').resize((cw, round(22 * s))), (x, round(5 * s)))
    return o
# ---------------- КРИЛАТА: Министерски съвет и Президентство ----------------
fl3, fh3 = etazhi(7.8, 25.0, 5)
def krilo_fas(n, var):
    w, h, d, g, dd, dg = K.st(n, 1.0 if var == 0 else .98, 18, 46, 5, .93); s = h / 20; py = lambda m: (27 - m) * s; bw = w / 4
    for k, fb in enumerate(fl3):
        for i in range(4): cx = (i + .5) * bw; okno(dd, dg, cx - 19, py(fb + fh3 - .7), cx + 19, py(fb + .8), 5, ('tri' if var == 0 else 'gor') if k == 0 else ('gor' if k < 4 else None))
    friz(dd, w, py, 25.0, 27.0)
    for i in range(5): polukolona(dd, i * bw, py(25.0), py(7.4), 15, s)
    dd.rectangle((0, py(7.6), w, h), fill=t3(T, 1.1)); patina(A, d, 10, (.9, .97)); K.kr(n, d, g, (1.45, .95))
krilo_fas('ms_fas', 0); krilo_fas('pr_fas', 1)
w, h, d, g, dd, dg = KG.st('ms_rust', 1.0, 12, 40, 5, .93); rust(dd, w, 6, h, 12, KG.T); KG.kr('ms_rust', d, g, (1.3, 1.0))
w, h, d, g, dd, dg = KG.st('ms_ark', 1.0, 12, 40, 5, .93); s = h / 7; bw = w / 4; rust(dd, w, 6, h, 12, KG.T)       # нарисувана аркада (LOD1 и страните)
for i in range(4): cx = (i + .5) * bw; dd.polygon(arka(cx - 2.2 * s, h - 6.8 * s, cx + 2.2 * s, h), fill=(40, 38, 40)); dg.polygon(arka(cx - 1.6 * s, h - 6.0 * s, cx + 1.6 * s, h), fill=t3(SV, .85)); dd.polygon(arka(cx - 1.6 * s, h - 6.0 * s, cx + 1.6 * s, h), fill=(72, 74, 80))
KG.kr('ms_ark', d, g, (1.3, 1.0))
w, h, d, g, dd, dg = KG.st('svod', 1.15, 12, 30, 4, .95); dg.rectangle((0, 0, w, h), fill=(150, 104, 52)); A.put('svod', d, g)
w, h, d, g, dd, dg, _ = A.cell('ms_vytre', (60, 66, 74)); [dd.rectangle((x, 30, x + 36, h), fill=(84, 96, 110)) for x in (14, 78)]; dg.rectangle((0, 0, w, h), fill=(255, 196, 120)); [dg.rectangle((x, 30, x + 36, h), fill=(255, 226, 170)) for x in (14, 78)]; A.put('ms_vytre', d, g)
w, h, d, g, dd, dg = KG.st('pr_parter', 1.0, 12, 40, 5, .93); s = h / 7; bw = w / 4; rust(dd, w, 6, h, 12, KG.T)
for i in range(4): cx = (i + .5) * bw; okno(dd, dg, cx - 1.1 * s, h - 5.6 * s, cx + 1.1 * s, h - 1.2 * s, 5, 'gor', KG.T, on=.7)
KG.kr('pr_parter', d, g, (1.3, 1.0))
w, h, d, g, dd, dg = K.st('ms_ugal', 1.03, 18, 46, 5, .93); s = h / 31; py = lambda m: (31 - m) * s
a = np.asarray(d).astype(np.float32); a[int(py(7.6)):] = KG.T + A.rnd.normal(0, 4, a[int(py(7.6)):].shape[:2] + (1,)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); rust(dd, w, py(7.6) + 8, h, 12, KG.T)
dd.polygon(arka(w / 2 - 2.6 * s, py(6.8), w / 2 + 2.6 * s, h), fill=(40, 38, 40)); dd.polygon(arka(w / 2 - 2 * s, py(6.0), w / 2 + 2 * s, h), fill=(74, 56, 42)); dg.polygon(arka(w / 2 - 2 * s, py(6.0), w / 2 + 2 * s, h), fill=SV)
for k, fb in enumerate(fl3): [okno(dd, dg, cx - 17, py(fb + fh3 - .7), cx + 17, py(fb + .8), 5, 'tri' if k == 0 else 'gor') for cx in (w * .3, w * .7)]
friz(dd, w, py, 25.0, 27.0); dd.rectangle((0, 0, w, py(27.0)), fill=t3(T, 1.04)); relef(d, lambda dr: (dr.rectangle((26, 10, w - 26, py(27.4)), fill=150), dr.ellipse((w / 2 - 22, 14, w / 2 + 22, py(27.6)), fill=225)))
[polukolona(dd, x, py(25.0), py(7.6), 12, s) for x in (14, w / 2, w - 14)]; dd.rectangle((0, py(7.8), w, py(7.5)), fill=t3(T, 1.12)); K.kr('ms_ugal', d, g, (1.45, 1.0))
w, h, d, g, dd, dg, _ = A.cell('med', (92, 140, 118)); [dd.line((x, 0, x, h), fill=(70, 116, 96), width=3) for x in range(0, w, 18)]
for cx in (w * .25, w * .75): dd.rectangle((cx - 16, h * .45, cx + 16, h * .8), fill=(212, 206, 190)); dd.polygon([(cx - 20, h * .45), (cx, h * .3), (cx + 20, h * .45)], fill=(80, 126, 106)); dd.rectangle((cx - 10, h * .5, cx + 10, h * .76), fill=ST); rnd.random() < .5 and dg.rectangle((cx - 10, h * .5, cx + 10, h * .76), fill=SV)
A.put('med', d, g)
w, h, d, g, dd, dg = K.st('chasovnik', 1.08, 12, 30, 3, .97); dd.ellipse((8, 8, w - 8, h - 8), fill=(244, 240, 228), outline=(60, 54, 44), width=4); [dd.line((w / 2 + 34 * math.cos(a_), h / 2 + 34 * math.sin(a_), w / 2 + 40 * math.cos(a_), h / 2 + 40 * math.sin(a_)), fill=(40, 36, 30), width=3) for a_ in np.linspace(0, 2 * math.pi, 13)[:-1]]
dd.line((w / 2, h / 2, w / 2, h / 2 - 30), fill=(30, 28, 26), width=4); dd.line((w / 2, h / 2, w / 2 + 20, h / 2 + 8), fill=(30, 28, 26), width=4); dg.ellipse((8, 8, w - 8, h - 8), fill=(255, 236, 190)); dg.line((w / 2, h / 2, w / 2, h / 2 - 30), fill=(30, 20, 10), width=4); dg.line((w / 2, h / 2, w / 2 + 20, h / 2 + 8), fill=(30, 20, 10), width=4); A.put('chasovnik', d, g)
# ---------------- ЦУМ ----------------
w, h, d, g, dd, dg = K.st('tsum_fas', .97, 18, 46, 5, .93); s = h / 17; py = lambda m: (22 - m) * s; bw = w / 4
fl4, fh4 = etazhi(5.2, 20.4, 4)
for k, fb in enumerate(fl4):
    for i in range(4): cx = (i + .5) * bw; okno(dd, dg, cx - 1.9 * s, py(fb + fh4 - .6), cx + 1.9 * s, py(fb + .7), 5, None, on=.6)
friz(dd, w, py, 20.4, 22.0); [polukolona(dd, i * bw, py(20.4), py(5.2), 10, s) for i in range(5)]; dd.rectangle((0, py(5.4), w, h), fill=t3(T, 1.1)); K.kr('tsum_fas', d, g, (1.3, .9))
w, h, d, g, dd, dg = KG.st('tsum_vitr', 1.05, 12, 40, 5, .93); s = h / 5; bw = w / 4
for i in range(4): cx = (i + .5) * bw; dd.rectangle((cx - 2.3 * s, .8 * s, cx + 2.3 * s, h), fill=(70, 84, 98)); dg.rectangle((cx - 2.3 * s, .8 * s, cx + 2.3 * s, h), fill=(255, 222, 160)); dd.line((cx, .8 * s, cx, h), fill=(40, 40, 44), width=3)
KG.kr('tsum_vitr', d, g, (1.2, 1.0))
# ---------------- общи ----------------
w, h, d, g, dd, dg = K.st('kap', 1.1, 16, 48, 4, .95); K.kr('kap', d, g, (1.3, 1.1))
w, h, d, g, dd, dg = K.st('glad', .98, 16, 40, 5, .93); s = h / 8
for cx in (w / 4, 3 * w / 4):
    for yb in (1.0, 5.0): okno(dd, dg, cx - 20, h - (yb + 2.0) * s, cx + 20, h - yb * s, 5, 'gor')
K.kr('glad', d, g, (1.0, .8))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((128, 130, 132)), 32, 64, 4, 3, .9); [dd.line((x, 0, x, h), fill=(110, 112, 114), width=2) for x in range(0, w, 27)]; A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('plocha'); A.shum(d, np.array((196, 190, 178)), 27, 27, 4, 3, .88); A.svetni(d, g, (0, 1), (.22, .22), LZ); A.put('plocha', d, g)
w, h, d, g, dd, dg, _ = A.cell('kaldaram'); A.shum(d, np.array((156, 150, 142)), 12, 18, 8, 6, .8); A.svetni(d, g, (0, 1), (.2, .2), LZ); A.put('kaldaram', d, g)
w, h, d, g, dd, dg, _ = A.cell('asfalt'); A.shum(d, np.array((62, 64, 68)), 8, 8, 3, 5, 1.0); [dd.rectangle((x - 3, y, x + 3, y + 40), fill=(220, 220, 214)) for x in (w / 2,) for y in range(0, h, 80)]; A.svetni(d, g, (0, 1), (.12, .12), LZ); A.put('asfalt', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((86, 128, 62)), 4, 4, 6, 9, 1.0); A.svetni(d, g, (0, 1), (.1, .1), LZ); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('cvetya'); A.shum(d, np.array((76, 110, 52)), 4, 4, 6, 9, 1.0); [dd.ellipse((x, y, x + 5, y + 5), fill=[(230, 200, 40), (120, 90, 200), (240, 240, 230)][rnd.integers(3)]) for x, y in rnd.integers(0, 60, (60, 2))]; A.svetni(d, g, (0, 1), (.2, .2), LZ); A.put('cvetya', d, g)
w, h, d, g, dd, dg, _ = A.cell('stuklo', (150, 176, 186)); [dd.line((x, 0, x, h), fill=(96, 110, 120), width=3) for x in range(0, w, 27)]; [dd.line((0, y, w, y), fill=(96, 110, 120), width=3) for y in range(0, h, 36)]; dg.rectangle((0, 0, w, h), fill=(70, 92, 112)); [dg.line((x, 0, x, h), fill=(150, 120, 70), width=3) for x in range(0, w, 27)]; A.put('stuklo', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyrvo'); A.shum(d, np.array((62, 96, 50)), 6, 6, 10, 10, 1.0); A.svetni(d, g, (0, 1), (.1, .03), LZ); A.put('dyrvo', d, g)
w, h, d, g, dd, dg, _ = A.cell('stvol', (84, 66, 52)); A.put('stvol', d, g)
w, h, d, g, dd, dg, _ = A.cell('fener', (250, 240, 214)); dg.rectangle((0, 0, w, h), fill=(255, 220, 150)); A.put('fener', d, g)
A.put('kolonada', sloji(A.D, True), sloji(A.N, False))
A.zapishi(); webp(IME)
