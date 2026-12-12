# Атлас за НАШАТА Триумфална арка (11.12.2026). python3 nash_atlas_arka.py
from uni_atlas2 import *
R = dict(zid=(0, 0, 480, 1056), strana=(488, 0, 352, 1056), svod=(848, 0, 320, 320), pano=(848, 328, 416, 224), grupa=(1272, 0, 320, 512), friz=(848, 560, 640, 110), korniz=(848, 678, 512, 112), atik=(848, 798, 640, 330), kap=(1496, 526, 128, 122), figura=(1632, 526, 128, 122), pokriv=(1600, 0, 256, 256), arhiv=(1600, 264, 64, 256), spandr=(1672, 264, 224, 224), pod=(1496, 656, 256, 256), ogan=(1768, 526, 64, 64), pano2=(0, 1064, 480, 224), medal=(1496, 920, 128, 128), golqm=(488, 1136, 640, 128))
A = Atlas('arka', R, seed=1836); rnd = A.rnd; T = np.array((224, 206, 176)); LZ = ((1.0, 0.80, 0.52), (1.0, 0.74, 0.44))
def st(n, k=1.0, red=22, blok=60): w, h, d, g, _, dg, _n = A.cell(n); A.shum(d, T * k, red, blok, 4.5, 1.8, 0.88); return w, h, d, g, dg
def kr(n, d, g, sila=(0.75, 0.45)): A.svetni(d, g, (0, 1), sila, LZ, base=0.16); A.put(n, d, g)
for n in ('zid', 'strana'): w, h, d, g, dg = st(n); patina(A, d, 26); kr(n, d, g, (0.95, 0.42))
w, h, d, g, dg = st('svod', 0.97)
def f(dr):
    for i in range(4):
        for j in range(4): x, y = i * 80, j * 80; dr.rectangle((x + 5, y + 5, x + 75, y + 75), fill=25); dr.rectangle((x + 14, y + 14, x + 66, y + 66), fill=60); [dr.ellipse((x + 40 + 13 * math.cos(a * math.pi / 3) - 9, y + 40 + 13 * math.sin(a * math.pi / 3) - 9, x + 40 + 13 * math.cos(a * math.pi / 3) + 9, y + 40 + 13 * math.sin(a * math.pi / 3) + 9), fill=200) for a in range(6)]; dr.ellipse((x + 33, y + 33, x + 47, y + 47), fill=255)
relef(d, f, 2.6); kr('svod', d, g, (1.3, 1.3))
for n in ('pano', 'pano2'):
    w, h, d, g, dg = st(n, 1.0, 300, 300)
    def f(dr):
        ramka(dr, w, h, 14); tylpa(dr, w - 10, h, h - 24, h * 0.62, 9, rnd); kon(dr, w * 0.3, h - 22, h * 0.62); kon(dr, w * 0.68, h - 22, h * 0.66, 225, -1); tylpa(dr, w, h, h - 20, h * 0.52, 7, rnd)
    relef(d, f); kr(n, d, g, (0.8, 0.8))
w, h, d, g, dg = st('grupa', 1.0, 22, 60)
def f(dr):
    for y, hh, n, k in ((h * 0.55, h * 0.34, 3, 0.5), (h * 0.75, h * 0.36, 4, 0.72), (h - 8, h * 0.40, 5, 0.9)): [chovek(dr, w / 2 + (i - (n - 1) / 2) * w * k / n, y, hh * rnd.uniform(0.9, 1.05), rnd) for i in range(n)]
    for s in (-1, 1): [dr.polygon([(w / 2 + s * 12, h * 0.30 + k * 9), (w / 2 + s * (w * 0.42 - k * 12), h * (0.06 + k * 0.06)), (w / 2 + s * (w * 0.40 - k * 14), h * (0.13 + k * 0.06))], fill=225 - k * 12) for k in range(5)]
relef(d, f, 3.4); kr('grupa', d, g, (0.95, 0.7))
w, h, d, g, dg = st('friz', 1.0, 200, 300); relef(d, lambda dr: (dr.rectangle((0, 0, w, 9), fill=245), dr.rectangle((0, h - 9, w, h), fill=240), tylpa(dr, w, h, h - 12, h * 0.74, 22, rnd))); kr('friz', d, g, (0.8, 0.8))
w, h, d, g, dg = st('korniz', 1.04, 60, 90); relef(d, lambda dr: (dr.rectangle((0, 0, w, 26), fill=250), dr.rectangle((0, 30, w, 38), fill=190), [dr.rectangle((x + 3, 62, x + 17, 92), fill=230) for x in range(0, w, 32)], [dr.rectangle((x + 1, 98, x + 8, 110), fill=200) for x in range(0, w, 16)])); kr('korniz', d, g, (0.9, 0.5))
w, h, d, g, dg = st('atik', 1.0, 30, 70)
def f(dr):
    dr.rectangle((0, 0, w, 14), fill=230); dr.rectangle((0, h - 22, w, h), fill=220)
    for i in range(4):
        x = (i + 0.5) * w / 4; dr.rectangle((x - 80, 22, x - 54, h - 24), fill=170); dr.rectangle((x - 74, 30, x - 60, h - 32), fill=120); dr.ellipse((x - 44, h / 2 - 62, x + 64, h / 2 + 46), fill=200); dr.ellipse((x - 34, h / 2 - 52, x + 54, h / 2 + 36), fill=120)
        for a in range(12): t = a * math.pi / 6; dr.line((x + 10 + 12 * math.cos(t), h / 2 - 8 + 12 * math.sin(t), x + 10 + 40 * math.cos(t), h / 2 - 8 + 40 * math.sin(t)), fill=190, width=6)
        dr.ellipse((x - 4, h / 2 - 22, x + 24, h / 2 + 6), fill=245); dr.rectangle((x - 36, h - 86, x + 56, h - 54), fill=185)
relef(d, f, 2.8); patina(A, d, 14); kr('atik', d, g, (0.6, 0.35))
w, h, d, g, dg = st('golqm', 1.02, 40, 90); relef(d, lambda dr: (dr.rectangle((0, 0, w, 14), fill=245), dr.rectangle((0, 24, w, 34), fill=190), [dr.arc((x, 44, x + 60, 104), 180, 360, fill=220, width=8) for x in range(-30, w, 40)], dr.rectangle((0, h - 18, w, h), fill=230))); kr('golqm', d, g, (0.8, 0.6))
for n, k in (('kap', 1.0),): w, h, d, g, dg = st(n, k, 64 if n == 'kap' else 128, 128); kr(n, d, g, (0.8, 0.8))
w, h, d, g, dg = st('figura', 1.0, 128, 128, 3) if 'sm' in st.__code__.co_varnames else st('figura', 1.0, 128, 128); relef(d, lambda dr: [dr.line((x, 0, x + rnd.uniform(-5, 5), h), fill=int(rnd.integers(80, 125)), width=int(rnd.integers(3, 7))) for x in range(0, w, 14)], 1.6, 2.2); kr('figura', d, g, (1.0, 0.9))
w, h, d, g, dg = st('arhiv', 1.05, 64, 64); relef(d, lambda dr: (dr.rectangle((0, 0, w, 36), fill=240), dr.rectangle((0, 60, w, 96), fill=170), [dr.ellipse((x + 4, 116, x + 28, 156), fill=220) for x in (0, 32)], dr.rectangle((0, 180, w, 214), fill=200), dr.rectangle((0, 226, w, h), fill=235))); kr('arhiv', d, g, (0.9, 0.7))
w, h, d, g, dg = st('spandr', 1.0, 200, 200); relef(d, lambda dr: (chovek(dr, w * 0.55, h * 0.86, h * 0.72, rnd, 235), [dr.polygon([(w * 0.5, h * (0.36 + k * 0.05)), (w * (0.06 + k * 0.05), h * (0.08 + k * 0.09)), (w * (0.1 + k * 0.05), h * (0.18 + k * 0.09))], fill=215 - k * 10) for k in range(5)], dr.line((w * 0.7, h * 0.3, w * 0.95, h * 0.1), fill=230, width=10))); kr('spandr', d, g, (0.8, 0.8))
w, h, d, g, dg = st('medal', 1.0, 128, 128); relef(d, lambda dr: (dr.ellipse((6, 6, w - 6, h - 6), fill=230), dr.ellipse((20, 20, w - 20, h - 20), fill=110), chovek(dr, w / 2, h - 26, h * 0.6, rnd, 235))); kr('medal', d, g, (0.8, 0.8))
w, h, d, g, dd, dg, _ = A.cell('pokriv'); A.shum(d, np.array((150, 142, 130)), 32, 32, 5, 3, 0.8); A.put('pokriv', d, g)
w, h, d, g, dd, dg, _ = A.cell('pod'); A.shum(d, np.array((152, 144, 132)), 32, 48, 7, 3, 0.8); A.svetni(d, g, (0, 1), (0.5, 0.5), LZ); A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('ogan', (255, 170, 60)); dg.rectangle((0, 0, w, h), fill=(255, 170, 60)); A.put('ogan', d, g)
A.zapishi(); webp('arka')
