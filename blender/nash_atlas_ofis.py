# Атлас 2048² №3 за НАШИТЕ офис сгради (4–6 етажа) и търговски центрове (по ~/Documents/Games/shared/3D_STANDART.md, т. 3).
# Марките и имената — измислени. Нощем светят пикселите от нощната карта (прозорци, входове, надписи, витрини).
# Фасадите са модули „една ос × един етаж“ (3 × 3,4 м) — четири облика: оси с колони, ленти, стъклена стена, камък/тухла.
#   python3 nash_atlas_ofis.py <atlas.png> <nosht.png> <atlas.json>
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (110, 110, 112)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def pad_edges(x, y, w, h):
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def ctext(d, x, y, t, f, fill): d.text((x, y), t, font=f, fill=fill, anchor='mm')
def fit(t, w, sz, f=FB):   # шрифтът — да се побере в широчината
    while sz > 10 and F(sz, f).getlength(t) > w * 0.9: sz -= 1
    return F(sz, f)
WHITE = (244, 244, 240)
def copy(src, x, y, w, h):
    sx, sy, sw, sh = rects[src]
    for im in (img, nig): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((w, h)), (x, y))
def interior(px, py, pw, ph, col, seed, lit):   # през стъклото: таван с лампи, бюра/хора — за да не е празно синьо
    rs = np.random.RandomState(seed)
    if lit:
        dn.rectangle([px, py, px + pw, py + ph], fill=col)
        for j in range(px + 6, px + pw - 10, 22): dn.rectangle([j, py + 3, j + 12, py + 7], fill=(255, 255, 250))   # лампите на тавана
        for j in range(px + 4, px + pw - 12, 16):   # бюрата/столовете — по-тъмни
            if rs.rand() < 0.6: dn.rectangle([j, py + ph - 30 - rs.randint(6), j + 10, py + ph - 6], fill=tuple(int(c * 0.55) for c in col))

# ---------- общи
x, y, w, h = cell('pokriv', 128, 128); noise(x, y, w, h, (92, 92, 94), 22, 3)
x, y, w, h = cell('beton', 128, 128); noise(x, y, w, h, (150, 150, 146), 14, 4); dr.line([(x, y + 1), (x + w, y + 1)], fill=(118, 118, 114), width=2); dr.line([(x + 1, y), (x + 1, y + h)], fill=(118, 118, 114), width=2)
x, y, w, h = cell('plochki', 128, 128); noise(x, y, w, h, (176, 168, 156), 10, 14); [dr.line([(x, y + k), (x + w, y + k)], fill=(146, 140, 130), width=2) for k in range(0, h, 32)]; [dr.line([(x + k, y), (x + k, y + h)], fill=(146, 140, 130), width=2) for k in range(0, w, 32)]   # площадът пред входа
x, y, w, h = cell('asfalt', 128, 128); noise(x, y, w, h, (62, 62, 64), 16, 5)
x, y, w, h = cell('liniq', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(236, 236, 230))
x, y, w, h = cell('trava', 128, 128); noise(x, y, w, h, (74, 118, 58), 30, 6)
x, y, w, h = cell('hrast', 128, 128); noise(x, y, w, h, (52, 96, 44), 40, 7)
x, y, w, h = cell('metal', 32, 32); noise(x, y, w, h, (170, 174, 180), 8, 8)
x, y, w, h = cell('tamen', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(40, 42, 46))
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 9); dr.ellipse([x + 12, y + 12, x + 52, y + 52], outline=(90, 90, 92), width=4)
x, y, w, h = cell('solar', 128, 64); dr.rectangle([x, y, x + w, y + h], fill=(28, 40, 76)); [dr.line([(x + k, y), (x + k, y + h)], fill=(150, 160, 180), width=1) for k in range(0, w, 16)]; [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 160, 180), width=1) for k in range(0, h, 16)]
x, y, w, h = cell('velo', 64, 32); dr.rectangle([x, y, x + w, y + h], fill=(60, 62, 66)); [dr.ellipse([x + 4 + j * 20, y + 4, x + 22 + j * 20, y + 28], outline=(30, 30, 30), width=3) for j in range(3)]
x, y, w, h = cell('of_slyap', 128, 256); noise(x, y, w, h, (200, 200, 196), 8, 13)   # глухата стена (стълбището)
x, y, w, h = cell('lampa', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(240, 236, 220)); dn.rectangle([x, y, x + w, y + h], fill=(255, 240, 200))
# ---------- облик „оси“ (еталонът): прозоречна ос с рамка и парапетна ивица — три вида за нощта
for k, (lit, col) in {'of_proz_a': (False, None), 'of_proz_b': (True, (255, 226, 170)), 'of_proz_c': (True, (210, 230, 255))}.items():
    x, y, w, h = cell(k, 192, 216); dr.rectangle([x, y, x + w, y + h], fill=(70, 74, 80))
    for i in range(2):
        px = x + 8 + i * 92; dr.rectangle([px, y + 8, px + 84, y + 158], fill=(92, 118, 140)); dr.line([(px + 10, y + 20), (px + 50, y + 80)], fill=(140, 166, 186), width=4)
        if lit: dn.rectangle([px, y + 8, px + 84, y + 158], fill=col); [dn.line([(px, y + 8 + j), (px + 84, y + 8 + j)], fill=tuple(int(c * 0.75) for c in col), width=2) for j in range(0, 150, 14)] if k == 'of_proz_c' else None
    dr.rectangle([x, y + 166, x + w, y + h], fill=(52, 56, 62)); dr.line([(x, y + 166), (x + w, y + 166)], fill=(150, 156, 164), width=3)
for k, c in {'of_kolona': (216, 214, 206), 'of_kolona2': (74, 78, 84), 'of_kolona3': (176, 104, 72), 'of_kolona4': (204, 188, 150)}.items():   # колоните: бяло, графит, теракота, пясък
    x, y, w, h = cell(k, 64, 256); noise(x, y, w, h, c, 8, 12 + c[0]); dr.line([(x + 2, y), (x + 2, y + h)], fill=tuple(min(255, v + 24) for v in c), width=3)
# ---------- облик „ленти“: долу парапетен панел (цвят), горе непрекъсната стъклена лента
for k, (pan, lit, col) in {'of_lenta1_a': ((214, 210, 200), False, None), 'of_lenta1_b': ((214, 210, 200), True, (255, 228, 176)),
                           'of_lenta2_a': ((60, 96, 120), False, None), 'of_lenta2_b': ((60, 96, 120), True, (222, 236, 255)),
                           'of_lenta3_a': ((168, 70, 52), False, None), 'of_lenta3_b': ((168, 70, 52), True, (255, 226, 176))}.items():
    x, y, w, h = cell(k, 192, 216); noise(x, y + 128, w, h - 128, pan, 8, len(k) + pan[0]); dr.line([(x, y + 128), (x + w, y + 128)], fill=tuple(min(255, v + 30) for v in pan), width=4)
    dr.rectangle([x, y, x + w, y + 126], fill=(86, 104, 118)); dr.line([(x + 30, y + 10), (x + 90, y + 100)], fill=(130, 150, 166), width=5)
    for j in (0, 96): dr.rectangle([x + j, y, x + j + 4, y + 126], fill=(40, 44, 48))   # профилите
    interior(x + 4, y + 2, w - 8, 122, tuple(int(v * 0.75) for v in col) if col else None, len(k), lit)
    for j in (0, 96): dn.rectangle([x + j, y, x + j + 4, y + 126], fill=(0, 0, 0))
# ---------- облик „стъклена стена“: окачена фасада с решетка, два оттенъка
for k, (gl, lit, col) in {'of_stena1_a': ((58, 92, 124), False, None), 'of_stena1_b': ((58, 92, 124), True, (214, 232, 255)),
                          'of_stena2_a': ((52, 108, 104), False, None), 'of_stena2_b': ((52, 108, 104), True, (255, 236, 196))}.items():
    x, y, w, h = cell(k, 192, 216); a = np.zeros((h, w, 3)); a[:] = gl; a += np.linspace(28, -18, h)[:, None, None]   # небето се отразява горе
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y)); dr.line([(x + 20, y + 40), (x + 120, y + 190)], fill=tuple(min(255, v + 40) for v in gl), width=6)
    interior(x + 2, y + 2, w - 4, 170, tuple(int(v * 0.62) for v in col) if col else None, len(k) * 3, lit)   # стъклената стена — по-приглушено (иначе нощем е бял блок)
    dr.rectangle([x, y + 176, x + w, y + h], fill=tuple(int(v * 0.6) for v in gl))   # плочата между етажите (матово стъкло)
    for j in (0, 64, 128, 188): dr.rectangle([x + j, y, x + j + 4, y + h], fill=(150, 158, 166)); dn.rectangle([x + j, y, x + j + 4, y + h], fill=(0, 0, 0))
    dr.rectangle([x, y + 174, x + w, y + 178], fill=(150, 158, 166)); dn.rectangle([x, y + 172, x + w, y + h], fill=(0, 0, 0))
# ---------- облик „камък/тухла“: мазилка или тухла с два прозореца с рамки и подпрозоречни плочи
for k, (wall, brick, lit, col) in {'of_kamyk_a': ((214, 200, 172), False, False, None), 'of_kamyk_b': ((214, 200, 172), False, True, (255, 222, 164)),
                                   'of_tuhla_a': ((156, 74, 52), True, False, None), 'of_tuhla_b': ((156, 74, 52), True, True, (255, 222, 164))}.items():
    x, y, w, h = cell(k, 192, 216); noise(x, y, w, h, wall, 14, len(k) * 5 + wall[0])
    if brick: [dr.line([(x, y + j), (x + w, y + j)], fill=(196, 180, 160), width=1) for j in range(0, h, 8)]; [dr.line([(x + (j * 13 + (r % 2) * 6) % w, y + r * 8), (x + (j * 13 + (r % 2) * 6) % w, y + r * 8 + 8)], fill=(196, 180, 160), width=1) for r in range(h // 8) for j in range(16)]
    for i in range(2):
        px = x + 22 + i * 84; dr.rectangle([px - 6, y + 34, px + 66, y + 170], fill=(236, 232, 222)); dr.rectangle([px, y + 40, px + 60, y + 164], fill=(84, 104, 120))
        dr.line([(px + 30, y + 40), (px + 30, y + 164)], fill=(236, 232, 222), width=4); dr.line([(px, y + 82), (px + 60, y + 82)], fill=(236, 232, 222), width=4)
        dr.rectangle([px - 10, y + 168, px + 70, y + 176], fill=(190, 186, 176))   # подпрозоречната плоча
        if lit: interior(px, y + 40, 60, 124, col, i + len(k), True); dn.line([(px + 30, y + 40), (px + 30, y + 164)], fill=(0, 0, 0), width=4); dn.line([(px, y + 82), (px + 60, y + 82)], fill=(0, 0, 0), width=4)
    dr.rectangle([x, y + h - 10, x + w, y + h], fill=tuple(int(v * 0.82) for v in wall))   # поясът
# ---------- партер: остъклено фоайе (за „камък“) и входът без надпис (надписът е над козирката)
x, y, w, h = cell('of_foaie', 192, 216); dr.rectangle([x, y, x + w, y + h], fill=(60, 64, 70)); dr.rectangle([x + 6, y + 10, x + w - 6, y + h - 6], fill=(112, 134, 150)); interior(x + 6, y + 10, w - 12, h - 16, (255, 234, 196), 77, True)
dr.line([(x + 96, y + 10), (x + 96, y + h - 6)], fill=(60, 64, 70), width=5); dn.line([(x + 96, y + 10), (x + 96, y + h - 6)], fill=(0, 0, 0), width=5)
x, y, w, h = cell('of_vhod', 512, 216); dr.rectangle([x, y, x + w, y + h], fill=(64, 68, 74))
for i in range(6): px = x + 6 + i * 84; dr.rectangle([px, y + 20, px + 78, y + h - 6], fill=(110, 132, 150)); dn.rectangle([px, y + 20, px + 78, y + h - 6], fill=(255, 236, 200))
dr.ellipse([x + 206, y + 90, x + 306, y + h - 6], outline=(210, 214, 220), width=6); dr.line([(x + 256, y + 90), (x + 256, y + h - 6)], fill=(210, 214, 220), width=5)   # въртящата се врата
# ---------- надписите (измислени имена): офисите 1–12 + еталонът; търговските центрове 0–2 и наемателите
NAD = {'of_nadpis': ('IMPERIA BUSINESS CENTER', (30, 40, 60), WHITE),
       'of_nad_1': ('ДЕЛТА ОФИС', (24, 70, 110), WHITE), 'of_nad_2': ('ВЕКТОР ПЛАЗА', (150, 40, 40), WHITE), 'of_nad_3': ('ОРИОН', (20, 24, 30), (120, 200, 255)), 'of_nad_4': ('БИЗНЕС ЦЕНТЪР ЛИПА', (40, 90, 50), WHITE),
       'of_nad_5': ('СИРИУС ТАУЪР', (20, 30, 60), (255, 214, 90)), 'of_nad_6': ('ПРИЗМА', (230, 230, 226), (30, 60, 120)), 'of_nad_7': ('ЗЕНИТ', (10, 60, 70), WHITE), 'of_nad_8': ('КАЛИСТО ХАУС', (110, 30, 40), WHITE),
       'of_nad_9': ('НОВА ЛИНИЯ', (20, 50, 120), WHITE), 'of_nad_10': ('ТРИГОН', (40, 40, 44), (255, 150, 40)), 'of_nad_11': ('АРКА ОФИС ПАРК', (40, 80, 90), WHITE), 'of_nad_12': ('МЕРИДИАН 6', (16, 20, 40), WHITE)}
for k, (t, bg, fg) in NAD.items():
    x, y, w, h = cell(k, 384, 56); dr.rectangle([x, y, x + w, y + h], fill=bg); f = fit(t, w, 30); ctext(dr, x + w // 2, y + 28, t, f, fg); ctext(dn, x + w // 2, y + 28, t, f, tuple(min(255, int(v * 1.05)) for v in fg))
# ---------- LOD1: фасадата на цялата сграда в една клетка (6 оси × 4 етажа) — по облик
def lodcell(name, mods, sz=192):
    x, y, w, h = cell(name, sz, sz); cw, ch = sz // 6, sz // 4
    for f in range(4):
        for i in range(6): copy(mods[(f * 7 + i * 3) % len(mods)], x + i * cw, y + f * ch, cw + 1, ch + 1)
for k, mods in {'of_lod': ['of_proz_a', 'of_proz_b', 'of_proz_c'], 'of_lod_l1': ['of_lenta1_a', 'of_lenta1_b'], 'of_lod_l2': ['of_lenta2_a', 'of_lenta2_b'], 'of_lod_l3': ['of_lenta3_a', 'of_lenta3_b'],
                'of_lod_s1': ['of_stena1_a', 'of_stena1_b'], 'of_lod_s2': ['of_stena2_a', 'of_stena2_b'], 'of_lod_k': ['of_kamyk_a', 'of_kamyk_b'], 'of_lod_t': ['of_tuhla_a', 'of_tuhla_b']}.items(): lodcell(k, mods)
# ---------- търговският център: облицовка, атриум, витрини, надписи, наематели, кино
for k, c in {'tc_panel1': (214, 216, 218), 'tc_panel2': (196, 176, 150), 'tc_panel3': (88, 96, 108)}.items():   # облицовъчни касети
    x, y, w, h = cell(k, 192, 192); noise(x, y, w, h, c, 6, c[0] + 90); [dr.line([(x, y + j), (x + w, y + j)], fill=tuple(int(v * 0.82) for v in c), width=3) for j in range(0, h, 48)]; [dr.line([(x + j, y), (x + j, y + h)], fill=tuple(int(v * 0.82) for v in c), width=3) for j in range(0, w, 96)]
x, y, w, h = cell('tc_atrium', 512, 384); a = np.zeros((h, w, 3)); a[:] = (96, 126, 150); a += np.linspace(30, -10, h)[:, None, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for lv in range(3):   # етажите вътре: плочите, магазинчетата, хората
    yy = y + 20 + lv * 120; dn.rectangle([x, yy, x + w, yy + 100], fill=(255, 232, 190)); dr.rectangle([x, yy + 100, x + w, yy + 118], fill=(70, 74, 80)); dn.rectangle([x, yy + 100, x + w, yy + 118], fill=(60, 50, 40))
    for j in range(8): c = [(210, 70, 60), (60, 140, 200), (230, 190, 60), (90, 170, 100), (200, 120, 190)][(j + lv) % 5]; dn.rectangle([x + 10 + j * 63, yy + 34, x + 60 + j * 63, yy + 98], fill=c); dr.rectangle([x + 10 + j * 63, yy + 50, x + 60 + j * 63, yy + 98], fill=tuple(int(v * 0.55) for v in c))
    rs = np.random.RandomState(lv + 5)
    for j in range(14): px = x + rs.randint(w - 10); dr.rectangle([px, yy + 70, px + 5, yy + 98], fill=(40, 40, 50)); dn.rectangle([px, yy + 70, px + 5, yy + 98], fill=(30, 24, 20))
for j in range(0, w, 64): dr.rectangle([x + j, y, x + j + 4, y + h], fill=(170, 176, 182)); dn.rectangle([x + j, y, x + j + 4, y + h], fill=(0, 0, 0))
x, y, w, h = cell('tc_vitrina', 512, 192); dr.rectangle([x, y, x + w, y + h], fill=(56, 58, 64))
for i in range(4):
    px = x + 6 + i * 126; c = [(200, 60, 70), (40, 120, 190), (230, 170, 50), (80, 160, 110)][i]; dr.rectangle([px, y + 36, px + 120, y + h - 6], fill=(110, 128, 140)); dn.rectangle([px, y + 36, px + 120, y + h - 6], fill=(255, 238, 210))
    for j in range(5): dr.rectangle([px + 8 + j * 22, y + 90 + (j % 2) * 10, px + 22 + j * 22, y + h - 10], fill=tuple(int(v * 0.8) for v in c)); dn.rectangle([px + 8 + j * 22, y + 90 + (j % 2) * 10, px + 22 + j * 22, y + h - 10], fill=c)   # манекени/стоки
    dr.rectangle([px, y + 6, px + 120, y + 30], fill=c); dn.rectangle([px, y + 6, px + 120, y + 30], fill=c)
for k, (t, bg, fg, sub) in {'tc_nad_0': ('МОЛ ИМПЕРИЯ', (120, 20, 40), WHITE, 'ТЪРГОВСКИ ЦЕНТЪР'), 'tc_nad_1': ('ОРБИТА', (20, 50, 110), (255, 214, 60), 'ТЪРГОВСКИ ЦЕНТЪР'), 'tc_nad_2': ('ЛАЗУР', (20, 120, 150), WHITE, 'МОЛ · КИНО · ХРАНА')}.items():
    x, y, w, h = cell(k, 768, 128); dr.rectangle([x, y, x + w, y + h], fill=bg); ctext(dr, x + w // 2, y + 52, t, fit(t, w, 84, FN), fg); ctext(dr, x + w // 2, y + 108, sub, F(22), fg)
    dn.rectangle([x, y, x + w, y + h], fill=tuple(int(v * 0.4) for v in bg)); ctext(dn, x + w // 2, y + 52, t, fit(t, w, 84, FN), fg); ctext(dn, x + w // 2, y + 108, sub, F(22), fg)
for k, (t, bg, fg) in {'tc_an_1': ('МОДА+', (20, 20, 22), WHITE), 'tc_an_2': ('ВОЛТА ТЕХ', (230, 90, 20), WHITE), 'tc_an_3': ('ЖИТО', (40, 130, 50), (255, 214, 40)), 'tc_an_4': ('ДОМ И ГРАДИНА', (60, 110, 60), WHITE), 'tc_an_5': ('СПОРТ ЛИНИЯ', (30, 60, 150), WHITE), 'tc_kino': ('КИНО ОРБИТА', (24, 20, 40), (255, 80, 120))}.items():
    x, y, w, h = cell(k, 224, 80); dr.rectangle([x, y, x + w, y + h], fill=bg); f = fit(t, w, 34); ctext(dr, x + w // 2, y + h // 2, t, f, fg); dn.rectangle([x, y, x + w, y + h], fill=tuple(int(v * 0.5) for v in bg)); ctext(dn, x + w // 2, y + h // 2, t, f, fg)
x, y, w, h = cell('tc_lod', 192, 192); copy('tc_panel1', x, y, w, h // 2); copy('tc_vitrina', x, y + h // 2, w, h // 2)
x, y, w, h = cell('tc_lod2', 192, 192); copy('tc_panel2', x, y, w, h // 2); copy('tc_vitrina', x, y + h // 2, w, h // 2)
x, y, w, h = cell('tc_lod3', 192, 192); copy('tc_panel3', x, y, w, h // 2); copy('tc_vitrina', x, y + h // 2, w, h // 2)
# 2.12 (потребителят): нощем стените да се виждат слабо — в нощната карта под светлините: тъмно копие на дневния цвят (~15 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.15).astype('uint8'))); dn = ImageDraw.Draw(nig)
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
img.save(OUT); nig.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
