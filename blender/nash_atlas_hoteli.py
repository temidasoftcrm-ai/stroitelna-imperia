# Атлас 2048² за НАШИТЕ хотели и курорти (nash_hoteli.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_hoteli“ в играта (nashigrad.js, група hoteli).
# Alpha на нощната карта = 255 − група (прозорецът свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (неон/табели с имената,
# лоби, ресторант, прожектори по фасадата, осветени басейни, гирлянди по терасите, маркизата на казиното); стаите — 6 групи (m0…m5),
# генераторът ги подрежда ПО ЕТАЖИ и БЛОКОВЕ от съседни оси (не шахматна дъска); t0/t1 — тъмни (завеси).
# Фасадите: модули „една ос × един етаж“ (96 × 104 px) в 8 облика:
#   градски — sb стъкло с балкони (модерна кула), st стъклена окачена фасада (кулите на подиума), ka варовик с ковани балкончета
#   (гранд хотел), tu тухла с черни рамки (бутиков); курортни — bl бяло с дълбоки балкони и стъклен парапет (морски), te теракота
#   с капаци (средиземноморски), dv дърво (шале, бунгало, хижа), km дялан камък (цокълът на шалето).
# Към всеки облик: гладка стена, партер (3 варианта), входна врата и LOD блок 4 оси × 4 етажа. Имената на хотелите — измислени.
#   python3 nash_atlas_hoteli.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf'
FI = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def fit(t, w, sz, f=FB, h=None):
    while sz > 8 and (F(sz, f).getlength(t) > w * 0.9 or (h and sz > h * 0.7)): sz -= 1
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
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def grad(x0, y0, x1, y1, col, top, bot, im=None):
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a += np.linspace(top, bot, y1 - y0)[:, None, None]
    (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))
def brick(x, y, w, h, col, mortar, seed, course=3):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = mortar
    for r in range(0, h, course):
        off = (r // course % 2) * 4
        for k in range(-off, w, 8): a[r:min(h, r + course - 1), max(0, k):max(0, min(w, k + 7))] = np.array(col) * (0.86 + rs.rand() * 0.26) + rs.randint(-6, 6, 3)
    a += ((rs.rand(h, w) - 0.5) * 10)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def blocks(x, y, w, h, col, seed, bh=13):
    noise(x, y, w, h, col, 10, seed); j = dk(col, 0.82)
    for r in range(0, h, bh):
        dr.line([(x, y + r), (x + w, y + r)], fill=j, width=1)
        for k in range(((r // bh) % 2) * 16, w, 32): dr.line([(x + k, y + r), (x + k, y + min(h, r + bh))], fill=j, width=1)
def planks(x, y, w, h, col, seed, ph=9, vert=False):   # дъски/трупи: хоризонтални (или вертикални) със сенки и чепове
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col
    n = (w if vert else h) // ph + 1
    for r in range(n):
        k = 0.82 + rs.rand() * 0.3; s0, s1 = r * ph, min((w if vert else h), r * ph + ph - 1)
        if vert: a[:, s0:s1] = np.array(col) * k; a[:, max(0, s1 - 1):s1 + 1] = dk(col, 0.55)
        else: a[s0:s1] = np.array(col) * k; a[max(0, s1 - 1):s1 + 1] = dk(col, 0.55); a[s0:s0 + 1] = add(dk(col, k), 22)
    a += ((rs.rand(h, w) - 0.5) * 16)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
    for k in range(max(1, w * h // 2600)): px, py = x + rs.randint(w - 4), y + rs.randint(h - 4); dr.ellipse([px, py, px + 3, py + 2], fill=dk(col, 0.6))
def rubble(x, y, w, h, col, seed):   # дялан камък на неправилни редове
    rs = np.random.RandomState(seed); noise(x, y, w, h, dk(col, 0.7), 8, seed); yy = 0
    while yy < h:
        rh = 9 + rs.randint(7); xx = -rs.randint(10)
        while xx < w:
            sw = 12 + rs.randint(16); c = dk(col, 0.82 + rs.rand() * 0.32)
            a0_, a1_ = x + max(0, xx) + 1, x + min(w, xx + sw) - 1; b1_ = y + min(h, yy + rh) - 1
            if a1_ - a0_ > 3 and b1_ - (y + yy + 1) > 3: dr.rounded_rectangle([a0_, y + yy + 1, a1_, b1_], radius=2, fill=c)
            xx += sw
        yy += rh
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.86, 0.62)):
    # прожекторите отдолу: там, където нощната карта е празна (стената), слагаме топъл градиент от дневния цвят; alpha 255 (група 0)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    nig.paste(Image.fromarray(np.clip(np.where(m, a * k, n), 0, 255).astype('uint8')), (x, y))

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130), (255, 236, 196), (246, 190, 120), (255, 220, 160)]
COOL = [(200, 222, 255), (226, 238, 255), (180, 206, 246)]; WHITE = (246, 246, 240)
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5 (ниска група = гасне последна)
def pane(x0, y0, x1, y1, col, g, rs, room=True):   # светнала стая: таван с лампа, вътре — нощна лампа, хора, перде отстрани
    if x1 - x0 < 3 or y1 - y0 < 3: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(0.9, 0.62, y1 - y0)[:, None, None]
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0)); dg.rectangle([x0, y0, x1 - 1, y1 - 1], fill=g)
    if room:
        w = x1 - x0; dn.rectangle([x0, y0, x0 + max(2, w // 6), y1 - 1], fill=dk(col, 0.7)); dn.rectangle([x1 - max(2, w // 6), y0, x1 - 1, y1 - 1], fill=dk(col, 0.7))
        for k in range(rs.randint(0, 3)):
            px = x0 + rs.randint(max(1, w - 9)); hh = 5 + rs.randint(max(2, (y1 - y0) // 3))
            dn.rectangle([px, y1 - hh, px + 7, y1 - 1], fill=dk(col, 0.4))
def glass(x0, y0, x1, y1, lit, rs, muntin=None, mcol=(240, 240, 236), base=(78, 98, 116), cur=True, room=True):
    # стъкло денем (отражение на небето, перде); lit = (цвят, група) или None
    grad(x0, y0, x1, y1, base, 34, -16)
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=add(base, 60), width=2)
    if cur and rs.rand() < 0.7: dr.rectangle([x0, y0, x0 + (x1 - x0) // 5, y1], fill=(222, 214, 196)); dr.rectangle([x1 - (x1 - x0) // 5, y0, x1, y1], fill=(222, 214, 196))
    if lit: pane(x0, y0, x1 + 1, y1 + 1, lit[0], lit[1], rs, room)
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2); dg.line([(xx, y0), (xx, y1)], fill=0, width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2); dg.line([(x0, yy), (x1, yy)], fill=0, width=2)
def rail(x0, x1, y0, y1, col, step=5, glassy=False):   # парапет на балкон: прътове (или стъкло) — денем и нощем (тъмен силует)
    if glassy:
        a = np.asarray(img.crop((x0, y0, x1, y1))).astype(np.float32) * 0.7 + np.array((150, 190, 200)) * 0.3; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0))
        n = np.asarray(nig.crop((x0, y0, x1, y1))).astype(np.float32) * 0.75; nig.paste(Image.fromarray(n.astype('uint8')), (x0, y0))
        dr.line([(x0, y0), (x1, y0)], fill=col, width=2); return
    dr.rectangle([x0, y0, x1, y0 + 2], fill=col); dn.rectangle([x0, y0, x1, y0 + 2], fill=(0, 0, 0)); dg.rectangle([x0, y0, x1, y0 + 2], fill=0)
    for k in range(x0, x1, step): dr.line([(k, y0), (k, y1)], fill=col, width=1); dn.line([(k, y0), (k, y1)], fill=(0, 0, 0), width=1); dg.line([(k, y0), (k, y1)], fill=0, width=1)

STY = {
    'sb': dict(wall=(226, 228, 228), frame=(90, 96, 104), trim=(244, 244, 242), kind='sb', nc='m'),     # модерна кула: стъкло + бели балконски плочи
    'st': dict(wall=(60, 92, 118), frame=(168, 176, 184), trim=(48, 56, 66), kind='st', nc='m'),        # окачена стъклена фасада (кулите на подиума)
    'ka': dict(wall=(222, 212, 190), frame=(70, 74, 70), trim=(236, 230, 214), kind='ka', nc='w', flood=(0.2, 0.32)),   # варовик + ковани балкончета (гранд)
    'tu': dict(wall=(140, 70, 52), mortar=(190, 176, 160), frame=(36, 38, 40), trim=(214, 204, 186), kind='tu', nc='w', flood=(0.14, 0.22)),   # тухла (бутиков)
    'bl': dict(wall=(244, 242, 236), frame=(150, 154, 156), trim=(196, 120, 86), kind='bl', nc='w'),     # бяло, дълбоки балкони, стъклен парапет (морски)
    'te': dict(wall=(206, 126, 84), frame=(244, 238, 226), trim=(60, 110, 84), kind='te', nc='w'),      # теракота с капаци (средиземноморски)
    'dv': dict(wall=(150, 100, 60), frame=(236, 226, 200), trim=(150, 40, 36), kind='dv', nc='w'),      # дърво (шале, бунгало, хижа)
    'km': dict(wall=(170, 164, 150), frame=(120, 82, 50), trim=(200, 194, 180), kind='km', nc='w'),     # дялан камък (цокъл на шалето)
}
def ncol(st, v):
    k = STY[st]['nc']
    if k == 'w': return WARM[v]
    return [WARM[0], COOL[0], WARM[1], WARM[3], COOL[1], WARM[5]][v]
MW, MH = 96, 104
def wall_fill(st, x, y, w, h, seed):
    s = STY[st]; k = s['kind']
    if k == 'tu': brick(x, y, w, h, s['wall'], s['mortar'], seed)
    elif k == 'ka': blocks(x, y, w, h, s['wall'], seed)
    elif k == 'st': grad(x, y, x + w, y + h, s['wall'], 24, -14)
    elif k == 'dv': planks(x, y, w, h, s['wall'], seed)
    elif k == 'km': rubble(x, y, w, h, s['wall'], seed)
    elif k == 'te': noise(x, y, w, h, s['wall'], 10, seed)
    else: noise(x, y, w, h, s['wall'], 5, seed); dr.line([(x, y), (x, y + h)], fill=dk(s['wall'], 0.93), width=1)
def modul(st, x, y, w, h, lit, seed):
    s = STY[st]; k = s['kind']; rs = np.random.RandomState(seed); wall_fill(st, x, y, w, h, seed); fr, tr = s['frame'], s['trim']
    X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    if k == 'sb':   # стъклена стена от пода до тавана + бяла балконска плоча долу + стъклен парапет
        glass(X(.04), Y(.04), X(.96), Y(.84), lit, rs, {'v': [0.5]}, fr, base=(70, 100, 124))
        rail(X(.0), X(1.0) - 1, Y(.6), Y(.84), (210, 220, 224), glassy=True)
        dr.rectangle([x, Y(.84), x + w, y + h], fill=tr); dr.line([(x, Y(.84)), (x + w, Y(.84))], fill=(200, 200, 200), width=1); dr.rectangle([x, Y(.96), x + w, y + h], fill=dk(tr, 0.72))
    elif k == 'st':   # окачена фасада: стъкло до 0,82, плътна ивица при плочата, профили
        glass(x, y, x + w, Y(.82), lit, rs, None, fr, base=(58, 90, 116), cur=True)
        grad(x, Y(.82), x + w, y + h, tr, 8, -8)
        for q in (0, w // 2, w - 2): dr.rectangle([x + q, y, x + q + 2, y + h], fill=fr); dn.rectangle([x + q, y, x + q + 2, y + h], fill=(0, 0, 0)); dg.rectangle([x + q, y, x + q + 2, y + h], fill=0)
        dr.rectangle([x, Y(.82), x + w, Y(.82) + 2], fill=fr)
    elif k == 'ka':   # висока френска врата с каменна рамка, корниз-„вежда“ и ковано балконче
        x0, x1, y0, y1 = X(.28), X(.72), Y(.12), Y(.9)
        dr.rectangle([x0 - 5, y0 - 5, x1 + 5, y1], fill=tr); dr.rectangle([x0 - 9, y0 - 13, x1 + 9, y0 - 6], fill=tr); dr.line([(x0 - 9, y0 - 6), (x1 + 9, y0 - 6)], fill=dk(tr, 0.72), width=2)
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 1, lit, rs, {'v': [0.5], 'h': [0.3, 0.62]}, fr)
        dr.rectangle([x0 - 8, Y(.9), x1 + 8, Y(.94)], fill=dk(tr, 0.9)); rail(x0 - 7, x1 + 7, Y(.68), Y(.9), (30, 30, 32), step=4)
        dr.rectangle([x, Y(.96), x + w, y + h], fill=dk(s['wall'], 1.05))
    elif k == 'tu':   # голям прозорец с черна стоманена рамка (индустриален) + малко балконче
        x0, x1, y0, y1 = X(.18), X(.82), Y(.16), Y(.84)
        dr.rectangle([x0 - 4, y0 - 9, x1 + 4, y0 - 2], fill=tr); dr.rectangle([x0 - 3, y1, x1 + 3, y1 + 5], fill=tr)
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, lit, rs, {'v': [0.33, 0.66], 'h': [0.5]}, fr)
        if rs.rand() < 0.5: rail(x0 + 4, x1 - 4, Y(.66), Y(.84), (30, 32, 34), step=4)
    elif k == 'bl':   # дълбок балкон: плъзгаща се стъклена врата навътре (сянка отгоре), теракотен ръб на плочата, стъклен парапет, саксия
        grad(x, y, x + w, Y(.86), dk(s['wall'], 0.86), -30, 6)   # сенчестата лоджия
        glass(X(.12), Y(.14), X(.88), Y(.84), lit, rs, {'v': [0.5]}, fr, base=(84, 110, 126))
        rail(x, x + w - 1, Y(.58), Y(.86), (230, 236, 236), glassy=True)
        dr.rectangle([x, Y(.86), x + w, y + h], fill=s['wall']); dr.rectangle([x, Y(.86), x + w, Y(.9)], fill=tr)
        if rs.rand() < 0.5: dr.ellipse([X(.06), Y(.6), X(.18), Y(.74)], fill=(70, 120, 60)); dr.rectangle([X(.08), Y(.72), X(.16), Y(.84)], fill=(176, 110, 70))
    elif k == 'te':   # сводест прозорец с отворени зелени капаци и перваз
        x0, x1, y0, y1 = X(.32), X(.68), Y(.2), Y(.82)
        dr.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 5], fill=s['frame']); dr.ellipse([x0 - 4, y0 - 10, x1 + 4, y0 + (x1 - x0) // 2 + 2], fill=s['frame'])
        dr.rectangle([x0, y0, x1, y1], fill=(60, 60, 58)); glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, lit, rs, {'v': [0.5], 'h': [0.4]}, s['frame'])
        for sx0, sx1 in ((x0 - 18, x0 - 4), (x1 + 4, x1 + 18)):
            dr.rectangle([sx0, y0 - 2, sx1, y1 + 2], fill=tr)
            for r in range(y0, y1, 5): dr.line([(sx0 + 1, r), (sx1 - 1, r)], fill=dk(tr, 0.7), width=1)
        dr.rectangle([x0 - 8, y1 + 3, x1 + 8, y1 + 7], fill=s['frame'])
    elif k == 'dv':   # прозорец с капаци с изрязани сърца и сандъче с червени мушката
        x0, x1, y0, y1 = X(.32), X(.68), Y(.2), Y(.74)
        dr.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=fr); glass(x0, y0, x1, y1, lit, rs, {'v': [0.5], 'h': [0.5]}, fr, base=(90, 100, 106))
        for sx0, sx1 in ((x0 - 18, x0 - 5), (x1 + 5, x1 + 18)):
            dr.rectangle([sx0, y0 - 3, sx1, y1 + 3], fill=(116, 60, 34)); dr.line([(sx0, (y0 + y1) // 2), (sx1, (y0 + y1) // 2)], fill=(80, 40, 22), width=2)
            dr.ellipse([(sx0 + sx1) // 2 - 3, y0 + 6, (sx0 + sx1) // 2 + 3, y0 + 12], fill=(40, 22, 14))
        dr.rectangle([x0 - 8, y1 + 5, x1 + 8, y1 + 14], fill=(96, 60, 32))
        for k_ in range(x0 - 6, x1 + 6, 6): dr.ellipse([k_, y1 + 1, k_ + 5, y1 + 7], fill=(200, 40, 46) if (k_ // 6) % 2 else (60, 120, 50))
    elif k == 'km':   # малък прозорец в дебела каменна стена с дървена рамка
        x0, x1, y0, y1 = X(.34), X(.66), Y(.24), Y(.72)
        dr.rectangle([x0 - 7, y0 - 8, x1 + 7, y1 + 6], fill=tr); dr.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=fr)
        glass(x0, y0, x1, y1, lit, rs, {'v': [0.5], 'h': [0.5]}, fr, base=(80, 90, 96))
    if s.get('flood'): flood(x, y, w, h, *s['flood'])

# ---------------------------------------------------------------- модулите: 8 облика × (6 светещи групи + 2 тъмни)
for si, st in enumerate(STY):
    for v in range(6):
        x, y, w, h = cell(f'{st}_m{v}', MW, MH); modul(st, x, y, w, h, (ncol(st, v), G[v]), 100 + si * 10 + v)
    for v in range(2):
        x, y, w, h = cell(f'{st}_t{v}', MW, MH); modul(st, x, y, w, h, None, 170 + si * 10 + v)
newrow()
for si, st in enumerate(STY):   # гладка стена
    x, y, w, h = cell(f'{st}_stena', MW, MH); wall_fill(st, x, y, w, h, 300 + si)
    if STY[st].get('flood'): flood(x, y, w, h, *STY[st]['flood'])
# ---------------------------------------------------------------- партер (1 ос × ~5 м): p0 лоби (свети винаги), p1 ресторант/бар (група 110), p2 магазин (група 190); врата
for si, st in enumerate(STY):
    s = STY[st]
    for v, lit in enumerate([((255, 222, 170), 0), ((255, 200, 140), 110), ((240, 236, 226), 190)]):
        x, y, w, h = cell(f'{st}_p{v}', MW, 128); rs = np.random.RandomState(400 + si * 5 + v)
        if s['kind'] == 'ka': blocks(x, y, w, h, dk(s['wall'], 0.95), 400 + v, bh=16)   # рустика
        else: wall_fill(st, x, y, w, h, 400 + v)
        if s['kind'] in ('sb', 'st', 'bl', 'tu'):   # витрина от пода до тавана
            dr.rectangle([x + 4, y + 10, x + w - 4, y + h - 4], fill=s['frame'] if s['kind'] != 'bl' else (120, 124, 126))
            glass(x + 7, y + 13, x + w - 7, y + h - 7, lit, rs, {'v': [0.5]}, s['frame'], cur=False, room=False)
            for q in range(rs.randint(1, 4)):   # гости/маси в лобито (силуети нощем)
                px = x + 10 + rs.randint(w - 26); dn.rectangle([px, y + h - 32, px + 8, y + h - 8], fill=dk(lit[0], 0.45))
            if v == 1:   # ресторант: тента отгоре
                for k_ in range(x, x + w, 12): dr.rectangle([k_, y, k_ + 6, y + 10], fill=(150, 30, 36)); dr.rectangle([k_ + 6, y, k_ + 12, y + 10], fill=(236, 230, 214))
        else:
            x0, x1, y0, y1 = x + 22, x + w - 22, y + 26, y + h - 10
            if s['kind'] in ('ka', 'te'): dr.ellipse([x0 - 4, y0 - 8, x1 + 4, y0 + (x1 - x0) + 2], fill=s['trim'] if s['kind'] == 'ka' else s['frame'])
            dr.rectangle([x0 - 4, y0 + 6, x1 + 4, y1 + 4], fill=s['trim'] if s['kind'] == 'ka' else s['frame']); dr.rectangle([x0, y0 + 2, x1, y1], fill=(60, 50, 40))
            glass(x0 + 3, y0 + 5, x1 - 3, y1 - 3, lit, rs, {'h': [0.5], 'v': [0.5]}, (60, 50, 40), cur=False, room=False)
        if s.get('flood'): flood(x, y, w, h, s['flood'][1], 0.62)
for si, st in enumerate(STY):   # входна врата (свети винаги: стъклото, лампите)
    s = STY[st]; x, y, w, h = cell(f'{st}_vrata', MW, 128); rs = np.random.RandomState(500 + si)
    if s['kind'] == 'ka': blocks(x, y, w, h, dk(s['wall'], 0.95), 500 + si, bh=16)
    else: wall_fill(st, x, y, w, h, 500 + si)
    if s['kind'] in ('sb', 'st', 'bl'):   # въртяща се стъклена врата под светеща козирка
        dr.rectangle([x + 8, y + 26, x + w - 8, y + h], fill=(70, 72, 76)); glass(x + 12, y + 30, x + w - 12, y + h - 2, ((255, 236, 200), 0), rs, {'v': [0.33, 0.66]}, (190, 160, 90), cur=False, room=False)
        dr.rectangle([x + 2, y + 14, x + w - 2, y + 24], fill=(40, 40, 44)); dn.rectangle([x + 8, y + 21, x + w - 8, y + 24], fill=(255, 240, 210))
        dr.ellipse([x + w // 2 - 18, y + 40, x + w // 2 + 18, y + h - 2], outline=(200, 170, 100), width=2)
    else:   # двукрила дървена врата с горно стъкло и фенери
        x0, x1, y0 = x + 20, x + w - 20, y + 18; c = {'tu': (30, 50, 44), 'dv': (110, 62, 30), 'km': (110, 62, 30)}.get(s['kind'], (96, 62, 36))
        dr.rectangle([x0 - 7, y0 - 4, x1 + 7, y + h], fill=s['trim'] if s['kind'] in ('ka', 'km') else s['frame'])
        dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=(90, 110, 124)); dn.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=(200, 150, 96))
        dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y + h], fill=c); xm = (x0 + x1) // 2; dr.line([(xm, y0 + (x1 - x0) // 2), (xm, y + h)], fill=dk(c, 0.55), width=2)
        for q in (x0 + 4, xm + 4):
            for r in range(2): dr.rectangle([q, y0 + 36 + r * 34, q + (x1 - x0) // 2 - 8, y0 + 64 + r * 34], outline=dk(c, 0.7), width=2)
        for q in (x0 - 16, x1 + 9): dr.rectangle([q, y0 + 28, q + 7, y0 + 40], fill=(230, 220, 190)); dn.ellipse([q - 1, y0 + 27, q + 8, y0 + 41], fill=(255, 214, 150))
        if s.get('flood'): flood(x, y, w, h, 0.3, 0.62)
newrow()
# ---------------------------------------------------------------- LOD блокове 4 оси × 4 етажа: редовете — по етажи (един вариант на ред; понякога тъмен)
for si, st in enumerate(STY):
    x, y, w, h = cell(f'{st}_lod', 4 * MW // 2, 4 * MH // 2); rs = np.random.RandomState(1000 + si)
    for r in range(4):
        v = [f'm{rs.randint(6)}', f'm{rs.randint(6)}', 't0', f'm{rs.randint(6)}'][r]
        for q in range(4):
            sx, sy, sw, sh = rects[f'{st}_{v if q != 3 or r % 2 else "t1"}']
            for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
newrow()
# ---------------------------------------------------------------- табели с имената (свети винаги; измислени имена)
def neon(n_, t, w, h, bg, fg, glow, font=FB, frame=None, sub=None):
    x, y, w, h = cell(n_, w, h); dr.rectangle([x, y, x + w, y + h], fill=bg)
    hh = h * (0.62 if sub else 1.0); f_ = fit(t, w, int(hh * 0.8), font, hh)
    if frame: dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=frame, width=2)
    dr.text((x + w // 2, y + hh / 2 + 1), t, font=f_, fill=fg, anchor='mm')
    a = np.zeros((h, w, 3), np.float32); a[:] = dk(bg, 0.35); nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
    gl = Image.new('L', (w, h), 0); ImageDraw.Draw(gl).text((w // 2, hh / 2 + 1), t, font=f_, fill=255, anchor='mm')
    from PIL import ImageFilter
    halo = np.asarray(gl.filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255 * 1.6
    base = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32); base = np.maximum(base, halo[..., None] * np.array(glow))
    nig.paste(Image.fromarray(np.clip(base, 0, 255).astype('uint8')), (x, y)); dn.text((x + w // 2, y + hh / 2 + 1), t, font=f_, fill=add(glow, 60), anchor='mm')
    if frame: dn.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=glow, width=2)
    if sub:
        f2 = fit(sub, w, int(h * 0.26), FB, h * 0.3); dr.text((x + w // 2, y + h * 0.8), sub, font=f2, fill=fg, anchor='mm'); dn.text((x + w // 2, y + h * 0.8), sub, font=f2, fill=add(glow, 40), anchor='mm')
neon('n_arenta', 'ARENTA', 384, 72, (26, 30, 38), (236, 244, 255), (140, 200, 255), sub='HOTEL · SKY BAR')
neon('n_alberia', 'GRAND HOTEL ALBERIA', 448, 60, (222, 214, 196), (150, 112, 40), (255, 206, 120), font=FS, frame=(176, 140, 70))
neon('n_lira', 'Lira', 256, 72, (30, 26, 30), (255, 120, 170), (255, 90, 160), font=FI, sub='BOUTIQUE HOTEL')
neon('n_novapalma', 'NOVA PALMA', 448, 80, (40, 10, 16), (255, 210, 90), (255, 180, 60), frame=(255, 200, 90), sub='HOTEL & CASINO')
neon('n_azurella', 'AZURELLA', 384, 64, (246, 246, 240), (30, 140, 170), (60, 220, 240), sub='RESORT & SPA')
neon('n_edelvia', 'CHALET EDELVIA', 384, 56, (110, 66, 34), (250, 230, 190), (255, 210, 140), font=FS)
neon('n_hotel_v', 'HOTEL', 320, 64, (150, 20, 30), (255, 236, 200), (255, 60, 70), frame=(255, 220, 180))   # вертикалната табела („ножът“) — генераторът я завърта
neon('n_casino_v', 'CASINO', 320, 64, (30, 10, 40), (255, 220, 120), (255, 80, 220), frame=(255, 210, 120))
newrow()
# маркиза с крушки (казиното, вход), LED екран, гирлянд с крушки, тенти
x, y, w, h = cell('markiza', 256, 96); dr.rectangle([x, y, x + w, y + h], fill=(40, 10, 16)); dn.rectangle([x, y, x + w, y + h], fill=(60, 20, 20))
dr.rectangle([x + 14, y + 16, x + w - 14, y + h - 16], fill=(250, 236, 200)); dn.rectangle([x + 14, y + 16, x + w - 14, y + h - 16], fill=(255, 240, 200))
for k, t in enumerate(['ТАЗИ ВЕЧЕР', 'ГОЛЕМИЯТ ДЖАКПОТ']): f_ = fit(t, w - 40, 22); [d_.text((x + w // 2, y + 32 + k * 30), t, font=f_, fill=(120, 16, 24), anchor='mm') for d_ in (dr, dn)]
for k in range(x + 6, x + w - 4, 10):
    for yy in (y + 6, y + h - 8): dr.ellipse([k, yy, k + 4, yy + 4], fill=(250, 230, 160)); dn.ellipse([k - 1, yy - 1, k + 5, yy + 5], fill=(255, 236, 150))
x, y, w, h = cell('led', 256, 128)   # LED фасадата на казиното: ветрило от лъчи + карти (рисувано отделно — да не излиза от клетката)
li, ln = Image.new('RGB', (w, h)), Image.new('RGB', (w, h)); dli, dln = ImageDraw.Draw(li), ImageDraw.Draw(ln)
for k in range(16):
    a0, a1 = k * math.pi / 16, (k + 1) * math.pi / 16; c = [(255, 60, 120), (255, 190, 40), (90, 60, 255), (40, 220, 200)][k % 4]
    poly = [(w // 2, h), (w // 2 + 300 * math.cos(math.pi + a0), h + 300 * math.sin(math.pi + a0)), (w // 2 + 300 * math.cos(math.pi + a1), h + 300 * math.sin(math.pi + a1))]
    dli.polygon(poly, fill=dk(c, 0.55)); dln.polygon(poly, fill=c)
img.paste(li, (x, y)); nig.paste(ln, (x, y))
for q, sym in enumerate(['A', 'K', '7', 'Q']):
    px = x + 30 + q * 56; dr.rounded_rectangle([px, y + 34, px + 40, y + 94], radius=5, fill=(250, 250, 244)); dn.rounded_rectangle([px, y + 34, px + 40, y + 94], radius=5, fill=(255, 255, 250))
    f_ = F(30); [d_.text((px + 20, y + 64), sym, font=f_, fill=(200, 20, 30) if q % 2 == 0 else (20, 20, 24), anchor='mm') for d_ in (dr, dn)]
x, y, w, h = cell('girlyanda', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(70, 66, 60)); dn.rectangle([x, y, x + w, y + h], fill=(30, 24, 16))   # гирлянд (ивица за ръба на терасата)
for k in range(x + 4, x + w, 11): yy = y + 10 + int(5 * math.sin((k - x) / 11 * 1.3)); dr.ellipse([k, yy, k + 5, yy + 5], fill=(240, 226, 180)); dn.ellipse([k - 2, yy - 2, k + 7, yy + 7], fill=(255, 220, 140))
for n_, c1, c2 in (('tenta_cherv', (170, 30, 36), (240, 234, 220)), ('tenta_sin', (40, 90, 150), (244, 242, 236)), ('tenta_zelena', (40, 100, 70), (240, 236, 220))):
    x, y, w, h = cell(n_, 64, 64)
    for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 8, y + h], fill=c1); dr.rectangle([x + k + 8, y, x + k + 16, y + h], fill=c2)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.18; nig.paste(Image.fromarray(a.astype('uint8')), (x, y))
x, y, w, h = cell('zname', 64, 48)   # знаме на хотела (измислено: синьо-бяло с жълта звезда)
dr.rectangle([x, y, x + w, y + h], fill=(30, 60, 130)); dr.rectangle([x, y + h // 3, x + w, y + 2 * h // 3], fill=(240, 240, 236)); dr.regular_polygon((x + w // 2, y + h // 2, 9), 5, fill=(240, 190, 40))
x, y, w, h = cell('heli', 128, 128); noise(x, y, w, h, (70, 72, 76), 8, 1510); dr.ellipse([x + 8, y + 8, x + 120, y + 120], outline=(240, 240, 236), width=5)
f_ = F(68); dr.text((x + 64, y + 64), 'H', font=f_, fill=(240, 240, 236), anchor='mm'); dn.ellipse([x + 5, y + 5, x + 123, y + 123], outline=(120, 255, 140), width=4); dn.text((x + 64, y + 64), 'H', font=f_, fill=(120, 110, 90), anchor='mm')
newrow()
# ---------------------------------------------------------------- басейн, палуба, плаж (отгоре); басейнът свети нощем (alpha 255)
def pool(n_, w, h, seed, deck=True):
    x, y, w, h = cell(n_, w, h); rs = np.random.RandomState(seed)
    a = np.zeros((h, w, 3), np.float32); a[:] = (60, 190, 210); a += ((rs.rand(h, w) - 0.5) * 16)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; a += (np.sin(xx * 0.35 + np.sin(yy * 0.2) * 2) * 10)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
    dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(236, 236, 228), width=6)
    for k in range(1, 4): dr.line([(x + 8, y + h * k // 4), (x + w - 8, y + h * k // 4)], fill=(40, 150, 190), width=2)
    b = np.zeros((h, w, 3), np.float32); b[:] = (30, 170, 220); b *= (0.75 + 0.25 * np.sin(xx * 0.35 + np.sin(yy * 0.2) * 2))[..., None]   # подводните лампи
    for px in (w // 6, w // 2, 5 * w // 6):
        for py in (6, h - 6): b += (np.exp(-(((xx - px) / (w / 5)) ** 2 + ((yy - py) / (h / 3)) ** 2)) * 160)[..., None] * np.array([0.6, 1.0, 1.0])
    nig.paste(Image.fromarray(np.clip(b, 0, 255).astype('uint8')), (x, y)); dn.rectangle([x, y, x + w - 1, y + h - 1], outline=(120, 110, 90), width=6)
pool('basein', 256, 128, 1700)
x, y, w, h = cell('paluba', 128, 128); planks(x, y, w, h, (168, 120, 78), 1710, ph=8, vert=True)   # дървена палуба
x, y, w, h = cell('shezlongi', 256, 96); noise(x, y, w, h, (232, 224, 206), 6, 1720); rs = np.random.RandomState(1721)   # плочки с шезлонги и чадъри (отгоре)
for q in range(6):
    px = x + 10 + q * 41; dr.rounded_rectangle([px, y + 46, px + 16, y + 88], radius=3, fill=(246, 246, 244)); dr.rectangle([px + 2, y + 48, px + 14, y + 60], fill=(40, 120, 160) if q % 2 else (226, 110, 60))
    cx_, cy_ = px + 28, y + 26; dr.ellipse([cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18], fill=(240, 240, 232) if q % 2 else (40, 120, 160)); [dr.line([(cx_, cy_), (cx_ + 18 * math.cos(a), cy_ + 18 * math.sin(a))], fill=(200, 200, 196), width=1) for a in np.linspace(0, 6.28, 9)]
x, y, w, h = cell('plochki', 128, 128); noise(x, y, w, h, (226, 216, 196), 8, 1730); [dr.line([(x, y + k), (x + w, y + k)], fill=(204, 194, 174), width=1) for k in range(0, h, 16)]; [dr.line([(x + k, y), (x + k, y + h)], fill=(204, 194, 174), width=1) for k in range(0, w, 16)]
x, y, w, h = cell('pyasak', 128, 128); noise(x, y, w, h, (226, 206, 160), 18, 1740)
x, y, w, h = cell('treva', 128, 128); noise(x, y, w, h, (92, 140, 64), 30, 1750)
x, y, w, h = cell('sneg', 64, 64); noise(x, y, w, h, (240, 244, 248), 8, 1760)
newrow()
# ---------------------------------------------------------------- покриви и материали
def roof(n_, c, amp, seed, pat=None, sz=128):
    x, y, w, h = cell(n_, sz, sz); noise(x, y, w, h, c, amp, seed)
    if pat == 'ker':
        for r in range(0, h, 10):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.62), width=2)
            for k in range(((r // 10) % 2) * 5, w, 10): dr.arc([x + k - 5, y + r - 2, x + k + 5, y + r + 7], 0, 180, fill=dk(c, 1.2), width=1)
    elif pat == 'shev':
        for k in range(0, w, 12): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.78), width=2); dr.line([(x + k + 2, y), (x + k + 2, y + h)], fill=add(c, 18), width=1)
    elif pat == 'shist':
        for r in range(0, h, 8):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.66), width=1)
            for k in range(((r // 8) % 2) * 6, w, 12): dr.line([(x + k, y + r), (x + k, y + r + 8)], fill=dk(c, 0.75), width=1)
    elif pat == 'shindla':   # дървени шинди
        rs = np.random.RandomState(seed)
        for r in range(0, h, 9):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.55), width=2)
            for k in range(((r // 9) % 2) * 5 + rs.randint(3), w, 10 + rs.randint(4)): dr.line([(x + k, y + r), (x + k, y + r + 9)], fill=dk(c, 0.7), width=1)
    elif pat == 'slama':   # тръстика/слама
        rs = np.random.RandomState(seed)
        for k in range(900): px, py = rs.randint(w), rs.randint(h); dr.line([(x + px, y + py), (x + px + rs.randint(-2, 3), y + min(h - 1, py + 8))], fill=dk(c, 0.7 + rs.rand() * 0.5), width=1)
    elif pat == 'bitum':
        rs = np.random.RandomState(seed)
        for k in range(8): px, py = rs.randint(w - 40), rs.randint(h - 30); dr.rectangle([x + px, y + py, x + px + 16 + rs.randint(24), y + py + 10 + rs.randint(20)], fill=dk(c, 0.8 + rs.rand() * 0.4))
        for k in range(0, w, 32): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.86), width=1)
    return x, y, w, h
roof('krov_bitum', (92, 92, 94), 16, 1800, 'bitum'); roof('krov_chakal', (150, 146, 138), 46, 1801); roof('keremidi', (176, 84, 54), 14, 1802, 'ker')
roof('shist', (66, 72, 84), 10, 1803, 'shist'); roof('med', (96, 150, 130), 14, 1804, 'shev'); roof('shindla', (120, 84, 52), 14, 1805, 'shindla'); roof('slama', (176, 146, 92), 10, 1806, 'slama')
roof('lamarina_tamna', (60, 64, 70), 8, 1807, 'shev'); roof('zelen_krov', (74, 120, 60), 40, 1808)
# мансарден прозорец (капандура) — за покрива на гранд хотела: шистова стена с прозорче, свети по групи
for v in range(3):
    x, y, w, h = cell(f'mansarda_m{v}', 96, 104); noise(x, y, w, h, (66, 72, 84), 10, 1820 + v); rs = np.random.RandomState(1830 + v)
    dr.rectangle([x + 26, y + 18, x + 70, y + 90], fill=(236, 230, 214)); dr.polygon([(x + 20, y + 22), (x + 76, y + 22), (x + 48, y + 4)], fill=(236, 230, 214))
    glass(x + 32, y + 26, x + 64, y + 84, (WARM[v * 2], G[1 + v * 2]) if v < 2 else None, rs, {'v': [0.5], 'h': [0.4]}, (236, 230, 214))
for n_, c in (('beton', (176, 174, 168)), ('beton_tamen', (120, 120, 116)), ('metal_tamen', (44, 46, 50)), ('metal_svetal', (172, 176, 180)), ('kamak_svetal', (228, 222, 206)),
              ('stalbi', (206, 200, 186)), ('zlato', (214, 172, 80)), ('cherven', (170, 30, 36)), ('bql', (244, 242, 238)), ('teracota', (196, 112, 74)), ('tamno_darvo', (92, 60, 36)),
              ('svetlo_darvo', (186, 140, 92)), ('cheren', (24, 24, 28)), ('tirkoaz', (70, 190, 200))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 8, 1840 + len(n_))
    if n_ == 'stalbi': [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.7), width=2) for k in range(0, h, 12)]
    if n_ in ('kamak_svetal', 'bql'): flood(x, y, w, h, 0.3, 0.3)
    if n_ == 'zlato': flood(x, y, w, h, 0.5, 0.5, (1.0, 0.9, 0.7))
    if n_ in ('svetlo_darvo', 'tamno_darvo'): [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.7), width=1) for k in range(0, h, 8)]
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_sin', (60, 200, 255)), ('svet_cherv', (255, 50, 40)), ('svet_roz', (255, 80, 170)), ('svet_zlato', (255, 190, 70))):   # светещи ленти/лампи
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 1860); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('komin', 64, 64); rubble(x, y, w, h, (170, 164, 150), 1861)
x, y, w, h = cell('parapet_darvo', 128, 32); dr.rectangle([x, y, x + w, y + h], fill=(70, 50, 34))   # дървен парапет на балкона на шалето (изрязани дъски)
for k in range(0, w, 10): dr.rectangle([x + k + 1, y + 4, x + k + 8, y + h - 3], fill=(150, 100, 58)); dr.ellipse([x + k + 3, y + 12, x + k + 6, y + 18], fill=(70, 50, 34))
dr.rectangle([x, y, x + w, y + 4], fill=(120, 80, 46)); dr.rectangle([x, y + h - 3, x + w, y + h], fill=(120, 80, 46))
x, y, w, h = cell('parapet_staklo', 128, 32); grad(x, y, x + w, y + h, (150, 190, 200), 20, -10); dr.rectangle([x, y, x + w, y + 3], fill=(210, 214, 216))
for k in range(0, w, 32): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(210, 214, 216))
x, y, w, h = cell('balkon_dolu', 64, 64); noise(x, y, w, h, (236, 234, 228), 4, 1870); dr.ellipse([x + 26, y + 26, x + 38, y + 38], fill=(250, 246, 230)); dn.ellipse([x + 22, y + 22, x + 42, y + 42], fill=(255, 220, 150))   # долната страна на балкона с лампичка

for n_, c, fl in (('friz', (230, 224, 208), True), ('korniz_tamen', (64, 66, 70), False), ('korniz_zlato', (210, 170, 84), True), ('korniz_bql', (240, 240, 236), False)):
    x, y, w, h = cell(n_, 128, 48); noise(x, y, w, h, c, 8, 1880 + len(n_)); [dr.rectangle([x + k, y + 30, x + k + 5, y + 38], fill=dk(c, 0.82)) for k in range(2, w, 10)]
    dr.line([(x, y + 26), (x + w, y + 26)], fill=dk(c, 0.78), width=2); dr.line([(x, y + 6), (x + w, y + 6)], fill=add(c, 14), width=2)
    if fl: flood(x, y, w, h, 0.35, 0.3)
x, y, w, h = cell('kolona', 64, 256); noise(x, y, w, h, (234, 228, 212), 6, 1890)
for k in range(4, w, 8): dr.rectangle([x + k, y + 14, x + k + 3, y + h - 14], fill=(200, 194, 178))
dr.rectangle([x, y, x + w, y + 12], fill=(222, 216, 200)); dr.rectangle([x, y + h - 12, x + w, y + h], fill=(222, 216, 200)); flood(x, y, w, h, 0.18, 0.7)
x, y, w, h = cell('palma', 64, 64); noise(x, y, w, h, (60, 120, 50), 30, 1891)   # листата на палмата
for k in range(0, w, 6): dr.line([(x + k, y), (x + w // 2, y + h)], fill=(40, 90, 36), width=1)

# нощем стените — слабо (тъмно копие на дневния цвят ~12 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.12).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
