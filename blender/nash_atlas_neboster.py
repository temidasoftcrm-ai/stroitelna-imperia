# Атлас 2048² за НАШИТЕ модерни небостъргачи (nash_neboster.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта → 1 материал в играта (emissiveMap, userData.winK). Надписите/марките — измислени.
# Фасадите са модули „4 оси × 8 етажа“ (ос 3 м, етаж 3,8 м → 12 × 30,4 м), по два варианта (a/b — едно и също денем, различни светнали прозорци нощем).
# LOD1: „lod_<облик>“ — същата фасада, смалена до 8 оси × 24 етажа в една клетка.
#   python3 nash_atlas_neboster.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (110, 110, 112)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
# маска ORM (за three.js: roughnessMap = G, metalnessMap = B): стъклото — гладко и метално (отразява небето от envMap), останалото — матово
orm = Image.new('RGB', (S, S), (255, 215, 0)); do = ImageDraw.Draw(orm)
GLASS = (255, 40, 170); FRAME = (255, 110, 120); MATTE = (255, 215, 0)
# група на прозореца 0–1 (в алфата на нощната карта като A = 255 − група): 0 = свети винаги (корони, лоби, надписи), прозорците — случайно 0,06–0,94
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def newrow():
    global cx, cy, rowh
    if cx: cx, cy, rowh = 0, cy + rowh, 0
def pad_edges(x, y, w, h):
    for im in (img, nig):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
def noise(x, y, w, h, col, amp, seed, im=None):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def ctext(d, x, y, t, f, fill): d.text((x, y), t, font=f, fill=fill, anchor='mm')
def fit(t, w, sz, f=FB):
    while sz > 10 and F(sz, f).getlength(t) > w * 0.9: sz -= 1
    return F(sz, f)
def mul(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
WHITE = (244, 244, 240)
WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(170, 205, 255), (196, 222, 255), (150, 188, 246)]   # студените — по-сини (LED офиси), не сиви

# ---------------------------------------------------------------- фасадите: 4 оси × 8 етажа
FW, FHp = 192, 456; BAY = FW // 4; FLR = FHp // 8   # 48 × 57 px
ST = {   # облик: стъкло, рамка, парапетна ивица (част от етажа, цвят), междинна рамка в оста, вид
    'sin':     dict(gl=(46, 104, 166), fr=(186, 200, 216), fw=2, sp=0.13, spc=(34, 64, 104), mid=False, kind='glass', lit=0.42, warm=0.35),
    'zlato':   dict(gl=(178, 138, 64), fr=(226, 198, 128), fw=3, sp=0.22, spc=(120, 88, 38), mid=True, kind='glass', lit=0.45, warm=0.8),
    'srebro':  dict(gl=(142, 154, 168), fr=(214, 220, 226), fw=2, sp=0.16, spc=(104, 110, 120), mid=True, kind='glass', lit=0.4, warm=0.3),
    'violet':  dict(gl=(104, 76, 158), fr=(206, 194, 236), fw=2, sp=0.12, spc=(70, 50, 112), mid=False, kind='glass', lit=0.4, warm=0.25),
    'toplo':   dict(gl=(132, 96, 70), fr=(120, 90, 66), fw=2, sp=0.3, spc=(236, 232, 224), mid=True, kind='glass', lit=0.5, warm=0.85),
    'led':     dict(gl=(150, 192, 222), fr=(238, 242, 246), fw=3, sp=0.1, spc=(120, 160, 196), mid=True, kind='glass', lit=0.4, warm=0.3),
    'dvoini':  dict(gl=(78, 104, 130), fr=(226, 228, 230), fw=2, sp=0.14, spc=(60, 80, 100), mid=False, kind='pier', lit=0.45, warm=0.5),
    'kamak':   dict(gl=(60, 84, 110), fr=(222, 214, 198), fw=2, sp=0.2, spc=(214, 206, 190), mid=False, kind='strip', lit=0.42, warm=0.6),
    'diagrid': dict(gl=(132, 172, 204), fr=(240, 242, 244), fw=2, sp=0.08, spc=(110, 150, 184), mid=False, kind='diag', lit=0.42, warm=0.4),
    'korona':  dict(gl=(84, 118, 112), fr=(150, 168, 164), fw=2, sp=0.24, spc=(56, 74, 72), mid=True, kind='glass', lit=0.44, warm=0.55),
    'jil':     dict(gl=(92, 112, 128), fr=(236, 232, 224), fw=3, sp=0.24, spc=(232, 228, 220), mid=False, kind='jil', lit=0.55, warm=0.9),
    'tamen':   dict(gl=(38, 46, 56), fr=(78, 84, 92), fw=2, sp=0.18, spc=(30, 34, 40), mid=True, kind='glass', lit=0.5, warm=0.45),
}
SPEC = [(232, 246, 226), (255, 188, 118), (186, 208, 255), (255, 236, 205)]   # „друг нюанс“ на цял етаж: луминесцентно, кехлибар, студено синьо, топло бяло
def night_plan(rn, p):
    # 2.12 (потребителят): нощта — на цели етажи и групи офиси, не шахматна дъска. Ленти от 1–3 етажа с общ режим:
    # тъмно / цял етаж (понякога друг нюанс) / блокове от съседни оси (1–3 оси, понякога два блока с различни групи).
    # Група (алфа) — една за цялата лента/блок → в играта с намаляването на k гаснат цели етажи и блокове.
    plan = [None] * 8; f = 0; pd = max(0.22, 0.85 - p['lit'])
    def col(): return WARM[rn.randint(3)] if rn.rand() < p['warm'] else COOL[rn.randint(3)]
    def grp_(): return int(15 + rn.rand() * 225)
    while f < 8:
        n = min(8 - f, [1, 1, 2, 2, 3][rn.randint(5)]); r = rn.rand(); bays = [None] * 4   # None = тъмно, иначе (цвят, група)
        if r < pd:
            if rn.rand() < 0.25: bays[rn.randint(4)] = (col(), grp_())   # закъснял служител
        elif r < pd + 0.2:
            c = SPEC[rn.randint(len(SPEC))] if rn.rand() < 0.35 else col(); g = grp_(); bays = [(c, g)] * 4
        else:
            L = [1, 2, 2, 3][rn.randint(4)]; s0 = rn.randint(4); c, g = col(), grp_()
            for i in range(L): bays[(s0 + i) % 4] = (c, g)
            if L <= 2 and rn.rand() < 0.35:   # втори офис със своя група
                c2, g2 = col(), grp_()
                for i in range(L, min(4, L + 1 + rn.randint(2))): bays[(s0 + i) % 4] = (c2, g2)
        for k in range(n): plan[f + k] = [(b[0] if b is None else (mul(b[0], 0.9 + 0.2 * rn.rand()), b[1])) if b else None for b in bays]
        f += n
    return plan
def lit_pane(px, py, pw, ph, col, rs, g=None):   # светнал прозорец: таван с лампи + бюра/хора (по-тъмни); g — групата (0–255)
    dg.rectangle([px, py, px + pw, py + ph], fill=g if g is not None else int(15 + rs.rand() * 225))
    dn.rectangle([px, py, px + pw, py + ph], fill=mul(col, 0.8))
    dn.rectangle([px, py, px + pw, py + max(2, ph // 9)], fill=mul(col, 1.15))
    for j in range(px + 3, px + pw - 6, 12):
        if rs.rand() < 0.55: dn.rectangle([j, py + ph - ph // 3 - rs.randint(4), j + 6, py + ph - 2], fill=mul(col, 0.5))
def facade(name, st, var):
    p = ST[st]; x, y, w, h = cell(name, FW, FHp); rs = np.random.RandomState(zlib.crc32((st + '7').encode()))   # денем — еднакво за a/b
    rn = np.random.RandomState(zlib.crc32((st + var + '3').encode()))   # нощем — различно
    do.rectangle([x, y, x + w - 1, y + h - 1], fill=GLASS if p['kind'] not in ('strip', 'jil') else MATTE)
    plan = night_plan(rn, p)   # кой прозорец свети: по етажи и блокове офиси
    a = np.zeros((h, w, 3), np.float32); a[:] = p['gl']
    for f in range(8):   # всеки етаж — леко различен тон по стъклата (окачената фасада не е еднаква), отражение на небето горе
        for i in range(4):
            j = (rs.rand(3) - 0.5) * 14; a[f * FLR:(f + 1) * FLR, i * BAY:(i + 1) * BAY] += j
        a[f * FLR:(f + 1) * FLR] += np.linspace(16, -10, FLR)[:, None, None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
    spH = int(FLR * p['sp'])
    for f in range(8):
        fy = y + f * FLR; gy0, gy1 = fy, fy + FLR - spH   # стъклото на етажа; отдолу — парапетната ивица
        if p['kind'] == 'strip':   # камък: тесни вертикални прозоречни ленти между каменни пиластри
            for i in range(4):
                bx = x + i * BAY; dr.rectangle([bx, fy, bx + BAY - 1, fy + FLR - 1], fill=add(p['fr'], (rs.rand() - 0.5) * 8))
                dr.rectangle([bx + 12, fy, bx + BAY - 13, fy + FLR - 1], fill=add(p['gl'], (rs.rand() - 0.5) * 16)); dr.rectangle([bx + 12, fy + FLR - spH, bx + BAY - 13, fy + FLR - 1], fill=mul(p['gl'], 0.7))
                do.rectangle([bx + 12, fy, bx + BAY - 13, fy + FLR - 1], fill=GLASS)
                if plan[f][i]: lit_pane(bx + 12, fy + 2, BAY - 25, FLR - spH - 3, plan[f][i][0], rn, plan[f][i][1])
            continue
        if p['kind'] == 'jil':   # жилище: стена, балконска врата + прозорец във всяка ос
            dr.rectangle([x, fy, x + w - 1, fy + FLR - 1], fill=add(p['fr'], (rs.rand() - 0.5) * 6))
            for i in range(4):
                bx = x + i * BAY; dw = 18; ww = 16
                dr.rectangle([bx + 5, fy + 6, bx + 5 + dw, fy + FLR - 2], fill=add(p['gl'], (rs.rand() - 0.5) * 18))   # вратата
                dr.rectangle([bx + 28, fy + 10, bx + 28 + ww, fy + FLR - 20], fill=add(p['gl'], (rs.rand() - 0.5) * 18))   # прозорецът
                cur = [(200, 80, 60), (90, 140, 200), (230, 200, 120), (240, 240, 236)][rs.randint(4)]
                if rs.rand() < 0.35: dr.rectangle([bx + 5, fy + 6, bx + 5 + dw, fy + 20], fill=cur)   # перде/щора
                do.rectangle([bx + 5, fy + 6, bx + 5 + dw, fy + FLR - 2], fill=GLASS); do.rectangle([bx + 28, fy + 10, bx + 28 + ww, fy + FLR - 20], fill=GLASS)
                if plan[f][i]:
                    c = plan[f][i][0]
                    dg.rectangle([bx + 5, fy + 6, bx + 44, fy + FLR - 2], fill=plan[f][i][1])
                    dn.rectangle([bx + 5, fy + 6, bx + 5 + dw, fy + FLR - 2], fill=mul(c, 0.85)); dn.rectangle([bx + 28, fy + 10, bx + 28 + ww, fy + FLR - 20], fill=mul(c, 0.7))
            continue
        for i in range(4):
            bx = x + i * BAY
            if plan[f][i]:
                lit_pane(bx + 1, gy0 + 1, BAY - 2, gy1 - gy0 - 2, mul(plan[f][i][0], 0.85 if p['kind'] != 'diag' else 0.75), rn, plan[f][i][1])
        dr.rectangle([x, fy + FLR - spH, x + w - 1, fy + FLR - 1], fill=p['spc'])   # парапетната ивица (плочата)
        do.rectangle([x, fy + FLR - spH, x + w - 1, fy + FLR - 1], fill=FRAME if p['kind'] != 'diag' else GLASS)
        dr.line([(x, fy + FLR - spH), (x + w, fy + FLR - spH)], fill=add(p['spc'], 26), width=1)
    for f in range(8): dr.line([(x, y + f * FLR), (x + w, y + f * FLR)], fill=mul(p['fr'], 0.9), width=1)
    if p['kind'] in ('glass', 'diag', 'pier'):
        for i in range(4):   # вертикалните профили (само отляво — модулът се повтаря)
            bx = x + i * BAY; dr.rectangle([bx, y, bx + p['fw'] - 1, y + h - 1], fill=p['fr']); do.rectangle([bx, y, bx + p['fw'] - 1, y + h - 1], fill=FRAME); dn.rectangle([bx, y, bx + p['fw'] - 1, y + h - 1], fill=(0, 0, 0))
            if p['mid']: dr.line([(bx + BAY // 2, y), (bx + BAY // 2, y + h)], fill=mul(p['fr'], 0.85), width=1)
    if p['kind'] == 'pier':   # близнаците: широки бели пиластри през две оси
        for i in (0, 2): bx = x + i * BAY; dr.rectangle([bx, y, bx + 9, y + h - 1], fill=p['fr']); do.rectangle([bx, y, bx + 9, y + h - 1], fill=MATTE); dn.rectangle([bx, y, bx + 9, y + h - 1], fill=(0, 0, 0))
    if p['kind'] == 'diag':   # диагрид: бяла решетка Х през 2 оси × 4 етажа (безшевно)
        pw, ph = BAY * 2, FLR * 4
        for gx in range(0, w, pw):
            for gy in range(0, h, ph):
                for (x0, y0, x1, y1) in ((gx, gy, gx + pw, gy + ph), (gx + pw, gy, gx, gy + ph)):
                    dr.line([(x + x0, y + y0), (x + x1, y + y1)], fill=p['fr'], width=6); do.line([(x + x0, y + y0), (x + x1, y + y1)], fill=FRAME, width=6); dn.line([(x + x0, y + y0), (x + x1, y + y1)], fill=(0, 0, 0), width=6)
for st in ST:
    for v in 'ab': facade(f'f_{st}_{v}', st, v)
pass  # (без нов ред — пакетира се по рафтове)
# ---------------------------------------------------------------- LOD1: 8 оси × 24 етажа в 128×256
def copy(src, x, y, w, h):
    sx, sy, sw, sh = rects[src]
    for im in (img, nig, orm, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((w, h), Image.LANCZOS if im is not grp else Image.NEAREST), (x, y))
for st in ST:
    x, y, w, h = cell(f'lod_{st}', 128, 256)
    for r in range(3):
        for c in range(2): copy(f'f_{st}_{"ab"[(r + c) % 2]}', x + c * 64, y + r * 85 + (1 if r == 2 else 0), 64, 85)
pass  # (без нов ред — пакетира се по рафтове)
# ---------------------------------------------------------------- партер (2 етажа = 7,6 м на 4 оси) и подиуми
LH = FLR * 2
def lobby(name, frame, glass, col_lit, stone=None):
    x, y, w, h = cell(name, FW, LH); dr.rectangle([x, y, x + w - 1, y + h - 1], fill=frame)
    for i in range(4):
        bx = x + i * BAY
        if stone: dr.rectangle([bx, y, bx + 9, y + h - 1], fill=stone)
        dr.rectangle([bx + (11 if stone else 3), y + 10, bx + BAY - 3, y + h - 4], fill=glass); dr.line([(bx + 14, y + 20), (bx + BAY - 8, y + 60)], fill=add(glass, 30), width=2)
        dn.rectangle([bx + (11 if stone else 3), y + 10, bx + BAY - 3, y + h - 4], fill=col_lit); do.rectangle([bx + (11 if stone else 3), y + 10, bx + BAY - 3, y + h - 4], fill=GLASS)
        for j in range(3): dn.rectangle([bx + 14 + j * 10, y + 14, bx + 18 + j * 10, y + 16], fill=(255, 255, 250))
    dr.rectangle([x, y + h // 2 - 2, x + w - 1, y + h // 2 + 1], fill=mul(frame, 0.8)); dn.rectangle([x, y + h // 2 - 2, x + w - 1, y + h // 2 + 1], fill=(0, 0, 0))
lobby('lob_a', (52, 56, 62), (104, 128, 148), (200, 170, 120))
lobby('lob_b', (210, 204, 190), (96, 120, 140), (205, 175, 125), stone=(226, 220, 206))
lobby('lob_c', (230, 232, 234), (120, 150, 176), (170, 190, 215))
lobby('lob_d', (140, 110, 70), (90, 100, 110), (210, 165, 100), stone=(170, 136, 86))
x, y, w, h = cell('vhod', 256, LH); dr.rectangle([x, y, x + w - 1, y + h - 1], fill=(50, 54, 60))   # главният вход: стъклена стена + въртяща се врата
for i in range(4): px = x + 4 + i * 63; dr.rectangle([px, y + 8, px + 58, y + h - 4], fill=(116, 140, 160)); dn.rectangle([px, y + 8, px + 58, y + h - 4], fill=(230, 200, 150)); do.rectangle([px, y + 8, px + 58, y + h - 4], fill=GLASS)
dr.ellipse([x + 98, y + 40, x + 158, y + h - 4], outline=(220, 224, 230), width=4); dr.line([(x + 128, y + 40), (x + 128, y + h - 4)], fill=(220, 224, 230), width=3)
pass  # (без нов ред — пакетира се по рафтове)
# ---------------------------------------------------------------- корони (светят нощем) — 4 оси × 2 етажа
def krona(name, col, base=(36, 40, 48)):
    x, y, w, h = cell(name, FW, LH); dr.rectangle([x, y, x + w - 1, y + h - 1], fill=base); do.rectangle([x, y, x + w - 1, y + h - 1], fill=GLASS)
    g = np.zeros((h, w, 3), np.float32); g[:] = col; g *= np.linspace(0.18, 0.75, h)[:, None, None]   # прожекторите отдолу: светло долу → тъмно горе
    nig.paste(Image.fromarray(np.clip(g, 0, 255).astype('uint8')), (x, y))
    for i in range(8):   # вертикални светещи пера
        bx = x + i * 24 + 10; dr.rectangle([bx, y + 4, bx + 5, y + h - 4], fill=add(mul(col, 0.55), 70)); dn.rectangle([bx - 1, y + 2, bx + 6, y + h - 2], fill=col)
    for yy in (y + 2, y + h - 6): dr.rectangle([x, yy, x + w - 1, yy + 4], fill=add(mul(col, 0.5), 80)); dn.rectangle([x, yy, x + w - 1, yy + 4], fill=col)
KR = {'kr_bql': (240, 244, 255), 'kr_zlato': (255, 196, 90), 'kr_violet': (190, 120, 255), 'kr_sin': (90, 170, 255), 'kr_topl': (255, 170, 110), 'kr_zelen': (120, 255, 200)}
for k, c in KR.items(): krona(k, c)
pass  # (без нов ред — пакетира се по рафтове)
# ---------------------------------------------------------------- дребните: покриви, метал, техника, светлини, парапет
def solid(name, w, h, col, ncol=None, amp=6, seed=1):
    x, y, w_, h_ = cell(name, w, h); noise(x, y, w, h, col, amp, seed)
    if ncol: dn.rectangle([x, y, x + w - 1, y + h - 1], fill=ncol)
    return x, y, w, h
x, y, w, h = solid('pokriv', 128, 128, (104, 104, 106), amp=20, seed=3)
for k in range(0, 128, 32): dr.line([(x, y + k), (x + w, y + k)], fill=(92, 92, 94), width=1)
x, y, w, h = solid('pokriv_t', 128, 128, (62, 64, 68), amp=14, seed=4)
x, y, w, h = solid('heli', 128, 128, (70, 72, 76), amp=10, seed=5); dr.ellipse([x + 8, y + 8, x + 120, y + 120], outline=(236, 236, 230), width=5)
ctext(dr, x + 64, y + 64, 'H', F(70, FN), (236, 236, 230)); dn.ellipse([x + 6, y + 6, x + 122, y + 122], outline=(120, 255, 140), width=3)   # нощем — зелените светлини по кръга
x, y, w, h = solid('zelen', 128, 128, (70, 116, 58), amp=40, seed=6)
for k in range(5): dr.rectangle([x + 4, y + 4 + k * 25, x + 124, y + 8 + k * 25], fill=(170, 160, 140))   # пътечки в покривната градина
x, y, w, h = solid('plochki', 128, 128, (180, 172, 160), amp=10, seed=7)
for k in range(0, 128, 32): dr.line([(x, y + k), (x + w, y + k)], fill=(150, 144, 134), width=2); dr.line([(x + k, y), (x + k, y + h)], fill=(150, 144, 134), width=2)
solid('metal', 32, 32, (176, 180, 186), seed=8); solid('tamen', 32, 32, (40, 42, 46), seed=9); solid('bql', 32, 32, (236, 236, 232), seed=10)
solid('beton', 64, 64, (170, 168, 162), amp=12, seed=11); solid('zlaten_m', 32, 32, (206, 170, 96), seed=12)
x, y, w, h = solid('klima', 64, 64, (196, 198, 200), seed=13); dr.ellipse([x + 12, y + 12, x + 52, y + 52], outline=(90, 90, 92), width=4)
x, y, w, h = cell('parapet', 64, 32); dr.rectangle([x, y, x + w, y + h], fill=(150, 186, 204)); dr.line([(x, y + 1), (x + w, y + 1)], fill=(220, 226, 230), width=3)
for k in range(0, 64, 16): dr.line([(x + k, y), (x + k, y + h)], fill=(200, 210, 216), width=1)
x, y, w, h = cell('balkon', 64, 32); noise(x, y, w, h, (222, 218, 210), 6, 14); dr.line([(x, y + h - 3), (x + w, y + h - 3)], fill=(160, 156, 150), width=3)
dn.rectangle([x, y + h - 4, x + w, y + h], fill=(120, 90, 50))   # нощем — отблясък от стаите отдолу
x, y, w, h = cell('avia', 16, 16); dr.rectangle([x, y, x + w, y + h], fill=(200, 40, 30)); dn.rectangle([x, y, x + w, y + h], fill=(255, 40, 30))   # авиационната светлина
for k, c in {'svet_bql': (250, 250, 255), 'svet_zlato': (255, 200, 100), 'svet_violet': (200, 130, 255), 'svet_sin': (110, 190, 255), 'svet_topl': (255, 180, 120), 'svet_zelen': (130, 255, 210)}.items():   # светещи ленти (ръбове, пръстени)
    x, y, w, h = cell(k, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(mul(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('rebro_bql', 32, 128); noise(x, y, w, h, (226, 224, 218), 6, 15); dr.line([(x + 3, y), (x + 3, y + h)], fill=(246, 246, 244), width=3)
x, y, w, h = cell('rebro_kamak', 32, 128); noise(x, y, w, h, (204, 194, 174), 10, 16); dr.line([(x + 3, y), (x + 3, y + h)], fill=(226, 218, 200), width=3)
x, y, w, h = cell('rebro_tamen', 32, 128); noise(x, y, w, h, (64, 68, 76), 6, 17); dr.line([(x + 3, y), (x + 3, y + h)], fill=(110, 116, 124), width=3)
x, y, w, h = cell('rebro_zlato', 32, 128); noise(x, y, w, h, (196, 160, 90), 8, 18); dr.line([(x + 3, y), (x + 3, y + h)], fill=(236, 206, 140), width=3)
x, y, w, h = cell('shpil', 32, 128); a = np.zeros((h, w, 3)); a[:] = (200, 206, 214); a += np.linspace(-30, 30, w)[None, :, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
for k in range(0, 128, 16): dn.rectangle([x, y + k, x + w, y + k + 3], fill=(220, 230, 255))   # шпилът — нощем светещи пояси
x, y, w, h = cell('kristal', 128, 128); a = np.zeros((h, w, 3)); a[:] = (150, 120, 210); a += np.linspace(40, -20, h)[:, None, None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))   # скосеният стъклен връх
for k in range(0, 128, 16): dr.line([(x + k, y), (x + k, y + h)], fill=(214, 200, 240), width=2); dn.line([(x + k, y), (x + k, y + h)], fill=(170, 110, 255), width=2)
dn.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], outline=(200, 140, 255), width=3)
x, y, w, h = cell('most', 128, 64); dr.rectangle([x, y, x + w, y + h], fill=(70, 78, 90))   # небесният мост между близнаците
for k in range(0, 128, 16): dr.rectangle([x + k + 2, y + 10, x + k + 14, y + 50], fill=(140, 170, 196)); dn.rectangle([x + k + 2, y + 10, x + k + 14, y + 50], fill=(255, 224, 170))
pass  # (без нов ред — пакетира се по рафтове)
# ---------------------------------------------------------------- надписите (измислени имена)
NAD = {'nad_1': ('АРКТУР', (20, 40, 80), WHITE), 'nad_2': ('ЗЛАТЕН ЛЪВ', (60, 40, 10), (255, 214, 120)), 'nad_3': ('СРЕБЪРНА ЛИНИЯ', (40, 46, 54), (220, 230, 240)),
       'nad_4': ('АМЕТИСТ', (40, 20, 70), (220, 180, 255)), 'nad_5': ('ХЕЛИОС', (90, 50, 30), (255, 200, 140)), 'nad_6': ('ВЕГА ТАУЪР', (20, 60, 100), WHITE),
       'nad_7': ('БЛИЗНАЦИ', (30, 40, 56), WHITE), 'nad_8': ('ИМПЕРИЯ 1', (24, 24, 30), (255, 220, 150)), 'nad_9': ('СПИРАЛА', (30, 70, 90), WHITE),
       'nad_10': ('КОРОНА', (20, 50, 44), (140, 255, 210)), 'nad_11': ('РЕЗИДЕНЦИЯ ЛАЗУР', (50, 70, 90), WHITE), 'nad_12': ('ОБЕЛИСК', (16, 18, 24), (255, 160, 60))}
for k, (t, bg, fg) in NAD.items():
    x, y, w, h = cell(k, 320, 56); dr.rectangle([x, y, x + w, y + h], fill=bg); f = fit(t, w, 34); ctext(dr, x + w // 2, y + 28, t, f, fg)
    dn.rectangle([x, y, x + w, y + h], fill=mul(bg, 0.5)); ctext(dn, x + w // 2, y + 28, t, f, fg)
for k_ in ('parapet', 'kristal', 'most'): x, y, w, h = rects[k_]; do.rectangle([x, y, x + w - 1, y + h - 1], fill=GLASS)
for k_ in ('metal', 'zlaten_m', 'shpil', 'rebro_zlato'): x, y, w, h = rects[k_]; do.rectangle([x, y, x + w - 1, y + h - 1], fill=(255, 70, 230))   # полиран метал
# нощем стените — слабо (тъмно копие на дневния цвят ~12 %), както в атласа на офисите
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.12).astype('uint8'))); dn = ImageDraw.Draw(nig)
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
for n_, (x, y, w, h) in rects.items():
    for im in (orm, grp):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); orm.save(NIGHT.replace('_nosht', '_orm')); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
