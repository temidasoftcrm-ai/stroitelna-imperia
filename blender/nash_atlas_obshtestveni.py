# Атлас 2048² за НАШИТЕ обществени сгради (nash_obshtestveni.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_obshtestveni“ в играта (nashigrad.js, група obshtestveni, winK 1,2).
# Alpha на нощната карта = 255 − група (прозорецът свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (табели, входове,
# прожектори по фасадите, гаражни врати, спешен вход); прозорците — 6 групи (варианти m0…m5), генераторът ги подрежда ПО ЕТАЖИ и
# БЛОКОВЕ от съседни оси (не шахматна дъска); t0/t1 — тъмни прозорци.
# Фасадите: модули „една ос × един етаж“ (96 × 104 px) в 6 облика: kl варовик (класика), ko охра с бели обрамчвания, tu червена тухла,
# mb модерна бяла (болници/училища), mp сив бетон (полиция/пожарна), ms стъклена окачена фасада. Към всеки облик: гладка стена,
# партер (3 варианта), врата и LOD блок 4 оси × 4 етажа (редовете — по етажи).
# Класическите облици (kl, ko, tu) нощем — осветени отдолу (прожекторен градиент по стената, alpha 255). Надписите — измислени/родови.
#   python3 nash_atlas_obshtestveni.py <atlas.png> <nosht.png> <atlas.json>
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
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.86, 0.62)):
    # прожекторите отдолу: там, където нощната карта е празна (стената), слагаме топъл градиент от дневния цвят; alpha 255 (група 0)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    nig.paste(Image.fromarray(np.clip(np.where(m, a * k, n), 0, 255).astype('uint8')), (x, y))

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(200, 222, 255), (226, 238, 255), (180, 206, 246)]; WHITE = (246, 246, 240)
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5 (ниска група = гасне последна)
def pane(x0, y0, x1, y1, col, g, rs, office=False):   # светнал прозорец: таван с лампи, вътре хора/бюра (по-тъмни)
    if x1 - x0 < 3 or y1 - y0 < 3: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(1.0, 0.72, y1 - y0)[:, None, None]
    nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x0, y0)); dg.rectangle([x0, y0, x1 - 1, y1 - 1], fill=g)
    dn.rectangle([x0, y0, x1 - 1, y0 + max(1, (y1 - y0) // 10)], fill=add(col, 10))
    for k in range(rs.randint(1, 3)):
        px = x0 + rs.randint(max(1, x1 - x0 - 9)); hh = 5 + rs.randint(max(2, (y1 - y0) // 3))
        dn.rectangle([px, y1 - hh, px + (9 if office else 7), y1 - 1], fill=dk(col, 0.45))
def glass(x0, y0, x1, y1, lit, rs, muntin=None, mcol=(240, 240, 236), base=(78, 98, 116), office=False, cur=True):
    # стъкло денем (отражение на небето, перде); lit = (цвят, група) или None
    grad(x0, y0, x1, y1, base, 34, -16)
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=add(base, 60), width=2)
    if cur and rs.rand() < 0.6: dr.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=(176, 178, 176))
    if lit: pane(x0, y0, x1 + 1, y1 + 1, lit[0], lit[1], rs, office)
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2); dg.line([(xx, y0), (xx, y1)], fill=0, width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2); dg.line([(x0, yy), (x1, yy)], fill=0, width=2)

STY = {
    'kl': dict(wall=(214, 206, 186), frame=(64, 72, 62), trim=(232, 226, 210), kind='kl', nc='w', flood=(0.2, 0.3)),     # варовик (съд, музей, опера, зала)
    'ko': dict(wall=(220, 176, 112), frame=(246, 244, 238), trim=(244, 238, 222), kind='ko', nc='w', flood=(0.2, 0.3)),  # охра + бели обрамчвания (кметство, театър)
    'tu': dict(wall=(150, 64, 48), mortar=(196, 182, 166), frame=(236, 232, 222), trim=(220, 210, 190), kind='tu', nc='w', flood=(0.14, 0.22)),   # червена тухла
    'mb': dict(wall=(236, 236, 232), frame=(150, 156, 162), trim=(120, 186, 196), kind='mb', nc='c'),                     # модерна бяла (болница, училище)
    'mp': dict(wall=(150, 152, 150), frame=(56, 60, 66), trim=(120, 122, 122), kind='mp', nc='m'),                        # сив бетон (полиция, пожарна)
    'ms': dict(wall=(64, 96, 118), frame=(170, 176, 182), trim=(52, 58, 66), kind='ms', nc='c'),                          # стъклена окачена фасада
}
def ncol(st, v):
    k = STY[st]['nc']
    if k == 'w': return (WARM + [COOL[0]] + WARM + [WARM[0]])[v]
    if k == 'c': return [COOL[0], COOL[1], WHITE, COOL[2], (236, 246, 236), COOL[1]][v]
    return [WARM[0], COOL[0], WARM[1], COOL[1], WHITE, WARM[2]][v]
MW, MH = 96, 104
def wall_fill(st, x, y, w, h, seed):
    s = STY[st]; k = s['kind']
    if k == 'tu': brick(x, y, w, h, s['wall'], s['mortar'], seed)
    elif k == 'kl': blocks(x, y, w, h, s['wall'], seed)
    elif k == 'ko': noise(x, y, w, h, s['wall'], 8, seed)
    elif k == 'ms': grad(x, y, x + w, y + h, s['wall'], 24, -14)
    elif k == 'mp': noise(x, y, w, h, s['wall'], 8, seed); [dr.line([(x, y + r), (x + w, y + r)], fill=dk(s['wall'], 0.86), width=1) for r in (0, h // 2)]; dr.line([(x, y), (x, y + h)], fill=dk(s['wall'], 0.86), width=1)
    else: noise(x, y, w, h, s['wall'], 5, seed); dr.line([(x, y), (x, y + h)], fill=dk(s['wall'], 0.92), width=1)
def modul(st, x, y, w, h, lit, seed):
    s = STY[st]; k = s['kind']; rs = np.random.RandomState(seed); wall_fill(st, x, y, w, h, seed); fr, tr = s['frame'], s['trim']
    X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    if k == 'kl':   # висок прозорец с каменна рамка, корниз-„вежда“ и перваз; пояс при плочата
        x0, x1, y0, y1 = X(.3), X(.7), Y(.16), Y(.82)
        dr.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 3], fill=tr); dr.rectangle([x0 - 9, y0 - 13, x1 + 9, y0 - 6], fill=tr); dr.line([(x0 - 9, y0 - 6), (x1 + 9, y0 - 6)], fill=dk(tr, 0.72), width=2)
        dr.rectangle([x0 - 7, y1 + 3, x1 + 7, y1 + 7], fill=dk(tr, 0.9)); dr.rectangle([x, Y(.95), x + w, y + h], fill=dk(s['wall'], 1.06))
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, lit, rs, {'v': [0.5], 'h': [0.3, 0.65]}, fr)
    elif k == 'ko':   # класически прозорец с бяло обрамчване и фронтонче
        x0, x1, y0, y1 = X(.3), X(.7), Y(.22), Y(.8)
        dr.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 2], fill=tr); dr.polygon([(x0 - 9, y0 - 6), (x1 + 9, y0 - 6), ((x0 + x1) // 2, y0 - 17)], fill=tr)
        dr.line([(x0 - 9, y0 - 6), (x1 + 9, y0 - 6)], fill=dk(tr, 0.75), width=2); dr.rectangle([x0 - 7, y1 + 2, x1 + 7, y1 + 6], fill=dk(tr, 0.9))
        dr.rectangle([x, Y(.96), x + w, y + h], fill=dk(tr, 0.94))
        dr.rectangle([x0, y0, x1, y1], fill=(236, 234, 226)); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, lit, rs, {'v': [0.5], 'h': [0.32]}, (236, 234, 226))
    elif k == 'tu':   # двукрил прозорец с каменен трегер и перваз
        x0, x1, y0, y1 = X(.27), X(.73), Y(.22), Y(.82)
        dr.rectangle([x0 - 4, y0 - 10, x1 + 4, y0 - 2], fill=tr); dr.rectangle([x0 - 3, y1, x1 + 3, y1 + 5], fill=tr)
        dr.rectangle([x0, y0, x1, y1], fill=fr); glass(x0 + 3, y0 + 3, x1 - 3, y1 - 3, lit, rs, {'h': [0.5]}, fr)
    elif k == 'mb':   # широк прозорец + цветна ивица под него (парапет)
        x0, x1, y0, y1 = X(.06), X(.94), Y(.14), Y(.7)
        dr.rectangle([x, Y(.76), x + w, Y(.92)], fill=tr); dr.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=fr)
        glass(x0, y0, x1, y1, lit, rs, {'v': [0.33, 0.66]}, fr, office=True, cur=True)
    elif k == 'mp':   # два тесни високи прозореца в бетона
        for (a0, a1) in ((.14, .42), (.58, .86)):
            x0, x1, y0, y1 = X(a0), X(a1), Y(.16), Y(.82)
            dr.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=fr); glass(x0, y0, x1, y1, lit, rs, {'h': [0.7]}, fr, office=True, cur=False)
        dr.rectangle([x, Y(.88), x + w, Y(.92)], fill=dk(s['wall'], 0.8))
    elif k == 'ms':   # окачена фасада: стъкло до 0,8, плътна ивица при плочата, профили
        glass(x, y, x + w, Y(.8), lit, rs, None, fr, base=(60, 92, 116), office=True, cur=False)
        grad(x, Y(.8), x + w, y + h, s['trim'], 8, -8)
        for q in (0, w // 2, w - 2): dr.rectangle([x + q, y, x + q + 2, y + h], fill=fr); dn.rectangle([x + q, y, x + q + 2, y + h], fill=(0, 0, 0)); dg.rectangle([x + q, y, x + q + 2, y + h], fill=0)
        dr.rectangle([x, Y(.8), x + w, Y(.8) + 2], fill=fr)
    if s.get('flood'): flood(x, y, w, h, *s['flood'])

# ---------------------------------------------------------------- модулите: 6 облика × (6 светещи групи + 2 тъмни)
for si, st in enumerate(STY):
    for v in range(6):
        x, y, w, h = cell(f'{st}_m{v}', MW, MH); modul(st, x, y, w, h, (ncol(st, v), G[v]), 100 + si * 10 + v)
    for v in range(2):
        x, y, w, h = cell(f'{st}_t{v}', MW, MH); modul(st, x, y, w, h, None, 170 + si * 10 + v)
newrow()
for si, st in enumerate(STY):   # гладка стена
    x, y, w, h = cell(f'{st}_stena', MW, MH); wall_fill(st, x, y, w, h, 300 + si)
    if STY[st].get('flood'): flood(x, y, w, h, *STY[st]['flood'])
# ---------------------------------------------------------------- партер (1 ос × ~4,5 м): p0 фоайе (свети винаги), p1 кабинет (група 150), p2 тъмно; врата
for si, st in enumerate(STY):
    s = STY[st]
    for v, lit in enumerate([((255, 226, 180) if s['nc'] == 'w' else (226, 236, 250), 0), (ncol(st, 3), 150), None]):
        x, y, w, h = cell(f'{st}_p{v}', MW, 128); rs = np.random.RandomState(400 + si * 5 + v)
        if s['kind'] in ('kl', 'ko'): blocks(x, y, w, h, dk(s['wall'], 0.95), 400 + v, bh=16)   # рустика
        else: wall_fill(st, x, y, w, h, 400 + v)
        if s['kind'] in ('mb', 'mp', 'ms'):
            dr.rectangle([x + 4, y + 12, x + w - 4, y + h - 6], fill=s['frame']); glass(x + 7, y + 15, x + w - 7, y + h - 9, lit, rs, {'v': [0.5]}, s['frame'], office=True, cur=False)
        else:
            x0, x1, y0, y1 = x + 24, x + w - 24, y + 30, y + h - 18
            if s['kind'] in ('kl', 'ko'): dr.ellipse([x0 - 4, y0 - 8, x1 + 4, y0 + (x1 - x0) + 2], fill=s['trim'])
            dr.rectangle([x0 - 4, y0 + 6, x1 + 4, y1 + 4], fill=s['trim']); dr.rectangle([x0, y0 + 2, x1, y1], fill=s['frame'] if s['kind'] != 'ko' else (236, 234, 226))
            glass(x0 + 3, y0 + 5, x1 - 3, y1 - 3, lit, rs, {'h': [0.5], 'v': [0.5]}, s['frame'] if s['kind'] != 'ko' else (236, 234, 226))
        if s.get('flood'): flood(x, y, w, h, s['flood'][1], 0.62)
for si, st in enumerate(STY):   # входна врата (свети винаги: стъклото, лампите)
    s = STY[st]; x, y, w, h = cell(f'{st}_vrata', MW, 128); rs = np.random.RandomState(500 + si)
    if s['kind'] in ('kl', 'ko'): blocks(x, y, w, h, dk(s['wall'], 0.95), 500 + si, bh=16)
    else: wall_fill(st, x, y, w, h, 500 + si)
    if s['kind'] in ('mb', 'mp', 'ms'):   # стъклена автоматична врата под козирка
        dr.rectangle([x + 8, y + 26, x + w - 8, y + h], fill=(70, 72, 76)); glass(x + 12, y + 30, x + w - 12, y + h - 2, ((255, 240, 214), 0), rs, {'v': [0.5]}, (70, 72, 76), cur=False)
        dr.rectangle([x + 2, y + 14, x + w - 2, y + 24], fill=(50, 52, 56)); dn.rectangle([x + 8, y + 21, x + w - 8, y + 24], fill=(255, 246, 226))
    else:   # двукрила дървена/бронзова врата с полукръгло горно стъкло и фенери
        x0, x1, y0 = x + 20, x + w - 20, y + 18; c = (92, 60, 38) if s['kind'] != 'tu' else (40, 60, 48)
        dr.rectangle([x0 - 7, y0 - 4, x1 + 7, y + h], fill=s['trim']); dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=(90, 110, 124)); dn.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=(255, 206, 140))
        dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y + h], fill=c); xm = (x0 + x1) // 2; dr.line([(xm, y0 + (x1 - x0) // 2), (xm, y + h)], fill=dk(c, 0.55), width=2)
        for q in (x0 + 4, xm + 4):
            for r in range(2): dr.rectangle([q, y0 + 36 + r * 34, q + (x1 - x0) // 2 - 8, y0 + 64 + r * 34], outline=dk(c, 0.7), width=2)
        for q in (x0 - 16, x1 + 9): dr.rectangle([q, y0 + 28, q + 7, y0 + 40], fill=(230, 220, 190)); dn.ellipse([q - 6, y0 + 22, q + 13, y0 + 46], fill=(255, 214, 150))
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
# ---------------------------------------------------------------- гаражни врати (свети винаги: прозорчетата и лампата над вратата), спешен вход
for n_, c, lc in (('gar_cherv', (186, 36, 32), (255, 226, 180)), ('gar_bql', (226, 228, 228), (226, 236, 250)), ('gar_sin', (44, 70, 120), (220, 232, 255))):
    x, y, w, h = cell(n_, 128, 144); noise(x, y, w, h, (96, 98, 100), 6, 1100 + len(n_))
    dr.rectangle([x + 6, y + 18, x + w - 6, y + h], fill=dk(c, 0.7))
    for r in range(y + 20, y + h, 18): dr.rectangle([x + 8, r, x + w - 8, r + 15], fill=c); dr.line([(x + 8, r + 15), (x + w - 8, r + 15)], fill=dk(c, 0.6), width=2)
    for q in range(4): px = x + 14 + q * 26; dr.rectangle([px, y + 40, px + 20, y + 52], fill=(110, 130, 146)); dn.rectangle([px, y + 40, px + 20, y + 52], fill=lc)
    dn.rectangle([x + 6, y + 18, x + w - 6, y + h], fill=dk(add(c, 30), 0.42))   # врата, осветена от лампата и от гаража отвътре
    dr.rectangle([x + 40, y + 4, x + w - 40, y + 12], fill=(60, 62, 66)); dn.rectangle([x + 40, y + 8, x + w - 40, y + 12], fill=(255, 246, 220))
    g_ = np.zeros((h - 18, w - 12, 3), np.float32); g_[:] = lc; g_ *= np.linspace(0.25, 0.75, h - 18)[:, None, None]   # светлото петно пред вратата (долу)
    base = np.asarray(nig.crop((x + 6, y + 18, x + w - 6, y + h))).astype(np.float32); nig.paste(Image.fromarray(np.clip(np.maximum(base, g_), 0, 255).astype('uint8')), (x + 6, y + 18))
x, y, w, h = cell('spesh', 256, 128); noise(x, y, w, h, (236, 236, 232), 5, 1120); rs = np.random.RandomState(1121)   # спешният вход: червена табела, стъклени врати, светнало
dr.rectangle([x, y + 4, x + w, y + 36], fill=(196, 30, 30)); f_ = fit('СПЕШНО ОТДЕЛЕНИЕ', w - 40, 24, h=32); dr.text((x + w // 2 + 14, y + 20), 'СПЕШНО ОТДЕЛЕНИЕ', font=f_, fill=WHITE, anchor='mm')
dn.rectangle([x, y + 4, x + w, y + 36], fill=(230, 40, 36)); dn.text((x + w // 2 + 14, y + 20), 'СПЕШНО ОТДЕЛЕНИЕ', font=f_, fill=(255, 255, 255), anchor='mm')
for im_d in (dr, dn): im_d.rectangle([x + 8, y + 10, x + 30, y + 30], fill=WHITE); im_d.rectangle([x + 16, y + 12, x + 22, y + 28], fill=(196, 30, 30)); im_d.rectangle([x + 10, y + 17, x + 28, y + 23], fill=(196, 30, 30))
dr.rectangle([x + 20, y + 44, x + w - 20, y + h], fill=(80, 84, 90)); glass(x + 24, y + 48, x + w - 24, y + h - 2, ((236, 244, 255), 0), rs, {'v': [0.25, 0.5, 0.75]}, (80, 84, 90), cur=False)
newrow()
# ---------------------------------------------------------------- табели (свети винаги): плоча с букви или издълбани в камъка (позлатени)
SIGNS = [('n_kmetstvo', 'КМЕТСТВО', 'kamak'), ('n_sad', 'СЪДЕБНА ПАЛАТА', 'kamak'), ('n_muzei', 'МУЗЕЙ', 'kamak'), ('n_opera', 'ОПЕРА', 'kamak'),
         ('n_teatar', 'ТЕАТЪР', 'kamak'), ('n_zala', 'КОНЦЕРТНА ЗАЛА', 'zlato'), ('n_uchilishte', 'УЧИЛИЩЕ', ((40, 110, 170), WHITE)),
         ('n_voda', 'ПРЕЧИСТВАТЕЛНА СТАНЦИЯ', ((30, 100, 150), WHITE)), ('n_pozharna', 'ПОЖАРНА', ((190, 30, 28), WHITE)),
         ('n_bolnica', 'БОЛНИЦА', ((246, 246, 244), (196, 30, 30))), ('n_policia', 'ПОЛИЦИЯ', ((24, 54, 120), WHITE)), ('n_teatar_us', 'ГРАНД ТЕАТЪР', ((30, 26, 30), (255, 214, 120)))]
for n_, t, kind in SIGNS:
    x, y, w, h = cell(n_, 336, 56)
    if kind in ('kamak', 'zlato'):
        noise(x, y, w, h, (226, 218, 198), 6, 1200 + len(t)); dr.rectangle([x + 2, y + 2, x + w - 3, y + h - 3], outline=(190, 182, 164), width=3)
        f_ = fit(t, w, 44, FS, h); fc = (176, 132, 50) if kind == 'zlato' else (70, 60, 44)
        dr.text((x + w // 2 + 1, y + h // 2 + 1), t, font=f_, fill=(150, 142, 126), anchor='mm'); dr.text((x + w // 2, y + h // 2), t, font=f_, fill=fc, anchor='mm')
        a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32) * 0.45 * np.array([1.0, 0.86, 0.64]); nig.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))   # прожектор
        dn.text((x + w // 2, y + h // 2), t, font=f_, fill=(255, 214, 140), anchor='mm')
    else:
        bg, fg = kind; dr.rectangle([x, y, x + w, y + h], fill=bg); f_ = fit(t, w, 44, FB, h)
        dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=dk(fg, 0.9), width=2); dr.text((x + w // 2, y + h // 2), t, font=f_, fill=fg, anchor='mm')
        dn.rectangle([x, y, x + w, y + h], fill=dk(bg, 0.55)); dn.text((x + w // 2, y + h // 2), t, font=f_, fill=fg, anchor='mm')
newrow()
# ---------------------------------------------------------------- емблеми (свети винаги)
def emblem(n_, draw):
    x, y, w, h = cell(n_, 96, 96)
    for d_ in (dr, dn): draw(d_, x, y, w, h)
emblem('e_krast', lambda d, x, y, w, h: (d.rectangle([x, y, x + w, y + h], fill=(246, 246, 244)), d.rectangle([x + 36, y + 12, x + 60, y + 84], fill=(206, 30, 30)), d.rectangle([x + 12, y + 36, x + 84, y + 60], fill=(206, 30, 30))))
def _pol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 54, 120)); d.polygon([(x + 16, y + 12), (x + 80, y + 12), (x + 80, y + 50), (x + 48, y + 86), (x + 16, y + 50)], fill=(236, 200, 90))
    c = (x + 48, y + 44); d.polygon([(c[0] + 22 * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.42), c[1] + 22 * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.42)) for k in range(10)], fill=(24, 54, 120))
emblem('e_policia', _pol)
def _poz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 30, 28)); d.ellipse([x + 14, y + 14, x + 82, y + 82], outline=(250, 220, 120), width=5)
    d.polygon([(x + 48, y + 22), (x + 66, y + 54), (x + 58, y + 74), (x + 38, y + 74), (x + 30, y + 54)], fill=(255, 196, 60)); d.polygon([(x + 48, y + 44), (x + 56, y + 62), (x + 48, y + 72), (x + 40, y + 62)], fill=(255, 246, 200))
emblem('e_pozhar', _poz)
def _gerb(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 206, 186)); d.polygon([(x + 18, y + 10), (x + 78, y + 10), (x + 78, y + 52), (x + 48, y + 88), (x + 18, y + 52)], fill=(160, 30, 36), outline=(214, 170, 70))
    d.rectangle([x + 30, y + 30, x + 66, y + 58], fill=(214, 170, 70)); [d.rectangle([x + 30 + k * 9, y + 22, x + 35 + k * 9, y + 30], fill=(214, 170, 70)) for k in range(5)]
emblem('e_gerb', _gerb)
x, y, w, h = cell('chasovnik', 96, 96); noise(x, y, w, h, (214, 206, 186), 6, 1300); dr.ellipse([x + 6, y + 6, x + w - 6, y + h - 6], fill=(240, 236, 222), outline=(40, 34, 28), width=4)
dn.ellipse([x + 9, y + 9, x + w - 9, y + h - 9], fill=(255, 236, 190))
for k in range(12): a = k * math.pi / 6; [d_.line([(x + 48 + 34 * math.cos(a), y + 48 + 34 * math.sin(a)), (x + 48 + 39 * math.cos(a), y + 48 + 39 * math.sin(a))], fill=(40, 34, 30), width=3) for d_ in (dr, dn)]
for d_ in (dr, dn): d_.line([(x + 48, y + 48), (x + 48, y + 22)], fill=(30, 26, 22), width=4); d_.line([(x + 48, y + 48), (x + 68, y + 56)], fill=(30, 26, 22), width=3)
# американската маркиза (светещи крушки) и вертикалната табела
x, y, w, h = cell('markiza', 256, 96); dr.rectangle([x, y, x + w, y + h], fill=(30, 26, 30)); dn.rectangle([x, y, x + w, y + h], fill=(40, 30, 24))
dr.rectangle([x + 14, y + 16, x + w - 14, y + h - 16], fill=(246, 240, 224)); dn.rectangle([x + 14, y + 16, x + w - 14, y + h - 16], fill=(255, 246, 222))
for k, t in enumerate(['ТАЗИ ВЕЧЕР', 'ГОЛЯМОТО ШОУ']): f_ = fit(t, w - 40, 22); [d_.text((x + w // 2, y + 32 + k * 30), t, font=f_, fill=(20, 18, 20), anchor='mm') for d_ in (dr, dn)]
for k in range(x + 6, x + w - 4, 10):
    for yy in (y + 6, y + h - 8): dr.ellipse([k, yy, k + 4, yy + 4], fill=(250, 230, 160)); dn.ellipse([k - 1, yy - 1, k + 5, yy + 5], fill=(255, 236, 150))
x, y, w, h = cell('tabela_v', 64, 256); dr.rectangle([x, y, x + w, y + h], fill=(150, 26, 30)); dn.rectangle([x, y, x + w, y + h], fill=(90, 16, 18))
for k, ch in enumerate('ТЕАТЪР'): f_ = F(34); [d_.text((x + w // 2, y + 24 + k * 40), ch, font=f_, fill=(255, 226, 150), anchor='mm') for d_ in (dr, dn)]
for yy in range(y + 4, y + h - 2, 9):
    for xx in (x + 3, x + w - 7): dr.ellipse([xx, yy, xx + 4, yy + 4], fill=(250, 230, 160)); dn.ellipse([xx, yy, xx + 4, yy + 4], fill=(255, 236, 150))
newrow()
# ---------------------------------------------------------------- класически детайли: колона, фронтон, фриз/корнизи, куполи, арка
x, y, w, h = cell('kolona', 64, 256); noise(x, y, w, h, (234, 228, 212), 6, 1400)
for k in range(4, w, 8): dr.rectangle([x + k, y + 14, x + k + 3, y + h - 14], fill=(200, 194, 178))
dr.rectangle([x, y, x + w, y + 12], fill=(222, 216, 200)); dr.rectangle([x, y + h - 12, x + w, y + h], fill=(222, 216, 200)); flood(x, y, w, h, 0.18, 0.7)
x, y, w, h = cell('frontone', 256, 96); noise(x, y, w, h, (226, 220, 204), 6, 1401); dr.polygon([(x + 24, y + h - 8), (x + w - 24, y + h - 8), (x + w // 2, y + 14)], outline=(186, 180, 164), width=4)
dr.ellipse([x + w // 2 - 16, y + 44, x + w // 2 + 16, y + 76], outline=(170, 164, 150), width=3); [dr.arc([x + w // 2 - 70 + k * 30, y + 60, x + w // 2 - 46 + k * 30, y + 84], 180, 360, fill=(176, 170, 156), width=2) for k in range(5) if k != 2]
flood(x, y, w, h, 0.35, 0.22)
for n_, c, fl in (('friz', (230, 224, 208), True), ('korniz_tamen', (64, 66, 70), False), ('korniz_zlato', (210, 170, 84), True), ('korniz_bql', (240, 240, 236), False)):
    x, y, w, h = cell(n_, 128, 48); noise(x, y, w, h, c, 8, 1410 + len(n_)); [dr.rectangle([x + k, y + 30, x + k + 5, y + 38], fill=dk(c, 0.82)) for k in range(2, w, 10)]
    dr.line([(x, y + 26), (x + w, y + 26)], fill=dk(c, 0.78), width=2); dr.line([(x, y + 6), (x + w, y + 6)], fill=add(c, 14), width=2)
    if fl: flood(x, y, w, h, 0.35, 0.3)
for n_, c, rib, lit in (('kupol_med', (92, 150, 128), (70, 120, 100), False), ('kupol_zlato', (214, 172, 80), (250, 222, 140), True), ('kupol_shist', (70, 76, 88), (110, 116, 128), False)):
    x, y, w, h = cell(n_, 128, 128); noise(x, y, w, h, c, 14, 1430 + len(n_)); grad(x, y, x + w, y + h, c, 20, -20)
    for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 3, y + h], fill=rib)
    if lit: flood(x, y, w, h, 0.28, 0.55, (1.0, 0.9, 0.7))
x, y, w, h = cell('kupol_staklo', 128, 128); grad(x, y, x + w, y + h, (120, 150, 170), 30, -20)
for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(200, 206, 212)); dn.rectangle([x + k, y, x + k + 2, y + h], fill=(0, 0, 0))
for k in range(0, h, 24): dr.line([(x, y + k), (x + w, y + k)], fill=(200, 206, 212), width=2)
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (255, 220, 160); a_ *= np.linspace(0.45, 0.9, h)[:, None, None]; nig.paste(Image.fromarray(a_.astype('uint8')), (x, y))   # отвътре свети (зала)
for k in range(0, w, 16): dn.rectangle([x + k, y, x + k + 2, y + h], fill=(40, 34, 26))
for n_, lit in (('arka', ((255, 214, 150), 0)), ('arka_t', ((255, 220, 160), 110))):   # висок сводест прозорец (2 етажа) — залата/фоайето
    x, y, w, h = cell(n_, 96, 208); rs = np.random.RandomState(1450 + len(n_)); blocks(x, y, w, h, (220, 210, 186), 1451)
    x0, x1, y0, y1 = x + 16, x + w - 16, y + 14, y + h - 14
    dr.ellipse([x0 - 6, y0 - 6, x1 + 6, y0 + (x1 - x0) + 6], fill=(240, 232, 214)); dr.rectangle([x0 - 6, y0 + (x1 - x0) // 2, x1 + 6, y1 + 6], fill=(240, 232, 214))
    dr.ellipse([x0, y0, x1, y0 + (x1 - x0)], fill=(64, 70, 62)); dr.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=(64, 70, 62))
    glass(x0 + 3, y0 + (x1 - x0) // 2, x1 - 3, y1 - 3, lit, rs, {'v': [0.5], 'h': [0.25, 0.5, 0.75]}, (64, 70, 62), cur=False)
    dr.ellipse([x0 + 3, y0 + 3, x1 - 3, y0 + (x1 - x0) - 3], fill=(96, 116, 130)); dn.ellipse([x0 + 3, y0 + 3, x1 - 3, y0 + (x1 - x0) - 3], fill=lit[0]); dg.ellipse([x0 + 3, y0 + 3, x1 - 3, y0 + (x1 - x0) - 3], fill=lit[1])
    flood(x, y, w, h, 0.22, 0.45)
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
    elif pat == 'bitum':
        rs = np.random.RandomState(seed)
        for k in range(8): px, py = rs.randint(w - 40), rs.randint(h - 30); dr.rectangle([x + px, y + py, x + px + 16 + rs.randint(24), y + py + 10 + rs.randint(20)], fill=dk(c, 0.8 + rs.rand() * 0.4))
        for k in range(0, w, 32): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.86), width=1)
    return x, y, w, h
roof('krov_bitum', (92, 92, 94), 16, 1500, 'bitum'); roof('krov_chakal', (150, 146, 138), 46, 1501); roof('keremidi', (164, 72, 50), 14, 1502, 'ker')
roof('shist', (70, 76, 88), 10, 1503, 'shist'); roof('med', (96, 150, 130), 14, 1504, 'shev'); roof('lamarina', (150, 154, 158), 8, 1505, 'shev'); roof('lamarina_cherv', (150, 46, 40), 8, 1506, 'shev')
x, y, w, h = roof('zelen_krov', (74, 120, 60), 40, 1507)
x, y, w, h = cell('heli', 128, 128); noise(x, y, w, h, (70, 72, 76), 8, 1510); dr.ellipse([x + 8, y + 8, x + 120, y + 120], outline=(240, 240, 236), width=5)
f_ = F(68); dr.text((x + 64, y + 64), 'H', font=f_, fill=(240, 240, 236), anchor='mm'); dn.ellipse([x + 5, y + 5, x + 123, y + 123], outline=(120, 255, 140), width=4); dn.text((x + 64, y + 64), 'H', font=f_, fill=(120, 110, 90), anchor='mm')
x, y, w, h = cell('voda_kragla', 256, 256); rs = np.random.RandomState(1520)   # утаител отгоре: вода, бетонен ръб, радиален мост
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (58, 96, 92); a_ += ((rs.rand(h, w) - 0.5) * 14)[..., None]; img.paste(Image.fromarray(np.clip(a_, 0, 255).astype('uint8')), (x, y))
dr.ellipse([x + 2, y + 2, x + w - 2, y + h - 2], outline=(176, 174, 168), width=10); dr.ellipse([x + 110, y + 110, x + 146, y + 146], fill=(176, 174, 168))
for k in range(0, 360, 30): a = math.radians(k); dr.line([(x + 128 + 30 * math.cos(a), y + 128 + 30 * math.sin(a)), (x + 128 + 118 * math.cos(a), y + 128 + 118 * math.sin(a))], fill=(78, 118, 112), width=1)
dr.rectangle([x + 128, y + 122, x + w - 8, y + 134], fill=(196, 196, 190)); dn.rectangle([x + 128, y + 126, x + w - 8, y + 130], fill=(255, 220, 150))   # мостът с лампичките
x, y, w, h = cell('voda_basein', 256, 128); rs = np.random.RandomState(1521)   # аерационен басейн: кафеникава вода с мехури
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (96, 104, 80); a_ += ((rs.rand(h, w) - 0.5) * 30)[..., None]; img.paste(Image.fromarray(np.clip(a_, 0, 255).astype('uint8')), (x, y))
for k in range(220): px, py = rs.randint(w), rs.randint(h); dr.ellipse([x + px, y + py, x + px + 3, y + py + 3], fill=(196, 200, 180))
for k in range(0, w, 64): dr.rectangle([x + k, y, x + k + 3, y + h], fill=(176, 174, 168))
for n_, c in (('beton', (176, 174, 168)), ('beton_tamen', (120, 120, 116)), ('metal_tamen', (44, 46, 50)), ('metal_svetal', (172, 176, 180)), ('kamak_svetal', (226, 220, 204)),
              ('stalbi', (206, 200, 186)), ('zlato', (214, 172, 80)), ('cherven', (190, 36, 32)), ('sin', (40, 74, 140)), ('bql', (240, 240, 236)), ('tirkoaz', (110, 180, 190)), ('zhalt', (232, 186, 40))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 8, 1530 + len(n_))
    if n_ == 'stalbi': [dr.line([(x, y + k), (x + w, y + k)], fill=dk(c, 0.7), width=2) for k in range(0, h, 12)]
    if n_ == 'kamak_svetal': flood(x, y, w, h, 0.3, 0.3)
    if n_ == 'zlato': flood(x, y, w, h, 0.4, 0.4, (1.0, 0.9, 0.7))
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_sin', (60, 130, 255)), ('svet_cherv', (255, 50, 40))):   # светещи ленти/лампи
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 1560); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('ograda', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(150, 154, 150)); [dr.rectangle([x + k, y, x + k + 2, y + h], fill=(70, 74, 78)) for k in range(0, w, 8)]; dr.rectangle([x, y, x + w, y + 4], fill=(70, 74, 78))
x, y, w, h = cell('kula_prozorci', 96, 104); brick(x, y, w, h, (150, 64, 48), (196, 182, 166), 1570)   # кулата за маркучи: тесни прозорчета
for q in (30, 58): dr.rectangle([x + q, y + 20, x + q + 10, y + 80], fill=(236, 232, 222)); dr.rectangle([x + q + 2, y + 22, x + q + 8, y + 78], fill=(70, 90, 110))
flood(x, y, w, h, 0.14, 0.22)

# нощем стените — слабо (тъмно копие на дневния цвят ~12 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.12).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
