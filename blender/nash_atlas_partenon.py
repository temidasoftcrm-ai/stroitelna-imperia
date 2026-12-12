# Атлас за НАШИЯ Партенон (11.12.2026): пентелийски мрамор с медена патина, метопи, трева между плочите. python3 nash_atlas_partenon.py
from uni_atlas2 import *
R = dict(kolona=(0, 0, 320, 1024), zid=(328, 0, 640, 640), metopi=(328, 648, 512, 160), arhitrav=(328, 816, 512, 150), korniz=(976, 0, 512, 96), kap=(976, 104, 128, 128), timpan=(976, 240, 768, 220), pod=(1112, 104, 128, 128), podtreva=(1248, 104, 128, 128), treva=(1384, 104, 128, 128), skala=(976, 468, 384, 256), stapalo=(976, 732, 512, 64), chupka=(1368, 468, 256, 256), friz=(976, 804, 640, 110), vytre=(1520, 0, 256, 232))
A = Atlas('partenon', R, seed=447); rnd = A.rnd; T = np.array((228, 208, 174)); LZ = ((1.0, 0.82, 0.54), (1.0, 0.76, 0.46))
def st(n, k=1.0, red=30, blok=80, sm=5): w, h, d, g, _, dg, _n = A.cell(n); A.shum(d, T * k, red, blok, sm, 2.2, 0.86); return w, h, d, g, dg
def kr(n, d, g, s=(1.0, 0.75)): A.svetni(d, g, (0, 1), s, LZ, base=0.2); A.put(n, d, g)
w, h, d, g, dg = st('kolona', 1.0, 96, 320, 5); kaneli(d, T, 10, 0.42); patina(A, d, 30, (0.82, 0.97), (4, 12)); kr('kolona', d, g, (1.25, 0.8))
w, h, d, g, dg = st('zid', 0.95, 32, 92, 8); patina(A, d, 30, (0.82, 0.96)); kr('zid', d, g, (0.9, 0.5))
w, h, d, g, dg = st('metopi', 1.0, 200, 400)
def f(dr):
    dr.rectangle((0, 0, w, 14), fill=235)
    for i in range(2):
        x = i * w / 2; dr.rectangle((x - 40, 16, x + 40, h), fill=205)
        for q in (-40, -14, 12): dr.rectangle((x + q + 4, 26, x + q + 22, h), fill=240); dr.rectangle((x + q + 24, 26, x + q + 29, h), fill=20)
        for s in (1, -1): chovek(dr, x + w / 4 + s * 34, h - 6, h * 0.82, rnd)
    x = w; dr.rectangle((x - 40, 16, x, h), fill=205); dr.rectangle((x - 36, 26, x - 18, h), fill=240)
relef(d, f); patina(A, d, 12); kr('metopi', d, g)
w, h, d, g, dg = st('arhitrav', 1.02, 200, 256, 6); relef(d, lambda dr: (dr.rectangle((0, 0, w, 16), fill=240), dr.rectangle((0, 16, w, 22), fill=20), dr.line((w / 2, 20, w / 2, h), fill=10, width=3))); patina(A, d, 14); kr('arhitrav', d, g)
w, h, d, g, dg = st('korniz', 1.05, 200, 200); relef(d, lambda dr: (dr.rectangle((0, 0, w, 40), fill=245), [dr.rectangle((x + 6, 56, x + 40, 88), fill=200) for x in range(0, w, 64)])); patina(A, d, 10); kr('korniz', d, g)
w, h, d, g, dg = st('timpan', 0.97, 110, 190)
def f(dr):
    for i in range(15): x = (i + 0.5) / 15; hh = h * 0.95 * (1 - abs(2 * x - 1)) * rnd.uniform(0.7, 0.92); (kon(dr, x * w, h, hh, 220, 1 if x < .5 else -1) if i in (4, 10) else chovek(dr, x * w, h, max(18, hh), rnd)) if rnd.random() < 0.85 else None
relef(d, f); patina(A, d, 14); kr('timpan', d, g)
w, h, d, g, dg = st('friz', 1.0, 200, 320); relef(d, lambda dr: (dr.rectangle((0, 0, w, 8), fill=240), [kon(dr, x, h - 8, h * 0.8, 215) for x in range(40, w, 92)], tylpa(dr, w, h, h - 8, h * 0.82, 12, rnd))); kr('friz', d, g)
for n, k, sm in (('kap', 1.04, 4), ('chupka', 1.06, 9), ('stapalo', 0.98, 6), ('vytre', 0.9, 8)): w, h, d, g, dg = st(n, k, 64 if n != 'chupka' else 40, 120, sm); patina(A, d, 8); kr(n, d, g, (0.8, 0.7))
w, h, d, g, dg = st('skala', 0.80, 34, 70, 14); patina(A, d, 40, (0.6, 0.95)); dd = ImageDraw.Draw(d); [dd.ellipse((x, y, x + s, y + s * 0.5), fill=t3((112, 122, 70), rnd.uniform(0.8, 1.2))) for x, y, s in zip(rnd.uniform(0, w, 30), rnd.uniform(0, h, 30), rnd.uniform(4, 20, 30))]; kr('skala', d, g, (0.5, 0.5))
def trev(d, n): dd = ImageDraw.Draw(d); [dd.ellipse((x - s, y - s * .8, x + s, y + s * .8), fill=t3((104, 120, 60), rnd.uniform(0.75, 1.25))) for x, y, s in zip(rnd.uniform(0, 128, n), rnd.uniform(0, 128, n), rnd.uniform(2, 9, n))]
for n, t in (('pod', 5), ('podtreva', 90)): w, h, d, g, dg = st(n, 0.9, 42, 64, 8); trev(d, t); kr(n, d, g, (0.5, 0.5))
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((106, 118, 62)), 8, 8, 14, 8, 1); kr('treva', d, g, (0.3, 0.3))
A.zapishi(); webp('partenon')
