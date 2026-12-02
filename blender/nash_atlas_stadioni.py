# Атлас 2048² за НАШИТЕ стадиони (nash_stadioni.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_stadioni“ (в играта — като групите на nashigrad.js: alpha на нощната карта = 255 − група;
# светенето е там, където alpha ≥ 1 − k, k пада с часа; 255 = винаги).
# Групи: 0 (alpha 255, винаги) — LED фасада, входове, табло, лампи по стълбищата; 55 (alpha 200, гасне късно — „след мача“) — осветеното
# игрище, прожекторите, седалките под прожекторите, рекламните табла около терена, лампите под покрива; фасадата на фоайетата — 90 (alpha 165).
# Клетки: игрището с маркировка (105 × 68 м + 4 м зона), игрище с лекоатлетическа писта (8 коридора, 400 м), седалки на редове в цветовете
# на измислените клубове („Искра“ червено-бяло, „Сокол“ синьо-бяло, „Дъбрава“ зелено-жълто; с надпис от седалките), фасади (бетон с
# ребра и стълбища, бели ребра над стъкло, LED лента, партер с фоайета), входове, табло, прожектор, покриви (мембрана, ламарина, долна
# страна с ферми), ферма, решетъчна мачта, трева, плочки, асфалт, рекламни табла (измислени марки).
#   python3 nash_atlas_stadioni.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def fit(t, w, sz, h=None):
    while sz > 8 and (F(sz).getlength(t) > w * 0.92 or (h and sz > h * 0.78)): sz -= 1
    return F(sz)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def newrow():
    global cx, cy, rowh
    if cx: cx, cy, rowh = 0, cy + rowh, 0
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
def noise(x, y, w, h, col, amp, seed, im=None):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]; (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def lit(x, y, w, h, k, g, tint=(1.0, 1.0, 1.0)):   # нощем: копие на дневния цвят × k (осветено от прожекторите), група g
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * k * np.array(tint)[None, None, :]
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=g)
G_POLE, G_FOY = 55, 90   # групите: игрището/прожекторите („след мача“), фоайетата

# ================================================================== игрището (маркировката по правилата: 105 × 68 м)
def pitch(x, y, ppm, ox, oy, rs):   # ox, oy — горният ляв ъгъл на терена (px); ppm — пиксела на метър
    L, W = 105 * ppm, 68 * ppm
    for k in range(14):   # косене на ивици (напречно на дългата ос)
        x0 = ox + L * k / 14; x1 = ox + L * (k + 1) / 14
        a = np.zeros((int(W) + 1, int(x1 - x0) + 1, 3), np.float32); a[:] = (62, 132, 54) if k % 2 else (74, 148, 62)
        a += ((rs.rand(*a.shape[:2]) - 0.5) * 10)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (int(x0), int(oy)))
    lw = max(2, int(round(0.14 * ppm))); wc = (240, 244, 236)
    P = lambda mx, my: (ox + mx * ppm, oy + my * ppm)
    def rr(a, b, c, d): dr.rectangle([*P(a, b), *P(c, d)], outline=wc, width=lw)
    rr(0, 0, 105, 68); dr.line([P(52.5, 0), P(52.5, 68)], fill=wc, width=lw)
    r = 9.15 * ppm; cxp, cyp = P(52.5, 34); dr.ellipse([cxp - r, cyp - r, cxp + r, cyp + r], outline=wc, width=lw); dr.ellipse([cxp - 3, cyp - 3, cxp + 3, cyp + 3], fill=wc)
    for s in (0, 1):   # наказателно и вратарско поле, точка, дъга, вратата
        x0 = 0 if s == 0 else 105; sg = 1 if s == 0 else -1
        rr(min(x0, x0 + sg * 16.5), 34 - 20.16, max(x0, x0 + sg * 16.5), 34 + 20.16); rr(min(x0, x0 + sg * 5.5), 34 - 9.16, max(x0, x0 + sg * 5.5), 34 + 9.16)
        px_, py_ = P(x0 + sg * 11, 34); dr.ellipse([px_ - 3, py_ - 3, px_ + 3, py_ + 3], fill=wc)
        a0, a1 = (-53, 53) if s == 0 else (127, 233); dr.arc([px_ - r, py_ - r, px_ + r, py_ + r], a0, a1, fill=wc, width=lw)
        gx0, gx1 = (P(x0 - 2.0, 34 - 3.66)[0], P(x0, 0)[0]) if s == 0 else (P(x0, 0)[0], P(x0 + 2.0, 0)[0])
        dr.rectangle([gx0, P(0, 34 - 3.66)[1], gx1, P(0, 34 + 3.66)[1]], fill=(250, 250, 250), outline=(150, 150, 150))   # вратата отгоре (мрежата)
    for (mx, my, a0) in ((0, 0, 0), (105, 0, 90), (105, 68, 180), (0, 68, 270)):   # ъглите
        q = P(mx, my); rc = 1 * ppm; dr.arc([q[0] - rc, q[1] - rc, q[0] + rc, q[1] + rc], a0, a0 + 90, fill=wc, width=lw)
    for sx in (-1, 1):   # резервните пейки (до страничната линия, на 4-метровата зона)
        q0, q1 = P(52.5 + sx * 7 - 4, -3.3), P(52.5 + sx * 7 + 4, -1.4); dr.rectangle([*q0, *q1], fill=(40, 60, 96)); dr.rectangle([q0[0], q0[1], q1[0], q0[1] + 2], fill=(200, 210, 220))
def margin(x, y, w, h, rs):   # зоната около терена: по-тъмна трева
    a = np.zeros((h, w, 3), np.float32); a[:] = (58, 120, 50); a += ((rs.rand(h, w) - 0.5) * 12)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))

x, y, w, h = cell('igrishte', 768, 512); rs = np.random.RandomState(11); margin(x, y, w, h, rs)   # 113 × 75,3 м (терен + 4 м)
ppm = w / 113.0; pitch(x, y, ppm, x + 4 * ppm, y + (h - 68 * ppm) / 2, rs); lit(x, y, w, h, 1.05, G_POLE, (0.96, 1.0, 1.04))

x, y, w, h = cell('igrishte_pista', 960, 512); rs = np.random.RandomState(12); margin(x, y, w, h, rs)   # 183 × 97,6 м: писта 400 м (8 коридора) около терена
ppm = w / 183.0; cxp, cyp = x + w / 2, y + h / 2; Ro, Ri = 46.26 * ppm, 36.5 * ppm; St = 84.39 * ppm
dr.rounded_rectangle([cxp - St / 2 - Ro, cyp - Ro, cxp + St / 2 + Ro, cyp + Ro], radius=Ro, fill=(176, 74, 58))
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); m_ = (np.abs(a - np.array([176, 74, 58])).sum(2) < 3)
a[m_] += ((rs.rand(int(m_.sum())) - 0.5) * 14)[:, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for k in range(9): rk = Ri + 1.22 * k * ppm; dr.rounded_rectangle([cxp - St / 2 - rk, cyp - rk, cxp + St / 2 + rk, cyp + rk], radius=rk, outline=(236, 232, 226), width=1)
dr.rounded_rectangle([cxp - St / 2 - Ri, cyp - Ri, cxp + St / 2 + Ri, cyp + Ri], radius=Ri, fill=(64, 134, 56))
for sx in (-1, 1):   # сектори за скок/хвърляния в двата „D“ (по-тъмна писта, пясъчник)
    q = cxp + sx * (St / 2 + Ri * 0.55); dr.rectangle([q - 3 * ppm, cyp - 16 * ppm, q + 3 * ppm, cyp - 10 * ppm], fill=(214, 196, 150))
    dr.pieslice([cxp + sx * St / 2 - Ri * 0.9, cyp - Ri * 0.9, cxp + sx * St / 2 + Ri * 0.9, cyp + Ri * 0.9], (-20 if sx > 0 else 160), (20 if sx > 0 else 200), fill=(150, 70, 56))
f_ = F(int(4 * ppm)); dr.text((cxp - St / 2 + 4 * ppm, cyp + Ro - 4.6 * ppm), '1 2 3 4 5 6 7 8', font=f_, fill=(236, 232, 226), anchor='lm')
pitch(x, y, ppm, cxp - 52.5 * ppm, cyp - 34 * ppm, rs); lit(x, y, w, h, 1.0, G_POLE, (0.96, 1.0, 1.04))

# ================================================================== табло, прожектор, рекламни табла
x, y, w, h = cell('tablo', 256, 96)
dr.rectangle([x, y, x + w, y + h], fill=(28, 30, 34)); dr.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], fill=(10, 12, 16)); dn.rectangle([x, y, x + w, y + h], fill=(6, 6, 8))
for im_, kk in ((dr, 0.55), (dn, 1.0)):
    c1, c2, c3 = dk((255, 70, 60), kk), dk((90, 150, 255), kk), dk((255, 220, 120), kk)
    im_.text((x + 14, y + 26), 'ИСКРА', font=F(22), fill=c1, anchor='lm'); im_.text((x + w - 14, y + 26), 'СОКОЛ', font=F(22), fill=c2, anchor='rm')
    im_.text((x + w / 2, y + 64), '2 : 1', font=F(34), fill=c3, anchor='mm'); im_.text((x + 40, y + 68), "67'", font=F(20), fill=dk((240, 240, 240), kk), anchor='mm')
    im_.rectangle([x + w - 70, y + 58, x + w - 16, y + 78], fill=dk((40, 160, 70), kk))
x, y, w, h = cell('prozhektor', 128, 64)   # панел прожектори 8 × 4: денем — стъклени кръгове в сива рамка; нощем — ярко бяло (група „след мача“)
dr.rectangle([x, y, x + w, y + h], fill=(70, 74, 80)); dn.rectangle([x, y, x + w, y + h], fill=(40, 40, 36)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_POLE)
for i in range(8):
    for j in range(4):
        q0, q1 = x + 3 + i * 15.5, y + 3 + j * 15
        dr.ellipse([q0, q1, q0 + 12, q1 + 12], fill=(196, 206, 214), outline=(40, 42, 46)); dn.ellipse([q0, q1, q0 + 12, q1 + 12], fill=(255, 252, 236)); dn.ellipse([q0 - 1, q1 - 1, q0 + 13, q1 + 13], outline=(220, 214, 190))
x, y, w, h = cell('reklami', 512, 40)   # LED табла около терена (измислени марки)
ADS = [('ТЕМИДА', (30, 40, 90), (255, 214, 90)), ('БАЛКАН ЕНЕРДЖИ', (200, 40, 30), (255, 255, 255)), ('ИМПЕРИЯ', (20, 20, 22), (255, 180, 40)), ('ДУНАВ БИРА', (30, 120, 60), (255, 255, 255))]
for k, (t, bg_, fg) in enumerate(ADS):
    x0 = x + k * w // 4; dr.rectangle([x0, y, x0 + w // 4 - 1, y + h], fill=bg_); fo = fit(t, w // 4 - 6, 24, h)
    dr.text((x0 + w // 8, y + h / 2), t, font=fo, fill=fg, anchor='mm'); dn.rectangle([x0, y, x0 + w // 4 - 1, y + h], fill=add(bg_, 30)); dn.text((x0 + w // 8, y + h / 2), t, font=fo, fill=fg, anchor='mm')
dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_POLE)

# ================================================================== седалките: редове по 8 px (5 px седалка + 3 px стъпало), стълбища през 64 px
CLUBS = {'iskra': ((196, 30, 36), (244, 244, 240), 'ИСКРА'), 'sokol': ((28, 72, 164), (244, 244, 240), 'СОКОЛ'), 'dabrava': ((28, 128, 62), (246, 206, 40), 'ДЪБРАВА'),
         'zhalt': ((236, 192, 40), (28, 128, 62), None), 'gosti': ((240, 240, 236), (28, 72, 164), None)}
def seats(x, y, w, h, col, seed, mask=None, col2=None, crowd=0.12):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3), np.float32); a[:] = (150, 150, 146)   # бетонът на стъпалата
    for r in range(0, h, 8):
        for q in range(0, w, 6):
            c = np.array(col2 if (mask is not None and mask[min(h - 1, r + 2), min(w - 1, q + 2)]) else col, np.float32) * (0.9 + rs.rand() * 0.16)
            a[r:r + 5, q:q + 5] = c; a[r + 4, q:q + 5] *= 0.7
            if rs.rand() < crowd: a[r:r + 5, q + 1:q + 4] = np.array([(30, 30, 34), (220, 200, 170), (180, 40, 40), (40, 60, 140), (240, 240, 236)][rs.randint(5)])   # хора
        a[r + 5:r + 8] *= 0.78   # сянката на стъпалото
    for q in range(28, w, 64): a[:, q:q + 7] = 168; a[::4, q:q + 7] = 128   # стълбищата
    a += ((rs.rand(h, w) - 0.5) * 8)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for k, (nm, (c1, c2, t)) in enumerate(CLUBS.items()):
    x, y, w, h = cell('sed_' + nm, 256, 256); seats(x, y, w, h, c1, 100 + k); lit(x, y, w, h, 0.42, G_POLE)
    if t:   # надпис от седалките (буквите — във втория цвят)
        w = 384; m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m); fo = fit(t, w, 120, h * 0.7); dm.text((w / 2, h / 2), t, font=fo, fill=255, anchor='mm')
        dm.rectangle([0, 6, w, 30], fill=255); dm.rectangle([0, h - 30, w, h - 6], fill=255)   # ивиците отгоре и отдолу
        x, y, w, h = cell('sed_' + nm + '_n', 384, 256); seats(x, y, w, h, c1, 120 + k, np.asarray(m) > 128, c2, crowd=0.05); lit(x, y, w, h, 0.42, G_POLE)
    else:   # шахматно в двата цвята (секторите на гостите / пейките)
        w = 384; m = np.zeros((h, w), bool); m[:, :] = ((np.arange(w)[None, :] // 64 + np.arange(h)[:, None] // 64) % 2) == 1
        x, y, w, h = cell('sed_' + nm + '_n', 384, 256); seats(x, y, w, h, c1, 140 + k, m, c2, crowd=0.05); lit(x, y, w, h, 0.42, G_POLE)

# ================================================================== фасади, входове
newrow()
x, y, w, h = cell('fasada_beton', 256, 128); noise(x, y, w, h, (176, 172, 164), 12, 300)   # гърбът на трибуна: бетонни ребра, стълбищни кули с лампи
for q in range(0, w, 32): dr.rectangle([x + q, y, x + q + 5, y + h], fill=(150, 146, 140)); dr.rectangle([x + q + 5, y, x + q + 7, y + h], fill=(112, 110, 106))
for q in (64, 192):
    dr.rectangle([x + q - 14, y + 8, x + q + 14, y + h], fill=(132, 130, 126))
    for j in range(4): dr.line([(x + q - 14, y + 16 + j * 28), (x + q + 14, y + 30 + j * 28)], fill=(96, 96, 94), width=3); dn.ellipse([x + q - 3, y + 14 + j * 28, x + q + 3, y + 20 + j * 28], fill=(255, 226, 160))
x, y, w, h = cell('fasada_rebra', 256, 128)   # голямата купа: бели диагонални ребра над тъмно стъкло; нощем — топлите фоайета зад тях
a = np.zeros((h, w, 3), np.float32); a[:] = (60, 74, 88); a += np.linspace(26, -10, h)[:, None, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_FOY)
for f in range(1, 4): dr.line([(x, y + f * 32), (x + w, y + f * 32)], fill=(40, 48, 56), width=2)
ri = Image.new('RGB', (w, h)); ri.paste(img.crop((x, y, x + w, y + h))); rn = Image.new('RGB', (w, h), (150, 116, 70)); dri, drn = ImageDraw.Draw(ri), ImageDraw.Draw(rn)
for f in range(1, 4): drn.line([(0, f * 32), (w, f * 32)], fill=(60, 50, 40), width=3)
for q in range(-128, w + 128, 32):   # ребрата — в отделна картинка (да не излизат от клетката)
    for sg in (1, -1): dri.line([(q, 0), (q + sg * 64, h)], fill=(236, 236, 230), width=7); drn.line([(q, 0), (q + sg * 64, h)], fill=(36, 34, 32), width=7)
img.paste(ri, (x, y)); nig.paste(rn, (x, y))
x, y, w, h = cell('fasada_led', 256, 64)   # LED лентата: денем — тъмни панели; нощем — преливащо зелено-жълто-бяло (винаги)
noise(x, y, w, h, (42, 46, 52), 6, 310)
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(30, 32, 36), width=1)
a = np.zeros((h, w, 3), np.float32); t_ = np.linspace(0, 2 * math.pi, w)
a[..., 0] = 120 + 120 * np.sin(t_)[None, :]; a[..., 1] = 200 + 50 * np.sin(t_ + 1.2)[None, :]; a[..., 2] = 80 + 60 * np.sin(t_ + 2.6)[None, :]
a *= (0.75 + 0.25 * np.sin(np.linspace(0, math.pi, h)))[:, None, None]
for q in range(0, w, 8): a[:, q] *= 0.55
nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y)); fo = fit('ДЪБРАВА АРЕНА', w, 40, h)
dn.text((x + w / 2, y + h / 2), 'ДЪБРАВА АРЕНА', font=fo, fill=(255, 255, 255), anchor='mm'); dr.text((x + w / 2, y + h / 2), 'ДЪБРАВА АРЕНА', font=fo, fill=(120, 130, 140), anchor='mm')
x, y, w, h = cell('fasada_parter', 256, 96)   # партерът на купата: стъклени фоайета, колони
a = np.zeros((h, w, 3), np.float32); a[:] = (74, 92, 108); a += np.linspace(30, -12, h)[:, None, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
dn.rectangle([x, y, x + w, y + h], fill=(255, 214, 150)); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_FOY)
for q in range(0, w, 32): dr.rectangle([x + q, y, x + q + 5, y + h], fill=(220, 220, 214)); dn.rectangle([x + q, y, x + q + 5, y + h], fill=(40, 36, 30))
dr.rectangle([x, y, x + w, y + 8], fill=(220, 220, 214)); dn.rectangle([x, y, x + w, y + 8], fill=(60, 54, 44))
x, y, w, h = cell('vhod', 128, 96)   # вход: решетъчна врата, турникети, табела „ВХОД“; нощем свети (винаги)
noise(x, y, w, h, (170, 168, 162), 8, 320); dr.rectangle([x + 8, y + 30, x + w - 8, y + h], fill=(40, 44, 50)); dn.rectangle([x + 8, y + 30, x + w - 8, y + h], fill=(255, 222, 160))
for q in range(x + 12, x + w - 8, 8): dr.line([(q, y + 32), (q, y + h)], fill=(120, 126, 132), width=2); dn.line([(q, y + 32), (q, y + h)], fill=(70, 60, 50), width=2)
dr.rectangle([x + 10, y + 4, x + w - 10, y + 26], fill=(28, 72, 164)); dn.rectangle([x + 10, y + 4, x + w - 10, y + 26], fill=(80, 150, 255))
dr.text((x + w / 2, y + 15), 'ВХОД', font=F(16), fill=(255, 255, 255), anchor='mm'); dn.text((x + w / 2, y + 15), 'ВХОД', font=F(16), fill=(255, 255, 255), anchor='mm')
x, y, w, h = cell('klub', 256, 104)   # сградата под главната трибуна на малкия: 2 етажа офиси/съблекални
noise(x, y, w, h, (226, 220, 206), 8, 330); dr.rectangle([x, y + 48, x + w, y + 52], fill=(196, 30, 36))
for f in range(2):
    for i in range(8):
        q0, q1 = x + 8 + i * 31, y + 10 + f * 50
        dr.rectangle([q0, q1, q0 + 20, q1 + 28], fill=(70, 92, 110)); dn.rectangle([q0, q1, q0 + 20, q1 + 28], fill=(255, 216, 150) if (i * 3 + f) % 5 < 3 else (20, 20, 22))
dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_FOY)
x, y, w, h = cell('n_iskra', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=(196, 30, 36)); fo = fit('СТАДИОН „ИСКРА“', w, 30, h)
dr.text((x + w / 2, y + h / 2), 'СТАДИОН „ИСКРА“', font=fo, fill=(255, 255, 255), anchor='mm'); dn.rectangle([x, y, x + w, y + h], fill=(220, 40, 40)); dn.text((x + w / 2, y + h / 2), 'СТАДИОН „ИСКРА“', font=fo, fill=(255, 255, 255), anchor='mm')
x, y, w, h = cell('n_sokol', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=(28, 72, 164)); fo = fit('НАЦИОНАЛЕН СТАДИОН „СОКОЛ“', w, 30, h)
dr.text((x + w / 2, y + h / 2), 'НАЦИОНАЛЕН СТАДИОН „СОКОЛ“', font=fo, fill=(255, 255, 255), anchor='mm'); dn.rectangle([x, y, x + w, y + h], fill=(50, 110, 240)); dn.text((x + w / 2, y + h / 2), 'НАЦИОНАЛЕН СТАДИОН „СОКОЛ“', font=fo, fill=(255, 255, 255), anchor='mm')

# ================================================================== покриви, ферми, мачти
newrow()
x, y, w, h = cell('krov_membrana', 256, 256); noise(x, y, w, h, (236, 236, 230), 6, 400)   # бяла мембрана на панели (отгоре)
for q in range(0, w, 32): dr.line([(x + q, y), (x + q, y + h)], fill=(206, 206, 200), width=2)
for q in range(0, h, 64): dr.line([(x, y + q), (x + w, y + q)], fill=(214, 214, 208), width=1)
x, y, w, h = cell('krov_dolu', 256, 128); noise(x, y, w, h, (120, 124, 130), 8, 410)   # долната страна: ферми + светлинни ленти (нощем)
for q in range(0, w, 32):
    dr.line([(x + q, y), (x + q, y + h)], fill=(220, 222, 226), width=3)
    for j in range(0, h, 32): dr.line([(x + q, y + j), (x + q + 32, y + j + 32)], fill=(190, 192, 196), width=2); dr.line([(x + q + 32, y + j), (x + q, y + j + 32)], fill=(190, 192, 196), width=2)
for j in (20, 100): dr.rectangle([x, y + j, x + w, y + j + 4], fill=(236, 236, 230)); dn.rectangle([x, y + j, x + w, y + j + 4], fill=(255, 246, 220))
dg.rectangle([x, y, x + w - 1, y + h - 1], fill=G_POLE)
x, y, w, h = cell('krov_lamarina', 128, 128); noise(x, y, w, h, (176, 184, 192), 6, 420)   # трапецовидна ламарина
for q in range(0, w, 8): dr.line([(x + q, y), (x + q, y + h)], fill=(140, 148, 156), width=2); dr.line([(x + q + 3, y), (x + q + 3, y + h)], fill=(206, 212, 218), width=1)
x, y, w, h = cell('ferma', 128, 64)   # решетъчна ферма (бяла стомана) на тъмен фон
dr.rectangle([x, y, x + w, y + h], fill=(64, 66, 70)); dr.rectangle([x, y, x + w, y + 5], fill=(236, 236, 232)); dr.rectangle([x, y + h - 5, x + w, y + h], fill=(236, 236, 232))
for q in range(0, w, 32): dr.line([(x + q, y + h), (x + q + 16, y)], fill=(226, 226, 222), width=4); dr.line([(x + q + 16, y), (x + q + 32, y + h)], fill=(226, 226, 222), width=4)
x, y, w, h = cell('machta', 64, 128)   # решетъчна мачта
dr.rectangle([x, y, x + w, y + h], fill=(96, 100, 106)); dr.rectangle([x, y, x + 5, y + h], fill=(200, 204, 208)); dr.rectangle([x + w - 5, y, x + w, y + h], fill=(200, 204, 208))
for j in range(0, h, 16): dr.line([(x, y + j), (x + w, y + j + 16)], fill=(186, 190, 196), width=3); dr.line([(x + w, y + j), (x, y + j + 16)], fill=(186, 190, 196), width=3)

# ================================================================== терен около стадиона и материали
x, y, w, h = cell('trava', 128, 128); noise(x, y, w, h, (86, 132, 66), 18, 500)
x, y, w, h = cell('plochki', 128, 128); noise(x, y, w, h, (196, 190, 178), 10, 510)   # площад: плочки 2 × 2 м с ивици
for q in range(0, w, 16): dr.line([(x + q, y), (x + q, y + h)], fill=(168, 162, 152), width=1); dr.line([(x, y + q), (x + w, y + q)], fill=(168, 162, 152), width=1)
for q in (40, 104): dr.rectangle([x + q, y, x + q + 6, y + h], fill=(150, 108, 90))
x, y, w, h = cell('asfalt', 128, 128); noise(x, y, w, h, (70, 72, 76), 12, 520)
for n_, c in (('beton', (184, 180, 172)), ('beton_tamen', (120, 118, 114)), ('metal_tamen', (44, 46, 50)), ('metal_svetal', (186, 190, 196)), ('bql', (240, 240, 236)),
              ('cherven', (196, 30, 36)), ('sin', (28, 72, 164)), ('zelen', (28, 128, 62)), ('zhalt', (246, 206, 40)), ('staklo', (70, 96, 120)), ('pista_cherv', (176, 74, 58))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 8, 530 + len(n_))
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (246, 248, 255))):   # светещи ленти/лампи (винаги)
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)

# нощем стените — слабо (тъмно копие на дневния цвят ~10 %, винаги)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.10).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
