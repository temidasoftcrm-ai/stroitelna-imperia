# Атлас 2048² за НАШИТЕ градски сгради (nash_gradski.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта → един материал „nash_gradski“ в играта (нощем: emissiveIntensity = winK × нощта).
# Фасадите са модули „една ос × един етаж“ (3 × 3,25 м = 96 × 104 px) в 10 облика; всеки облик — 5 нощни варианта
# (светло топло / тъмно / полуспусната щора / студено (телевизор) / тъмно) → в играта прозорците светят разбъркано.
# Към всеки облик: гладка стена, партер (1 ос × 4 м), врата и LOD блок 4 оси × 4 етажа (за LOD1 — малко квадчета, верен брой прозорци).
# Партерът: витрини (европейски/американски), офис входове, банкова врата, надписи — ИЗМИСЛЕНИ имена/марки.
# Под светлините на нощната карта — тъмно копие на дневния цвят (~15 %), както при къщите и офисите.
#   python3 nash_atlas_gradski.py <atlas.png> <nosht.png> <atlas.json>
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def fit(t, w, sz, f=FB):
    while sz > 8 and F(sz, f).getlength(t) > w * 0.88: sz -= 1
    return F(sz, f)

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
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def grad(x0, y0, x1, y1, col, top, bot, im=None):   # вертикален преход (светлото горе)
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a += np.linspace(top, bot, y1 - y0)[:, None, None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))

# ================================================================== стени
def brick(x, y, w, h, col, mortar, seed, course=3):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = mortar
    for r in range(0, h, course):
        off = (r // course % 2) * 4
        for k in range(-off, w, 8):
            c = np.array(col) * (0.86 + rs.rand() * 0.26) + rs.randint(-6, 6, 3)
            a[r:min(h, r + course - 1), max(0, k):max(0, min(w, k + 7))] = c
    a += ((rs.rand(h, w) - 0.5) * 10)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def stone_blocks(x, y, w, h, col, seed, bh=13, joint=None):
    noise(x, y, w, h, col, 12, seed); j = joint or dk(col, 0.8)
    for r in range(0, h, bh):
        dr.line([(x, y + r), (x + w, y + r)], fill=j, width=1)
        for k in range(((r // bh) % 2) * 16, w, 32): dr.line([(x + k, y + r), (x + k, y + min(h, r + bh))], fill=j, width=1)

# стиловете: стена, рамка, обрамчване; вид на прозореца
STY = {
    'tc': dict(wall=(152, 64, 48), mortar=(190, 176, 160), frame=(236, 232, 222), trim=(214, 204, 184), kind='brick'),      # червена тухла (САЩ)
    'tk': dict(wall=(106, 64, 46), mortar=(170, 156, 140), frame=(44, 62, 50), trim=(196, 184, 160), kind='brick_arch'),   # кафява тухла, сводести прозорци
    'bs': dict(wall=(112, 78, 62), frame=(46, 36, 30), trim=(92, 62, 50), kind='brownstone'),                              # бруклински кафяв камък
    'me': dict(wall=(226, 214, 186), frame=(244, 242, 236), trim=(242, 236, 222), kind='eu'),                              # кремава мазилка (Европа)
    'mp': dict(wall=(214, 168, 110), frame=(244, 242, 236), trim=(240, 230, 210), kind='eu'),                              # охра мазилка (Европа)
    'ka': dict(wall=(208, 200, 182), frame=(70, 58, 40), trim=(222, 216, 200), kind='stone'),                              # варовик (банка/обществена)
    'mo': dict(wall=(214, 214, 210), frame=(66, 68, 72), trim=(190, 190, 186), kind='modern'),                             # модерна светла (жилищна)
    'mt': dict(wall=(86, 90, 96), frame=(196, 198, 200), trim=(120, 124, 130), kind='modern_dark'),                       # модерна тъмна облицовка
    'st': dict(wall=(70, 96, 112), frame=(150, 158, 166), trim=(60, 66, 74), kind='glass'),                                # стъклена стена (офис/кула)
    'ol': dict(wall=(222, 222, 218), frame=(90, 96, 104), trim=(200, 200, 196), kind='ribbon'),                            # офис с ленти
}
MW, MH = 96, 104   # модул: 3 м × 3,25 м
NV = ['w', 't', 'p', 'c', 't']   # нощните варианти на модулите (3 от 5 светят)
NV_OF = ['o', 'o', 't', 'w', 't']   # офисите: студено бяло

def wall_fill(st, x, y, w, h, seed):
    s = STY[st]; k = s['kind']
    if k.startswith('brick'): brick(x, y, w, h, s['wall'], s['mortar'], seed)
    elif k == 'brownstone': noise(x, y, w, h, s['wall'], 10, seed); [dr.line([(x, y + r), (x + w, y + r)], fill=dk(s['wall'], 0.9), width=1) for r in range(0, h, 26)]
    elif k == 'stone': stone_blocks(x, y, w, h, s['wall'], seed)
    elif k == 'eu': noise(x, y, w, h, s['wall'], 9, seed)
    elif k == 'modern': noise(x, y, w, h, s['wall'], 6, seed); [dr.line([(x + q, y), (x + q, y + h)], fill=dk(s['wall'], 0.93), width=1) for q in (0, w // 2)]
    elif k == 'modern_dark': noise(x, y, w, h, s['wall'], 6, seed); [dr.line([(x, y + r), (x + w, y + r)], fill=dk(s['wall'], 0.8), width=1) for r in (0, h // 2)]; [dr.line([(x + q, y), (x + q, y + h)], fill=dk(s['wall'], 0.8), width=1) for q in (0, w // 3, 2 * w // 3)]
    elif k == 'glass': grad(x, y, x + w, y + h, s['wall'], 26, -16)
    else: noise(x, y, w, h, s['wall'], 6, seed)

def glass(x0, y0, x1, y1, night, seed, cur=True, muntin=None, mcol=(240, 240, 236), office=False):
    # стъкло с отражение на небето; night: w топло, c студено, p полуспусната щора, o офис (бяло), t тъмно
    rs = np.random.RandomState(seed)
    grad(x0, y0, x1, y1, (78, 98, 116), 34, -16)
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=(146, 166, 182), width=2)
    hascur = cur and rs.rand() < 0.65
    if hascur: dr.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=(172, 176, 178))
    if night != 't':
        col = {'w': (255, 212, 146), 'p': (255, 206, 140), 'c': (170, 196, 255), 'o': (186, 198, 214)}[night]
        a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(1.0, 0.7, y1 - y0)[:, None, None]
        nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))
        if hascur: dn.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=dk(col, 0.78))
        if night == 'p':
            yy = y0 + (y1 - y0) // 2; dr.rectangle([x0, y0, x1, yy], fill=(196, 190, 176)); dn.rectangle([x0, y0, x1, yy], fill=(70, 56, 38))
            [dr.line([(x0, k), (x1, k)], fill=(170, 164, 150), width=1) for k in range(y0, yy, 4)]
        if office:
            for k in range(2): px = x0 + rs.randint(max(1, x1 - x0 - 10)); dn.rectangle([px, y1 - 8, px + 9, y1], fill=dk(col, 0.4))   # бюрата
        else:
            for k in range(rs.randint(1, 3)): px = x0 + rs.randint(max(1, x1 - x0 - 10)); dn.rectangle([px, y1 - 6 - rs.randint(14), px + 8, y1], fill=dk(col, 0.45))
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2)

def modul(st, x, y, w, h, night, seed, ground=False):
    s = STY[st]; k = s['kind']; wall_fill(st, x, y, w, h, seed); fr = s['frame']; tr = s['trim']
    X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    if k == 'brick':   # двукрилен прозорец, каменен трегер и перваз
        x0, x1, y0, y1 = X(.29), X(.71), Y(.24), Y(.8)
        dr.rectangle([x0 - 4, y0 - 9, x1 + 4, y0 - 2], fill=tr); dr.rectangle([x0 - 3, y1, x1 + 3, y1 + 5], fill=tr)
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, night, seed, muntin={'h': [0.5]}, mcol=fr)
    elif k == 'brick_arch':   # сводест прозорец с тухлен свод
        x0, x1, y0, y1 = X(.3), X(.7), Y(.2), Y(.8)
        dr.ellipse([x0 - 5, y0 - 5, x1 + 5, y0 + (x1 - x0) + 5], fill=tr); dr.rectangle([x0 - 3, y1, x1 + 3, y1 + 5], fill=tr)
        dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=fr); dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=fr)
        glass(x0 + 3, y0 + 8, x1 - 3, y1 - 3, night, seed, muntin={'h': [0.45], 'v': [0.5]}, mcol=fr)
    elif k == 'brownstone':   # висок прозорец с тежка каменна „вежда“
        x0, x1, y0, y1 = X(.3), X(.7), Y(.2), Y(.84)
        dr.rectangle([x0 - 7, y0 - 13, x1 + 7, y0 - 3], fill=dk(s['wall'], 1.18)); dr.rectangle([x0 - 7, y0 - 4, x1 + 7, y0 - 2], fill=dk(s['wall'], 0.7))
        dr.rectangle([x0 - 4, y1, x1 + 4, y1 + 5], fill=dk(s['wall'], 1.12))
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, night, seed, muntin={'h': [0.5]}, mcol=fr)
    elif k == 'eu':   # класически прозорец с обрамчване, фронтонче и пояс под перваза
        x0, x1, y0, y1 = X(.3), X(.7), Y(.22), Y(.8)
        dr.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 2], fill=tr); dr.polygon([(x0 - 8, y0 - 6), (x1 + 8, y0 - 6), ((x0 + x1) // 2, y0 - 16)], fill=tr)
        dr.line([(x0 - 8, y0 - 6), (x1 + 8, y0 - 6)], fill=dk(tr, 0.75), width=2)
        dr.rectangle([x0 - 7, y1 + 2, x1 + 7, y1 + 6], fill=dk(tr, 0.9)); dr.rectangle([x, Y(.96), x + w, y + h], fill=dk(s['wall'], 0.92))
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, night, seed, muntin={'v': [0.5], 'h': [0.32]}, mcol=fr)
    elif k == 'stone':   # висок сводест прозорец в каменна стена с ключов камък
        x0, x1, y0, y1 = X(.28), X(.72), Y(.12), Y(.86)
        dr.ellipse([x0 - 5, y0 - 5, x1 + 5, y0 + (x1 - x0) + 5], fill=dk(tr, 0.86)); dr.rectangle([x0 + (x1 - x0) // 2 - 4, y0 - 7, x0 + (x1 - x0) // 2 + 4, y0 + 4], fill=tr)
        dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=fr); dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=fr)
        glass(x0 + 3, y0 + 9, x1 - 3, y1 - 3, night, seed, cur=False, muntin={'h': [0.3, 0.65], 'v': [0.5]}, mcol=fr)
        dr.rectangle([x0 - 5, y1, x1 + 5, y1 + 5], fill=tr)
    elif k == 'modern':   # френски прозорец до пода (балконът е отделна плоча в геометрията)
        x0, x1, y0, y1 = X(.12), X(.88), Y(.1), Y(.96)
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 2, night, seed, muntin={'v': [0.45]}, mcol=fr)
        dr.rectangle([x, Y(.96), x + w, y + h], fill=dk(s['wall'], 0.85))
    elif k == 'modern_dark':   # тесен висок прозорец със светла рамка + плътно табло
        x0, x1, y0, y1 = X(.18), X(.62), Y(.1), Y(.9)
        dr.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=fr); glass(x0, y0, x1, y1, night, seed, muntin={'h': [0.7]}, mcol=fr)
        dr.rectangle([X(.68), Y(.1), X(.9), Y(.9)], fill=dk(s['wall'], 1.25))
    elif k == 'glass':   # окачена стъклена фасада: 2 панела + плътна ивица при плочата
        nv = 'o' if night in ('w', 'c', 'p') else night
        glass(x, y, x + w, Y(.8), nv, seed, cur=False, office=True)
        grad(x, Y(.8), x + w, y + h, s['trim'], 8, -8)
        for q in (0, w // 2, w - 2): dr.rectangle([x + q, y, x + q + 2, y + h], fill=fr)
        dr.rectangle([x, Y(.8), x + w, Y(.8) + 2], fill=fr)
    elif k == 'ribbon':   # хоризонтална лента прозорци + бетонен парапет
        nv = 'o' if night in ('w', 'c', 'p') else night
        glass(x, Y(.08), x + w, Y(.64), nv, seed, cur=False, office=True, muntin={'v': [0.33, 0.66]}, mcol=fr)
        dr.rectangle([x, Y(.64), x + w, Y(.66)], fill=fr)
    dn.rectangle([x, y, x, y], fill=(0, 0, 0))

newrow()
for st in STY:   # модулите: 10 облика × 5 нощни варианта
    for v in range(5):
        x, y, w, h = cell(f'{st}_m{v}', MW, MH); modul(st, x, y, w, h, (NV_OF if st in ('st', 'ol') else NV)[v], 100 + list(STY).index(st) * 10 + v)
newrow()
for st in STY:   # гладка стена (без прозорец) — калкани, асансьорни кули, ъгли
    x, y, w, h = cell(f'{st}_stena', MW, MH); wall_fill(st, x, y, w, h, 300 + list(STY).index(st))
# ---------- партер на облика (1 ос × 4 м): по-висок прозорец (3 нощни варианта) и входна врата
for st in STY:
    s = STY[st]
    for v, nv in enumerate(['w', 't', 'c']):
        x, y, w, h = cell(f'{st}_p{v}', MW, 128)
        if s['kind'] in ('eu', 'stone'): stone_blocks(x, y, w, h, dk(s['wall'], 0.94), 400 + v, bh=16, joint=dk(s['wall'], 0.7))   # рустика
        else: wall_fill(st, x, y, w, h, 400 + v)
        if s['kind'] in ('glass', 'ribbon', 'modern', 'modern_dark'):   # стъклен партер (фоайе/магазин)
            dr.rectangle([x + 4, y + 10, x + w - 4, y + h - 4], fill=s['frame']); glass(x + 7, y + 13, x + w - 7, y + h - 6, 'o' if nv != 't' else 't', 450 + v, cur=False, office=True, muntin={'v': [0.5]}, mcol=s['frame'])
        else:
            x0, x1, y0, y1 = x + 26, x + w - 26, y + 34, y + h - 20
            dr.rectangle([x0 - 4, y0 - 6, x1 + 4, y1 + 4], fill=dk(s['trim'], 0.95)); dr.rectangle([x0, y0, x1, y1], fill=s['frame']); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, nv, 460 + v, muntin={'h': [0.5]}, mcol=s['frame'])
            for k in range(0, x1 - x0 - 2, 6): dr.line([(x0 + 3 + k, y0 + 3), (x0 + 3 + k, y1 - 3)], fill=(40, 40, 42), width=1)   # решетка на партера
newrow()
DOOR = {'tc': (64, 44, 34), 'tk': (40, 60, 48), 'bs': (70, 40, 30), 'me': (96, 64, 40), 'mp': (60, 80, 70), 'ka': (120, 90, 40), 'mo': (60, 62, 66), 'mt': (40, 42, 46), 'st': (60, 62, 66), 'ol': (60, 62, 66)}
for st in STY:   # входна врата (двукрила, с горно стъкло и лампа)
    s = STY[st]; c = DOOR[st]
    x, y, w, h = cell(f'{st}_vrata', MW, 128); wall_fill(st, x, y, w, h, 500 + list(STY).index(st))
    if s['kind'] in ('glass', 'ribbon', 'modern', 'modern_dark'):
        dr.rectangle([x + 10, y + 26, x + w - 10, y + h], fill=(70, 72, 76)); glass(x + 14, y + 30, x + w - 14, y + h - 2, 'w', 520, cur=False, muntin={'v': [0.5]}, mcol=(70, 72, 76))
        dr.rectangle([x + 4, y + 16, x + w - 4, y + 24], fill=(50, 52, 56)); dn.rectangle([x + 10, y + 22, x + w - 10, y + 24], fill=(255, 236, 200))
        dr.text((x + w // 2, y + 10), str(12 + list(STY).index(st) * 7), font=F(10), fill=(240, 240, 240), anchor='mm')
        continue
    x0, x1, y0 = x + 22, x + w - 22, y + 22
    dr.rectangle([x0 - 6, y0 - 6, x1 + 6, y + h], fill=s['trim'])
    dr.rectangle([x0, y0, x1, y0 + 20], fill=(90, 110, 124)); dn.rectangle([x0, y0, x1, y0 + 20], fill=(230, 190, 120))   # горното стъкло (светло нощем)
    dr.rectangle([x0, y0 + 22, x1, y + h], fill=c); xm = (x0 + x1) // 2; dr.line([(xm, y0 + 22), (xm, y + h)], fill=dk(c, 0.6), width=2)
    for q in (x0 + 5, xm + 5):
        for r in range(2): dr.rectangle([q, y0 + 30 + r * 36, q + (x1 - x0) // 2 - 10, y0 + 60 + r * 36], outline=dk(c, 0.7), width=2)
    for q in (x0 - 14, x1 + 8): dr.rectangle([q, y0 + 26, q + 6, y0 + 36], fill=(230, 220, 190)); dn.rectangle([q, y0 + 26, q + 6, y0 + 36], fill=(255, 222, 160))   # лампите
    dr.text((xm, y0 - 12), str(17 + list(STY).index(st) * 5), font=F(10), fill=dk(s['trim'], 0.4), anchor='mm')   # измислен номер

# ---------- витрини (2 оси × 4 м): тента с надпис, витрини със стоки; нощем — витрините и надписът светят. ИМЕНАТА — измислени.
SHOPS = [('eu', 'ПЕКАРНА', (150, 40, 36), (250, 236, 214)), ('eu', 'КАФЕ ЛИПА', (36, 80, 60), (240, 230, 200)), ('eu', 'BISTRO NOVA', (40, 44, 70), (240, 214, 140)), ('eu', 'ЦВЕТЯ', (110, 50, 90), (250, 240, 240)),
         ('us', "SAL'S DELI", (30, 90, 50), (250, 246, 230)), ('us', 'CORNER MARKET', (150, 30, 30), (255, 244, 220)), ('us', 'LAUNDRY', (30, 70, 140), (240, 246, 255)), ('us', 'PIZZA 7', (190, 110, 20), (40, 24, 10))]
for i, (rg, name, sc, tc) in enumerate(SHOPS):
    x, y, w, h = cell(f'mag_{rg}{i % 4}', 192, 128); rs = np.random.RandomState(600 + i)
    noise(x, y, w, h, (58, 56, 54) if rg == 'us' else (196, 186, 168), 8, 610 + i)
    dr.rectangle([x, y + 6, x + w, y + 32], fill=sc); f_ = fit(name, w, 20); dr.text((x + w // 2, y + 19), name, font=f_, fill=tc, anchor='mm'); dn.text((x + w // 2, y + 19), name, font=f_, fill=dk(tc, 0.95), anchor='mm')
    dr.rectangle([x, y + 34, x + w, y + 40], fill=dk(sc, 0.7))
    for q in range(3):   # витрините и вратата в средата
        x0, x1 = x + 6 + q * 62, x + 6 + q * 62 + 56; y0, y1 = y + 46, y + h - 6 if q == 1 else y + h - 22
        dr.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=(40, 40, 42)); glass(x0, y0, x1, y1, 'w', 620 + i * 3 + q, cur=False, muntin={'v': [0.5]} if q == 1 else None, mcol=(40, 40, 42))
        if q != 1:
            for g in range(5): gx = x0 + 3 + rs.randint(x1 - x0 - 12); gh = 6 + rs.randint(14); gc = tuple(int(c) for c in rs.randint(60, 230, 3)); dr.rectangle([gx, y1 - gh, gx + 8, y1], fill=gc); dn.rectangle([gx, y1 - gh, gx + 8, y1], fill=dk(gc, 0.8))
            dr.rectangle([x0 - 2, y1 + 2, x1 + 2, y + h], fill=(70, 68, 66))
for k, (name, sub) in enumerate([('ARKONA', 'ОФИСИ'), ('VEGA PLAZA', 'OFFICES')]):   # офис вход (2 оси): стъкло, козирка с надпис
    x, y, w, h = cell(f'of_vhod{k}', 192, 128); noise(x, y, w, h, (60, 62, 66), 6, 700 + k)
    dr.rectangle([x, y + 4, x + w, y + 30], fill=(36, 38, 42)); f_ = fit(name, w, 20); dr.text((x + w // 2, y + 17), name, font=f_, fill=(236, 240, 246), anchor='mm'); dn.text((x + w // 2, y + 17), name, font=f_, fill=(236, 244, 255), anchor='mm')
    glass(x + 6, y + 36, x + w - 6, y + h - 2, 'o', 710 + k, cur=False, office=True, muntin={'v': [0.25, 0.5, 0.75], 'h': [0.15]}, mcol=(90, 94, 100))
    dr.text((x + w // 2, y + 46), sub, font=F(9), fill=(220, 224, 230), anchor='mm')
newrow()
# ---------- покриви 256²: битум, чакъл, керемиди, шисти (мансарда), мед (патина), дъски (покривна градина)
x, y, w, h = cell('krov_bitum', 256, 256); noise(x, y, w, h, (92, 92, 94), 18, 800); rs = np.random.RandomState(801)
for k in range(10): px, py = rs.randint(w - 60), rs.randint(h - 40); dr.rectangle([x + px, y + py, x + px + 30 + rs.randint(30), y + py + 14 + rs.randint(26)], fill=dk((92, 92, 94), 0.8 + rs.rand() * 0.4))
for k in range(0, w, 64): dr.line([(x + k, y), (x + k, y + h)], fill=(80, 80, 82), width=2)
x, y, w, h = cell('krov_chakal', 256, 256); noise(x, y, w, h, (150, 146, 138), 50, 802)
KER = {'keremidi': (164, 72, 50), 'shist': (70, 76, 88), 'med': (96, 150, 130)}
for n_, c in KER.items():
    x, y, w, h = cell(n_, 256, 256); noise(x, y, w, h, c, 16, 810 + len(n_))
    if n_ == 'keremidi':
        for r in range(0, h, 12):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.62), width=2)
            for k in range(((r // 12) % 2) * 6, w, 12): dr.arc([x + k - 6, y + r - 2, x + k + 6, y + r + 8], 0, 180, fill=dk(c, 1.2), width=1)
    elif n_ == 'shist':
        for r in range(0, h, 10):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.66), width=1)
            for k in range(((r // 10) % 2) * 8, w, 16): dr.line([(x + k, y + r), (x + k, y + r + 10)], fill=dk(c, 0.75), width=1)
    else:
        for k in range(0, w, 16): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.78), width=2); dr.line([(x + k + 2, y), (x + k + 2, y + h)], fill=dk(c, 1.15), width=1)
x, y, w, h = cell('deck', 128, 128); noise(x, y, w, h, (150, 112, 76), 14, 820); [dr.line([(x, y + k), (x + w, y + k)], fill=(110, 80, 52), width=1) for k in range(0, h, 8)]
x, y, w, h = cell('zelenina', 128, 128); noise(x, y, w, h, (60, 104, 50), 46, 821)
rs = np.random.RandomState(822)
for k in range(40): px, py, r = rs.randint(w), rs.randint(h), 4 + rs.randint(8); dr.ellipse([x + px - r, y + py - r, x + min(w - 1, px + r), y + min(h - 1, py + r)], fill=(70 + rs.randint(30), 120 + rs.randint(40), 50 + rs.randint(20)))
newrow()
# ---------- детайли: корнизи, метал, бетон, климатици, водна кула, стъпала, парапети, пожарна стълба, тента, мансардни прозорци
x, y, w, h = cell('korniz_svetal', 128, 48); noise(x, y, w, h, (226, 220, 204), 8, 900); [dr.rectangle([x + k, y + 30, x + k + 5, y + 38], fill=(190, 184, 170)) for k in range(2, w, 10)]; dr.line([(x, y + 26), (x + w, y + 26)], fill=(180, 174, 160), width=2)
x, y, w, h = cell('korniz_tamen', 128, 48); noise(x, y, w, h, (58, 52, 48), 8, 901); [dr.rectangle([x + k, y + 28, x + k + 4, y + 40], fill=(86, 78, 72)) for k in range(2, w, 9)]; dr.line([(x, y + 22), (x + w, y + 22)], fill=(90, 82, 76), width=2)   # металният корниз (САЩ) със зъбци
for k in range(0, w, 32): dr.rectangle([x + k + 12, y + 6, x + k + 20, y + 20], fill=(80, 72, 66))
x, y, w, h = cell('korniz_bs', 128, 48); noise(x, y, w, h, (96, 66, 52), 8, 902); [dr.rectangle([x + k, y + 28, x + k + 5, y + 38], fill=(76, 50, 40)) for k in range(2, w, 10)]
for n_, c in (('metal_tamen', (40, 42, 46)), ('metal_svetal', (170, 174, 178)), ('beton', (176, 174, 168)), ('kamak_svetal', (218, 212, 196)), ('stalbi', (150, 112, 92))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 10, 910 + len(n_))
    if n_ == 'stalbi': [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.7), width=2) for k in range(0, h, 16)]
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 920); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('voda', 64, 64); noise(x, y, w, h, (120, 90, 60), 12, 921); [dr.line([(x + k, y), (x + k, y + h)], fill=(90, 66, 44), width=1) for k in range(0, w, 6)]; [dr.line([(x, y + k), (x + w, y + k)], fill=(50, 50, 52), width=2) for k in (10, 32, 54)]   # водната кула (дъски + обръчи)
x, y, w, h = cell('ograda_metal', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(64, 52, 46)); dr.rectangle([x, y, x + w - 1, y + 4], fill=(26, 26, 28)); dr.rectangle([x, y + h - 5, x + w - 1, y + h - 1], fill=(26, 26, 28))   # парапет на пожарната стълба
for k in range(2, w, 7): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(30, 30, 32))
x, y, w, h = cell('stalba_metal', 48, 128); dr.rectangle([x, y, x + w, y + h], fill=(70, 56, 48)); [dr.rectangle([x, y + k, x + w, y + k + 3], fill=(28, 28, 30)) for k in range(0, h, 10)]; dr.rectangle([x, y, x + 4, y + h], fill=(24, 24, 26)); dr.rectangle([x + w - 5, y, x + w, y + h], fill=(24, 24, 26))
x, y, w, h = cell('par_staklo', 128, 48); grad(x, y, x + w, y + h, (150, 172, 184), 20, -10); dr.rectangle([x, y, x + w - 1, y + 4], fill=(196, 200, 204)); dr.line([(x + 10, y + 40), (x + 40, y + 10)], fill=(200, 216, 226), width=3)
for k in range(0, w, 32): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(196, 200, 204))
x, y, w, h = cell('par_kovan', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(120, 116, 108)); dr.rectangle([x, y, x + w - 1, y + 4], fill=(30, 30, 32))   # кован парапет (френски балкон)
for k in range(3, w, 8): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(32, 32, 34)); dr.arc([x + k - 2, y + 18, x + k + 6, y + 28], 0, 360, fill=(32, 32, 34))
for k, c in enumerate([(176, 40, 40), (30, 90, 60), (40, 60, 120)]):   # тенти с ивици
    x, y, w, h = cell(f'tenta{k}', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(236, 232, 222))
    for q in range(0, w, 16): dr.rectangle([x + q, y, x + q + 7, y + h], fill=c)
    dr.rectangle([x, y + h - 8, x + w, y + h], fill=dk(c, 0.8))
for k, nv in enumerate(['w', 't', 'c']):   # мансарден прозорец (капандура): рамка + стъкло
    x, y, w, h = cell(f'mansarda{k}', 64, 80); dr.rectangle([x, y, x + w, y + h], fill=(236, 232, 222)); dr.rectangle([x + 8, y + 10, x + w - 8, y + h - 8], fill=(240, 240, 236))
    glass(x + 11, y + 13, x + w - 11, y + h - 11, nv, 940 + k, muntin={'v': [0.5], 'h': [0.4]})
x, y, w, h = cell('kolona', 64, 256); noise(x, y, w, h, (230, 226, 212), 6, 950)   # канелюри
for k in range(4, w, 8): dr.rectangle([x + k, y, x + k + 3, y + h], fill=(196, 192, 178))
x, y, w, h = cell('frontone', 256, 96); noise(x, y, w, h, (222, 216, 200), 8, 951); dr.polygon([(x + 30, y + h - 10), (x + w - 30, y + h - 10), (x + w // 2, y + 18)], outline=(190, 184, 168), width=4)
dr.ellipse([x + w // 2 - 16, y + 46, x + w // 2 + 16, y + 78], outline=(170, 164, 150), width=3)   # медальон
x, y, w, h = cell('chasovnik', 128, 128); noise(x, y, w, h, (208, 200, 182), 8, 952); dr.ellipse([x + 10, y + 10, x + w - 10, y + h - 10], fill=(240, 236, 222), outline=(60, 50, 40), width=5)
dn.ellipse([x + 15, y + 15, x + w - 15, y + h - 15], fill=(255, 236, 190))
import math
for k in range(12): a = k * math.pi / 6; dr.line([(x + 64 + 44 * math.cos(a), y + 64 + 44 * math.sin(a)), (x + 64 + 50 * math.cos(a), y + 64 + 50 * math.sin(a))], fill=(40, 34, 30), width=3)
dr.line([(x + 64, y + 64), (x + 64, y + 30)], fill=(30, 26, 22), width=4); dr.line([(x + 64, y + 64), (x + 90, y + 72)], fill=(30, 26, 22), width=3)
dn.line([(x + 64, y + 64), (x + 64, y + 30)], fill=(30, 26, 22), width=4); dn.line([(x + 64, y + 64), (x + 90, y + 72)], fill=(30, 26, 22), width=3)
for n_, t, f_, c in (('nadpis_banka', 'TEMIDA BANK · 1912', FS, (60, 50, 34)), ('nadpis_dom', 'ГРАДСКИ ДОМ · 1908', FS, (60, 50, 34))):   # измислени надписи
    x, y, w, h = cell(n_, 512, 64); noise(x, y, w, h, (222, 216, 200), 6, 960 + len(n_)); dr.rectangle([x + 2, y + 2, x + w - 3, y + h - 3], outline=(190, 184, 168), width=3)
    ff = fit(t, w, 40, f_); dr.text((x + w // 2, y + h // 2), t, font=ff, fill=c, anchor='mm'); dn.text((x + w // 2, y + h // 2), t, font=ff, fill=(120, 100, 70), anchor='mm')
x, y, w, h = cell('banka_vrata', 128, 192); stone_blocks(x, y, w, h, (208, 200, 182), 970)   # голямата бронзова врата с полукръгло стъкло
dr.ellipse([x + 16, y + 8, x + w - 16, y + w - 24], fill=(70, 58, 40)); dr.rectangle([x + 16, y + (w - 24) // 2 + 4, x + w - 16, y + h], fill=(70, 58, 40))
dr.ellipse([x + 22, y + 14, x + w - 22, y + w - 30], fill=(110, 128, 140)); dn.ellipse([x + 22, y + 14, x + w - 22, y + w - 30], fill=(255, 210, 140))
dr.rectangle([x + 22, y + 78, x + w - 22, y + h], fill=(140, 104, 50)); dr.line([(x + w // 2, y + 78), (x + w // 2, y + h)], fill=(80, 60, 30), width=3)
for q in (x + 28, x + w // 2 + 6):
    for r in range(3): dr.rectangle([q, y + 88 + r * 32, q + 30, y + 112 + r * 32], outline=(96, 72, 36), width=2)
x, y, w, h = cell('nadpis_krov0', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=(28, 30, 34)); ff = fit('ARKONA', w, 34); dr.text((x + w // 2, y + 24), 'ARKONA', font=ff, fill=(236, 240, 246), anchor='mm'); dn.text((x + w // 2, y + 24), 'ARKONA', font=ff, fill=(220, 236, 255), anchor='mm')
x, y, w, h = cell('nadpis_krov1', 256, 48); dr.rectangle([x, y, x + w, y + h], fill=(28, 30, 34)); ff = fit('VEGA', w, 34); dr.text((x + w // 2, y + 24), 'VEGA', font=ff, fill=(250, 200, 90), anchor='mm'); dn.text((x + w // 2, y + 24), 'VEGA', font=ff, fill=(255, 200, 90), anchor='mm')
newrow()
# ---------- LOD блокове: 4 оси × 4 етажа от модулите на облика (половин резолюция) — за LOD1 (частичните блокове взимат част от клетката)
for st in STY:
    x, y, w, h = cell(f'{st}_lod', 4 * MW // 2, 4 * MH // 2); rs = np.random.RandomState(1000 + list(STY).index(st))
    for r in range(4):
        for q in range(4):
            sx, sy, sw, sh = rects[f'{st}_m{rs.randint(5)}']
            for src, dst in ((img, img), (nig, nig)): dst.paste(src.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR), (x + q * MW // 2, y + r * MH // 2))

# нощем стените да се виждат слабо: под светлините — тъмно копие на дневния цвят (~15 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.15).astype('uint8')))
for n_, (x, y, w, h) in rects.items(): pad_edges(x, y, w, h)
img.save(OUT); nig.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
