# Атлас за НАШИЯ Колизеум (11.12.2026): травертин, тухла, атик с конзоли, седалки, пясък; нощ — топла светлина в арките. python3 nash_atlas_kolizeum.py
import numpy as np, math
from uni_atlas import *
R = dict(trav=(0, 0, 512, 512), atik=(520, 0, 512, 560), korniz=(1040, 0, 512, 96), kolona=(1040, 104, 96, 512), tuhla=(1144, 104, 400, 400), svod=(1560, 0, 256, 256), tamno=(1560, 264, 256, 256), sedal=(0, 570, 512, 128), pyasak=(0, 706, 256, 256), jama=(264, 706, 256, 256), treva=(528, 706, 128, 128), ruina=(664, 640, 480, 256), pat=(1152, 570, 256, 256))
A = Atlas('kolizeum', R, seed=80); rnd = A.rnd; T = np.array((196, 164, 132)); TU = np.array((158, 104, 74)); LZ = ((1.0, 0.62, 0.26), (1.0, 0.62, 0.26))
def petna(d, n, k=(0.72, 0.95), r=(6, 40)):      # тъмни потеци и дупки от скобите
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n): x, y, rx, ry = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(*r), rnd.uniform(*r) * 2.2; m = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)); a *= (1 - (1 - rnd.uniform(*k)) * m)[..., None]
    q = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dd = ImageDraw.Draw(q); [dd.ellipse((x, y, x + 4, y + 5), fill=t3(T, 0.45)) for x, y in zip(rnd.uniform(0, w, n * 2), rnd.uniform(0, h, n * 2))]; return q
w, h, d, g, dd, dg, _ = A.cell('trav'); A.shum(d, T, 32, 80, 9, 3, 0.8); d = petna(d, 34); A.svetni(d, g, (0, 1), (0.30, 0.16), LZ); A.put('trav', d, g)
# атикът: 2 оси × 14,6 м — пиластри, конзоли, прозорче през ос
w, h, d, g, dd, dg, _ = A.cell('atik'); A.shum(d, T * 1.02, 32, 80, 9, 3, 0.8); d = petna(d, 30); dd = ImageDraw.Draw(d); m = h / 14.6
for x in (0, w / 2, w): dd.rectangle((x - 17, 30, x + 17, h), fill=t3(T, 1.1)); dd.line((x + 18, 30, x + 18, h), fill=t3(T, 0.55), width=3); dd.rectangle((x - 24, 34, x + 24, 60), fill=t3(T, 1.18), outline=t3(T, 0.6))
dd.rectangle((0, 0, w, 26), fill=t3(T, 1.14)); dd.line((0, 28, w, 28), fill=t3(T, 0.5), width=5); dd.rectangle((0, h - 60, w, h - 52), fill=t3(T, 0.66))
for i in range(6): x = (i + 0.5) * w / 6; dd.rectangle((x - 9, 190, x + 9, 222), fill=t3(T, 1.2)); dd.rectangle((x - 9, 222, x + 9, 230), fill=t3(T, 0.42)); dd.rectangle((x - 6, 34, x + 6, 52), fill=t3(T, 0.4))
dd.rectangle((w * 0.25 - 26, 300, w * 0.25 + 26, 384), fill=(46, 34, 26)); dg.rectangle((w * 0.25 - 26, 300, w * 0.25 + 26, 384), fill=(150, 84, 32)); dd.rectangle((w * 0.75 - 20, 440, w * 0.75 + 20, 486), fill=(50, 38, 30)); g2 = g.copy(); A.svetni(d, g, (0, 1), (0.30, 0.10), LZ); A.put('atik', d, g)
w, h, d, g, dd, dg, _ = A.cell('korniz'); A.shum(d, T * 1.06, 24, 70, 8, 3, 0.85); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 14), fill=t3(T, 1.2)); dd.rectangle((0, 40, w, 46), fill=t3(T, 0.6)); dd.rectangle((0, 70, w, 76), fill=t3(T, 0.7)); A.svetni(d, g, (0, 1), (0.28, 0.16), LZ); A.put('korniz', d, g)
w, h, d, g, dd, dg, _ = A.cell('kolona'); A.shum(d, T * 1.12, 60, 96, 9, 3, 0.8); dd = ImageDraw.Draw(d); dd.rectangle((0, 0, w, 34), fill=t3(T, 1.22)); dd.line((0, 36, w, 36), fill=t3(T, 0.55), width=5); dd.rectangle((0, h - 30, w, h), fill=t3(T, 1.2)); dd.line((0, h - 32, w, h - 32), fill=t3(T, 0.6), width=4); A.svetni(d, g, (0, 1), (0.5, 0.2), LZ); A.put('kolona', d, g)
w, h, d, g, dd, dg, _ = A.cell('tuhla'); A.shum(d, TU, 8, 26, 12, 4, 0.72); d = petna(d, 60, (0.84, 0.97), (6, 22)); A.svetni(d, g, (0, 1), (0.30, 0.14), LZ); A.put('tuhla', d, g)
w, h, d, g, dd, dg, _ = A.cell('svod'); A.shum(d, T * 0.8, 24, 60, 9, 3, 0.8); A.svetni(d, g, (0, 1), (1.5, 1.1), LZ, base=0.4); A.put('svod', d, g)
w, h, d, g, dd, dg, _ = A.cell('tamno'); A.shum(d, T * 0.30, 24, 60, 5, 2, 0.8); a = np.zeros((h, w, 3)); v = np.linspace(0.25, 1.0, h)[:, None, None]; g = Image.fromarray((a + v * np.array((255, 150, 60)) * 0.85).astype(np.uint8)); A.put('tamno', d, g)
w, h, d, g, dd, dg, _ = A.cell('sedal'); A.shum(d, T * 0.92, 16, 50, 12, 4, 0.8); dd = ImageDraw.Draw(d); [dd.rectangle((0, k, w, k + 6), fill=t3(T, 0.55)) for k in range(0, h, 26)]; A.svetni(d, g, (0, 1), (0.16, 0.16), LZ); A.put('sedal', d, g)
w, h, d, g, dd, dg, _ = A.cell('ruina'); A.shum(d, (T + TU) / 2, 10, 34, 16, 6, 0.75); d = petna(d, 40, (0.5, 0.95)); dd = ImageDraw.Draw(d); [dd.ellipse((x, y, x + r, y + r * 0.6), fill=t3((104, 112, 66), rnd.uniform(0.8, 1.2))) for x, y, r in zip(rnd.uniform(0, w, 26), rnd.uniform(0, h, 26), rnd.uniform(5, 18, 26))]; A.svetni(d, g, (0, 1), (0.18, 0.18), LZ); A.put('ruina', d, g)
w, h, d, g, dd, dg, _ = A.cell('pyasak'); A.shum(d, np.array((206, 184, 142)), 64, 64, 4, 5, 1); A.svetni(d, g, (0, 1), (0.3, 0.3), LZ); A.put('pyasak', d, g)
w, h, d, g, dd, dg, _ = A.cell('jama'); A.shum(d, TU * 0.62, 8, 26, 10, 4, 0.75); A.svetni(d, g, (0, 1), (0.5, 0.7), LZ, base=0.25); A.put('jama', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((104, 116, 66)), 8, 8, 14, 8, 1); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('pat'); A.shum(d, np.array((140, 130, 116)), 24, 28, 9, 4, 0.75); A.put('pat', d, g)
A.zapishi(); webp('kolizeum')
