# Атлас (RGBA) за НАШИЯ Бруклински мост (12.12.2026): гранитните кули с готическите арки (лице, долу, страна), мрежата от въжета (висящи + ветрилни, прозрачна),
#   фермата на платното, пътят, дървената алея, кабелите (нощем — светлини), подходите с арки, анкерите. python3 nash_atlas_bruklin_most.py
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_atlas3 import *
import bruklin_dim as D
R = dict(mreja_g=(0, 0, 2048, 224), mreja_s=(0, 232, 2048, 264), kula_front=(0, 504, 512, 660), kula_dolu=(520, 504, 480, 320), kula_s=(1240, 504, 256, 256), kornij=(1240, 768, 256, 128),
         resetka=(1504, 504, 544, 128), pat=(1504, 640, 512, 256), aleya=(520, 832, 256, 256), dyno=(784, 832, 216, 128), parapet=(784, 968, 216, 48), kabel=(1240, 904, 64, 256),
         lampa=(1312, 904, 48, 48), avia=(1368, 904, 48, 48), kula_strana=(1792, 904, 224, 840), arkada=(0, 1176, 1024, 384), anker=(1032, 1176, 512, 384),
         voda=(0, 1568, 512, 480), zemya=(520, 1568, 256, 256), kamak=(784, 1568, 256, 256))
A = Atlas('bruklin_most', R, seed=1883, alfa=True, fon=(186, 176, 152)); rnd = A.rnd
GR = (192, 181, 156); TAN = np.array((150, 128, 96)); SV = ((1, .82, .58), (1, .9, .74)); PR = (0, 0, 0, 0)
K = Kam(A, GR, SV)
C = lambda c, k=1.0: t3(c, k) + (255,)
def kam(n, k=1.0, red=24, blok=60):
    w, h, d, g, dd, dg = K.st(n, k, red, blok, 4, .88); return w, h, d, g, dd, dg
def flood(n, d, g, sila=(.75, .5)):
    m = (np.asarray(d)[..., :3].sum(2) > 150); A.svetni(d, g, (0, 1), sila, SV, m, .12); A.put(n, d, g)
# ── лицето на кулата над y = 30: x ∈ [−21, 21], y ∈ [30, 84] ──
w, h, d, g, dd, dg = kam('kula_front', 1.0, 18, 46)
X = lambda x: (x + D.XT) / (2 * D.XT) * w; Y = lambda y: (D.YTOP - y) / (D.YTOP - 30) * h
for x0, x1 in ((-D.XT, -15.0), (-3.0, 3.0), (15.0, D.XT)):        # вдлъбнати пана по стълбовете
    dd.rectangle((X(x0 + 1.3), Y(55.5), X(x1 - 1.3), Y(32)), fill=C(GR, .90)); dd.rectangle((X(x0 + 1.3), Y(55.5), X(x1 - 1.3), Y(55.0)), fill=C(GR, .62)); dd.rectangle((X(x0 + 1.3), Y(55.5), X(x0 + 1.7), Y(32)), fill=C(GR, .7))
for a, b in D.ARKI:
    pts = [(x, D.arka_y(x, a, b)) for x in np.linspace(a, b, 41)]
    ext = [(x, D.arka_y(x, a - 1.4, b + 1.4, D.YS, D.YA + 1.8)) for x in np.linspace(a - 1.4, b + 1.4, 41)]
    dd.polygon([(X(x), Y(y)) for x, y in ext] + [(X(b + 1.4), Y(D.YS - 1)), (X(a - 1.4), Y(D.YS - 1))], fill=C(GR, 1.08))       # арх.: каменна рамка
    for x, y in ext[2:-2:3]:
        cx_ = (a + b) / 2; dd.line([(X(x), Y(y)), (X(x + (cx_ - x) * .12), Y(y - 1.6))], fill=C(GR, .72), width=2)
    dd.line([(X(x), Y(y)) for x, y in ext], fill=C(GR, .7), width=3)
    dd.polygon([(X(x), Y(y)) for x, y in pts] + [(X(b), Y(30)), (X(a), Y(30))], fill=(30, 30, 34, 255))
    dd.rectangle((X(a - 1.6), Y(D.YS + .1), X(a), Y(D.YS - 1.1)), fill=C(GR, 1.12)); dd.rectangle((X(b), Y(D.YS + .1), X(b + 1.6), Y(D.YS - 1.1)), fill=C(GR, 1.12))
dd.rectangle((0, Y(73.2), w, Y(72.2)), fill=C(GR, 1.1)); dd.rectangle((0, Y(72.2), w, Y(71.8)), fill=C(GR, .66))       # пояс
for x0, x1 in ((-19.0, -7.5), (-5.0, 5.0), (7.5, 19.0)): dd.rectangle((X(x0), Y(77.6), X(x1), Y(74.0)), fill=C(GR, .86)); dd.rectangle((X(x0), Y(77.6), X(x1), Y(77.2)), fill=C(GR, .6))
dd.rectangle((0, Y(79.0), w, Y(78.0)), fill=C(GR, 1.12)); dd.rectangle((0, Y(84), w, Y(83.4)), fill=C(GR, 1.1))
for x in (-12.0, 0.0, 12.0): dd.rectangle((X(x - 2.2), Y(83), X(x + 2.2), Y(81.2)), fill=C(GR, .78))
patina(A, d, 30, (.88, .97), (3, 9)); flood('kula_front', d, g)
# ── долната част на кулата: x ∈ [−23, 23], y ∈ [0, 30] ──
w, h, d, g, dd, dg = kam('kula_dolu', .97, 22, 64); Y0 = lambda y: (30 - y) / 30 * h
for y in (4.0, 29.0): dd.rectangle((0, Y0(y + .8), w, Y0(y)), fill=C(GR, 1.1)); dd.rectangle((0, Y0(y), w, Y0(y - .3)), fill=C(GR, .66))
dd.rectangle((0, Y0(3.0), w, h), fill=C((96, 98, 84))); a = np.asarray(d).astype(np.float32); a[int(Y0(4.6)):int(Y0(3.0)), :, :3] *= .8; d.paste(Image.fromarray(a.astype(np.uint8)))
patina(A, d, 24, (.85, .96), (4, 12)); flood('kula_dolu', d, g, (.7, .55))
# ── страната на кулата: u = (z − zc) / 22 + .5, v = y / 84 ──
w, h, d, g, dd, dg = kam('kula_strana', .95, 16, 40); YY = lambda y: (D.YTOP - y) / D.YTOP * h; ZZ = lambda z: (z / 22 + .5) * w
dd.rectangle((ZZ(-5.5), YY(70), ZZ(5.5), YY(34)), fill=C(GR, .88)); dd.rectangle((ZZ(-5.5), YY(70), ZZ(5.5), YY(69.4)), fill=C(GR, .62))
for y in (29.0, 72.2, 78.0): dd.rectangle((0, YY(y + 1), w, YY(y)), fill=C(GR, 1.1))
dd.rectangle((0, YY(3.0), w, h), fill=C((96, 98, 84))); patina(A, d, 30, (.88, .97), (2, 7)); flood('kula_strana', d, g)
w, h, d, g, dd, dg = kam('kula_s', .9, 20, 50); flood('kula_s', d, g, (.5, .4))
w, h, d, g, dd, dg = kam('kornij', 1.05, 16, 40); [dd.rectangle((0, y, w, y + t), fill=C(GR, k)) for y, t, k in ((0, 10, 1.18), (10, 6, .62), (40, 14, 1.12), (54, 8, .7), (96, 10, 1.1))]; flood('kornij', d, g)
# ── анкерът: 40 × 30 м, грубо гранитно лице с пояси и слепи арки ──
w, h, d, g, dd, dg = kam('anker', .92, 28, 80); YA_ = lambda y: (30 - y) / 30 * h
for y in (26.0, 29.0): dd.rectangle((0, YA_(y + 1), w, YA_(y)), fill=C(GR, 1.12))
for i in range(3): x0, x1 = w * (i + .5) / 3 - 46, w * (i + .5) / 3 + 46; dd.polygon(arka(x0, YA_(18), x1, YA_(1)), fill=C(GR, .74)); dd.line(arka(x0 - 6, YA_(18) - 6, x1 + 6, YA_(1)), fill=C(GR, 1.12), width=5)
patina(A, d, 30, (.85, .96), (4, 14)); flood('anker', d, g, (.6, .4))
# ── подходите: сегмент 40 м, горният ръб е при пътя (v = 1), отдолу — 30 м зид с две полукръгли арки ──
w, h, d, g, dd, dg = kam('arkada', .95, 22, 64); YB = lambda dy: dy / 30 * h        # dy — метри под пътя
dd.rectangle((0, 0, w, YB(1.2)), fill=C(GR, 1.1)); dd.rectangle((0, YB(1.2), w, YB(1.6)), fill=C(GR, .6))
for i in range(2): cx_ = w * (i + .5) / 2; x0, x1 = cx_ - w * .3 / 2 * 1.2, cx_ + w * .3 / 2 * 1.2; pr_ = arka(x0, YB(7), x1, h + 4); dd.polygon(arka(x0 - 14, YB(7) - 14, x1 + 14, h + 4), fill=C(GR, 1.08)); dd.polygon(pr_, fill=(36, 34, 34, 255))
dd.rectangle((0, YB(4.6), w, YB(5.2)), fill=C(GR, 1.12)); patina(A, d, 40, (.85, .96), (3, 12)); flood('arkada', d, g, (.55, .4))
w, h, d, g, dd, dg = kam('kamak', .9, 24, 64); flood('kamak', d, g, (.4, .3))
# ── фермата отстрани (прозрачна между пръчките), мръсно-бежово ──
w, h, d, g, dd, dg, _ = A.cell('resetka', PR); P_ = lambda k: C(TAN, k)
dd.rectangle((0, 0, w, 12), fill=P_(1.1)); dd.rectangle((0, h - 18, w, h), fill=P_(.95)); dd.rectangle((0, 26, w, 34), fill=P_(1.0))
for x in range(0, w + 1, 32): dd.line((x, 0, x, h), fill=P_(1.02), width=6)
for x in range(0, w, 64): dd.line((x, 30, x + 32, h - 16), fill=P_(.85), width=4); dd.line((x + 64, 30, x + 32, h - 16), fill=P_(.85), width=4)
[dg.ellipse((x - 3, 1, x + 3, 8), fill=(255, 214, 150)) for x in range(64, w, 128)]; A.put('resetka', d, g)
w, h, d, g, dd, dg, _ = A.cell('parapet', PR); dd.rectangle((0, 0, w, 7), fill=P_(1.15)); dd.rectangle((0, h - 6, w, h), fill=P_(1.0)); [dd.line((x, 0, x, h), fill=P_(1.0), width=3) for x in range(0, w, 12)]; A.put('parapet', d, g)
w, h, d, g, dd, dg, _ = A.cell('dyno', (70, 64, 56)); [dd.line((0, y, w, y), fill=(46, 42, 38, 255), width=8) for y in range(0, h, 24)]; A.put('dyno', d, g)
# ── пътят (v по дължината на сегмент 16 м, u — през 10-те метра на платното) ──
w, h, d, g, dd, dg, _ = A.cell('pat'); A.shum(d, np.array((66, 66, 68)), 999, 999, 0, 6, 1); dd = ImageDraw.Draw(d)
for k in (1, 2): x = w * k / 3; [dd.rectangle((x - 2, y, x + 2, y + 20), fill=(222, 222, 214, 255)) for y in range(0, h, 64)]
dd.rectangle((4, 0, 9, h), fill=(225, 225, 218, 255)); dd.rectangle((w - 10, 0, w - 5, h), fill=(230, 190, 40, 255)); A.put('pat', d, g)
w, h, d, g, dd, dg, _ = A.cell('aleya', (150, 118, 82)); [dd.line((0, y, w, y), fill=(112, 86, 60, 255), width=2) for y in range(0, h, 9)]; a = np.asarray(d).astype(np.float32); a[..., :3] *= (1 + .08 * rnd.normal(0, 1, (h // 9 + 1, 1, 1)).repeat(9, 0)[:h]); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
dd = ImageDraw.Draw(d); dd.rectangle((w // 2 - 2, 0, w // 2 + 2, h), fill=(230, 228, 220, 255)); A.put('aleya', d, g)
# ── кабелът (сегмент ~16 м = v 0…1): навиване; нощем — 4 венеца крушки ──
w, h, d, g, dd, dg, _ = A.cell('kabel', t3(TAN, 1.12)); [dd.line((0, y, w, y), fill=P_(.92), width=2) for y in range(0, h, 6)]
for y in range(16, h, 32):
    for x in (w / 8, 3 * w / 8, 5 * w / 8, 7 * w / 8): dg.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 238, 200))
A.svetni(d, g, (0, 1), (.25, .25), SV); A.put('kabel', d, g)
# ── мрежата: висящите въжета на всеки 5 м + ветрилата от върха на кулата ──
def mreja(n, U0, U1, Y0, Y1, glavna, S=4):
    """Въжетата се рисуват S пъти по-едро като маска и се смаляват — гладък алфа ръб (без стъпала отблизо)."""
    w, h, d, g, dd, dg, _ = A.cell(n, PR); M = Image.new('L', (w * S, h * S)); mm = ImageDraw.Draw(M)
    px = lambda z: S * ((abs(z) - U0) / (U1 - U0) * w if not glavna else (D.ZT - abs(z)) / D.ZT * w); pyy = lambda y: S * (Y1 - y) / (Y1 - Y0) * h
    zs = np.arange(D.ZT - D.KD - 2, 0, -D.VIS) if glavna else np.arange(D.ZT + D.KD + 2, D.ZA - 12, D.VIS)
    for z in zs: mm.line((px(z), 0, px(z), h * S), fill=255, width=3 * S)
    for r in D.VETR:
        z = D.ZT - r if glavna else D.ZT + r
        if not glavna and z > D.ZA - 14: continue
        mm.line((px(D.ZT), pyy(D.VETR_Y), px(z), pyy(D.py(z) - .5)), fill=255, width=3 * S)
    m = np.asarray(M.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    a = np.zeros((h, w, 4), np.uint8); a[..., :3] = t3(TAN, 1.02); a[..., 3] = np.clip(m * 1.15 * 255, 0, 255)
    gg = (np.array(t3(TAN, .45))[None, None] * np.clip(m, 0, 1)[..., None]).astype(np.uint8)
    A.put(n, Image.fromarray(a, 'RGBA'), Image.fromarray(gg))
mreja('mreja_g', *D.MG['u'], *D.MG['y'], True); mreja('mreja_s', *D.MS['u'], *D.MS['y'], False)
w, h, d, g, dd, dg, _ = A.cell('voda'); a = np.zeros((h, w, 3), np.float32) + (52, 74, 86); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .06 * np.sin(xx * .15 + 3 * np.sin(yy * .05)) * np.sin(yy * .11))[..., None]; d.paste(Image.fromarray(a.astype(np.uint8)).convert('RGBA')); dg.rectangle((0, 0, w, h), fill=(6, 10, 18)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('zemya'); A.shum(d, np.array((128, 124, 116)), 32, 32, 8, 5, .9); A.put('zemya', d, g)
for n, c_, s_ in (('avia', (200, 24, 18), (255, 30, 20)), ('lampa', (230, 220, 190), (255, 214, 150))): w, h, d, g, dd, dg, _ = A.cell(n, c_); dg.rectangle((0, 0, w, h), fill=s_); A.put(n, d, g)
A.zapishi(); webp('bruklin_most')
