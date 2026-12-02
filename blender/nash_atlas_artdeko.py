# Атлас 2048² за НАШИТЕ АРТ ДЕКО сгради (Ню Йорк) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3: един атлас + нощна карта → 1 материал.
# Имената/надписите — измислени. Детайлът е в текстурата: пиластри, шеврони, зигзаг, фризове, слънчеви лъчи на короните.
# Фасаден модул = 4 оси × 6 етажа = 12 × 24 м (клетка 248 × 480 px, ~20 px/м); плочките се повтарят без шев (половин пиластър на ръба).
# Облици: kamak (варовик + тъмни метални парапети), tuhla_k (кафява тухла), tuhla_c (червена тухла), krem (светъл пясъчник + позеленяла мед).
# Нощем: случайно светнали прозорци; короните — „прожектори отдолу“ (градиент отдолу нагоре); шпилът — светещ връх.
# МАСКИ (2.12, за шейдъра в играта):
#   * нощната карта е RGBA: alpha = „група за гасене“ 0–1 на всеки светнат прозорец (по етажи ± шум); 1,0 (255) = винаги свети
#     (корони, лоби, неон, шпил, авиационни). Шейдърът: прозорецът свети, докато alpha > праг(час) — така късно вечер гаснат етаж по етаж.
#   * atlas_artdeko_maska.webp: R = стъкло (1 → отражение на небето/env map), G = метал (стомана/бронз/мед → metalness), B = неон.
#   python3 nash_atlas_artdeko.py <atlas.png> <nosht.png> <atlas.json> [<папка за webp>]
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]; WEBP = sys.argv[4] if len(sys.argv) > 4 else None
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 116, 108)); nig = Image.new('RGB', (S, S), (0, 0, 0))
grp = Image.new('L', (S, S), 255); msk = Image.new('RGB', (S, S), (0, 0, 0))   # група за гасене (alpha на нощната), маска стъкло/метал/неон
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def F(sz): return ImageFont.truetype(FB, sz)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def put(name, day, night, g=None, glass=None, metal=0, neon=0):   # готова клетка → в атласа (+ група за гасене, маска)
    x, y, w, h = cell(name, *day.size); img.paste(day, (x, y)); nig.paste(night, (x, y))
    if g is not None: grp.paste(g, (x, y))
    m = Image.merge('RGB', (glass if glass is not None else Image.new('L', day.size, 0), Image.new('L', day.size, metal), Image.new('L', day.size, neon))); msk.paste(m, (x, y))
def canvas(w, h, col, amp=0, seed=0):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col
    if amp: a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8')), Image.new('RGB', (w, h), (0, 0, 0))
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def bricks(d, w, h, mortar, step=6):   # тухлена зидария (редове + фуги на смяна)
    for r in range(0, h, step):
        d.line([(0, r), (w, r)], fill=mortar, width=1)
        for j in range(-1, w // 12 + 1): xx = j * 12 + (6 if (r // step) % 2 else 0); d.line([(xx, r), (xx, r + step)], fill=mortar, width=1)
def uplight(night, day, col, k0=0.95, k1=0.18, gam=1.3):   # прожектори отдолу: дневният цвят × топла светлина, ярко долу → слабо горе
    w, h = day.size; d = np.asarray(day).astype(np.float32) / 255.0
    t =(k1 + (k0 - k1) * np.linspace(0, 1, h) ** gam)[:, None, None]   # ред 0 = горе → слабо; последният = долу → ярко
    a = d * np.array(col, np.float32)[None, None, :] * t * 1.25
    return Image.fromarray(np.clip(np.maximum(a, np.asarray(night).astype(np.float32)), 0, 255).astype('uint8'))

ST = {   # wall, pier, spandrel, ornament, sill, brick?
    'kamak':   dict(wall=(204, 196, 176), pier=(226, 219, 199), spand=(56, 54, 52), orn=(150, 126, 78), sill=(232, 226, 212), brick=False),
    'tuhla_k': dict(wall=(122, 80, 58), pier=(136, 90, 66), spand=(44, 42, 40), orn=(176, 150, 100), sill=(206, 196, 176), brick=True),
    'tuhla_c': dict(wall=(134, 54, 40), pier=(144, 60, 44), spand=(134, 54, 40), orn=(214, 204, 186), sill=(214, 204, 186), brick=True),
    'krem':    dict(wall=(222, 204, 164), pier=(236, 222, 190), spand=(58, 104, 90), orn=(132, 184, 160), sill=(242, 234, 214), brick=False)}
GLASS = (54, 68, 82)
LIT = [((255, 212, 142), 0.58), ((226, 234, 255), 0.27), ((176, 140, 92), 0.15)]
def litcol(rs):
    r = rs.rand(); acc = 0
    for c, p in LIT:
        acc += p
        if r < acc: return c
    return LIT[0][0]

# ---------- 1) фасадни модули 248 × 480 (4 оси × 6 етажа), по два варианта (различни светнали прозорци)
BW, FH = 62, 80
def facade(st, seed, pfill=0.42):
    s = ST[st]; w, h = BW * 4, FH * 6; day, night = canvas(w, h, s['wall'], 14, seed); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night); rs = np.random.RandomState(seed + 99)
    g = Image.new('L', (w, h), 255); dg = ImageDraw.Draw(g); gl = Image.new('L', (w, h), 0); dgl = ImageDraw.Draw(gl)
    if s['brick']: bricks(d, w, h, sh(s['wall'], 1.25))
    red = st == 'tuhla_c'
    for f in range(6):
        y = f * FH; mode = rs.rand(); pf = 0.06 if mode < 0.18 else 0.85 if mode > 0.8 else pfill   # тъмни / пълни / обикновени етажи
        gf = 30 + rs.rand() * 200   # етажът гасне заедно (± шум по прозорци)
        for i in range(4):
            x0 = i * BW + 10; x1 = (i + 1) * BW - 10
            if red:   # червена тухла: прозорци с каменен праг и преклад, ромбов орнамент под тях
                wy0, wy1 = y + 14, y + 58
                d.rectangle([x0 - 2, wy0 - 6, x1 + 2, wy0 - 1], fill=s['sill']); d.rectangle([x0 - 3, wy1 + 1, x1 + 3, wy1 + 5], fill=s['sill'])
                for k in range(3): cxk = x0 + 8 + k * 14; d.polygon([(cxk, wy1 + 9), (cxk + 4, wy1 + 14), (cxk, wy1 + 19), (cxk - 4, wy1 + 14)], fill=sh(s['wall'], 0.72))
            else:
                wy0, wy1 = y + 8, y + 54
                d.rectangle([x0, wy1, x1, y + FH - 2], fill=s['spand'])   # тъмният метален парапет между прозорците
                if st in ('kamak', 'krem'):   # шеврони
                    for k in range(-1, 5):
                        px = x0 + k * 10; d.line([(px, wy1 + 20), (px + 5, wy1 + 6), (px + 10, wy1 + 20)], fill=s['orn'], width=2)
                else:   # зигзаг
                    pts = [(x0 + k * 6, wy1 + (6 if k % 2 else 18)) for k in range((x1 - x0) // 6 + 1)]; d.line(pts, fill=s['orn'], width=2)
                d.line([(x0, wy1), (x1, wy1)], fill=sh(s['spand'], 1.6), width=1)
            d.rectangle([x0, wy0, x1, wy1], fill=GLASS); dgl.rectangle([x0, wy0, x1, wy1], fill=255); d.line([(x0 + 4, wy0 + 6), (x0 + 16, wy0 + 30)], fill=sh(GLASS, 1.45), width=3)   # отблясък
            mx = (x0 + x1) // 2; ty = wy0 + (wy1 - wy0) // 3
            d.line([(mx, wy0), (mx, wy1)], fill=sh(s['spand'], 1.2) if not red else (230, 226, 216), width=2); d.line([(x0, ty), (x1, ty)], fill=sh(s['spand'], 1.2) if not red else (230, 226, 216), width=2)
            if rs.rand() < pf:
                c = litcol(rs); half = rs.rand() < 0.25; dg.rectangle([x0, wy0, x1, wy1], fill=int(np.clip(gf + (rs.rand() - 0.5) * 60, 8, 250)))
                if rs.rand() < 0.3: c = sh(c, 0.55 + rs.rand() * 0.3)   # по-слаби (нощна лампа, телевизор)
                n.rectangle([x0, wy0 + ((wy1 - wy0) // 2 if half else 0), x1, wy1], fill=c); n.rectangle([x0 + 3, wy0 + 2, x1 - 3, wy0 + 5], fill=sh(c, 1.15))
                n.line([(mx, wy0), (mx, wy1)], fill=(0, 0, 0), width=2); n.line([(x0, ty), (x1, ty)], fill=(0, 0, 0), width=2)
    for i in range(5):   # пиластрите (вертикалните ребра) — на границите на осите; на ръба — половин (без шев при повторение)
        px = i * BW; d.rectangle([px - 7, 0, px + 7, h], fill=s['pier']); d.line([(px - 7, 0), (px - 7, h)], fill=sh(s['pier'], 1.1), width=2); d.line([(px + 6, 0), (px + 6, h)], fill=sh(s['pier'], 0.8), width=2)
        if s['brick'] and not red: [d.line([(px - 7, r), (px + 7, r)], fill=sh(s['pier'], 1.2), width=1) for r in range(0, h, 6)]
        dgl.rectangle([px - 7, 0, px + 7, h], fill=0)
    return day, night, g, gl
for st in ST:
    for v, sd in (('a', 11), ('b', 23)): dd, nn, gg, gls = facade(st, sd + len(st) * 7); put(f'fas_{st}_{v}', dd, nn, gg, gls)
# ---------- 2) LOD1: 3 × 3 модула (36 × 72 м) в една клетка, a/b на смяна
for st in ST:
    x, y, w, h = cell(f'lod_{st}', BW * 4, FH * 6); tw, th = w // 3, h // 3
    for im in (img, nig, grp, msk):
        A = im.crop(tuple(rects[f'fas_{st}_a'][:2] + [rects[f'fas_{st}_a'][0] + w, rects[f'fas_{st}_a'][1] + h])).resize((tw, th), Image.LANCZOS)
        B = im.crop(tuple(rects[f'fas_{st}_b'][:2] + [rects[f'fas_{st}_b'][0] + w, rects[f'fas_{st}_b'][1] + h])).resize((tw, th), Image.LANCZOS)
        for r in range(3):
            for c in range(3): im.paste(A if (r + c) % 2 == 0 else B, (x + c * tw, y + r * th))
        if 3 * tw < w: im.paste(im.crop((x + 3 * tw - 1, y, x + 3 * tw, y + h)).resize((w - 3 * tw, h)), (x + 3 * tw, y))
        if 3 * th < h: im.paste(im.crop((x, y + 3 * th - 1, x + w, y + 3 * th)).resize((w, h - 3 * th)), (x, y + 3 * th))
# ---------- 3) партер (2 етажа, 12 × 9 м): гранитен цокъл, високи витрини с каменни рамки, фриз с шеврони отгоре
def baza(st, seed):
    s = ST[st]; w, h = BW * 4, 180; day, night = canvas(w, h, s['wall'], 12, seed); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night); rs = np.random.RandomState(seed)
    if s['brick']: bricks(d, w, h, sh(s['wall'], 1.25))
    d.rectangle([0, h - 14, w, h], fill=(58, 56, 58)); d.rectangle([0, 0, w, 34], fill=s['pier'] if st != 'tuhla_c' else s['sill'])
    for k in range(-1, w // 14 + 2): px = k * 14; d.line([(px, 28), (px + 7, 8), (px + 14, 28)], fill=s['orn'] if st != 'tuhla_c' else (150, 66, 50), width=3)   # шеврони
    d.line([(0, 34), (w, 34)], fill=sh(s['pier'], 0.7), width=3)
    for i in range(2):
        x0 = i * 124 + 12; x1 = x0 + 100; d.rectangle([x0 - 6, 42, x1 + 6, h - 14], fill=s['sill'])
        d.rectangle([x0, 48, x1, h - 16], fill=GLASS); d.rectangle([x0, 48, x1, 76], fill=sh(GLASS, 1.2))
        for k in range(1, 4): d.line([(x0 + k * 25, 48), (x0 + k * 25, 76)], fill=(160, 140, 90), width=2)   # бронзовият надпрозоречник
        d.line([(x0, 77), (x1, 77)], fill=(160, 140, 90), width=3)
        c = [(255, 220, 160), (255, 236, 200), (240, 200, 150)][(i + seed) % 3]
        n.rectangle([x0, 80, x1, h - 16], fill=c); n.rectangle([x0, 48, x1, 76], fill=sh(c, 0.6))
        for k in range(5): px = x0 + 6 + k * 19; hh = 30 + int(rs.rand() * 40); d.rectangle([px, h - 16 - hh, px + 10, h - 16], fill=sh(c, 0.45)); n.rectangle([px, h - 16 - hh, px + 10, h - 16], fill=sh(c, 0.55))   # стоки/хора
    for i in range(3): px = i * 124; d.rectangle([px - 5, 34, px + 5, h - 14], fill=s['pier'])
    gl = Image.new('L', (w, h), 0); [ImageDraw.Draw(gl).rectangle([i * 124 + 12, 48, i * 124 + 112, h - 16], fill=255) for i in range(2)]
    return day, night, None, gl
for st in ST: put(f'baza_{st}', *baza(st, len(st) * 3))
# ---------- 4) порталите (12 × 12 м): стъпаловиден свод, врати, висок надпрозоречник със слънчеви лъчи
def portal(st):
    s = ST[st]; w, h = BW * 4, 240; day, night = canvas(w, h, s['wall'], 12, 5); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night)
    if s['brick']: bricks(d, w, h, sh(s['wall'], 1.25))
    fr = s['pier'] if st != 'tuhla_c' else s['sill']
    for k in range(5):   # стъпаловидните рамки (вдлъбнат портал)
        ins = 14 + k * 9; top = 22 + k * 12; c = sh(fr, 1.0 - k * 0.08)
        d.polygon([(ins, h), (ins, top + 24), (ins + 22, top + 24), (ins + 22, top), (w - ins - 22, top), (w - ins - 22, top + 24), (w - ins, top + 24), (w - ins, h)], fill=c)
    ix0, ix1, iy = 14 + 5 * 9, w - 14 - 5 * 9, 22 + 5 * 12
    d.rectangle([ix0, iy + 24, ix1, h], fill=(40, 38, 36)); cxp = (ix0 + ix1) // 2
    d.rectangle([ix0 + 4, iy + 28, ix1 - 4, h - 92], fill=sh(GLASS, 1.15))   # надпрозоречникът
    for k in range(-6, 7): d.line([(cxp, h - 92), (cxp + k * 14, iy + 28)], fill=(176, 150, 92), width=2)   # лъчите
    d.ellipse([cxp - 18, h - 110, cxp + 18, h - 74], outline=(190, 164, 100), width=4)
    d.rectangle([ix0 + 4, h - 88, ix1 - 4, h - 2], fill=(150, 126, 76))   # бронзовите врати
    for k in range(3): x0 = ix0 + 8 + k * ((ix1 - ix0 - 16) // 3); d.rectangle([x0, h - 82, x0 + (ix1 - ix0 - 16) // 3 - 6, h - 4], fill=sh(GLASS, 1.0))
    n.rectangle([ix0 + 4, iy + 28, ix1 - 4, h - 2], fill=(255, 220, 160))
    for k in range(-6, 7): n.line([(cxp, h - 92), (cxp + k * 14, iy + 28)], fill=(150, 110, 60), width=2)
    n.rectangle([ix0 + 4, h - 88, ix1 - 4, h - 82], fill=(90, 70, 40))
    for k in range(3): x0 = ix0 + 8 + k * ((ix1 - ix0 - 16) // 3); n.rectangle([x0, h - 82, x0 + (ix1 - ix0 - 16) // 3 - 6, h - 4], fill=(255, 236, 196))
    return day, uplight(night, day, (255, 230, 190), 0.75, 0.1)
for st in ('kamak', 'tuhla_k', 'tuhla_c', 'krem'): put(f'portal_{st}', *portal(st))
# ---------- 5) короните: дъги със слънчеви лъчи (центърът на дъгата — в средата на квадрата; плочата е W × W, дъгата е горе)
def luchi(metal, frame, seed):
    w = h = 248; day, night = canvas(w, h, metal, 10, seed); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night); c = (w // 2, h // 2)
    for r, nw in ((122, 9), (92, 7), (62, 5)):   # три пръстена с триъгълни „лъчеви“ прозорци
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], 180, 360, fill=frame, width=5)
        r1, r0 = r - 8, r - 28
        for k in range(nw):
            a0 = math.pi + (k + 0.15) / nw * math.pi; a1 = math.pi + (k + 0.85) / nw * math.pi; am = (a0 + a1) / 2
            tri = [(c[0] + r1 * math.cos(a0), c[1] + r1 * math.sin(a0)), (c[0] + r1 * math.cos(a1), c[1] + r1 * math.sin(a1)), (c[0] + r0 * math.cos(am), c[1] + r0 * math.sin(am))]
            d.polygon(tri, fill=(34, 40, 50)); n.polygon(tri, fill=(255, 248, 228))
    for k in range(-4, 5):   # правоъгълната част: тесни вертикални прозорци
        px = c[0] + k * 24; d.rectangle([px - 4, c[1] + 12, px + 4, h - 10], fill=(34, 40, 50)); n.rectangle([px - 4, c[1] + 12, px + 4, h - 10], fill=(255, 236, 200))
    d.rectangle([0, c[1], w, c[1] + 5], fill=frame)
    return day, uplight(night, day, (255, 244, 224), 1.0, 0.25, 1.0)
put('luchi_st', *luchi((186, 192, 200), (226, 230, 236), 1), metal=230); put('luchi_med', *luchi((92, 150, 128), (180, 150, 90), 2), metal=120)
def kruna(st):   # каменна/тухлена стена на короната: канелюри (вертикални ребра), тесни прорези; нощем — осветена отдолу
    s = ST[st]; w, h = BW * 4, 240; base = s['pier'] if st != 'tuhla_c' else s['wall']; day, night = canvas(w, h, base, 10, 7); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night)
    if s['brick']: bricks(d, w, h, sh(base, 1.2))
    for k in range(0, w, 16): d.line([(k + 3, 0), (k + 3, h)], fill=sh(base, 1.12), width=3); d.line([(k + 7, 0), (k + 7, h)], fill=sh(base, 0.8), width=2)
    for k in range(3): px = 62 * (k + 1); d.rectangle([px - 4, 40, px + 4, 200], fill=(40, 44, 50)); n.rectangle([px - 4, 40, px + 4, 200], fill=(255, 226, 170))
    d.rectangle([0, 0, w, 14], fill=s['sill']); d.rectangle([0, h - 18, w, h], fill=s['orn'] if st != 'tuhla_c' else s['sill'])
    for k in range(-1, w // 12 + 1): px = k * 12; d.line([(px, h - 4), (px + 6, h - 15), (px + 12, h - 4)], fill=sh(base, 0.6), width=2)
    return day, uplight(night, day, (255, 236, 200) if not s['brick'] else (255, 214, 170), 1.0, 0.14)
for st in ST: put(f'kr_{st}', *kruna(st))
# ---------- 6) шпил, мед, пиластри, обикновени повърхности, покрив, фризове
w, h = 64, 256; a = np.zeros((h, w, 3)); xs = np.linspace(-1, 1, w); a[:] = (150 + 80 * np.cos(xs * 1.4))[None, :, None] * np.array([1.0, 1.02, 1.06])[None, None, :]
day = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(day); [d.line([(0, k), (w, k)], fill=(110, 114, 120), width=2) for k in range(16, h, 32)]
night = uplight(Image.new('RGB', (w, h)), day, (220, 230, 255), 0.8, 0.15); n = ImageDraw.Draw(night); n.rectangle([0, 0, w, 26], fill=(255, 250, 240))
put('shpil', day, night, metal=240)
day, night = canvas(128, 256, (92, 148, 126), 26, 31); d = ImageDraw.Draw(day); [d.line([(k, 0), (k, 256)], fill=(70, 116, 98), width=3) for k in range(0, 128, 16)]; [d.line([(0, k), (128, k)], fill=(110, 166, 144), width=1) for k in range(0, 256, 32)]
put('med', day, uplight(night, day, (230, 255, 240), 0.85, 0.12), metal=110)
for st in ST:
    s = ST[st]; day, night = canvas(64, 256, s['pier'], 10, 41 + len(st)); d = ImageDraw.Draw(day)
    if s['brick'] and st != 'tuhla_c': bricks(d, 64, 256, sh(s['pier'], 1.2))
    for k in (8, 24, 40, 56): d.line([(k, 0), (k, 256)], fill=sh(s['pier'], 0.8), width=3); d.line([(k + 3, 0), (k + 3, 256)], fill=sh(s['pier'], 1.12), width=2)
    put(f'pil_{st}', day, night)
    day, night = canvas(64, 64, s['pier'] if st != 'tuhla_c' else s['wall'], 10, 51 + len(st))
    if s['brick']: bricks(ImageDraw.Draw(day), 64, 64, sh(s['wall'], 1.25))
    put(f'gl_{st}', day, night)
put('gl_stoman', *canvas(64, 64, (176, 182, 190), 8, 61), metal=230); put('tamen', *canvas(32, 32, (40, 42, 46), 4, 62))
day, night = canvas(128, 128, (96, 94, 92), 22, 63); d = ImageDraw.Draw(day); [d.rectangle([12 + k * 40, 20 + (k % 2) * 50, 30 + k * 40, 38 + (k % 2) * 50], fill=(140, 140, 138)) for k in range(3)]; put('pokriv', day, night)   # покривът с техниката
day, night = canvas(128, 128, (176, 168, 152), 10, 64); d = ImageDraw.Draw(day); [d.line([(0, k), (128, k)], fill=(150, 142, 128), width=2) for k in range(0, 128, 21)]; [d.line([(k, 0), (k, 128)], fill=(150, 142, 128), width=2) for k in range(0, 128, 21)]; put('terasa', day, night)   # каменни плочи на отстъпите
for nm, (bg, fg) in {'friz_shev': ((52, 50, 48), (196, 168, 104)), 'friz_zig': ((214, 204, 186), (120, 52, 40)), 'friz_med': ((70, 118, 102), (214, 196, 140))}.items():
    day, night = canvas(BW * 4, 24, bg, 6, 70 + len(nm)); d = ImageDraw.Draw(day)
    if nm == 'friz_zig': d.line([(k * 8, 4 if k % 2 else 20) for k in range(BW * 4 // 8 + 2)], fill=fg, width=3)
    else: [d.line([(k * 16, 20), (k * 16 + 8, 4), (k * 16 + 16, 20)], fill=fg, width=3) for k in range(BW * 4 // 16 + 1)]
    d.line([(0, 1), (BW * 4, 1)], fill=sh(fg, 0.9), width=2); d.line([(0, 22), (BW * 4, 22)], fill=sh(fg, 0.9), width=2)
    put(nm, day, uplight(night, day, (255, 232, 190), 0.55, 0.12))
IMENA = {'avrora': 'AVRORA BUILDING', 'merkur': 'MERKUR TRUST', 'orfey': 'ORFEY TOWER', 'halkion': 'HALKION', 'lumen': 'LUMEN HALL', 'kalvert': 'KALVERT & CO', 'vesta': 'VESTA ARMS', 'sorel': 'SOREL HOUSE'}   # измислени
for k, t in IMENA.items():
    day, night = canvas(BW * 4, 28, (46, 40, 32), 4, 80); d = ImageDraw.Draw(day); n = ImageDraw.Draw(night); sz = 22
    while sz > 10 and F(sz).getlength(t) > BW * 4 * 0.9: sz -= 1
    d.text((BW * 2, 14), t, font=F(sz), fill=(222, 190, 112), anchor='mm'); n.text((BW * 2, 14), t, font=F(sz), fill=(255, 226, 150), anchor='mm')
    d.rectangle([0, 0, BW * 4 - 1, 27], outline=(176, 146, 84), width=2); put(f'ime_{k}', day, night)
# ---------- неонови ленти по ръбовете на стъпалата и авиационните светлини (малки обекти avia_* — играта ги кара да мигат)
for nm, (dc, nc) in {'neon_zl': ((176, 146, 84), (255, 206, 96)), 'neon_sin': ((120, 150, 160), (110, 236, 255)), 'neon_roz': ((170, 120, 130), (255, 110, 170))}.items():
    day, night = canvas(64, 16, dc, 6, 90); ImageDraw.Draw(night).rectangle([0, 0, 63, 15], fill=nc); ImageDraw.Draw(night).rectangle([0, 6, 63, 9], fill=(255, 250, 235)); put(nm, day, night, metal=160, neon=255)
day, night = canvas(16, 16, (170, 30, 26), 4, 91); ImageDraw.Draw(night).rectangle([0, 0, 15, 15], fill=(255, 36, 24)); put('avia', day, night, neon=255)
# ---------- нощем стените се виждат слабо (както при офисите, 2.12): тъмно копие на дневния цвят ~12 %
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.12).astype('uint8')))
for n_, (x, y, w, h) in rects.items():   # ръбовете (PAD) — повторение на крайните пиксели, за да няма шев при mip-map
    for im in (img, nig, grp, msk):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nigA = nig.convert('RGBA'); nigA.putalpha(grp)
img.save(OUT); nigA.save(NIGHT); msk.save(OUT.replace('.png', '_maska.png')); json.dump({'size': S, 'rects': rects, 'maski': {'nosht_alpha': 'група за гасене 0–1 (1 = винаги)', 'maska_R': 'стъкло', 'maska_G': 'метал', 'maska_B': 'неон'}}, open(JS, 'w'), ensure_ascii=False)
if WEBP:
    os.makedirs(WEBP, exist_ok=True); img.save(os.path.join(WEBP, 'atlas_artdeko.webp'), quality=90, method=6); nigA.save(os.path.join(WEBP, 'atlas_artdeko_nosht.webp'), quality=92, method=6, exact=True)
    msk.save(os.path.join(WEBP, 'atlas_artdeko_maska.webp'), lossless=True, method=6)
print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
