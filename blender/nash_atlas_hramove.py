# Атлас 2048² за НАШИТЕ храмове (nash_hramove.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → 1 материал „nash_hramove“ в играта (nashigrad.js, група hramove).
# Мащаб ~32 px/м. Стените са клетки „една ос × цялата височина на стената“ (прожекторът отдолу е изрисуван в нощната карта:
# светло долу → тъмно горе); прозорците/витражите светят по групи, прожекторите, куполите и символите (кръст, полумесец) — винаги.
# Алфа на нощната карта = 255 − група (група 0 = свети винаги → alpha 1; прозорците — случайна група → гаснат с часа).
# Облици: o_ (български кръстокуполен: камък + тухлени редове), m_ (малка стара църква: ломен камък), r_ (руска: бяла мазилка),
#         k_ (католическа: варовик, витражи, розетка), p_ (американска бяла дървена), d_ (джамия: светъл камък, аблак арки).
#   python3 nash_atlas_hramove.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math, zlib
import numpy as np
from PIL import Image, ImageDraw

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 118, 112)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # 0 = свети винаги
rects = {}; cx = cy = rowh = 0
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def mul(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
def put(a, x, y, im=None): (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def crc(s): return zlib.crc32(s.encode())
WARM = (255, 196, 120); CANDLE = (255, 176, 92); FLOOD = np.array([1.0, 0.86, 0.66])

# ================================================================== зидарии (numpy)
def base(w, h, col, amp, rs):
    a = np.zeros((h, w, 3), np.float32); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 10 + 2, w // 10 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp)[..., None]; return a
def clois(w, h, rs, stone=(198, 178, 142), brick=(166, 80, 50), mortar=(222, 210, 188)):
    # византийска зидария (клетъчна): ред дялани камъни, обградени с тухли + 2 реда тухли (отдолу нагоре)
    a = base(w, h, mortar, 10, rs); y = h
    while y > 0:
        for k in range(2):   # два реда тухли (3 px + 1 фуга)
            y0 = y - 3
            for xx in range(-(k * 4), w, 9): a[max(0, y0):max(0, y), max(0, xx):max(0, min(w, xx + 8))] = np.array(brick) * (0.85 + rs.rand() * 0.3)
            y -= 4
        y0 = y - 12; xx = -rs.randint(0, 10)
        while xx < w:   # камъните, между тях — вертикални тухли
            sw = rs.randint(18, 28); c = np.array(stone) * (0.88 + rs.rand() * 0.22) + rs.randint(-8, 8, 3)
            a[max(0, y0):max(0, y - 1), max(0, xx):max(0, min(w, xx + sw))] = c
            a[max(0, y0):max(0, y - 1), max(0, xx + sw + 1):max(0, min(w, xx + sw + 4))] = np.array(brick) * (0.9 + rs.rand() * 0.2)
            xx += sw + 5
        y -= 13
    a += ((rs.rand(h, w) - 0.5) * 12)[..., None]; return a
def rubble(w, h, rs, cols=((150, 136, 116), (128, 118, 104), (168, 152, 126), (140, 122, 98)), mortar=(186, 176, 156)):
    a = base(w, h, mortar, 12, rs); yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(int(w * h / 90)):
        cx_, cy_ = rs.randint(0, w), rs.randint(0, h); rx, ry = rs.randint(5, 11), rs.randint(3, 7)
        m = ((xx - cx_) / rx) ** 2 + ((yy - cy_) / ry) ** 2 < 1; c = np.array(cols[rs.randint(len(cols))]) * (0.85 + rs.rand() * 0.25)
        a[m] = c + (((yy[m] - cy_) / ry) * -10)[:, None]
    a += ((rs.rand(h, w) - 0.5) * 14)[..., None]; return a
def plaster(w, h, rs, col=(238, 236, 228)):
    a = base(w, h, col, 8, rs); a[-12:] *= np.linspace(1, 0.86, 12)[:, None, None]; return a   # долу — малко по-тъмно (пръски)
def ashlar(w, h, rs, col=(200, 192, 172), bh=14, bw=(22, 40), joint=0.82):
    a = base(w, h, col, 10, rs); y = h
    while y > 0:
        xx = -rs.randint(0, 30)
        while xx < w:
            sw = rs.randint(*bw); a[max(0, y - bh):y, max(0, xx):max(0, min(w, xx + sw))] *= 0.93 + rs.rand() * 0.12
            a[max(0, y - bh):y, max(0, min(w - 1, xx + sw))] *= joint; xx += sw + 1
        a[max(0, y - 1):y] *= joint; y -= bh
    return a
def clap(w, h, rs, col=(242, 242, 238)):
    a = base(w, h, col, 5, rs)
    for y in range(h - 1, 0, -7): a[y] *= 0.8; a[max(0, y - 2):y] *= 0.93   # дъските: сянка под всяка
    return a
WALL = {'o': lambda w, h, rs: clois(w, h, rs), 'm': lambda w, h, rs: rubble(w, h, rs), 'r': lambda w, h, rs: plaster(w, h, rs),
        'k': lambda w, h, rs: ashlar(w, h, rs), 'p': lambda w, h, rs: clap(w, h, rs), 'd': lambda w, h, rs: ashlar(w, h, rs, (222, 214, 196), 12, (26, 44), 0.86)}
TRIM = {'o': (166, 80, 50), 'm': (120, 104, 86), 'r': (214, 206, 188), 'k': (176, 166, 146), 'p': (236, 236, 232), 'd': (196, 186, 166)}

# ================================================================== отвори
def arch_pts(x0, x1, ys, yb, kind='round', n=10):
    # отвор: правоъгълник от yb (долу) до ys (пета на свода), отгоре свод (кръгъл / остър / плосък); координати на изображението (y надолу)
    w = x1 - x0; pts = [(x0, yb)]
    if kind == 'rect': return [(x0, yb), (x0, ys), (x1, ys), (x1, yb)]
    if kind == 'round':
        r = w / 2; c = (x0 + x1) / 2
        pts += [(c - r * math.cos(math.pi * t / n), ys - r * math.sin(math.pi * t / n)) for t in range(n + 1)]
    else:   # остър (готически / ислямски): две дъги с радиус ~0,8 от широчината
        R = w * 0.8; c = (x0 + x1) / 2; a_end = math.acos((R - w / 2) / R)
        pts += [(x0 + R - R * math.cos(a_end * t / n), ys - R * math.sin(a_end * t / n)) for t in range(n + 1)]
        pts += [(x1 - R + R * math.cos(a_end * t / n), ys - R * math.sin(a_end * t / n)) for t in range(n, -1, -1)]
    pts.append((x1, yb)); return pts
def opening(x0, x1, ys, yb, kind, frame, glass, lit, g, fw=3, mosaic=None, rs=None, grille=False):
    # рамка (обрамчване) + стъкло; lit — цвят нощем (None = тъмно); g — група; mosaic — витраж (цветни парчета)
    dr.polygon(arch_pts(x0 - fw, x1 + fw, ys, yb + fw, kind), fill=frame)
    P = arch_pts(x0, x1, ys, yb, kind); dr.polygon(P, fill=glass)
    if mosaic and rs is not None:
        m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(P, fill=255); bx0, by0 = int(x0), int(min(p[1] for p in P)); bw, bh = int(x1 - x0) + 1, int(yb - by0) + 1
        mk = np.asarray(m.crop((bx0, by0, bx0 + bw, by0 + bh))) > 0; day = np.zeros((bh, bw, 3), np.float32); nite = np.zeros((bh, bw, 3), np.float32)
        for yy in range(0, bh, 6):
            for xx in range(0, bw, 5):
                c = np.array(mosaic[rs.randint(len(mosaic))], np.float32); day[yy:yy + 5, xx:xx + 4] = c * 0.42 + 18; nite[yy:yy + 5, xx:xx + 4] = c
        for yy in range(0, bh, 18): day[yy] = nite[yy] = (30, 26, 22)   # оловните пояси
        d0 = np.asarray(img.crop((bx0, by0, bx0 + bw, by0 + bh))).astype(np.float32); d0[mk] = day[mk]; put(d0, bx0, by0)
        LIGHTS.append(('mos', bx0, by0, nite, mk, g))
    else:
        if grille:   # решетка (джамия): ромбоидна мрежа само в отвора
            bx0, by0, bx1 = int(x0), int(min(p[1] for p in P)), int(x1); t = Image.new('RGB', (bx1 - bx0 + 1, int(yb) - by0 + 1), glass); dt = ImageDraw.Draw(t)
            for k in range(-t.size[1], t.size[0] + t.size[1], 7): dt.line([(k, 0), (k + t.size[1], t.size[1])], fill=mul(frame, 0.8)); dt.line([(k, t.size[1]), (k + t.size[1], 0)], fill=mul(frame, 0.8))
            m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(P, fill=255); img.paste(t, (bx0, by0), m.crop((bx0, by0, bx0 + t.size[0], by0 + t.size[1])))
        if lit: LIGHTS.append(('poly', P, lit, g))
    dr.line([((x0 + x1) / 2, ys - (x1 - x0) * 0.2), ((x0 + x1) / 2, yb)], fill=mul(frame, 0.85), width=1)   # средната летва
LIGHTS = []
def flood(x, y, w, h, top=0.12, bot=0.62, pw=1.6):   # прожектор отдолу: нощем = дневният цвят × преход (светло долу), топло
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32)
    k = (top + (bot - top) * np.linspace(0, 1, h) ** pw)[:, None, None]
    # и пет „петна“ от прожекторите в основата (по-светло на равни разстояния)
    xs = np.linspace(0, 1, w); spot = 1 + 0.25 * np.cos(xs * math.pi * 2 * max(1, round(w / 128))) ** 2
    put(a * k * FLOOD * spot[None, :, None], x, y, nig)
def lights():   # нощните прозорци (след прожектора)
    for L_ in LIGHTS:
        if L_[0] == 'poly':
            _, P, col, g = L_; dn.polygon(P, fill=col); dg.polygon(P, fill=g)
            ys = [p[1] for p in P]; xs = [p[0] for p in P]   # светло петно горе (лампа/полилей)
            dn.ellipse([min(xs) + 2, min(ys) + 4, max(xs) - 2, min(ys) + 4 + (max(xs) - min(xs))], fill=add(col, 30))
        else:
            _, bx0, by0, nite, mk, g = L_; h, w = mk.shape
            d0 = np.asarray(nig.crop((bx0, by0, bx0 + w, by0 + h))).astype(np.float32); d0[mk] = nite[mk]; put(d0, bx0, by0, nig)
            g0 = np.asarray(grp.crop((bx0, by0, bx0 + w, by0 + h))).copy(); g0[mk] = g; grp.paste(Image.fromarray(g0), (bx0, by0))
    LIGHTS.clear()
def wgrp(name, i=0): return 25 + crc(name + str(i)) % 200   # групата на прозореца (по сийд на името)
STAINED = [(200, 30, 40), (40, 70, 200), (230, 180, 40), (40, 150, 70), (130, 40, 160), (220, 110, 30), (60, 150, 220)]

# ================================================================== стенни клетки по облик
def wallcell(name, st, w, h, seed, top=0.12, bot=0.62):
    x, y, w, h = cell(name, w, h); rs = np.random.RandomState(crc(name) + seed); put(WALL[st](w, h, rs), x, y); return x, y, w, h, rs
def cornice(x, y, w, col, hh=5): dr.rectangle([x, y, x + w - 1, y + hh], fill=col); dr.line([(x, y + hh), (x + w, y + hh)], fill=mul(col, 0.7), width=1)

def ortho_set(st):   # o_ / m_ / r_ — 7 клетки на православния облик
    T = TRIM[st]; GL = (40, 36, 34); FR = mul(T, 0.95) if st != 'r' else (226, 220, 206)
    # ос 4 × 8 м: сводест прозорец (двоен свод в тухла); r_ — с кокошник-обрамчване
    x, y, w, h, rs = wallcell(f'{st}_bay', st, 128, 256, 1)
    if st == 'r': dr.polygon(arch_pts(x + 34, x + 94, y + 74, y + 176, 'round'), fill=(250, 248, 242)); dr.line([(x + 30, y + 178), (x + 98, y + 178)], fill=(200, 190, 170), width=3)
    opening(x + 46, x + 82, y + 92, y + 172, 'round', FR, GL, CANDLE, wgrp(st + 'bay'), 4 if st != 'r' else 5)
    if st == 'o': dr.arc([x + 38, y + 68, x + 90, y + 118], 180, 360, fill=T, width=4)   # втори (външен) тухлен свод
    cornice(x, y, w, mul(T, 0.9) if st != 'r' else (228, 224, 214), 6); flood(x, y, w, h); lights()
    x, y, w, h, rs = wallcell(f'{st}_plain', st, 128, 256, 2)
    if st == 'o': [dr.arc([x + 18 + k * 50, y + 60, x + 60 + k * 50, y + 104], 180, 360, fill=T, width=3) for k in range(2)]   # слепи арки
    if st == 'r': [dr.polygon(arch_pts(x + 14 + k * 54, x + 60 + k * 54, y + 70, y + 74, 'round'), fill=(250, 248, 242)) for k in range(2)]
    cornice(x, y, w, mul(T, 0.9) if st != 'r' else (228, 224, 214), 6); flood(x, y, w, h)
    x, y, w, h, rs = wallcell(f'{st}_door', st, 128, 256, 3)   # вход: портал + дървена врата + стенопис (икона) в люнета
    dr.polygon(arch_pts(x + 22, x + 106, y + 120, y + h, 'round'), fill=mul(T, 1.05) if st != 'r' else (226, 220, 206))
    dr.polygon(arch_pts(x + 34, x + 94, y + 150, y + h, 'round'), fill=(30, 26, 24))
    dr.rectangle([x + 38, y + 182, x + 90, y + h - 1], fill=(96, 58, 32)); dr.line([(x + 64, y + 182), (x + 64, y + h)], fill=(60, 36, 20), width=2)
    for k in range(4): dr.rectangle([x + 42, y + 190 + k * 16, x + 86, y + 191 + k * 16], fill=(70, 42, 22))
    dr.pieslice([x + 38, y + 124, x + 90, y + 178], 180, 360, fill=(70, 104, 150)); dr.ellipse([x + 56, y + 132, x + 72, y + 148], fill=(226, 186, 90))   # иконата: синьо + златен ореол
    dr.rectangle([x + 58, y + 148, x + 70, y + 176], fill=(150, 40, 36))
    cornice(x, y, w, mul(T, 0.9) if st != 'r' else (228, 224, 214), 6); flood(x, y, w, h, 0.15, 0.75)
    dn.pieslice([x + 38, y + 124, x + 90, y + 178], 180, 360, fill=(120, 150, 200)); dn.ellipse([x + 56, y + 132, x + 72, y + 148], fill=(255, 220, 130))   # фенерът над входа
    dn.ellipse([x + 58, y + 150, x + 70, y + 162], fill=(255, 220, 150))
    x, y, w, h, rs = wallcell(f'{st}_apse', st, 64, 224, 4)   # апсида: тесен прозорец
    opening(x + 24, x + 40, y + 90, y + 160, 'round', FR, GL, CANDLE, wgrp(st + 'apse'), 3)
    cornice(x, y, w, mul(T, 0.9) if st != 'r' else (228, 224, 214), 5); flood(x, y, w, h); lights()
    x, y, w, h, rs = wallcell(f'{st}_drum', st, 64, 112, 5)   # барабан на купола: прозорец, аркатурен пояс горе
    opening(x + 22, x + 42, y + 34, y + 92, 'round', FR, GL, CANDLE, wgrp(st + 'drum'), 3)
    for k in range(0, 64, 16): dr.arc([x + k, y + 6, x + k + 16, y + 20], 180, 360, fill=T, width=2)
    flood(x, y, w, h, 0.3, 0.55); lights()
    x, y, w, h, rs = wallcell(f'{st}_belfry', st, 128, 128, 6)   # камбанария: отворена арка, камбана в сянка
    dr.polygon(arch_pts(x + 30, x + 98, y + 54, y + 118, 'round'), fill=(26, 22, 20))
    dr.polygon([(x + 52, y + 90), (x + 76, y + 90), (x + 70, y + 62), (x + 58, y + 62)], fill=(150, 116, 52)); dr.ellipse([x + 50, y + 86, x + 78, y + 96], fill=(170, 132, 60))
    cornice(x, y, w, mul(T, 0.9) if st != 'r' else (228, 224, 214), 6); flood(x, y, w, h, 0.35, 0.6)
    dn.polygon([(x + 52, y + 90), (x + 76, y + 90), (x + 70, y + 62), (x + 58, y + 62)], fill=(255, 200, 110)); dn.ellipse([x + 50, y + 86, x + 78, y + 96], fill=(255, 214, 130))   # осветената камбана
    x, y, w, h, rs = wallcell(f'{st}_gable', st, 128, 128, 7)   # фронтон: кръгъл прозорец (окулус)
    dr.ellipse([x + 50, y + 54, x + 78, y + 82], fill=FR); dr.ellipse([x + 54, y + 58, x + 74, y + 78], fill=GL)
    flood(x, y, w, h, 0.25, 0.5); dn.ellipse([x + 54, y + 58, x + 74, y + 78], fill=CANDLE); dg.ellipse([x + 54, y + 58, x + 74, y + 78], fill=wgrp(st + 'gab'))
for st in 'omr': ortho_set(st)

# ---------------------------------------------------------------- католическа: варовик, остри прозорци с витражи, розетка, портал
GLK = (34, 34, 40); FRK = (176, 166, 146)
x, y, w, h, rs = wallcell('k_aisle', 'k', 160, 256, 11)   # страничен кораб: ос 5 × 8 м
opening(x + 54, x + 106, y + 70, y + 210, 'pointed', FRK, GLK, None, wgrp('kaisle'), 5, STAINED, rs)
cornice(x, y, w, (186, 176, 156), 6); flood(x, y, w, h); lights()
x, y, w, h, rs = wallcell('k_clere', 'k', 160, 192, 12)   # горен ред (клерестори): 5 × 6 м
opening(x + 50, x + 110, y + 50, y + 172, 'pointed', FRK, GLK, None, wgrp('kclere'), 5, STAINED, rs)
cornice(x, y, w, (186, 176, 156), 6); flood(x, y, w, h, 0.12, 0.4); lights()
x, y, w, h, rs = wallcell('k_apse', 'k', 96, 448, 13)   # апсида: висок ланцет 3 × 14 м
opening(x + 30, x + 66, y + 110, y + 380, 'pointed', FRK, GLK, None, wgrp('kapse'), 4, STAINED, rs)
cornice(x, y, w, (186, 176, 156), 6); flood(x, y, w, h); lights()
x, y, w, h, rs = wallcell('k_plain', 'k', 160, 256, 14); cornice(x, y, w, (186, 176, 156), 6)
for k in range(3): dr.polygon(arch_pts(x + 14 + k * 46, x + 50 + k * 46, y + 40, y + 46, 'pointed'), outline=FRK)
flood(x, y, w, h)
x, y, w, h, rs = wallcell('k_portal', 'k', 288, 320, 15)   # главният портал: стъпаловидни архиволти, тимпан, двукрила врата
for k, c in enumerate([(184, 174, 152), (166, 156, 136), (190, 180, 160), (160, 150, 130), (180, 170, 150)]):
    dr.polygon(arch_pts(x + 54 + k * 12, x + 234 - k * 12, y + 150 + k * 6, y + h, 'pointed'), fill=c)
dr.polygon(arch_pts(x + 114, x + 174, y + 210, y + h, 'pointed'), fill=(84, 52, 30)); dr.line([(x + 144, y + 214), (x + 144, y + h)], fill=(50, 30, 18), width=3)
dr.rectangle([x + 112, y + 206, x + 176, y + 214], fill=(170, 160, 140))
for k in range(3): dr.ellipse([x + 126 + k * 14, y + 170, x + 136 + k * 14, y + 196], fill=(150, 140, 122))   # фигурите в тимпана
for k in range(-1, 2, 2): dr.rectangle([x + 144 + k * 110 - 6, y + 70, x + 144 + k * 110 + 6, y + h], fill=(188, 178, 158))   # контрафорсите на фасадата
cornice(x, y, w, (186, 176, 156), 8); flood(x, y, w, h, 0.18, 0.8)
dn.polygon(arch_pts(x + 114, x + 174, y + 210, y + h, 'pointed'), fill=(150, 100, 60))
x, y, w, h, rs = wallcell('k_roza', 'k', 288, 256, 16)   # розетката: 6 м кръг, 12 спици, витраж
cx_, cy_, R = x + 144, y + 124, 92
dr.ellipse([cx_ - R - 10, cy_ - R - 10, cx_ + R + 10, cy_ + R + 10], fill=(170, 160, 140))
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse([cx_ - R, cy_ - R, cx_ + R, cy_ + R], fill=255)
mk = np.asarray(m.crop((cx_ - R, cy_ - R, cx_ + R + 1, cy_ + R + 1))) > 0; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; ang = (np.arctan2(yy, xx) + math.pi) / (2 * math.pi); rr = np.hypot(yy, xx) / R
seg = (ang * 24).astype(int) % 24; ring = (rr * 5).astype(int); nite = np.zeros(mk.shape + (3,), np.float32)
pal = np.array(STAINED, np.float32)
for s_ in range(24):
    for r_ in range(6): nite[(seg == s_) & (ring == r_)] = pal[(s_ * 3 + r_ * 5 + (s_ // 2)) % len(pal)]
nite[(np.abs(((ang * 12) % 1) - 0.5) > 0.46) | (np.abs(((rr * 5) % 1) - 0.5) > 0.44)] = (34, 28, 24)   # спиците и пръстените
d0 = np.asarray(img.crop((cx_ - R, cy_ - R, cx_ + R + 1, cy_ + R + 1))).astype(np.float32); d0[mk] = nite[mk] * 0.42 + 16; put(d0, cx_ - R, cy_ - R)
opening(x + 26, x + 58, y + 120, y + 236, 'pointed', FRK, GLK, None, wgrp('kroza1'), 4, STAINED, rs); opening(x + 230, x + 262, y + 120, y + 236, 'pointed', FRK, GLK, None, wgrp('kroza2'), 4, STAINED, rs)
cornice(x, y, w, (186, 176, 156), 6); flood(x, y, w, h, 0.18, 0.5); lights()
d0 = np.asarray(nig.crop((cx_ - R, cy_ - R, cx_ + R + 1, cy_ + R + 1))).astype(np.float32); d0[mk] = nite[mk]; put(d0, cx_ - R, cy_ - R, nig)   # розетката свети винаги (група 0)
x, y, w, h, rs = wallcell('k_tower', 'k', 288, 256, 17)   # кулата: слепи аркади + тесни прозорци
for k in range(5): dr.polygon(arch_pts(x + 20 + k * 52, x + 58 + k * 52, y + 70, y + 230, 'pointed'), fill=(184, 176, 156)); dr.polygon(arch_pts(x + 26 + k * 52, x + 52 + k * 52, y + 80, y + 226, 'pointed'), fill=(164, 156, 138))
opening(x + 132, x + 156, y + 110, y + 200, 'pointed', FRK, GLK, WARM, wgrp('ktow'), 3)
cornice(x, y, w, (186, 176, 156), 8); flood(x, y, w, h, 0.18, 0.4); lights()
x, y, w, h, rs = wallcell('k_belfry', 'k', 288, 256, 18)   # камбанарията: два високи отвора с жалузи + часовник
for k in (0, 1):
    x0 = x + 50 + k * 120; dr.polygon(arch_pts(x0, x0 + 68, y + 110, y + 236, 'pointed'), fill=(28, 26, 26))
    for j in range(y + 126, y + 236, 10): dr.line([(x0 + 4, j), (x0 + 64, j)], fill=(70, 66, 62), width=3)
dr.ellipse([x + 114, y + 18, x + 174, y + 78], fill=(240, 236, 220), outline=(60, 50, 40), width=4)
dr.line([(x + 144, y + 48), (x + 144, y + 26)], fill=(30, 26, 22), width=3); dr.line([(x + 144, y + 48), (x + 160, y + 52)], fill=(30, 26, 22), width=3)
cornice(x, y, w, (186, 176, 156), 8); flood(x, y, w, h, 0.25, 0.45)
dn.ellipse([x + 114, y + 18, x + 174, y + 78], fill=(255, 240, 200)); dn.line([(x + 144, y + 48), (x + 144, y + 26)], fill=(40, 30, 20), width=3); dn.line([(x + 144, y + 48), (x + 160, y + 52)], fill=(40, 30, 20), width=3)

# ---------------------------------------------------------------- американска бяла дървена (p_): дъски, високи прозорци с капаци
GLP = (44, 52, 60); SH = (40, 70, 52)
def p_win(x, y, w, h, name, top=50, bot=150):
    cxw = x + w // 2; dr.rectangle([cxw - 30, y + top, cxw - 20, y + bot], fill=SH); dr.rectangle([cxw + 20, y + top, cxw + 30, y + bot], fill=SH)   # капаците
    opening(cxw - 17, cxw + 17, y + top + 16, y + bot, 'round', (250, 250, 248), GLP, (255, 214, 150), wgrp(name), 3)
    for j in range(y + top + 22, y + bot, 14): dr.line([(cxw - 17, j), (cxw + 17, j)], fill=(240, 240, 236), width=1)
x, y, w, h, rs = wallcell('p_bay', 'p', 128, 208, 21); p_win(x, y, w, h, 'pbay', 44, 170); cornice(x, y, w, (250, 250, 248), 6); flood(x, y, w, h, 0.15, 0.6); lights()
x, y, w, h, rs = wallcell('p_plain', 'p', 128, 208, 22); [dr.rectangle([x + k, y, x + k + 4, y + h], fill=(250, 250, 248)) for k in (0, w - 5)]; cornice(x, y, w, (250, 250, 248), 6); flood(x, y, w, h, 0.15, 0.6)
x, y, w, h, rs = wallcell('p_door', 'p', 128, 208, 23)   # вход: двукрила врата, фронтонче, полукръгло прозорче (ветрило)
dr.polygon([(x + 22, y + 88), (x + 64, y + 62), (x + 106, y + 88)], fill=(250, 250, 248)); dr.rectangle([x + 28, y + 88, x + 100, y + h], fill=(250, 250, 248))
dr.rectangle([x + 38, y + 116, x + 90, y + h - 1], fill=(120, 30, 30)); dr.line([(x + 64, y + 116), (x + 64, y + h)], fill=(80, 20, 20), width=2)
dr.pieslice([x + 40, y + 94, x + 88, y + 140], 180, 360, fill=GLP)
cornice(x, y, w, (250, 250, 248), 6); flood(x, y, w, h, 0.2, 0.75)
dn.pieslice([x + 40, y + 94, x + 88, y + 140], 180, 360, fill=(255, 210, 140)); dn.ellipse([x + 26, y + 120, x + 34, y + 130], fill=(255, 230, 170)); dn.ellipse([x + 94, y + 120, x + 102, y + 130], fill=(255, 230, 170))   # лампите до вратата
x, y, w, h, rs = wallcell('p_tower', 'p', 128, 192, 24)   # кулата: часовник + кръгъл прозорец
dr.ellipse([x + 34, y + 40, x + 94, y + 100], fill=(246, 244, 236), outline=(40, 40, 40), width=4); dr.line([(x + 64, y + 70), (x + 64, y + 48)], fill=(20, 20, 20), width=3); dr.line([(x + 64, y + 70), (x + 80, y + 76)], fill=(20, 20, 20), width=3)
p_win(x, y, w, h, 'ptow', 120, 180); cornice(x, y, w, (250, 250, 248), 6); flood(x, y, w, h, 0.2, 0.5); lights()
dn.ellipse([x + 34, y + 40, x + 94, y + 100], fill=(255, 246, 220)); dn.line([(x + 64, y + 70), (x + 64, y + 48)], fill=(30, 30, 30), width=3); dn.line([(x + 64, y + 70), (x + 80, y + 76)], fill=(30, 30, 30), width=3)
x, y, w, h, rs = wallcell('p_belfry', 'p', 128, 128, 25)   # камбанария с жалузи
dr.polygon(arch_pts(x + 24, x + 104, y + 46, y + 116, 'round'), fill=(250, 250, 248)); dr.polygon(arch_pts(x + 32, x + 96, y + 52, y + 112, 'round'), fill=(40, 44, 48))
for j in range(y + 58, y + 112, 7): dr.line([(x + 32, j), (x + 96, j)], fill=(210, 210, 206), width=2)
cornice(x, y, w, (250, 250, 248), 6); flood(x, y, w, h, 0.3, 0.55)
x, y, w, h, rs = wallcell('p_gable', 'p', 128, 128, 26); dr.pieslice([x + 44, y + 66, x + 84, y + 106], 180, 360, fill=GLP); dr.rectangle([x + 42, y + 86, x + 86, y + 90], fill=(250, 250, 248))
flood(x, y, w, h, 0.2, 0.45); dn.pieslice([x + 44, y + 66, x + 84, y + 106], 180, 360, fill=(255, 210, 140)); dg.pieslice([x + 44, y + 66, x + 84, y + 106], 180, 360, fill=wgrp('pgab'))

# ---------------------------------------------------------------- джамия (d_): светъл камък, двуредови прозорци с решетки, аблак арки, портал
GLD = (36, 40, 46); FRD = (186, 176, 156); TIL = (40, 150, 160)
def ablaq(x0, x1, ys, yb, kind='pointed'):   # редуващи се червено/бели клинове на свода
    P = arch_pts(x0 - 8, x1 + 8, ys, yb, kind); dr.polygon(P, fill=(236, 230, 216))
    c = ((x0 + x1) / 2, ys)
    for t in range(0, 12, 2):
        a0, a1 = math.pi * t / 12, math.pi * (t + 1) / 12; r = (x1 - x0) / 2 + 9
        dr.polygon([c, (c[0] - r * math.cos(a0), c[1] - r * math.sin(a0) * 1.25), (c[0] - r * math.cos(a1), c[1] - r * math.sin(a1) * 1.25)], fill=(176, 70, 56))
x, y, w, h, rs = wallcell('d_bay', 'd', 144, 320, 31)   # ос 4,5 × 10 м: долен правоъгълен прозорец с решетка + горен остър
ablaq(x + 46, x + 98, y + 200, y + 280, 'pointed'); opening(x + 50, x + 94, y + 200, y + 276, 'rect', FRD, GLD, CANDLE, wgrp('dbay1'), 3, grille=True)
opening(x + 56, x + 88, y + 92, y + 150, 'pointed', FRD, GLD, CANDLE, wgrp('dbay2'), 4)
dr.rectangle([x, y + 4, x + w, y + 16], fill=TIL)
for k in range(x + 4, x + w, 12): dr.ellipse([k, y + 6, k + 8, y + 14], fill=(240, 236, 220))   # фриз от плочки
cornice(x, y, w, (210, 200, 180), 4); flood(x, y, w, h); lights()
x, y, w, h, rs = wallcell('d_plain', 'd', 144, 320, 32); dr.rectangle([x, y + 4, x + w, y + 16], fill=TIL)
for k in range(x + 4, x + w, 12): dr.ellipse([k, y + 6, k + 8, y + 14], fill=(240, 236, 220))
cornice(x, y, w, (210, 200, 180), 4); flood(x, y, w, h)
x, y, w, h, rs = wallcell('d_arch', 'd', 128, 176, 33)   # аркада на портика (4 × 5,5 м): отворена арка, колони, фенер
ablaq(x + 18, x + 110, y + 76, y + h); dr.polygon(arch_pts(x + 18, x + 110, y + 76, y + h, 'pointed'), fill=(46, 40, 36))
dr.rectangle([x + 18, y + 120, x + 110, y + h - 1], fill=(60, 54, 48)); dr.rectangle([x + 40, y + 126, x + 88, y + h - 1], fill=(30, 52, 60))   # стената отзад с плочки
dr.line([(x + 64, y + 40), (x + 64, y + 96)], fill=(30, 30, 30), width=1); dr.ellipse([x + 58, y + 96, x + 70, y + 110], fill=(170, 140, 80))
for k in (0, w - 10): dr.rectangle([x + k, y + 70, x + k + 10, y + h], fill=(232, 228, 218))
cornice(x, y, w, (210, 200, 180), 5); flood(x, y, w, h, 0.2, 0.7)
dn.rectangle([x + 18, y + 120, x + 110, y + h - 1], fill=(150, 110, 60)); dn.ellipse([x + 54, y + 92, x + 74, y + 114], fill=(255, 220, 140))   # фенерът свети
x, y, w, h, rs = wallcell('d_portal', 'd', 192, 320, 34)   # монументалният портал (пищак): рамка с плочки, мукарнас, врата
dr.rectangle([x + 10, y + 20, x + w - 10, y + h], fill=(206, 198, 180)); dr.rectangle([x + 18, y + 28, x + w - 18, y + h], fill=TIL)
dr.polygon(arch_pts(x + 34, x + w - 34, y + 120, y + h, 'pointed'), fill=(230, 224, 210))
for r_ in range(5):   # мукарнас: редове ниши
    for k in range(5 - r_ // 2):
        xx = x + 44 + r_ * 6 + k * (104 - r_ * 12) // max(1, 4 - r_ // 2); dr.polygon(arch_pts(xx, xx + 14, y + 78 + r_ * 16, y + 90 + r_ * 16, 'pointed'), fill=(190, 182, 164))
dr.polygon(arch_pts(x + 66, x + w - 66, y + 200, y + h, 'pointed'), fill=(80, 50, 30)); dr.line([(x + 96, y + 206), (x + 96, y + h)], fill=(50, 30, 18), width=2)
for k in range(8): dr.rectangle([x + 24 + k * 18, y + 36, x + 34 + k * 18, y + 46], fill=(240, 236, 220))
cornice(x, y, w, (210, 200, 180), 6); flood(x, y, w, h, 0.2, 0.8)
dn.polygon(arch_pts(x + 66, x + w - 66, y + 200, y + h, 'pointed'), fill=(190, 130, 70))
x, y, w, h, rs = wallcell('d_drum', 'd', 80, 96, 35); opening(x + 30, x + 50, y + 30, y + 80, 'pointed', FRD, GLD, CANDLE, wgrp('ddrum'), 3); flood(x, y, w, h, 0.3, 0.55); lights()
x, y, w, h, rs = wallcell('d_minare', 'd', 96, 256, 36)   # минаре: канелюри (вертикални ръбове)
for k in range(0, w, 12): dr.line([(x + k, y), (x + k, y + h)], fill=(196, 188, 168), width=2)
flood(x, y, w, h, 0.1, 0.4)
x, y, w, h = cell('d_balkon', 96, 32); put(ashlar(w, h, np.random.RandomState(37), (226, 218, 200), 8), x, y)   # балконът (шерефе): решетка; нощем — пръстен лампи
for k in range(x + 2, x + w, 8): dr.polygon(arch_pts(k, k + 6, y + 12, y + 28, 'pointed'), fill=(140, 130, 112))
dn.rectangle([x, y, x + w - 1, y + h - 1], fill=(120, 96, 60))
for k in range(x + 4, x + w, 12): dn.ellipse([k, y + 10, k + 6, y + 18], fill=(255, 236, 180))
x, y, w, h = cell('d_friz', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=TIL)
for k in range(x, x + w, 16): dr.polygon([(k + 8, y + 4), (k + 15, y + 16), (k + 8, y + 28), (k + 1, y + 16)], fill=(244, 238, 220)); dr.ellipse([k + 5, y + 13, k + 11, y + 19], fill=(200, 60, 50))

# ---------------------------------------------------------------- покриви и куполи 128² (куполите: една „долька“ — играта повтаря по u; нощем осветени отдолу)
def roofcell(name, col, kind, glow=None, seed=0):
    x, y, w, h = cell(name, 128, 128); rs = np.random.RandomState(crc(name) + seed); a = base(w, h, col, 10, rs)
    if kind == 'keremidi':   # керемиди: редове с вълна
        for r in range(0, h, 10):
            a[r:r + 2] *= 0.7
            for k in range((r // 10 % 2) * 8, w, 16): a[r:r + 10, k:k + 2] *= 0.82
    elif kind == 'shisti':   # шисти (каменни плочи)
        for r in range(0, h, 8):
            a[r] *= 0.72
            for k in range((r // 8 % 2) * 6, w, 12): a[r:r + 8, k] *= 0.8
    elif kind == 'shindle':
        for r in range(0, h, 7):
            a[r] *= 0.68
            for k in range(rs.randint(0, 10), w, rs.randint(10, 16)): a[r:r + 7, k] *= 0.8
    elif kind == 'olovo':   # оловни/медни листа: вертикални шевове (ръбовете на дольката)
        for k in range(0, w, 32): a[:, k:k + 3] *= 0.75; a[:, k + 3:k + 5] *= 1.12
        a *= np.linspace(1.08, 0.9, h)[:, None, None]
    elif kind == 'zlato':
        a *= (0.8 + 0.4 * np.sin(np.linspace(0, math.pi, w)))[None, :, None]; a[:, :3] *= 0.7
    elif kind == 'zvezdi':   # синьо със златни звезди (руски купол)
        for _ in range(30):
            sx, sy = rs.randint(4, w - 4), rs.randint(4, h - 4); a[sy - 2:sy + 3, sx] = (230, 190, 80); a[sy, sx - 2:sx + 3] = (230, 190, 80)
        a[:, :3] *= 0.7
    elif kind == 'plochi':
        for r in range(0, h, 16): a[r] *= 0.8; a[:, r] *= 0.8
    put(a, x, y)
    if glow is not None: lo, hi = glow; flood(x, y, w, h, lo, hi, 1.0)
    else: put(np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.06, x, y, nig)
    return x, y, w, h
roofcell('keremidi', (176, 84, 52), 'keremidi', seed=1); roofcell('keremidi_tamni', (140, 72, 50), 'keremidi', seed=2)
roofcell('shisti', (78, 86, 98), 'shisti', seed=3); roofcell('shindle', (70, 70, 74), 'shindle', seed=4)
roofcell('kub_olovo', (128, 134, 140), 'olovo', (0.12, 0.55)); roofcell('kub_med', (92, 150, 128), 'olovo', (0.12, 0.55))
roofcell('kub_zlato', (214, 170, 72), 'zlato', (0.25, 0.8)); roofcell('kub_sin', (40, 70, 150), 'zvezdi', (0.15, 0.6)); roofcell('kub_zelen', (60, 120, 80), 'olovo', (0.12, 0.5))
roofcell('olovo', (120, 126, 132), 'olovo')   # обикновени ламарини (покрив на кула, без прожектор)
x, y, w, h = roofcell('spire_k', (80, 88, 100), 'shisti', (0.08, 0.35), 5)   # готическият шпил
x, y, w, h = cell('spire_p', 64, 256); a = base(w, h, (244, 244, 240), 4, np.random.RandomState(6)); a *= (0.82 + 0.25 * np.sin(np.linspace(0, math.pi, w)))[None, :, None]
for r in range(h - 1, 0, -6): a[r] *= 0.88
put(a, x, y); flood(x, y, w, h, 0.15, 0.7, 1.2)
roofcell('plochi', (190, 182, 166), 'plochi'); roofcell('cokal', (150, 142, 128), 'plochi', seed=7)
x, y, w, h = cell('cokal_k', 128, 32); put(ashlar(w, h, np.random.RandomState(8), (156, 148, 134), 10), x, y); flood(x, y, w, h, 0.4, 0.6)
# ---------------------------------------------------------------- символи и дребни
x, y, w, h = cell('zlato_svet', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(220, 178, 80)); dr.rectangle([x, y, x + 6, y + h], fill=(250, 220, 140))
dn.rectangle([x, y, x + w, y + h], fill=(255, 214, 120))   # кръстове, полумесеци — светят винаги
x, y, w, h = cell('bql_svet', 32, 32); dr.rectangle([x, y, x + w, y + h], fill=(236, 236, 230)); dn.rectangle([x, y, x + w, y + h], fill=(255, 240, 210))
for k, c in {'bql': (240, 240, 236), 'tamen': (40, 40, 42), 'tamno_dyrvo': (90, 60, 40), 'kamak_svetal': (210, 202, 184), 'tuhla': (166, 80, 50)}.items():
    x, y, w, h = cell(k, 32, 32); put(base(w, h, c, 8, np.random.RandomState(crc(k))), x, y)
    put(np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.35 * FLOOD, x, y, nig)   # корнизи, контрафорси — слабо осветени

# ================================================================== край: ръбове (PAD), фон нощ ~6 %, алфа = 255 − група
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.06).astype('uint8'))); dn = ImageDraw.Draw(nig)
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp):
        reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
